# School Control – Sistemi për Menaxhimin e Shkollave Fillore

## Informacionet e projektit

- **Studenti:** Bekir Nafezi
- **Universiteti:** Universiteti "Ukshin Hoti" – Prizren
- **Programi:** Dizajn Softuer Profesional
- **Lënda:** Projekt – Praktikë Profesionale
- **Profesori:** Prof. Ass. Dr. Endrit Fetahi
- **Viti akademik:** 2026/2027

## Përshkrimi i projektit

School Control është një sistem web për menaxhimin e shkollave fillore, i cili mundëson digjitalizimin e proceseve shkollore dhe komunikimin ndërmjet drejtorit, mësimdhënësve, nxënësve dhe prindërve.

Qëllimi i sistemit është të lehtësojë administrimin e shkollës, menaxhimin e evidencës mësimore dhe komunikimin ndërmjet përdoruesve.

## Versioni online

**https://bnafezi.pythonanywhere.com**

Versioni beta është publikuar në platformën PythonAnywhere dhe është i qasshëm përmes HTTPS.

## Funksionalitetet kryesore

### Drejtori

- Menaxhimi i klasave.
- Menaxhimi i mësimdhënësve.
- Menaxhimi i nxënësve dhe prindërve.
- Menaxhimi i lëndëve dhe angazhimeve.
- Kontrolli i notave dhe mungesave.
- Menaxhimi i aktiviteteve dhe vendimeve.
- Shqyrtimi i kërkesave.
- Statistikat dhe raportet shkollore.

### Mësimdhënësi

- Shfaqja e klasave dhe lëndëve.
- Regjistrimi i notave dhe mungesave.
- Menaxhimi i evidencës sipas autorizimeve.
- Dërgimi i njoftimeve.
- Shqyrtimi i kërkesave të nxënësve.
- Komunikimi me drejtorin dhe prindërit.

### Nxënësi

- Shfaqja e klasës dhe kujdestarit.
- Shfaqja e notave dhe mesatares.
- Shfaqja e mungesave.
- Shfaqja e aktiviteteve.
- Pranimi i njoftimeve.
- Dërgimi i kërkesave dhe ankesave.
- Menaxhimi i fotografisë së profilit.

### Prindi

- Qasja në të dhënat e fëmijës.
- Shfaqja e notave dhe mungesave.
- Komunikimi me shkollën.
- Dërgimi i kërkesave dhe ankesave.
- Kërkesat për arsyetimin e mungesave.
- Pranimi i përgjigjeve dhe njoftimeve.
- Menaxhimi i profilit.
- Qasja në të dhënat e disa fëmijëve të lidhur me llogarinë.

## Teknologjitë e përdorura

| Teknologjia | Përdorimi |
|---|---|
| Python | Gjuha programuese |
| Django 5.2.18 | Backend |
| Django REST Framework | REST API |
| SQLite | Databaza |
| HTML | Struktura e ndërfaqes |
| CSS | Dizajni |
| JavaScript | Ndërveprimi me përdoruesin |
| Pillow | Përpunimi i fotografive |
| Git dhe GitHub | Menaxhimi i versioneve |
| PythonAnywhere | Deployment |

## Instalimi lokal

### 1. Klonimi i repository-t

```bash
git clone https://github.com/bekirnafezi/Bekir-Nafezi-Sistemi-per-Menaxhimin-e-Shkollave.git
cd Bekir-Nafezi-Sistemi-per-Menaxhimin-e-Shkollave
```

### 2. Krijimi dhe aktivizimi i ambientit virtual në Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Instalimi i bibliotekave

```powershell
python -m pip install -r requirements.txt
```

### 4. Konfigurimi privat

Krijo skedarin `.env` në folderin kryesor të projektit.

Konfiguro variablat:

```text
DJANGO_SECRET_KEY=<celesi-privat>
SCHOOL_DIRECTOR_SIGNUP_CODE=<kodi-privat>
```

Përdor vlera të gjeneruara në mënyrë të sigurt. Kodi i regjistrimit të drejtorit duhet të ketë të paktën 20 karaktere.

Skedari `.env` dhe çelësat privatë nuk duhet të publikohen në GitHub.

### 5. Migrimet e databazës

```powershell
python manage.py migrate
```

### 6. Ekzekutimi i projektit

```powershell
python manage.py runserver
```

Aplikacioni hapet në:

http://127.0.0.1:8000/

## Testimi

Për ekzekutimin e testeve automatike:

```powershell
python manage.py test
```

Rezultatet gjatë Raportit Teknik 4:

| Lloji i testimit | Rezultati |
|---|---|
| Testet automatike | 29/29 PASS |
| Testimi manual | 34/34 PASS |
| Testimi i roleve online | 4/4 PASS |
| Django system check | 0 probleme |
| Verifikimi HTTPS | 200 OK |
| Ridrejtimi HTTP në HTTPS | 302 |

Testet përfshijnë autentikimin, validimin e të dhënave, autorizimet, notat, mungesat dhe modulin e prindit.

## Siguria

- Ruajtja e fjalëkalimeve përmes hashing.
- Autentikimi dhe autorizimi sipas roleve.
- Validimi i të dhënave në backend.
- Kufizimi i qasjes në të dhënat e nxënësve.
- Mbrojtja e konfigurimeve private.
- Mbrojtja e fotografive private të nxënësve dhe prindërve.
- Konfigurim i veçantë për production.
- Çaktivizimi i DEBUG në production.
- Përdorimi i HTTPS.

## Deployment

Sistemi është vendosur në PythonAnywhere duke përdorur Python 3.13, WSGI dhe një databazë të pavarur SQLite.

Konfigurimi për production gjendet në:

`config/settings_production.py`

Variablat e nevojshme për production:

```text
DJANGO_SECRET_KEY
DJANGO_ALLOWED_HOSTS
SCHOOL_DIRECTOR_SIGNUP_CODE
DJANGO_HSTS_SECONDS
```

Pas konfigurimit të variablave të ambientit:

```bash
python manage.py migrate --settings=config.settings_production
python manage.py collectstatic --noinput --settings=config.settings_production
python manage.py check --deploy --settings=config.settings_production
```

Serveri WSGI duhet të përdorë `config.settings_production`, ndërsa skedarët statikë duhet të shërbehen nga folderi `staticfiles`.

## Dokumentacioni

Dokumentacioni teknik dhe evidencat e testimit gjenden në folderin `docs`.

- Raportet teknike të projektit.
- RT4_Testimi_Manual.md
- RT4_Korrigjimi_Gabimeve.md
- RT4_Siguria.md
- RT4_Deployment.md

## Kufizimet aktuale

- Versioni online përdor planin falas të PythonAnywhere.
- Resurset e hostimit janë të kufizuara.
- Konfigurimi HSTS mbetet për verifikim përfundimtar.
- Në ambientin e serverit është evidentuar një konflikt ndërmjet MoviePy dhe Pillow, i cili nuk ka penguar testimin funksional të raportuar.

## Gjendja e projektit

Versioni beta është implementuar, testuar dhe publikuar online në kuadër të Raportit Teknik 4.

**Zhvilluar nga Bekir Nafezi – 2026.**