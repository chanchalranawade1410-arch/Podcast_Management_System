# 🎙 PodWave – Podcast Management System

A Full Stack Podcast Management Web Application developed using **Python, FastAPI, MySQL and Bootstrap 5**.

PodWave allows users to create podcasts, upload audio episodes, publish content, listen to episodes, download audio and interact through comments and ratings.

## 🚀 Features

- User Registration, Login and Logout
- Secure Password Hashing
- Creator Dashboard
- Create and Manage Multiple Podcasts
- Podcast Categories
- Upload Audio Episodes (MP3, WAV, M4A, OGG)
- Edit and Delete Episodes
- Publish Episodes or Save as Draft
- Online Audio Streaming
- Download Podcast Episodes
- RSS Feed Generation (XML)
- Listen and Download Analytics
- Episode Comments
- 1–5 Star Ratings

## 🛠 Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| FastAPI | Web Framework |
| MySQL | Database |
| SQLAlchemy | ORM |
| Jinja2 | Template Engine |
| HTML5 | Page Structure |
| CSS3 | Styling |
| Bootstrap 5 | Responsive UI |
| RSS/XML | Podcast Feed |

## 📁 Project Structure

```text
Podcast_Management_System/
│
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── security.py
│
├── templates/
├── static/
│   └── css/
│       └── style.css
│
├── uploads/
├── database.sql
├── requirements.txt
├── README.md
├── .gitignore
└── .env.example
```

## ⚙️ Installation and Setup

### 1. Clone Repository

```bash
git clone https://github.com/chanchalranawade1410-arch/Podcast_Management_System.git
cd Podcast_Management_System
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Database Setup

- Open MySQL Workbench.
- Run the `database.sql` file.
- Create the `.env` file using `.env.example`.
- Configure your own MySQL username, password and database connection.
- Set a secure SECRET_KEY.

### 5. Run Application

```bash
python -m uvicorn app.main:app --reload
```

### 6. Open in Browser

```text
http://127.0.0.1:8000
```

## 📡 RSS Feed

Each podcast provides an RSS feed in XML format.

Example:

```text
http://127.0.0.1:8000/rss/1
```

Replace `1` with the actual podcast ID.

## 📸 Screenshots

Project screenshots are available in the `screenshots/` folder.

## 👩‍💻 Developer

**Project Name:** PodWave – Podcast Management System

**Developer:** Chanchal Ranawade

**Internship Domain:** Python Full Stack Development

## 🔗 GitHub Repository

https://github.com/chanchalranawade1410-arch/Podcast_Management_System

---

**Note:** This project was developed as part of a Python Full Stack Internship task. Local development and testing have been performed. Production deployment and hosting configuration are separate steps.