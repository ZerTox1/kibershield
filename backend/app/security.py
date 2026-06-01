# -*- coding: utf-8 -*-
"""Безопасность: хеширование паролей (stdlib pbkdf2) и JWT-токены."""
import os
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import jwt  # PyJWT

SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production-please")
ALGORITHM = "HS256"
TOKEN_TTL_HOURS = 12
_ITERATIONS = 200_000


def hash_password(password: str) -> str:
    """Хеширует пароль алгоритмом PBKDF2-HMAC-SHA256 (без нативных зависимостей)."""
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), _ITERATIONS)
    return f"pbkdf2_sha256${_ITERATIONS}${salt}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Проверяет пароль против сохранённого хеша."""
    try:
        _, iters, salt, hex_hash = stored.split("$")
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(iters))
        return secrets.compare_digest(dk.hex(), hex_hash)
    except (ValueError, AttributeError):
        return False


def create_token(data: dict) -> str:
    """Создаёт JWT-токен с временем жизни TOKEN_TTL_HOURS."""
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + timedelta(hours=TOKEN_TTL_HOURS)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict | None:
    """Декодирует и проверяет JWT-токен. Возвращает payload или None."""
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        return None
