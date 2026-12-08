# School Control - Deployment RT4

Data: 08.12.2026
Studenti: Bekir Nafezi

## Platforma e hostimit

Platforma: PythonAnywhere
Plani: Free
URL: https://bnafezi.pythonanywhere.com

## Teknologjite

- Python 3.13.1
- Django 5.2.18
- Django REST Framework
- SQLite
- HTML, CSS dhe JavaScript
- WSGI
- HTTPS

## Procesi i deployment-it

1. Importimi i projektit nga GitHub.
2. Instalimi i bibliotekave nga requirements.txt.
3. Konfigurimi i celesave private ne server.
4. Krijimi i databazes se pavarur SQLite.
5. Ekzekutimi i te gjitha migrimeve.
6. Konfigurimi i aplikacionit web dhe WSGI.
7. Konfigurimi i 231 skedareve statike.
8. Konfigurimi per HTTPS.
9. Hapja e aplikacionit online.
10. Testimi funksional i roleve.

## Problemet e hasura

- Krijimi i ambientit virtual nuk perfundoi.
  U perdor instalimi i bibliotekave me pip --user.

- Mungesa e DJANGO_SECRET_KEY.
  U krijua konfigurimi privat ne server.

- Mungesa e STATIC_ROOT.
  U shtua konfigurimi per production.

- Konflikti MoviePy dhe Pillow.
  Versioni origjinal i Pillow u ruajt.
  Konflikti mbetet ne ambientin e serverit,
  por nuk pengoi testimin funksional te raportuar.

## Rezultatet

Aplikacioni eshte hapur me sukses online.

Rolet e testuara nga studenti:

- Drejtori: PASS
- Mesimdhenesi: PASS
- Nxenesi: PASS
- Prindi: PASS

Dizajni origjinal eshte ruajtur.
Databaza lokale nuk eshte ndryshuar.
Databaza online eshte e pavarur.

## Kufizimet

Hostimi falas ka kufizime te resurseve.
HSTS mbetet per verifikim dhe konfigurim.

## Perfundimi

Versioni beta i School Control eshte publikuar
dhe eshte i qasshem per demonstrim online.

## Verifikimi i versionit beta - 08.12.2026

HTTPS: HTTP 200 OK
HTTP: HTTP 302 - Ridrejtim ne HTTPS

Security headers:

- X-Frame-Options: DENY
- X-Content-Type-Options: nosniff
- Referrer-Policy: same-origin
- Cross-Origin-Opener-Policy: same-origin

Te kater rolet jane testuar online nga studenti
dhe funksionojne sipas rezultateve te raportuara.

Projekti lokal dhe databaza lokale mbeten
te paprekura.
