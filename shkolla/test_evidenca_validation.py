from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import (
    Perdorues,
    Klasa,
    Mesimdhenesi,
    Nxenesi,
    Lenda,
    Angazhimi,
    Nota,
    Mungesa,
    NdryshimEvidence
)


class EvidencaValidationTests(TestCase):

    # Krijimi i të dhënave testuese
    @classmethod
    def setUpTestData(cls):

        cls.perdoruesi_m = Perdorues.objects.create_user(
            email="mesimdhenesi@example.test",
            password="TestPassword2026!",
            first_name="Arben",
            last_name="Test",
            roli="mesimdhenes"
        )

        cls.perdoruesi_m2 = Perdorues.objects.create_user(
            email="mesimdhenesi2@example.test",
            password="TestPassword2026!",
            first_name="Blerim",
            last_name="Test",
            roli="mesimdhenes"
        )

        cls.mesimdhenesi = Mesimdhenesi.objects.create(
            perdorues=cls.perdoruesi_m,
            miratuar=True
        )

        cls.mesimdhenesi2 = Mesimdhenesi.objects.create(
            perdorues=cls.perdoruesi_m2,
            miratuar=True
        )

        cls.klasa = Klasa.objects.create(
            emri="6/1",
            kujdestari=cls.mesimdhenesi
        )

        cls.klasa2 = Klasa.objects.create(
            emri="7/1",
            kujdestari=cls.mesimdhenesi2
        )

        cls.perdoruesi_n = Perdorues.objects.create_user(
            email="nxenesi@example.test",
            password="TestPassword2026!",
            first_name="Erion",
            last_name="Test",
            roli="nxenes"
        )

        cls.perdoruesi_n2 = Perdorues.objects.create_user(
            email="nxenesi2@example.test",
            password="TestPassword2026!",
            first_name="Drenit",
            last_name="Test",
            roli="nxenes"
        )

        cls.nxenesi = Nxenesi.objects.create(
            perdorues=cls.perdoruesi_n,
            klasa=cls.klasa
        )

        cls.nxenesi2 = Nxenesi.objects.create(
            perdorues=cls.perdoruesi_n2,
            klasa=cls.klasa2
        )

        cls.lenda = Lenda.objects.create(
            emri="Matematike"
        )

        cls.angazhimi = Angazhimi.objects.create(
            mesimdhenesi=cls.mesimdhenesi,
            klasa=cls.klasa,
            lenda=cls.lenda
        )

    def setUp(self):

        self.client = APIClient()

        self.client.force_authenticate(
            user=self.perdoruesi_m
        )

        self.notat_url = "/api/notat/"
        self.mungesat_url = "/api/mungesat/"

    # Përgatitja e të dhënave për notën
    def te_dhenat_notes(self, vleresimi=4):

        return {
            "nxenesi": self.nxenesi.id,
            "angazhimi": self.angazhimi.id,
            "vleresimi": vleresimi
        }

    # Përgatitja e të dhënave për mungesën
    def te_dhenat_mungeses(self, ora=1):

        return {
            "nxenesi": self.nxenesi.id,
            "angazhimi": self.angazhimi.id,
            "data": timezone.localdate().isoformat(),
            "ora_mesimore": ora,
            "statusi": "ne_shqyrtim"
        }

    # TESTI 1: Nota minimale
    def test_regjistrimi_i_notes_1(self):

        response = self.client.post(
            self.notat_url,
            self.te_dhenat_notes(1),
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        self.assertTrue(
            Nota.objects.filter(
                nxenesi=self.nxenesi,
                vleresimi=1,
                regjistruar_nga=self.perdoruesi_m
            ).exists()
        )

        # Kontrolli i historikut të evidencës
        self.assertTrue(
            NdryshimEvidence.objects.filter(
                lloji="nota",
                rekordi_id=response.data["id"],
                veprimi="krijim"
            ).exists()
        )

    # TESTI 2: Nota maksimale
    def test_regjistrimi_i_notes_5(self):

        response = self.client.post(
            self.notat_url,
            self.te_dhenat_notes(5),
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        self.assertTrue(
            Nota.objects.filter(
                nxenesi=self.nxenesi,
                vleresimi=5
            ).exists()
        )

    # TESTI 3: Notat jashtë intervalit 1-5
    def test_refuzimi_i_notave_te_pavlefshme(self):

        for nota in [0, 6]:

            with self.subTest(nota=nota):

                response = self.client.post(
                    self.notat_url,
                    self.te_dhenat_notes(nota),
                    format="json"
                )

                self.assertEqual(
                    response.status_code, 400
                )

        self.assertEqual(Nota.objects.count(), 0)

    # TESTI 4: Nxënësi i një klase tjetër
    def test_nota_per_nxenes_jashte_klases(self):

        data = self.te_dhenat_notes()
        data["nxenesi"] = self.nxenesi2.id

        response = self.client.post(
            self.notat_url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Nota.objects.count(), 0)

    # TESTI 5: Mësimdhënësi pa autorizim
    def test_nota_nga_mesimdhenesi_i_paautorizuar(self):

        self.client.force_authenticate(
            user=self.perdoruesi_m2
        )

        response = self.client.post(
            self.notat_url,
            self.te_dhenat_notes(),
            format="json"
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Nota.objects.count(), 0)

    # TESTI 6: Nxënësi tenton të ndryshojë notën
    def test_nxenesi_nuk_mund_te_ndryshoje_noten(self):

        nota = Nota.objects.create(
            nxenesi=self.nxenesi,
            angazhimi=self.angazhimi,
            vleresimi=3,
            data=timezone.localdate(),
            regjistruar_nga=self.perdoruesi_m
        )

        self.client.force_authenticate(
            user=self.perdoruesi_n
        )

        response = self.client.patch(
            f"/api/notat/{nota.id}/",
            {"vleresimi": 5},
            format="json"
        )

        self.assertEqual(response.status_code, 403)

        nota.refresh_from_db()

        self.assertEqual(nota.vleresimi, 3)

    # TESTI 7: Kufijtë e orëve mësimore
    def test_mungesa_ne_oret_e_lejuara(self):

        for ora in [1, 10]:

            with self.subTest(ora=ora):

                response = self.client.post(
                    self.mungesat_url,
                    self.te_dhenat_mungeses(ora),
                    format="json"
                )

                self.assertEqual(
                    response.status_code, 201
                )

        self.assertEqual(Mungesa.objects.count(), 2)

    # TESTI 8: Orët mësimore të pavlefshme
    def test_mungesa_me_ore_te_pavlefshme(self):

        for ora in [0, 11, None]:

            with self.subTest(ora=ora):

                data = self.te_dhenat_mungeses(ora)

                if ora is None:
                    data.pop("ora_mesimore")

                response = self.client.post(
                    self.mungesat_url,
                    data,
                    format="json"
                )

                self.assertEqual(
                    response.status_code, 400
                )

        self.assertEqual(Mungesa.objects.count(), 0)

    # TESTI 9: Mungesa e dyfishtë
    def test_refuzimi_i_mungeses_se_dyfishte(self):

        data = self.te_dhenat_mungeses(2)

        response1 = self.client.post(
            self.mungesat_url,
            data,
            format="json"
        )

        self.assertEqual(response1.status_code, 201)

        response2 = self.client.post(
            self.mungesat_url,
            data,
            format="json"
        )

        self.assertEqual(response2.status_code, 400)
        self.assertEqual(Mungesa.objects.count(), 1)

    # TESTI 10: Mungesa nuk mund të regjistrohet
    # drejtpërdrejt si e arsyeshme
    def test_mungesa_me_status_te_palejuar(self):

        data = self.te_dhenat_mungeses()
        data["statusi"] = "e_arsyeshme"
        data["arsyetimi"] = "Arsye familjare"

        response = self.client.post(
            self.mungesat_url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Mungesa.objects.count(), 0)

    # TESTI 11: Mungesa për nxënës jashtë klasës
    def test_mungesa_per_nxenes_jashte_klases(self):

        data = self.te_dhenat_mungeses()
        data["nxenesi"] = self.nxenesi2.id

        response = self.client.post(
            self.mungesat_url,
            data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Mungesa.objects.count(), 0)

    # TESTI 12: Mungesa nga rol i paautorizuar
    def test_mungesa_nga_mesimdhenesi_i_paautorizuar(self):

        self.client.force_authenticate(
            user=self.perdoruesi_m2
        )

        response = self.client.post(
            self.mungesat_url,
            self.te_dhenat_mungeses(),
            format="json"
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Mungesa.objects.count(), 0)