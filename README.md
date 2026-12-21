# Podcast Management System

A Python Full Stack Podcast Management System built with FastAPI, SQLAlchemy, MySQL, Jinja2, Bootstrap 5 and RSS/XML.

## Main features
- User registration, login and logout
- Creator dashboard
- Create podcasts and assign categories
- Upload audio episodes (MP3, WAV, M4A, OGG; max 50 MB)
- Save episodes as drafts or publish them
- Public episode listening and audio downloads
- RSS feed for each podcast
- Listen and download counters
- Episode comments and 1–5 star ratings

## Requirements
- Python 3.10+
- MySQL 8+
- VS Code (recommended)

## Setup on Windows

1. Create a MySQL database by running `database.sql` in MySQL Workbench or MySQL command line.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

4. Install packages:

```powershell
python -m pip install -r requirements.txt
```

5. Copy `.env.example` to `.env` and replace `YOUR_MYSQL_PASSWORD` with your own local MySQL password. Do not upload `.env` to GitHub.

6. Start the application:

```powershell
python -m uvicorn app.main:app --reload
```

7. Open `http://127.0.0.1:8000` in Chrome.

## RSS feed
After creating a podcast, its RSS feed appears in the dashboard. The URL format is `/rss/1` (replace 1 with the podcast ID).

## Project structure

```text
Podcast_Management_System/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── security.py
├── static/css/style.css
├── templates/
├── uploads/
├── .env.example
├── .gitignore
├── database.sql
└── requirements.txt
```

## Important notes
- This is a student project starter implementation. Test locally before deployment.
- Audio files are stored in the local `uploads/` directory. For production hosting, use object storage.
- Before public deployment, set a strong `SECRET_KEY`, configure a hosted MySQL database, enable HTTPS, and add CSRF protection and stronger moderation/validation.
- Add your own screenshots and demo video before internship submission.
- Internship task page: https://www.freeinternships.in/blog/
