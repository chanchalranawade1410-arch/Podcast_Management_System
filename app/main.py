
import os
import uuid
from datetime import datetime
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

from fastapi import (
    FastAPI, Request, Depends, Form,
    UploadFile, File, HTTPException
)
from fastapi.responses import (
    HTMLResponse, RedirectResponse,
    FileResponse, Response
)
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware
from dotenv import load_dotenv

from .database import Base, engine, get_db
from . import models
from .security import hash_password, verify_password


# LOAD ENVIRONMENT
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg"}
MAX_AUDIO_SIZE = 50 * 1024 * 1024


# FASTAPI APP
app = FastAPI(title="Podcast Management System")

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "change-this-secret-key")
)

app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)

app.mount(
    "/uploads",
    StaticFiles(directory=str(UPLOAD_DIR)),
    name="uploads"
)

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


# DATABASE STARTUP
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

    from sqlalchemy.orm import Session as DBSession

    with DBSession(engine) as db:
        if db.query(models.Category).count() == 0:
            categories = [
                "Education",
                "Technology",
                "Entertainment",
                "Business",
                "Lifestyle"
            ]

            db.add_all([
                models.Category(name=name)
                for name in categories
            ])
            db.commit()


# CURRENT USER
def current_user(request: Request, db: Session):
    user_id = request.session.get("user_id")

    if user_id:
        return db.get(models.User, user_id)

    return None


# TEMPLATE HELPER
def page(request, name, **context):
    return templates.TemplateResponse(
        name,
        {"request": request, **context}
    )


# HOME PAGE
@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):

    episodes = (
        db.query(models.Episode)
        .filter_by(is_published=True)
        .order_by(models.Episode.published_at.desc())
        .limit(8)
        .all()
    )

    return page(
        request,
        "home.html",
        episodes=episodes,
        user=current_user(request, db)
    )


# REGISTER PAGE
@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return page(request, "register.html", error=None)


# REGISTER USER
@app.post("/register")
def register(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):

    if len(password) < 6:
        return page(
            request,
            "register.html",
            error="Password must be at least 6 characters."
        )

    email = email.lower().strip()

    existing_user = db.query(models.User).filter_by(
        email=email
    ).first()

    if existing_user:
        return page(
            request,
            "register.html",
            error="Email already registered."
        )

    user = models.User(
        name=name.strip(),
        email=email,
        password_hash=hash_password(password)
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    request.session["user_id"] = user.id

    return RedirectResponse("/dashboard", status_code=303)


# LOGIN PAGE
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return page(request, "login.html", error=None)


# LOGIN USER
@app.post("/login")
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):

    user = db.query(models.User).filter_by(
        email=email.lower().strip()
    ).first()

    if not user or not verify_password(
        password,
        user.password_hash
    ):
        return page(
            request,
            "login.html",
            error="Invalid email or password."
        )

    request.session["user_id"] = user.id

    return RedirectResponse("/dashboard", status_code=303)


# LOGOUT
@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)


# DASHBOARD
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(
    request: Request,
    db: Session = Depends(get_db)
):

    user = current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    podcasts = db.query(models.Podcast).filter_by(
        owner_id=user.id
    ).all()

    episodes = (
        db.query(models.Episode)
        .join(models.Podcast)
        .filter(models.Podcast.owner_id == user.id)
        .order_by(models.Episode.created_at.desc())
        .all()
    )

    return page(
        request,
        "dashboard.html",
        user=user,
        podcasts=podcasts,
        episodes=episodes,
        total_listens=sum(e.listens for e in episodes),
        total_downloads=sum(e.downloads for e in episodes)
    )


# CREATE PODCAST PAGE
@app.get("/podcasts/new", response_class=HTMLResponse)
def podcast_form(
    request: Request,
    db: Session = Depends(get_db)
):

    user = current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    categories = db.query(models.Category).all()

    return page(
        request,
        "podcast_form.html",
        user=user,
        categories=categories
    )


# CREATE PODCAST
@app.post("/podcasts/new")
def create_podcast(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    category_id: int = Form(...),
    db: Session = Depends(get_db)
):

    user = current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    category = db.get(models.Category, category_id)

    if not category:
        raise HTTPException(404, "Category not found")

    podcast = models.Podcast(
        title=title.strip(),
        description=description,
        category_id=category_id,
        owner_id=user.id
    )

    db.add(podcast)
    db.commit()

    return RedirectResponse("/dashboard", status_code=303)


# CREATE EPISODE PAGE
@app.get("/episodes/new", response_class=HTMLResponse)
def episode_form(
    request: Request,
    db: Session = Depends(get_db)
):

    user = current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    podcasts = db.query(models.Podcast).filter_by(
        owner_id=user.id
    ).all()

    if not podcasts:
        return RedirectResponse("/podcasts/new", status_code=303)

    return page(
        request,
        "episode_form.html",
        user=user,
        podcasts=podcasts,
        error=None
    )


# CREATE EPISODE
@app.post("/episodes/new")
async def create_episode(
    request: Request,
    podcast_id: int = Form(...),
    title: str = Form(...),
    description: str = Form(""),
    audio: UploadFile = File(...),
    publish: str = Form("no"),
    db: Session = Depends(get_db)
):

    user = current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    podcast = db.query(models.Podcast).filter_by(
        id=podcast_id,
        owner_id=user.id
    ).first()

    if not podcast:
        raise HTTPException(404, "Podcast not found")

    ext = Path(audio.filename or "").suffix.lower()

    if ext not in ALLOWED_AUDIO_EXTENSIONS:
        raise HTTPException(
            400,
            "Upload MP3, WAV, M4A or OGG audio only."
        )

    content = await audio.read()

    if len(content) > MAX_AUDIO_SIZE:
        raise HTTPException(
            413,
            "Audio file must be 50 MB or smaller"
        )

    filename = f"{uuid.uuid4().hex}{ext}"
    (UPLOAD_DIR / filename).write_bytes(content)

    published = publish == "yes"

    episode = models.Episode(
        podcast_id=podcast.id,
        title=title.strip(),
        description=description,
        audio_file=filename,
        is_published=published,
        published_at=datetime.utcnow() if published else None
    )

    db.add(episode)
    db.commit()

    return RedirectResponse("/dashboard", status_code=303)


# EDIT EPISODE PAGE
@app.get("/episodes/{episode_id}/edit", response_class=HTMLResponse)
def edit_episode_page(
    episode_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    user = current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    episode = db.get(models.Episode, episode_id)

    if not episode or episode.podcast.owner_id != user.id:
        raise HTTPException(404, "Episode not found")

    return page(
        request,
        "episode_edit.html",
        user=user,
        episode=episode,
        error=None
    )


# UPDATE EPISODE
@app.post("/episodes/{episode_id}/edit")
async def update_episode(
    episode_id: int,
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    audio: UploadFile = File(None),
    db: Session = Depends(get_db)
):

    user = current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    episode = db.get(models.Episode, episode_id)

    if not episode or episode.podcast.owner_id != user.id:
        raise HTTPException(404, "Episode not found")

    title = title.strip()

    if not title:
        return page(
            request,
            "episode_edit.html",
            user=user,
            episode=episode,
            error="Episode title is required."
        )

    old_audio = episode.audio_file
    new_audio_path = None

    if audio and audio.filename:
        ext = Path(audio.filename).suffix.lower()

        if ext not in ALLOWED_AUDIO_EXTENSIONS:
            return page(
                request,
                "episode_edit.html",
                user=user,
                episode=episode,
                error="Upload MP3, WAV, M4A or OGG audio only."
            )

        content = await audio.read()

        if len(content) > MAX_AUDIO_SIZE:
            raise HTTPException(
                413,
                "Audio file must be 50 MB or smaller"
            )

        filename = f"{uuid.uuid4().hex}{ext}"
        new_audio_path = UPLOAD_DIR / filename
        new_audio_path.write_bytes(content)

        episode.audio_file = filename

    episode.title = title
    episode.description = description.strip()

    try:
        db.commit()
    except Exception:
        db.rollback()

        if new_audio_path and new_audio_path.exists():
            new_audio_path.unlink()

        raise

    if new_audio_path and old_audio:
        old_path = UPLOAD_DIR / old_audio

        if old_path.exists():
            old_path.unlink()

    return RedirectResponse("/dashboard", status_code=303)


# PUBLISH EPISODE
@app.post("/episodes/{episode_id}/publish")
def publish_episode(
    episode_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    user = current_user(request, db)
    episode = db.get(models.Episode, episode_id)

    if not user:
        return RedirectResponse("/login", status_code=303)

    if not episode or episode.podcast.owner_id != user.id:
        raise HTTPException(404, "Episode not found")

    episode.is_published = True
    episode.published_at = datetime.utcnow()

    db.commit()

    return RedirectResponse("/dashboard", status_code=303)


# DELETE EPISODE
@app.post("/episodes/{episode_id}/delete")
def delete_episode(
    episode_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    user = current_user(request, db)
    episode = db.get(models.Episode, episode_id)

    if not user:
        return RedirectResponse("/login", status_code=303)

    if not episode or episode.podcast.owner_id != user.id:
        raise HTTPException(404, "Episode not found")

    audio_path = None

    if episode.audio_file:
        audio_path = UPLOAD_DIR / episode.audio_file

    db.delete(episode)
    db.commit()

    if audio_path and audio_path.exists():
        audio_path.unlink()

    return RedirectResponse("/dashboard", status_code=303)


# EPISODE DETAILS
@app.get("/episodes/{episode_id}", response_class=HTMLResponse)
def episode_detail(
    episode_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    episode = db.get(models.Episode, episode_id)

    if not episode or not episode.is_published:
        raise HTTPException(404, "Episode not found")

    return page(
        request,
        "episode.html",
        episode=episode,
        user=current_user(request, db)
    )


# LISTEN COUNT
@app.post("/episodes/{episode_id}/listen")
def listen(
    episode_id: int,
    db: Session = Depends(get_db)
):

    episode = db.get(models.Episode, episode_id)

    if not episode or not episode.is_published:
        raise HTTPException(404)

    episode.listens += 1
    db.commit()

    return {"listens": episode.listens}


# DOWNLOAD AUDIO
@app.get("/episodes/{episode_id}/download")
def download(
    episode_id: int,
    db: Session = Depends(get_db)
):

    episode = db.get(models.Episode, episode_id)

    if (
        not episode
        or not episode.is_published
        or not episode.audio_file
    ):
        raise HTTPException(404)

    audio_path = UPLOAD_DIR / episode.audio_file

    if not audio_path.exists():
        raise HTTPException(404, "Audio file not found")

    episode.downloads += 1
    db.commit()

    return FileResponse(
        audio_path,
        filename=f"{episode.title}{Path(episode.audio_file).suffix}"
    )


# ADD COMMENT
@app.post("/episodes/{episode_id}/comment")
def comment(
    episode_id: int,
    user_name: str = Form(...),
    body: str = Form(...),
    db: Session = Depends(get_db)
):

    episode = db.get(models.Episode, episode_id)

    if not episode or not episode.is_published:
        raise HTTPException(404)

    if not user_name.strip() or not body.strip():
        raise HTTPException(400, "Name and comment are required.")

    db.add(
        models.Comment(
            episode_id=episode_id,
            user_name=user_name.strip(),
            body=body.strip()
        )
    )

    db.commit()

    return RedirectResponse(
        f"/episodes/{episode_id}",
        status_code=303
    )


# RATE EPISODE
@app.post("/episodes/{episode_id}/rate")
def rate(
    episode_id: int,
    user_name: str = Form(...),
    score: int = Form(...),
    db: Session = Depends(get_db)
):

    episode = db.get(models.Episode, episode_id)

    if not episode or not episode.is_published:
        raise HTTPException(404)

    if score < 1 or score > 5:
        raise HTTPException(400, "Rating must be 1 to 5")

    old_rating = db.query(models.Rating).filter_by(
        episode_id=episode_id,
        user_name=user_name.strip()
    ).first()

    if old_rating:
        old_rating.score = score
    else:
        db.add(
            models.Rating(
                episode_id=episode_id,
                user_name=user_name.strip(),
                score=score
            )
        )

    db.commit()

    return RedirectResponse(
        f"/episodes/{episode_id}",
        status_code=303
    )


# RSS FEED
@app.get("/rss/{podcast_id}")
def rss(
    podcast_id: int,
    db: Session = Depends(get_db)
):

    podcast = db.get(models.Podcast, podcast_id)

    if not podcast:
        raise HTTPException(404, "Podcast not found")

    episodes = (
        db.query(models.Episode)
        .filter_by(
            podcast_id=podcast_id,
            is_published=True
        )
        .order_by(models.Episode.published_at.desc())
        .all()
    )

    rss_root = Element("rss", version="2.0")
    channel = SubElement(rss_root, "channel")

    SubElement(channel, "title").text = podcast.title
    SubElement(channel, "description").text = podcast.description
    SubElement(channel, "link").text = "http://localhost:8000/"

    for episode in episodes:
        item = SubElement(channel, "item")

        SubElement(item, "title").text = episode.title
        SubElement(item, "description").text = episode.description
        SubElement(item, "guid").text = str(episode.id)

        if episode.audio_file:
            ext = Path(episode.audio_file).suffix.lower()

            audio_types = {
                ".mp3": "audio/mpeg",
                ".wav": "audio/wav",
                ".m4a": "audio/mp4",
                ".ogg": "audio/ogg"
            }

            SubElement(
                item,
                "enclosure",
                url=f"http://localhost:8000/uploads/{episode.audio_file}",
                type=audio_types.get(ext, "application/octet-stream")
            )

    xml_content = tostring(
        rss_root,
        encoding="utf-8",
        xml_declaration=True
    )

    return Response(
        content=xml_content,
        media_type="application/rss+xml"
    )


# HEALTH CHECK
@app.get("/health")
def health():
    return {
        "status": "ok",
        "app": "Podcast Management System"
    }
