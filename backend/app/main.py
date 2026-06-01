# -*- coding: utf-8 -*-
"""
Платформа «КиберЩит» — REST API на FastAPI.
Обучение сотрудников основам информационной безопасности.
"""
from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app import models, schemas
from app.security import hash_password, verify_password, create_token, decode_token
from app.seed import seed

# Создание таблиц и наполнение демо-данными при старте
Base.metadata.create_all(bind=engine)
seed()

app = FastAPI(
    title="КиберЩит API",
    description="Обучающая платформа по информационной безопасности",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Вспомогательное: текущий пользователь по токену ----------
def get_current_user(authorization: str = Header(default=""),
                     db: Session = Depends(get_db)) -> models.User:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    payload = decode_token(authorization[7:])
    if not payload:
        raise HTTPException(status_code=401, detail="Недействительный токен")
    user = db.query(models.User).filter(models.User.email == payload.get("sub")).first()
    if not user:
        raise HTTPException(status_code=401, detail="Пользователь не найден")
    return user


# ---------- Служебное ----------
@app.get("/api/health")
def health():
    return {"status": "ok", "service": "КиберЩит"}


# ---------- Аутентификация ----------
@app.post("/api/auth/register", response_model=schemas.TokenOut)
def register(data: schemas.RegisterIn, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Пользователь уже существует")
    company = models.Company(name=data.company_name)
    db.add(company)
    db.flush()
    user = models.User(
        full_name=data.full_name, email=data.email,
        password_hash=hash_password(data.password), role="employee",
        company_id=company.id,
    )
    db.add(user)
    db.commit()
    token = create_token({"sub": user.email, "role": user.role})
    return schemas.TokenOut(access_token=token, full_name=user.full_name, role=user.role)


@app.post("/api/auth/login", response_model=schemas.TokenOut)
def login(data: schemas.LoginIn, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    token = create_token({"sub": user.email, "role": user.role})
    return schemas.TokenOut(access_token=token, full_name=user.full_name, role=user.role)


# ---------- Курсы ----------
@app.get("/api/courses", response_model=list[schemas.CourseShort])
def list_courses(db: Session = Depends(get_db)):
    return db.query(models.Course).all()


@app.get("/api/courses/{course_id}", response_model=schemas.CourseDetail)
def get_course(course_id: int, db: Session = Depends(get_db)):
    course = db.query(models.Course).get(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Курс не найден")
    return course


# ---------- Тесты ----------
@app.get("/api/courses/{course_id}/test", response_model=schemas.TestOut)
def get_test(course_id: int, db: Session = Depends(get_db)):
    test = db.query(models.Test).filter(models.Test.course_id == course_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Тест не найден")
    # Отдаём вопросы без правильных ответов
    questions = [{"id": q["id"], "text": q["text"], "options": q["options"]}
                 for q in test.questions]
    return schemas.TestOut(course_id=course_id, pass_score=test.pass_score, questions=questions)


@app.post("/api/courses/{course_id}/submit", response_model=schemas.ResultOut)
def submit_test(course_id: int, data: schemas.SubmitIn,
                user: models.User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    test = db.query(models.Test).filter(models.Test.course_id == course_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Тест не найден")
    total = len(test.questions)
    correct = sum(1 for q in test.questions
                  if data.answers.get(str(q["id"])) == q["correct"])
    score = round(correct / total * 100) if total else 0
    passed = score >= test.pass_score

    db.add(models.Result(user_id=user.id, course_id=course_id, score=score,
                         passed=1 if passed else 0))
    cert_issued = False
    if passed:
        exists = db.query(models.Certificate).filter_by(
            user_id=user.id, course_id=course_id).first()
        if not exists:
            db.add(models.Certificate(user_id=user.id, course_id=course_id))
            cert_issued = True
    db.commit()
    return schemas.ResultOut(score=score, passed=passed, certificate_issued=cert_issued)


# ---------- Прогресс пользователя ----------
@app.get("/api/me/progress", response_model=list[schemas.ProgressItem])
def my_progress(user: models.User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    results = db.query(models.Result).filter(models.Result.user_id == user.id).all()
    out = []
    for r in results:
        course = db.query(models.Course).get(r.course_id)
        out.append(schemas.ProgressItem(
            course_id=r.course_id, title=course.title if course else "—",
            score=r.score, passed=bool(r.passed), passed_at=r.passed_at))
    return out
