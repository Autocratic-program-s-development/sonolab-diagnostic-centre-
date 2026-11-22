# Sonolab Diagnostic Centre

Sonolab Diagnostic Centre-এর জন্য HTML, CSS, JavaScript এবং FastAPI/Python backend ব্যবহার করে তৈরি একটি নিরাপদ staff report portal।

## বৈশিষ্ট্য

- Staff login
- Patient ID ও report number দিয়ে report search
- PDF report upload
- Authorized staff-দের report download/print
- Role-based access
- PostgreSQL database
- Audit logging
- Docker deployment
- HTTPS support

## Technology

- HTML
- CSS
- JavaScript
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Docker/Docker Compose

## Project Structure

```text
app/
├── main.py
├── config.py
├── database.py
├── models.py
├── schemas.py
├── auth.py
└── reports.py

frontend/
uploads/
tests/
requirements.txt
.env.example
Dockerfile
docker-compose.yml
README.md
