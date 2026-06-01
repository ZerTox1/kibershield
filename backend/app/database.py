# -*- coding: utf-8 -*-
"""Настройка подключения к базе данных (SQLAlchemy + SQLite)."""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# По умолчанию — SQLite (файл рядом с проектом). Для продакшена можно
# указать PostgreSQL через переменную окружения DATABASE_URL.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./kibershield.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Зависимость FastAPI: выдаёт сессию БД и закрывает её после запроса."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
