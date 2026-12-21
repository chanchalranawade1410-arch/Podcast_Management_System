
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    String,
    Integer,
    Text,
    DateTime,
    ForeignKey,
    Boolean,
    UniqueConstraint
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


# USER MODEL
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    podcasts = relationship(
        "Podcast",
        back_populates="owner",
        cascade="all, delete-orphan"
    )


# CATEGORY MODEL
class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)

    podcasts = relationship("Podcast", back_populates="category")


# PODCAST MODEL
class Podcast(Base):
    __tablename__ = "podcasts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")

    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    category_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("categories.id"),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    owner = relationship("User", back_populates="podcasts")
    category = relationship("Category", back_populates="podcasts")

    episodes = relationship(
        "Episode",
        back_populates="podcast",
        cascade="all, delete-orphan"
    )


# EPISODE MODEL
class Episode(Base):
    __tablename__ = "episodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    podcast_id: Mapped[int] = mapped_column(
        ForeignKey("podcasts.id"),
        nullable=False
    )

    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")

    audio_file: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True
    )

    is_published: Mapped[bool] = mapped_column(Boolean, default=False)

    published_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True
    )

    listens: Mapped[int] = mapped_column(Integer, default=0)
    downloads: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    podcast = relationship("Podcast", back_populates="episodes")

    comments = relationship(
        "Comment",
        back_populates="episode",
        cascade="all, delete-orphan"
    )

    ratings = relationship(
        "Rating",
        back_populates="episode",
        cascade="all, delete-orphan"
    )


# COMMENT MODEL
class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    episode_id: Mapped[int] = mapped_column(
        ForeignKey("episodes.id"),
        nullable=False
    )

    user_name: Mapped[str] = mapped_column(String(100), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    episode = relationship("Episode", back_populates="comments")


# RATING MODEL
class Rating(Base):
    __tablename__ = "ratings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    episode_id: Mapped[int] = mapped_column(
        ForeignKey("episodes.id"),
        nullable=False
    )

    user_name: Mapped[str] = mapped_column(String(100), nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "episode_id",
            "user_name",
            name="uq_episode_user_rating"
        ),
    )

    episode = relationship("Episode", back_populates="ratings")
