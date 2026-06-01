// КиберЩит — клиентское приложение (SPA на чистом JS)
const app = document.getElementById("app");
const navUser = document.getElementById("navUser");

const store = {
  get token() { return localStorage.getItem("ks_token"); },
  get name() { return localStorage.getItem("ks_name"); },
  set(token, name) { localStorage.setItem("ks_token", token); localStorage.setItem("ks_name", name); },
  clear() { localStorage.removeItem("ks_token"); localStorage.removeItem("ks_name"); },
};

let USE_DEMO = false; // включается автоматически, если backend недоступен

async function api(path, { method = "GET", body = null, auth = false } = {}) {
  // Демо-режим: работаем без сервера (например, на GitHub Pages)
  if (USE_DEMO) return demoHandle(path, { method, body });
  const headers = { "Content-Type": "application/json" };
  if (auth && store.token) headers["Authorization"] = "Bearer " + store.token;
  try {
    const res = await fetch(API_BASE + path, {
      method, headers, body: body ? JSON.stringify(body) : null,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || "Ошибка запроса");
    return data;
  } catch (e) {
    // Сервер не отвечает -> переключаемся на демо-режим
    if (e instanceof TypeError) {
      USE_DEMO = true;
      showDemoBanner();
      return demoHandle(path, { method, body });
    }
    throw e;
  }
}

function showDemoBanner() {
  if (document.getElementById("demoBanner")) return;
  const b = document.createElement("div");
  b.id = "demoBanner";
  b.textContent = "Демо-режим: платформа работает без сервера, данные хранятся локально в браузере.";
  b.style.cssText = "background:#2e86c1;color:#fff;text-align:center;padding:8px;font-size:14px";
  document.body.prepend(b);
}

function renderNav() {
  if (store.token) {
    navUser.innerHTML =
      `<a href="#" onclick="route('courses');return false">Курсы</a>
       <a href="#" onclick="route('progress');return false">Прогресс</a>
       <span style="margin-left:22px;color:var(--accent2)">${store.name || ""}</span>
       <a href="#" onclick="logout();return false">Выйти</a>`;
  } else {
    navUser.innerHTML = `<a href="index.html">На главную</a>`;
  }
}

function logout() { store.clear(); route("auth"); }

// ---------- Экраны ----------
function screenAuth() {
  app.innerHTML = `
    <div class="auth-wrap">
      <div class="tabs">
        <div class="tab active" id="tabLogin" onclick="toggleAuth('login')">Вход</div>
        <div class="tab" id="tabReg" onclick="toggleAuth('reg')">Регистрация</div>
      </div>
      <div id="authMsg"></div>
      <form id="loginForm">
        <div class="field"><label>Email</label><input type="email" id="le" value="admin@demo.ru" required></div>
        <div class="field"><label>Пароль</label><input type="password" id="lp" value="admin123" required></div>
        <button class="btn block" type="submit">Войти</button>
        <p style="color:var(--muted);font-size:13px;margin-top:12px">Демо-доступ: admin@demo.ru / admin123</p>
      </form>
      <form id="regForm" class="hidden">
        <div class="field"><label>ФИО</label><input id="rn" required></div>
        <div class="field"><label>Компания</label><input id="rc" value="Моя компания"></div>
        <div class="field"><label>Email</label><input type="email" id="re" required></div>
        <div class="field"><label>Пароль</label><input type="password" id="rp" required></div>
        <button class="btn block" type="submit">Зарегистрироваться</button>
      </form>
    </div>`;
  document.getElementById("loginForm").onsubmit = async (e) => {
    e.preventDefault();
    try {
      const d = await api("/api/auth/login", { method: "POST",
        body: { email: le.value, password: lp.value } });
      store.set(d.access_token, d.full_name); renderNav(); route("courses");
    } catch (err) { msg(err.message, "err"); }
  };
  document.getElementById("regForm").onsubmit = async (e) => {
    e.preventDefault();
    try {
      const d = await api("/api/auth/register", { method: "POST",
        body: { full_name: rn.value, company_name: rc.value, email: re.value, password: rp.value } });
      store.set(d.access_token, d.full_name); renderNav(); route("courses");
    } catch (err) { msg(err.message, "err"); }
  };
}

function toggleAuth(which) {
  const login = which === "login";
  document.getElementById("loginForm").classList.toggle("hidden", !login);
  document.getElementById("regForm").classList.toggle("hidden", login);
  document.getElementById("tabLogin").classList.toggle("active", login);
  document.getElementById("tabReg").classList.toggle("active", !login);
}

function msg(text, type) {
  const box = document.getElementById("authMsg") || app;
  box.innerHTML = `<div class="msg ${type}">${text}</div>`;
}

async function screenCourses() {
  app.innerHTML = `<h2 class="section-title" style="margin-bottom:30px">Доступные курсы</h2>
                   <div id="cList" class="grid cols-2"></div>`;
  try {
    const [courses, progress] = await Promise.all([
      api("/api/courses"),
      store.token ? api("/api/me/progress", { auth: true }).catch(() => []) : [],
    ]);
    const passed = new Map(progress.map(p => [p.course_id, p]));
    const box = document.getElementById("cList");
    courses.forEach(c => {
      const p = passed.get(c.id);
      const badge = p && p.passed
        ? `<span class="badge ok">Пройден · ${p.score}%</span>`
        : `<span class="badge muted">Не пройден</span>`;
      const el = document.createElement("div");
      el.className = "card";
      el.innerHTML = `
        <div class="course-item"><h3>${c.title}</h3>${badge}</div>
        <p style="margin:10px 0 16px">${c.description}</p>
        <button class="btn sm" onclick="route('course', ${c.id})">Открыть</button>`;
      box.appendChild(el);
    });
  } catch (err) { msg(err.message, "err"); }
}

async function screenCourse(id) {
  try {
    const c = await api("/api/courses/" + id);
    app.innerHTML = `
      <a href="#" onclick="route('courses');return false">← К курсам</a>
      <h2 style="margin:14px 0">${c.title}</h2>
      <div class="card"><p style="white-space:pre-line">${c.content}</p></div>
      <button class="btn" style="margin-top:20px" onclick="route('test', ${id})">Пройти тест</button>`;
  } catch (err) { msg(err.message, "err"); }
}

async function screenTest(id) {
  if (!store.token) { msg("Войдите, чтобы пройти тест", "err"); return; }
  try {
    const t = await api("/api/courses/" + id + "/test");
    let html = `<h2 style="margin-bottom:20px">Тест по курсу</h2><form id="testForm">`;
    t.questions.forEach(q => {
      html += `<div class="question"><h4>${q.text}</h4>`;
      q.options.forEach((opt, i) => {
        html += `<label class="option"><input type="radio" name="q${q.id}" value="${i}" required>${opt}</label>`;
      });
      html += `</div>`;
    });
    html += `<button class="btn" type="submit">Завершить тест</button></form>`;
    app.innerHTML = html;
    document.getElementById("testForm").onsubmit = async (e) => {
      e.preventDefault();
      const answers = {};
      t.questions.forEach(q => {
        const sel = document.querySelector(`input[name="q${q.id}"]:checked`);
        if (sel) answers[q.id] = parseInt(sel.value);
      });
      try {
        const r = await api("/api/courses/" + id + "/submit",
          { method: "POST", body: { answers }, auth: true });
        app.innerHTML = `
          <div class="card" style="text-align:center;max-width:480px;margin:40px auto">
            <div style="font-size:48px">${r.passed ? "🎉" : "📘"}</div>
            <h2 style="margin:12px 0">${r.passed ? "Курс пройден!" : "Попробуйте ещё раз"}</h2>
            <p style="font-size:32px;font-weight:800;color:var(--accent2)">${r.score}%</p>
            ${r.certificate_issued ? '<p class="badge ok" style="display:inline-block;margin-top:10px">Сертификат выдан 🎓</p>' : ""}
            <div style="margin-top:24px">
              <button class="btn" onclick="route('courses')">К курсам</button>
            </div>
          </div>`;
      } catch (err) { msg(err.message, "err"); }
    };
  } catch (err) { msg(err.message, "err"); }
}

async function screenProgress() {
  if (!store.token) { route("auth"); return; }
  try {
    const list = await api("/api/me/progress", { auth: true });
    let html = `<h2 class="section-title" style="margin-bottom:30px">Мой прогресс</h2>`;
    if (!list.length) {
      html += `<p style="text-align:center;color:var(--muted)">Вы ещё не проходили курсы.</p>`;
    } else {
      html += `<div class="grid cols-2">`;
      list.forEach(p => {
        html += `<div class="card course-item">
          <div><h3>${p.title}</h3><p style="color:var(--muted)">Результат: ${p.score}%</p></div>
          <span class="badge ${p.passed ? "ok" : "muted"}">${p.passed ? "Пройден" : "Не сдан"}</span>
        </div>`;
      });
      html += `</div>`;
    }
    app.innerHTML = html;
  } catch (err) { msg(err.message, "err"); }
}

// ---------- Роутер ----------
function route(name, arg) {
  renderNav();
  if (name === "auth") return screenAuth();
  if (name === "courses") return screenCourses();
  if (name === "course") return screenCourse(arg);
  if (name === "test") return screenTest(arg);
  if (name === "progress") return screenProgress();
}

// Старт
renderNav();
route(store.token ? "courses" : "auth");
