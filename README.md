# 🛡️ КиберЩит — обучающая платформа по информационной безопасности

Веб-платформа (SaaS) для обучения сотрудников организаций основам информационной
безопасности. Учебный проект по дисциплине «Основы проектной деятельности»
(АГУ им. В.Н. Татищева).

**Команда:** Хафизуллин К. (менеджер), Рогожин Н. (тимлид), Абулхасов А. (разработчик), Муканов Р. (аналитик).

## Возможности

- 📚 Библиотека из 10 курсов по ИБ (фишинг, пароли, ПДн, социальная инженерия и др.)
- ✅ Тестирование с автоматической проверкой и баллами
- 🎓 Автоматическая выдача сертификатов
- 👤 Регистрация и личный кабинет, отслеживание прогресса
- 🔒 Аутентификация по JWT, хеширование паролей (PBKDF2)

## Технологии

| Слой | Стек |
|------|------|
| Backend | Python, FastAPI, SQLAlchemy, SQLite, PyJWT |
| Frontend | HTML, CSS, JavaScript (без сборки) |
| Инфраструктура | Docker, Nginx |

## Структура проекта

```
kibershield/
├── backend/
│   ├── app/
│   │   ├── main.py        # точка входа, эндпоинты API
│   │   ├── database.py    # подключение к БД
│   │   ├── models.py      # модели SQLAlchemy
│   │   ├── schemas.py     # схемы Pydantic
│   │   ├── security.py    # пароли и JWT
│   │   └── seed.py        # наполнение курсами
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── index.html         # лендинг
│   ├── app.html           # личный кабинет (SPA)
│   ├── css/style.css
│   └── js/{app.js, config.js}
├── docker-compose.yml
└── README.md
```

## Быстрый старт

### Вариант 1. Локально (Python)

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend запустится на http://localhost:8000
(документация API — http://localhost:8000/docs).

Откройте `frontend/index.html` в браузере (или запустите простой сервер:
`python -m http.server 8080 --directory frontend` и зайдите на http://localhost:8080).

### Вариант 2. Docker

```bash
docker compose up --build
```

- Фронтенд: http://localhost:8080
- API: http://localhost:8000

## Демо-доступ

```
Email:  admin@demo.ru
Пароль: admin123
```

## API (основные эндпоинты)

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/auth/register` | Регистрация |
| POST | `/api/auth/login` | Вход (JWT) |
| GET | `/api/courses` | Список курсов |
| GET | `/api/courses/{id}` | Курс |
| GET | `/api/courses/{id}/test` | Тест по курсу |
| POST | `/api/courses/{id}/submit` | Отправка ответов |
| GET | `/api/me/progress` | Прогресс пользователя |

## Лицензия

MIT — учебный проект.
