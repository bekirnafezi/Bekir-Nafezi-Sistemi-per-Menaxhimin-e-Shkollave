from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token
from .models import Perdorues, Klasa, Nxenesi, Mesimdhenesi, Lenda, Angazhimi, Nota, Mungesa, NdryshimEvidence
from .parent_models import Prindi, PrindiNxenesi, KerkesaPrindit
from .parent_registration import link_parent


class ParentModuleTests(TestCase):
    def setUp(self):
        self.client=APIClient()
        self.director=self.user('director','drejtor')
        self.teacher=self.user('teacher','mesimdhenes')
        self.outsider=self.user('outsider','mesimdhenes')
        self.guardian=Mesimdhenesi.objects.create(perdorues=self.teacher)
        Mesimdhenesi.objects.create(perdorues=self.outsider)
        self.cls=Klasa.objects.create(emri='6/1',kujdestari=self.guardian)
        self.student=Nxenesi.objects.create(perdorues=self.user('student','nxenes'),klasa=self.cls)
        self.second=Nxenesi.objects.create(perdorues=self.user('second','nxenes'),klasa=self.cls)
        self.assignment=Angazhimi.objects.create(klasa=self.cls,mesimdhenesi=self.guardian,lenda=Lenda.objects.create(emri='Matematikë'))
        self.details=dict(emri='Prind',mbiemri='Test',email='parent@example.test',telefoni='044123456',adresa='Rruga Test',qyteti='Prizren',lidhja='babai')
        self.created=link_parent(self.student,self.details)
        self.parent=Perdorues.objects.get(email=self.details['email'])
        self.link=PrindiNxenesi.objects.get(pk=self.created['lidhja_id'])
    def user(self,n,role):
        return Perdorues.objects.create_user(email=f'{n}@example.test',password='Test-Password-927!',roli=role,first_name=n)
    def auth(self,u):
        token,_=Token.objects.get_or_create(user=u)
        self.client.credentials(HTTP_AUTHORIZATION='Token '+token.key)
    def ready(self):
        p=self.parent.profili_prindit;p.duhet_fjalekalim=False;p.save(update_fields=['duhet_fjalekalim']);self.auth(self.parent)
    def post(self,url,d):
        return self.client.post(url,d,format='json')
    def test_automatic_creation_and_rollback(self):
        self.auth(self.director)
        data=dict(emri='Student',mbiemri='Test',email='new@example.test',fjalekalimi='Strong-Password-842!',klasa=self.cls.pk,prindi={**self.details,'email':'secondparent@example.test'})
        response=self.post('/api/nxenesit/regjistro/',data)
        self.assertEqual(response.status_code,201,response.data)
        self.assertTrue(response.data['prindi']['fjalekalim_perkohshem'])
        self.assertTrue(PrindiNxenesi.objects.filter(nxenesi__perdorues__email=data['email'],prindi__perdorues__email='secondparent@example.test').exists())
        data.update(email='rollback@example.test',prindi={**self.details,'email':self.director.email})
        self.assertEqual(self.post('/api/nxenesit/regjistro/',data).status_code,400)
        self.assertFalse(Perdorues.objects.filter(email='rollback@example.test').exists())
    def test_existing_parent_multiple_children(self):
        r=link_parent(self.second,self.details)
        self.assertIsNone(r['fjalekalim_perkohshem']);self.assertEqual(Prindi.objects.count(),1);self.assertEqual(self.parent.profili_prindit.femijet.count(),2)
    def test_first_login_and_generic_login_block(self):
        self.client.credentials()
        d={'email':self.parent.email,'password':self.created['fjalekalim_perkohshem']}
        self.assertEqual(self.post('/api/auth/login/',d).status_code,403)
        r=self.post('/api/prindi/hyr/',d);self.assertTrue(r.data['duhet_fjalekalim']);self.assertNotIn('token',r.data)
        r=self.post('/api/prindi/hyr/',{**d,'fjalekalimi_i_ri':'New-Secure-Password-874!'});self.assertEqual(r.status_code,200,r.data);self.assertIn('token',r.data)
        self.parent.refresh_from_db();self.assertTrue(self.parent.check_password('New-Secure-Password-874!'))
    def test_child_data_isolation(self):
        other=link_parent(self.second,{**self.details,'email':'otherparent@example.test'})
        Nota.objects.create(nxenesi=self.student,angazhimi=self.assignment,data=timezone.localdate(),vleresimi=4)
        Nota.objects.create(nxenesi=self.second,angazhimi=self.assignment,data=timezone.localdate(),vleresimi=5)
        self.ready()
        r=self.client.get(f'/api/prindi/femija/{self.link.pk}/');self.assertEqual(r.status_code,200);self.assertEqual([n['nota'] for n in r.data['notat']],[4]);self.assertEqual(r.data['mesatarja'],4)
        self.assertEqual(self.client.get(f"/api/prindi/femija/{other['lidhja_id']}/").status_code,404)
        self.assertEqual(self.client.get(f"/api/prindi/femija/{other['lidhja_id']}/foto/").status_code,404)
        self.assertEqual(self.post('/api/notat/',{'nxenesi':self.student.pk,'angazhimi':self.assignment.pk,'vleresimi':5}).status_code,403)
        self.assertEqual(self.client.get('/api/prindi/menaxhimi/').status_code,403)
    def test_request_and_reply_permissions(self):
        self.ready();url='/api/prindi/komunikimi/'
        data=dict(lidhja=self.link.pk,marresi=self.outsider.pk,lloji='ankese',titulli='Test',pershkrimi='Përshkrim')
        self.assertEqual(self.post(url,data).status_code,403)
        data['marresi']=self.teacher.pk;r=self.post(url,data);self.assertEqual(r.status_code,201,r.data);rid=r.data['id']
        answer=dict(veprimi='pergjigju',id=rid,statusi='pergjigjur',pergjigjja='Përgjigje')
        self.auth(self.outsider);self.assertEqual(self.client.get(url).data['kerkesat'],[]);self.assertEqual(self.post(url,answer).status_code,403)
        self.auth(self.teacher);self.assertEqual(self.post(url,answer).status_code,200)
        self.auth(self.parent);self.assertEqual(self.client.get(url).data['kerkesat'][0]['pergjigjja'],'Përgjigje')
    def test_absence_approval_updates_history(self):
        m=Mungesa.objects.create(nxenesi=self.student,angazhimi=self.assignment,data=timezone.localdate(),ora_mesimore=1)
        self.ready();url='/api/prindi/komunikimi/'
        r=self.post(url,dict(lidhja=self.link.pk,marresi=self.teacher.pk,lloji='arsyetim',mungesa=m.pk,titulli='Mungesë',pershkrimi='Arsye familjare'));self.assertEqual(r.status_code,201,r.data)
        self.auth(self.teacher);r=self.post(url,dict(veprimi='pergjigju',id=r.data['id'],statusi='miratuar',pergjigjja='Miratohet.'));self.assertEqual(r.status_code,200,r.data)
        m.refresh_from_db();self.assertEqual(m.statusi,'e_arsyeshme');self.assertTrue(NdryshimEvidence.objects.filter(lloji='mungesa',rekordi_id=m.pk).exists())
    def test_staff_notification_and_deactivation(self):
        self.ready();self.auth(self.director);url='/api/prindi/komunikimi/'
        self.assertEqual(self.post(url,dict(lidhja=self.link.pk,lloji='njoftim',titulli='Takim',pershkrimi='Takim me prindër')).status_code,201)
        self.auth(self.parent);self.assertFalse(self.client.get(url).data['kerkesat'][0]['lexuar_prindi'])
        self.auth(self.director);self.assertEqual(self.post('/api/prindi/menaxhimi/',dict(veprimi='caktivizo',lidhja_id=self.link.pk)).status_code,200)
        self.assertFalse(Token.objects.filter(user=self.parent).exists())
