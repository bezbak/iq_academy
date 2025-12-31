# telc Certificate Verification System

Система верификации сертификатов telc на Django с поддержкой QR-кодов и PDF.

A Django-based certificate verification system for telc exam results with QR code support and PDF generation.

## Features / Функции

- ✅ **Search & Verify** - Поиск и верификация сертификатов по номеру участника, дате рождения и дате выдачи
- ✅ **QR Code URLs** - Уникальные QR-коды для каждого сертификата
- ✅ **PDF Generation** - Автоматическое создание PDF сертификатов
- ✅ **Admin Panel** - Админ-панель для управления сертификатами
- ✅ **Responsive Design** - Адаптивный дизайн для мобильных устройств
- ✅ **telc.net Design** - Дизайн как на официальном сайте telc.net

## Quick Start / Быстрый старт

### 1. Install Python 3.8+

```bash
python3 --version
```

### 2. Extract Project

```bash
unzip django-certs.zip
cd django-certs
```

### 3. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run Migrations

```bash
python manage.py migrate
```

### 6. Create Admin User

```bash
python manage.py createsuperuser
```

### 7. Run Development Server

```bash
python manage.py runserver
```

Server will be available at `http://localhost:8000`

## Usage / Использование

### Home Page - Search Certificates

Go to `http://localhost:8000/` and search for certificate by:
- **Teilnehmernummer** (Participant Number): e.g., `D239397`
- **Geburtsdatum** (Birth Date): e.g., `25.01.1997`
- **Datum der Ausstellung** (Issue Date): e.g., `07.07.2025`

### Verify Certificate

After search, you'll see the certificate details page with:
- Personal information
- Written exam scores
- Oral exam scores
- Total score and grade
- Download PDF button

### Admin Panel

1. Go to `http://localhost:8000/admin/`
2. Login with admin credentials
3. Click "Certificates" to manage certificates
4. Add, edit, or delete certificates

### QR Code Verification

Each certificate has a unique QR code URL:
```
http://localhost:8000/qr/<unique-token>/
```

Scan the QR code to verify the certificate.

### Download PDF

Click "PDF herunterladen" button to download certificate as PDF.

## Project Structure

```
django-certs/
├── certs/                      # Main app
│   ├── models.py              # Certificate model
│   ├── views.py               # View functions
│   ├── urls.py                # URL routing
│   ├── admin.py               # Admin configuration
│   ├── utils.py               # PDF generation
│   └── migrations/            # Database migrations
├── config/                     # Django configuration
│   ├── settings.py            # Settings
│   ├── urls.py                # Main URLs
│   └── wsgi.py                # WSGI
├── templates/                  # HTML templates
│   ├── base.html              # Base template
│   ├── index.html             # Search page
│   └── verify.html            # Certificate display
├── static/                     # Static files (CSS, JS)
├── media/                      # Uploaded PDFs
├── manage.py                   # Django management
├── requirements.txt            # Python dependencies
└── db.sqlite3                 # SQLite database
```

## Database Schema

### Certificate Model

```python
- token: Unique URL-safe token for verification
- participant_number: Unique participant ID
- last_name, first_name: Personal info
- birth_date, birth_place: Birth information
- exam_name: e.g., "telc Deutsch B2"
- exam_level: e.g., "Europaratsstufe B2"
- exam_date, issue_date: Important dates
- exam_center: Exam location
- reading_score/max, grammar_score/max, etc.: Detailed scores
- written_total/max: Total written exam score
- oral_total/max: Total oral exam score
- total_score/max: Combined total
- grade: Final grade (e.g., "Befriedigend")
- pdf_file: Uploaded PDF certificate
```

## API Endpoints

### Public

- `GET /` - Search page
- `POST /` - Search certificate
- `GET /qr/<token>/` - Certificate verification page
- `GET /download/<token>/` - Download PDF

### Admin

- `GET /admin/` - Admin panel
- `GET /admin/certs/certificate/` - Certificate list
- `GET /admin/certs/certificate/add/` - Add certificate
- `GET /admin/certs/certificate/<id>/change/` - Edit certificate
- `GET /admin/certs/certificate/<id>/delete/` - Delete certificate

## Adding Test Data

### Via Admin Panel

1. Go to `http://localhost:8000/admin/`
2. Click "Add Certificate"
3. Fill in all fields
4. Click "Save"

### Via Django Shell

```bash
python manage.py shell
```

```python
from certs.models import Certificate

cert = Certificate.objects.create(
    last_name="Suyunov",
    first_name="Elnazar",
    birth_date="25.01.1997",
    birth_place="Surkhandarya region / UZ",
    participant_number="D239397",
    exam_name="telc Deutsch B2",
    exam_level="Europaratsstufe B2",
    exam_date="13.06.2025",
    issue_date="07.07.2025",
    exam_center="Bildung und Beruf GmbH",
    reading_score=75.0,
    reading_max=75.0,
    grammar_score=22.5,
    grammar_max=30.0,
    listening_score=55.0,
    listening_max=75.0,
    writing_score=9.0,
    writing_max=45.0,
    written_total=161.5,
    written_max=225.0,
    presentation_score=23.0,
    presentation_max=25.0,
    discussion_score=17.0,
    discussion_max=25.0,
    problem_solving_score=19.0,
    problem_solving_max=25.0,
    oral_total=59.0,
    oral_max=75.0,
    total_score=220.5,
    total_max=300.0,
    grade="Befriedigend"
)

print(f"Token: {cert.token}")
```

## Customization

### Change Language

Edit `config/settings.py`:
```python
LANGUAGE_CODE = 'en-us'  # Change from 'de-de'
```

### Change Database

Edit `config/settings.py` to use PostgreSQL:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'certificate_db',
        'USER': 'postgres',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Customize Styling

Edit `templates/base.html` and `templates/verify.html` CSS sections.

## Deployment

### Production Checklist

1. Set `DEBUG = False` in settings.py
2. Change `SECRET_KEY` to random string
3. Update `ALLOWED_HOSTS` with your domain
4. Use PostgreSQL instead of SQLite
5. Set up HTTPS with SSL
6. Use production WSGI server (Gunicorn)

### Deploy with Gunicorn

```bash
pip install gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### Deploy with Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN python manage.py migrate
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

Build and run:
```bash
docker build -t django-certs .
docker run -p 8000:8000 django-certs
```

## Troubleshooting

### Static files not loading

```bash
python manage.py collectstatic --noinput
```

### Database errors

```bash
python manage.py makemigrations
python manage.py migrate
```

### Port already in use

```bash
python manage.py runserver 8001
```

### Reset database

```bash
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

## Default Credentials

- **Username**: admin
- **Password**: (set during `createsuperuser`)

## Support

For issues, check:
- Django documentation: https://docs.djangoproject.com/
- telc website: https://www.telc.net/

## License

This project is provided as-is for educational and commercial use.

## Author

Certificate Verification System - 2025
