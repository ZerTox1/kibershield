# -*- coding: utf-8 -*-
"""Pydantic-схемы для валидации запросов и ответов API."""
from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict


# --- Аутентификация ---
class RegisterIn(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    company_name: str = "Моя компания"


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    full_name: str
    role: str


# --- Курсы ---
class CourseShort(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    duration_min: int


class QuestionOut(BaseModel):
    id: int
    text: str
    options: list[str]


class CourseDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    content: str
    duration_min: int


# --- Тесты ---
class TestOut(BaseModel):
    course_id: int
    pass_score: int
    questions: list[QuestionOut]


class SubmitIn(BaseModel):
    # {"1": 0, "2": 2, ...} — id вопроса -> индекс выбранного варианта
    answers: dict[str, int]


class ResultOut(BaseModel):
    score: int
    passed: bool
    certificate_issued: bool


# --- Прогресс ---
class ProgressItem(BaseModel):
    course_id: int
    title: str
    score: int
    passed: bool
    passed_at: datetime | None = None
