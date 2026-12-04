from django.db import models
from django.utils import timezone


class Prindi(models.Model):
    perdorues = models.OneToOneField('shkolla.Perdorues', on_delete=models.CASCADE, related_name='profili_prindit')
    telefoni = models.CharField(max_length=30)
    adresa = models.CharField(max_length=200)
    qyteti = models.CharField(max_length=100)
    duhet_fjalekalim = models.BooleanField(default=True)


class PrindiNxenesi(models.Model):
    LIDHJET = [('babai', 'Babai'), ('nena', 'Nëna'), ('kujdestari', 'Kujdestari ligjor')]
    prindi = models.ForeignKey(Prindi, on_delete=models.CASCADE, related_name='femijet')
    nxenesi = models.ForeignKey('shkolla.Nxenesi', on_delete=models.CASCADE, related_name='prinderit')
    lidhja = models.CharField(max_length=20, choices=LIDHJET)
    njoftimet_lexuar = models.DateTimeField(default=timezone.now)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['prindi', 'nxenesi'], name='prindi_nxenesi_unik')]


class KerkesaPrindit(models.Model):
    LLOJET = [('mesazh','Mesazh'), ('leje','Leje'), ('ankese','Ankesë'), ('arsyetim','Arsyetim mungese'), ('takim','Takim'), ('njoftim','Njoftim')]
    lidhja = models.ForeignKey(PrindiNxenesi, on_delete=models.CASCADE, related_name='komunikimet')
    punonjesi = models.ForeignKey('shkolla.Perdorues', on_delete=models.CASCADE, related_name='komunikimet_me_prinder')
    nga_prindi = models.BooleanField(default=True)
    lloji = models.CharField(max_length=20, choices=LLOJET)
    titulli = models.CharField(max_length=150)
    pershkrimi = models.TextField(max_length=3000)
    nga_data = models.DateField(null=True, blank=True)
    deri_data = models.DateField(null=True, blank=True)
    mungesa = models.ForeignKey('shkolla.Mungesa', on_delete=models.SET_NULL, null=True, blank=True)
    statusi = models.CharField(max_length=20, default='ne_shqyrtim', choices=[('ne_shqyrtim','Në shqyrtim'),('miratuar','Miratuar'),('refuzuar','Refuzuar'),('pergjigjur','Me përgjigje')])
    pergjigjja = models.TextField(max_length=3000, blank=True)
    krijuar = models.DateTimeField(auto_now_add=True)
    perditesuar = models.DateTimeField(auto_now=True)
    lexuar_prindi = models.BooleanField(default=False)
    lexuar_punonjesi = models.BooleanField(default=False)
