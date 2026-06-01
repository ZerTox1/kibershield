// Адрес backend API. Локально — http://localhost:8000.
// При деплое фронтенда на хостинг укажите сюда публичный адрес API.
const API_BASE = (location.hostname === "localhost" || location.hostname === "127.0.0.1")
  ? "http://localhost:8000"
  : "http://localhost:8000"; // замените на адрес вашего развёрнутого API
