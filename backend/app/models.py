# -*- coding: utf-8 -*-
"""Модели базы данных платформы «КиберЩит»."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Company(Base):
    """Организация-заказчик."""
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    tariff = Column(String, default="Старт")  # Старт | Бизнес | Корпоратив
    users = relationship("User", back_populates="company")


class User(Base):
    """Пользователь: сотрудник или администратор."""
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="employee")  # employee | admin
    company_id = Column(Integer, ForeignKey("companies.id"))
    company = relationship("Company", back_populates="users")
    results = relationship("Result", back_populates="user")
    certificates = relationship("Certificate", back_populates="user")


class Course(Base):
    """Учебный курс по информационной безопасности."""
    __tablename__ = "courses"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, default="")
    content = Column(Text, default="")          # учебный материал
    duration_min = Column(Integer, default=15)   # длительность, минут
    test = relationship("Test", back_populates="course", uselist=False)


class Test(Base):
    """Тест по курсу. Вопросы хранятся в JSON."""
    __tablename__ = "tests"
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"))
    # questions: [{"id":1,"text":"...","options":["a","b"],"correct":0}, ...]
    questions = Column(JSON, default=list)
    pass_score = Column(Integer, default=70)     # проходной балл, %
    course = relationship("Course", back_populates="test")


class Result(Base):
    """Результат прохождения теста сотрудником."""
    __tablename__ = "results"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    course_id = Column(Integer, ForeignKey("courses.id"))
    score = Column(Integer, default=0)           # результат, %
    passed = Column(Integer, default=0)          # 0 | 1
    passed_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="results")


class Certificate(Base):
    """Сертификат о прохождении курса."""
    __tablename__ = "certificates"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    course_id = Column(Integer, ForeignKey("courses.id"))
    issued_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="certificates")
