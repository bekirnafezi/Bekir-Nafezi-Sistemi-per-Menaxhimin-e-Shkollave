from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token

from .models import Perdorues, Klasa


class AuthValidationTests(TestCase):

    # Krijimi i të dhënave testuese
    @classmethod
    def setUpTestData(cls):

        cls.fjalekalimi = "TestPassword2026!"

        cls.drejtori = Perdorues.objects.create_user(
            email="drejtori@example.test",
            password=cls.fjalekalimi,
            first_name="Drejtor",
            last_name="Test",
            roli="drejtor"
        )

        cls.nxenesi = Perdorues.objects.create_user(
            email="nxenesi@example.test",
            password=cls.fjalekalimi,
            first_name="Nxenes",
            last_name="Test",
            roli="nxenes"
        )

        cls.klasa = Klasa.objects.create(
            emri="7/1"
        )

    def setUp(self):
        self.client = APIClient()

        self.login_url = "/api/auth/login/"
        self.regjistrimi_url = "/api/nxenesit/regjistro/"

    # Të dhënat bazë për regjistrimin e një nxënësi
    def te_dhenat_nxenesit(self):
        return {
            "emri": "Erion",
            "mbiemri": "Test",
            "email": "erion@example.test",
            "fjalekalimi": "TestPassword2026!",
            "klasa": self.klasa.id
        }

    # TESTI 1: Hyrja me kredenciale të sakta
    def test_login_me_kredenciale_te_sakta(self):

        response = self.client.post(
            self.login_url,
            {
                "email": self.drejtori.email,
                "password": self.fjalekalimi
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            response.data.get("token")
        )

    # TESTI 2: Hyrja me fjalëkalim të gabuar
    def test_login_me_fjalekalim_te_gabuar(self):

        response = self.client.post(
            self.login_url,
            {
                "email": self.drejtori.email,
                "password": "FjalekalimGabim"
            },
            format="json"
        )

        self.assertIn(
            response.status_code,
            [400, 401]
        )

        self.assertFalse(
            Token.objects.filter(
                user=self.drejtori
            ).exists()
        )

    # TESTI 3: Regjistrimi pa autentikim
    def test_regjistrimi_pa_autentikim(self):

        response = self.client.post(
            self.regjistrimi_url,
            self.te_dhenat_nxenesit(),
            format="json"
        )

        self.assertIn(
            response.status_code,
            [401, 403]
        )

        self.assertFalse(
            Perdorues.objects.filter(
                email="erion@example.test"
            ).exists()
        )

    # TESTI 4: Nxënësi tenton të regjistrojë nxënës tjetër
    def test_regjistrimi_nga_rol_i_paautorizuar(self):

        self.client.force_authenticate(
            user=self.nxenesi
        )

        response = self.client.post(
            self.regjistrimi_url,
            self.te_dhenat_nxenesit(),
            format="json"
        )

        self.assertEqual(response.status_code, 403)

        self.assertFalse(
            Perdorues.objects.filter(
                email="erion@example.test"
            ).exists()
        )

    # TESTI 5: Regjistrimi me email ekzistues
    def test_regjistrimi_me_email_te_dyfishte(self):

        self.client.force_authenticate(
            user=self.drejtori
        )

        data = self.te_dhenat_nxenesit()
        data["email"] = self.nxenesi.email

        response = self.client.post(
            self.regjistrimi_url,
            data,
            format="json"
        )

        self.assertIn(
            response.status_code,
            [400, 409]
        )

        self.assertEqual(
            Perdorues.objects.filter(
                email=self.nxenesi.email
            ).count(),
            1
        )

    # TESTI 6: Regjistrimi pa emër
    def test_regjistrimi_me_emer_te_zbrazet(self):

        self.client.force_authenticate(
            user=self.drejtori
        )

        data = self.te_dhenat_nxenesit()
        data["emri"] = ""

        response = self.client.post(
            self.regjistrimi_url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.assertFalse(
            Perdorues.objects.filter(
                email=data["email"]
            ).exists()
        )

    # TESTI 7: Regjistrimi me email të pavlefshëm të prindit
    def test_email_i_pavlefshem_i_prindit(self):

        self.client.force_authenticate(
            user=self.drejtori
        )

        data = self.te_dhenat_nxenesit()

        data["prindi"] = {
            "emri": "Besnik",
            "mbiemri": "Test",
            "email": "email-i-pavlefshem",
            "telefoni": "044000000",
            "adresa": "Rruga Testuese",
            "qyteti": "Prizren",
            "lidhja": "babai"
        }

        response = self.client.post(
            self.regjistrimi_url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        # Nuk duhet të krijohet as nxënësi
        # nëse të dhënat e prindit janë të pavlefshme.
        self.assertFalse(
            Perdorues.objects.filter(
                email=data["email"]
            ).exists()
        )