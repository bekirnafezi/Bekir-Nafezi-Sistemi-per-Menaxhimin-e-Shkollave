import secrets
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import Perdorues, Nxenesi
from .parent_models import Prindi, PrindiNxenesi
from .permissions import EshteDrejtor
from rest_framework.authtoken.models import Token


def parent_data(raw):
    if not isinstance(raw, dict):
        raise ValidationError('Plotëso të dhënat e prindit.')
    fields = {'emri':150,'mbiemri':150,'email':254,'telefoni':30,'adresa':200,'qyteti':100,'lidhja':20}
    d = {}
    for key, limit in fields.items():
        v = raw.get(key)
        if not isinstance(v, str) or not v.strip() or len(v.strip()) > limit:
            raise ValidationError('Kontrollo fushën e prindit: ' + key)
        d[key] = v.strip()
    d['email'] = d['email'].lower()
    validate_email(d['email'])
    if d['lidhja'] not in dict(PrindiNxenesi.LIDHJET):
        raise ValidationError('Zgjidh lidhjen familjare.')
    return d


def link_parent(student, raw):
    d = parent_data(raw)
    user = Perdorues.objects.filter(email__iexact=d['email']).first()
    temporary = None
    if user:
        if user.roli != 'prind' or not hasattr(user, 'profili_prindit') or not user.is_active:
            raise ValidationError('Emaili i prindit i përket një llogarie tjetër ose joaktive.')
        if (user.first_name.casefold(), user.last_name.casefold()) != (d['emri'].casefold(), d['mbiemri'].casefold()):
            raise ValidationError('Emri dhe mbiemri nuk përputhen me llogarinë ekzistuese.')
        parent = user.profili_prindit
    else:
        temporary = secrets.token_urlsafe(18)
        user = Perdorues.objects.create_user(email=d['email'], password=temporary, first_name=d['emri'], last_name=d['mbiemri'], roli='prind')
        parent = Prindi.objects.create(perdorues=user, telefoni=d['telefoni'], adresa=d['adresa'], qyteti=d['qyteti'])
    link, created = PrindiNxenesi.objects.get_or_create(prindi=parent, nxenesi=student, defaults={'lidhja':d['lidhja']})
    if not created and link.lidhja != d['lidhja']:
        raise ValidationError('Lidhja familjare ekziston me një vlerë tjetër.')
    return {'email':user.email,'fjalekalim_perkohshem':temporary,'lidhja_id':link.pk}


@api_view(['GET','POST'])
@permission_classes([EshteDrejtor])
def parent_manage_api(request):
    if request.method == 'GET':
        return Response({'nxenesit':[{'id':s.pk,'emri':str(s),'klasa':s.klasa.emri} for s in Nxenesi.objects.select_related('perdorues','klasa').order_by('pk')], 'lidhjet':[{'id':l.pk,'prindi':l.prindi.perdorues.get_full_name(),'email':l.prindi.perdorues.email,'aktiv':l.prindi.perdorues.is_active,'nxenesi':str(l.nxenesi),'lidhja':l.get_lidhja_display()} for l in PrindiNxenesi.objects.select_related('prindi__perdorues','nxenesi__perdorues')]})
    try:
        with transaction.atomic():
            action = request.data.get('veprimi','lidh')
            if action == 'lidh':
                student = Nxenesi.objects.get(pk=request.data.get('nxenesi'))
                result = link_parent(student, request.data.get('prindi'))
            else:
                link = PrindiNxenesi.objects.select_related('prindi__perdorues').get(pk=request.data.get('lidhja_id'))
                parent, user = link.prindi, link.prindi.perdorues
                if action == 'reset':
                    temporary = secrets.token_urlsafe(18)
                    user.set_password(temporary)
                    user.save(update_fields=['password'])
                    parent.duhet_fjalekalim = True
                    parent.save(update_fields=['duhet_fjalekalim'])
                    Token.objects.filter(user=user).delete()
                    result = {'email':user.email,'fjalekalim_perkohshem':temporary}
                elif action in ('aktivizo','caktivizo'):
                    user.is_active = action == 'aktivizo'
                    user.save(update_fields=['is_active'])
                    Token.objects.filter(user=user).delete()
                    result = {'mesazhi':'Statusi u përditësua.'}
                elif action == 'shkeput':
                    link.delete()
                    result = {'mesazhi':'Lidhja u largua.'}
                else:
                    raise ValidationError('Veprim i panjohur.')
        response = Response(result)
        response['Cache-Control'] = 'no-store'
        return response
    except (ValidationError, ValueError, TypeError, Nxenesi.DoesNotExist, PrindiNxenesi.DoesNotExist, IntegrityError, OverflowError) as exc:
        return Response({'gabim':getattr(exc,'messages',['Kontrollo të dhënat.'])}, status=400)
