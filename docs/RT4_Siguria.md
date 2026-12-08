# School Control - Kontrolli i sigurise RT4

Data: 08.12.2026
Studenti: Bekir Nafezi

## 1. Siguria e fjalekalimeve

Perdorues gjithsej: 6
Fjalekalime te hash-uara: 6
Llogari pa fjalekalim aktiv: 0

Kontrolli nuk ekspozon fjalekalimet ose hash-et.

## 2. Mbrojtja e te dhenave private

Ne skedaret e versionuar ne Git nuk u gjeten:

- Databaza db.sqlite3
- Skedari .env
- Ambienti virtual .venv
- Fotografite ne media
- Fotografite private te nxenesve
- Fotografite private te prinderve

Ne historikun e kontrolluar te Git-it nuk u
gjeten databaza, .env ose fotografite private.

Mbetet per verifikim perjashtimi i .env dhe
.venv ne gitignore dhe konfigurimi i SECRET_KEY.

## 3. Autorizimi ne backend

Testet automatike verifikojne:

- Refuzimin e autentikimit te pasakte.
- Refuzimin e regjistrimit te paautorizuar.
- Mbrojtjen e notave nga ndryshimet e nxenesve.
- Kufizimin e mesimdhenesve sipas angazhimeve.
- Kufizimin e prindit te te dhenat e femijes.
- Validimin e notave dhe mungesave.
- Parandalimin e mungesave te dyfishta.

## 4. Rezultatet e testimit

Teste automatike: 29/29 PASS
Teste manuale: 34/34 PASS

Ritestimi pas korrigjimeve:
29 teste ne 56.047 sekonda.
Asnje test i deshtuar.

## 5. Kontrolli per deployment

Komanda:
python manage.py check --deploy

Paralajmerimet e identifikuara:

- W004: HSTS
- W008: HTTPS redirect
- W012: SESSION_COOKIE_SECURE
- W016: CSRF_COOKIE_SECURE
- W018: DEBUG
- W020: ALLOWED_HOSTS

Gjithsej: 6 paralajmerime.

## 6. Veprimet e planifikuara

- Ndarja e konfigurimit lokal nga production.
- Verifikimi i mbrojtjes se konfigurimeve private.
- Konfigurimi i HTTPS dhe cookies.
- Caktivizimi i DEBUG ne production.
- Konfigurimi i ALLOWED_HOSTS.
- Perseritja e kontrollit te sigurise.

## Perfundimi

Kontrollet e kryera konfirmojne mbrojtjen
e fjalekalimeve dhe autorizimet e testuara.

Konfigurimi per deployment kerkon permiresime
para publikimit te versionit beta.

## 7. Permiresimet e konfigurimit

U krijua config/settings_production.py per
ndarjen e ambientit lokal nga production.

Paralajmerimet para permiresimit: 6
Paralajmerimet pas permiresimit: 1

HSTS mbetet per aktivizim pas verifikimit
te HTTPS ne serverin e deployment-it.

Ritestimi: 29/29 PASS
Koha: 56.916 sekonda.

Konfigurimi lokal vazhdon te funksionoje
pa ndryshime ne funksionalitetet ekzistuese.
