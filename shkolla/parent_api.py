from collections import defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile
from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes, authentication_classes, throttle_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import AnonRateThrottle
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from .models import Perdorues, Mesimdhenesi, Angazhimi, Nota, Mungesa, Vendim, Aktivitet, NjoftimMesimdhenesi
from .parent_models import Prindi, PrindiNxenesi, KerkesaPrindit
from .student_portal import _avg
from .student_photo_api import prepare_photo
from .evidenca_permissions import mund_te_arsyetoje_mungese
from .evidenca_api import MungesaEvidencaSerializer, regjistro_historikun


def problem(message, code=400):
    return Response({'gabim': message}, status=code)


def name(u):
    return u.get_full_name().strip() or u.email


def parent(u):
    if u.is_authenticated and u.is_active and u.roli == 'prind':
        return Prindi.objects.filter(perdorues=u, duhet_fjalekalim=False).first()
    return None


def staff(u):
    return u.is_authenticated and u.is_active and (u.roli == 'drejtor' or (u.roli == 'mesimdhenes' and Mesimdhenesi.objects.filter(perdorues=u, miratuar=True).exists()))


def staff_links(u):
    qs = PrindiNxenesi.objects.filter(prindi__perdorues__is_active=True)
    if u.roli == 'drejtor':
        return qs
    return qs.filter(Q(nxenesi__klasa__kujdestari__perdorues=u) | Q(nxenesi__klasa__angazhimet__mesimdhenesi__perdorues=u)).distinct()


def recipients(s):
    ids = Angazhimi.objects.filter(klasa=s.klasa, mesimdhenesi__miratuar=True).values_list('mesimdhenesi__perdorues_id', flat=True)
    guardian = s.klasa.kujdestari
    return Perdorues.objects.filter(is_active=True).filter(Q(roli='drejtor') | Q(roli='mesimdhenes', pk__in=ids) | Q(roli='mesimdhenes', pk=guardian.perdorues_id if guardian and guardian.miratuar else None)).distinct()


def label_staff(u, s):
    if u.roli == 'drejtor': return 'Drejtori'
    if s.klasa.kujdestari_id and s.klasa.kujdestari.perdorues_id == u.pk: return 'Kujdestari'
    subjects = Angazhimi.objects.filter(klasa=s.klasa,mesimdhenesi__perdorues=u).values_list('lenda__emri',flat=True)
    return 'Mësimdhënësi – ' + ', '.join(subjects)


def profile(p):
    u=p.perdorues
    return dict(id=p.pk, emri=name(u), email=u.email, telefoni=p.telefoni, adresa=p.adresa, qyteti=p.qyteti, foto=photo_path(p).is_file())


def link_row(l):
    s=l.nxenesi
    return dict(id=l.pk, nxenesi_id=s.pk, emri=str(s), klasa=s.klasa.emri, lidhja=l.lidhja, prindi=name(l.prindi.perdorues))


def row(r):
    return dict(id=r.pk, lidhja=r.lidhja_id, nxenesi=str(r.lidhja.nxenesi), prindi=name(r.lidhja.prindi.perdorues), punonjesi=name(r.punonjesi), nga_prindi=r.nga_prindi, lloji=r.lloji, titulli=r.titulli, pershkrimi=r.pershkrimi, statusi=r.statusi, pergjigjja=r.pergjigjja, nga_data=r.nga_data, deri_data=r.deri_data, mungesa=r.mungesa_id, data=r.krijuar.isoformat(), lexuar_prindi=r.lexuar_prindi, lexuar_punonjesi=r.lexuar_punonjesi)


class ParentLoginLimit(AnonRateThrottle):
    rate='8/min'


def login_page(request):
    return render(request,'shkolla/parent_login.html')


def portal_page(request, section='femija'):
    if section not in ('femija','notat','mungesat','komunikimi','kerkesat','njoftimet','aktivitetet','profili','stafi','menaxhimi'):
        raise Http404
    return render(request,'shkolla/parent_portal.html', {'section':section})


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
@throttle_classes([ParentLoginLimit])
def login_api(request):
    email,password=request.data.get('email'),request.data.get('password')
    if not isinstance(email,str) or not isinstance(password,str): return problem('Plotëso të dhënat.')
    u=authenticate(request,email=email.strip().lower(),password=password)
    if not u or u.roli != 'prind' or not u.is_active:
        return problem('Emaili ose fjalëkalimi nuk është i saktë.',401)
    p=Prindi.objects.filter(perdorues=u).first()
    if not p or not p.femijet.exists(): return problem('Kontakto shkollën për lidhjen me fëmijën.',403)
    if p.duhet_fjalekalim:
        new=request.data.get('fjalekalimi_i_ri')
        if not new: return Response({'duhet_fjalekalim':True})
        if not isinstance(new,str) or new==password: return problem('Zgjidh një fjalëkalim të ri.')
        try: validate_password(new,u)
        except ValidationError as exc: return problem(exc.messages)
        with transaction.atomic():
            u.set_password(new); u.save(update_fields=['password'])
            p.duhet_fjalekalim=False; p.save(update_fields=['duhet_fjalekalim'])
            Token.objects.filter(user=u).delete()
    token,_=Token.objects.get_or_create(user=u)
    res=Response({'token':token.key}); res['Cache-Control']='no-store'; return res


@api_view(['GET','PATCH'])
@permission_classes([IsAuthenticated])
def profile_api(request):
    p=parent(request.user)
    if not p: return problem('Qasje e ndaluar.',403)
    if request.method=='PATCH':
        data=request.data
        try:
            if 'password' in data:
                current=data.get('current_password'); new=data.get('password')
                if not isinstance(current,str) or not isinstance(new,str) or not request.user.check_password(current) or new==current: return problem('Kontrollo fjalëkalimet.')
                validate_password(new,request.user)
                with transaction.atomic():
                    request.user.set_password(new); request.user.save(update_fields=['password']); Token.objects.filter(user=request.user).delete()
                return Response({'hyr_serish':True})
            for key,limit in [('telefoni',30),('adresa',200),('qyteti',100)]:
                val=data.get(key)
                if not isinstance(val,str) or not val.strip() or len(val.strip())>limit: return problem('Kontrollo të dhënat e profilit.')
                setattr(p,key,val.strip())
            p.save(update_fields=['telefoni','adresa','qyteti'])
        except ValidationError as exc: return problem(exc.messages)
    return Response({'profili':profile(p),'femijet':[link_row(l) for l in p.femijet.select_related('nxenesi__perdorues','nxenesi__klasa','prindi__perdorues')]})


def photo_path(p): return Path(settings.BASE_DIR)/'private_parent_photos'/f'prindi_{p.pk}.jpg'


@api_view(['GET','POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser,FormParser])
def photo_api(request):
    p=parent(request.user)
    if not p: return problem('Qasje e ndaluar.',403)
    path=photo_path(p)
    if request.method=='GET':
        if not path.is_file(): return problem('Nuk ka fotografi.',404)
        res=FileResponse(path.open('rb'),content_type='image/jpeg'); res['Cache-Control']='private, no-store';res['X-Content-Type-Options']='nosniff'; return res
    upload=request.FILES.get('foto')
    if not upload: return problem('Zgjidh fotografinë.')
    try: content=prepare_photo(upload)
    except (ValueError,ImportError) as exc: return problem(str(exc))
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=None
    try:
        with NamedTemporaryFile(dir=path.parent,delete=False) as f: temp=Path(f.name);f.write(content)
        temp.replace(path)
    finally:
        if temp: temp.unlink(missing_ok=True)
    return Response({'mesazhi':'Fotografia u ruajt.'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def child_api(request,pk):
    p=parent(request.user)
    if not p: return problem('Qasje e ndaluar.',403)
    l=p.femijet.filter(pk=pk).select_related('nxenesi__perdorues','nxenesi__klasa__kujdestari__perdorues').first()
    if not l: return problem('Fëmija nuk është i lidhur me llogarinë.',404)
    s=l.nxenesi; guardian=s.klasa.kujdestari
    groups=defaultdict(list); grades=[]; absences=[]; notices=[]
    for n in Nota.objects.filter(nxenesi=s).select_related('angazhimi__lenda','angazhimi__mesimdhenesi__perdorues').order_by('-data','-pk'):
        subject=n.angazhimi.lenda.emri; groups[subject].append(n.vleresimi)
        grades.append(dict(id=n.pk,lenda=subject,nota=n.vleresimi,data=n.data,mesimdhenesi=name(n.angazhimi.mesimdhenesi.perdorues)))
        notices.append(dict(key=f'nota:{n.pk}',titulli='Notë e regjistruar',permbajtja=f'{subject}: {n.vleresimi}',data=str(n.data),derguesi='Evidenca'))
    for m in Mungesa.objects.filter(nxenesi=s).select_related('angazhimi__lenda').order_by('-data','-pk'):
        absences.append(dict(id=m.pk,lenda=m.angazhimi.lenda.emri,ora=m.ora_mesimore,data=m.data,statusi=m.statusi,arsyetimi=m.arsyetimi))
        notices.append(dict(key=f'mungesa:{m.pk}:{m.statusi}',titulli='Mungesë e regjistruar',permbajtja=f'{m.angazhimi.lenda.emri} – {m.get_statusi_display()}',data=str(m.data),derguesi='Evidenca'))
    for d in Vendim.objects.filter(Q(kategoria='shkolle')|Q(kategoria='nxenes',nxenesi=s)):
        notices.append(dict(key=f'vendim:{d.pk}',titulli=d.titulli,permbajtja=d.permbajtja,data=str(d.data_vendimit),derguesi='Drejtori'))
    for n in NjoftimMesimdhenesi.objects.filter(nxenesit=s):
        notices.append(dict(key=f'njoftim:{n.pk}',titulli=n.titulli,permbajtja=n.permbajtja,data=n.krijuar_me.date().isoformat(),derguesi=n.derguesi))
    averages=[dict(lenda=k,mesatarja=_avg(v),notat=len(v)) for k,v in sorted(groups.items())]
    return Response({'femija':link_row(l),'id_nxenesi':f'NX-{s.pk:04d}','kujdestari':name(guardian.perdorues) if guardian else None,'email':s.perdorues.email,'angazhimet':[dict(lenda=a.lenda.emri,mesimdhenesi=name(a.mesimdhenesi.perdorues)) for a in Angazhimi.objects.filter(klasa=s.klasa).select_related('lenda','mesimdhenesi__perdorues')], 'mesatarja':_avg([x['mesatarja'] for x in averages]),'mesataret':averages,'notat':grades,'mungesat':absences,'marresit':[dict(id=u.pk,emri=name(u),roli=label_staff(u,s)) for u in recipients(s)],'njoftimet':sorted(notices,key=lambda x:x['data'],reverse=True),'aktivitetet':list(Aktivitet.objects.order_by('-data','-pk').values('emri','data','statusi','arsye_anulimi'))})


@api_view(['GET','POST'])
@permission_classes([IsAuthenticated])
def communication_api(request):
    u=request.user; p=parent(u); employee=staff(u)
    if not p and not employee: return problem('Qasje e ndaluar.',403)
    links=p.femijet.all() if p else staff_links(u)
    qs=KerkesaPrindit.objects.filter(lidhja__in=links)
    if employee: qs=qs.filter(punonjesi=u)
    if request.method=='GET':
        return Response({'profili':profile(p) if p else {'emri':name(u),'email':u.email,'roli':u.roli},'lidhjet':[link_row(l) for l in links.select_related('nxenesi__perdorues','nxenesi__klasa','prindi__perdorues')], 'kerkesat':[row(r) for r in qs.select_related('lidhja__nxenesi__perdorues','lidhja__prindi__perdorues','punonjesi').order_by('-perditesuar','-pk')]})
    d=request.data; action=d.get('veprimi','dergo')
    try:
        with transaction.atomic():
            if action=='lexuar':
                qs.filter(pk=d.get('id')).update(**({'lexuar_prindi':True} if p else {'lexuar_punonjesi':True})); return Response({'mesazhi':'Lexuar.'})
            if action=='pergjigju':
                r=qs.select_for_update().filter(pk=d.get('id'),statusi='ne_shqyrtim').first()
                if not r or r.nga_prindi==bool(p): return problem('Kërkesa nuk mund të shqyrtohet.',403)
                answer=d.get('pergjigjja'); decision=d.get('statusi')
                choices=('miratuar','refuzuar') if r.lloji in ('leje','arsyetim','takim') else ('pergjigjur',)
                if decision not in choices or not isinstance(answer,str) or not answer.strip() or len(answer)>3000: return problem('Shkruaj përgjigjen dhe zgjidh statusin.')
                if r.lloji=='arsyetim' and decision=='miratuar':
                    m=Mungesa.objects.select_for_update().filter(pk=r.mungesa_id,nxenesi=r.lidhja.nxenesi).first()
                    if not m or not mund_te_arsyetoje_mungese(u,m): return problem('Vetëm kujdestari ose drejtori mund ta arsyetojë mungesën.',403)
                    before=MungesaEvidencaSerializer(m).data
                    m.statusi='e_arsyeshme';m.arsyetimi=r.pershkrimi;m.arsyetuar_nga=u;m.data_arsyetimit=timezone.now();m.save(update_fields=['statusi','arsyetimi','arsyetuar_nga','data_arsyetimit'])
                    regjistro_historikun('mungesa',m.pk,'ndryshim',u,para=before,pas=MungesaEvidencaSerializer(m).data,arsyeja=answer.strip())
                r.statusi=decision;r.pergjigjja=answer.strip();r.lexuar_prindi=bool(p);r.lexuar_punonjesi=bool(employee);r.save();return Response(row(r))
            if action!='dergo': return problem('Veprim i panjohur.')
            l=links.filter(pk=d.get('lidhja')).first()
            if not l: return problem('Lidhje e pavlefshme.',403)
            target=recipients(l.nxenesi).filter(pk=d.get('marresi')).first() if p else u
            if not target: return problem('Marrësi nuk është i autorizuar.',403)
            kind=d.get('lloji'); title=d.get('titulli'); body=d.get('pershkrimi')
            allowed=('mesazh','leje','ankese','arsyetim','takim') if p else ('mesazh','njoftim')
            if kind not in allowed or not isinstance(title,str) or not title.strip() or len(title)>150 or not isinstance(body,str) or not body.strip() or len(body)>3000: return problem('Plotëso të gjitha fushat.')
            start=end=None; absence=None
            if kind=='leje':
                start=parse_date(str(d.get('nga_data','')));end=parse_date(str(d.get('deri_data','')))
                if not start or not end or end<start or start<timezone.localdate(): return problem('Kontrollo datat e lejes.')
            if kind=='arsyetim':
                absence=Mungesa.objects.filter(pk=d.get('mungesa'),nxenesi=l.nxenesi).first()
                if not absence or not mund_te_arsyetoje_mungese(target,absence): return problem('Zgjidh mungesën dhe kujdestarin ose drejtorin.',403)
                if absence.statusi=='e_arsyeshme': return problem('Mungesa tashmë është arsyetuar.')
                if KerkesaPrindit.objects.filter(lidhja=l,mungesa=absence,statusi='ne_shqyrtim').exists(): return problem('Ekziston një kërkesë në shqyrtim.')
            r=KerkesaPrindit.objects.create(lidhja=l,punonjesi=target,nga_prindi=bool(p),lloji=kind,titulli=title.strip(),pershkrimi=body.strip(),nga_data=start,deri_data=end,mungesa=absence,lexuar_prindi=bool(p),lexuar_punonjesi=bool(employee))
            return Response(row(r),status=201)
    except (ValueError,TypeError,OverflowError): return problem('Kontrollo të dhënat e kërkesës.')


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def child_photo_api(request, pk):
    p = parent(request.user)
    if not p: return problem('Qasje e ndaluar.',403)
    l = p.femijet.filter(pk=pk).select_related('nxenesi').first()
    if not l: return problem('Fëmija nuk është i lidhur me llogarinë.',404)
    from .student_photo_api import photo_path as student_photo_path
    path = student_photo_path(l.nxenesi)
    if not path.is_file(): return problem('Nuk ka fotografi.',404)
    response = FileResponse(path.open('rb'),content_type='image/jpeg')
    response['Cache-Control'] = 'private, no-store'
    response['X-Content-Type-Options'] = 'nosniff'
    return response
