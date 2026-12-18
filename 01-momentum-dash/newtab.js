// Momentum Dash replica: new tab dashboard.
// Security notes: all user and API data is written with textContent (never innerHTML),
// there are no inline scripts or handlers, and no eval (Manifest V3 forbids them anyway).
"use strict";

/* ---------- Storage ---------- */
// chrome.storage.local when running as an extension; localStorage fallback when the page
// is opened directly as a file (useful for previews and screenshots).
const hasChromeStorage =
  typeof chrome !== "undefined" && chrome.storage && chrome.storage.local;

const store = {
  async get(keys) {
    if (hasChromeStorage) return chrome.storage.local.get(keys);
    const out = {};
    for (const k of keys) {
      const raw = localStorage.getItem("mdr:" + k);
      if (raw !== null) {
        try { out[k] = JSON.parse(raw); } catch { /* ignore corrupt value */ }
      }
    }
    return out;
  },
  async set(obj) {
    if (hasChromeStorage) return chrome.storage.local.set(obj);
    for (const [k, v] of Object.entries(obj)) localStorage.setItem("mdr:" + k, JSON.stringify(v));
  },
  async remove(keys) {
    if (hasChromeStorage) return chrome.storage.local.remove(keys);
    keys.forEach((k) => localStorage.removeItem("mdr:" + k));
  },
  async clear() {
    if (hasChromeStorage) return chrome.storage.local.clear();
    Object.keys(localStorage).filter((k) => k.startsWith("mdr:")).forEach((k) => localStorage.removeItem(k));
  }
};

/* ---------- State ---------- */
const DEFAULT_SETTINGS = { name: "", city: "", use24h: false, showPhoto: true };
const MAX_TODOS = 100;
const WEATHER_TTL_MS = 30 * 60 * 1000; // refresh weather at most every 30 minutes

let settings = { ...DEFAULT_SETTINGS };
let focus = null;   // { date: "YYYY-MM-DD", text, done }
let todos = [];     // [{ id, text, done }]
let currentDay = todayKey();

const $ = (id) => document.getElementById(id);

/* ---------- Helpers ---------- */
function todayKey(d = new Date()) {
  const pad = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

function cleanText(value, max) {
  return String(value ?? "").replace(/\s+/g, " ").trim().slice(0, max);
}

function partOfDay(hour) {
  if (hour < 5) return "night";
  if (hour < 12) return "morning";
  if (hour < 18) return "afternoon";
  if (hour < 22) return "evening";
  return "night";
}

/* ---------- Clock, greeting, background gradient ---------- */
function renderClock() {
  const now = new Date();
  let h = now.getHours();
  const m = String(now.getMinutes()).padStart(2, "0");
  if (!settings.use24h) h = h % 12 || 12;
  $("clock").textContent = settings.use24h ? `${String(h).padStart(2, "0")}:${m}` : `${h}:${m}`;

  const part = partOfDay(now.getHours());
  const greet = part === "night" ? "Good night" : `Good ${part}`;
  $("greeting").textContent = settings.name ? `${greet}, ${settings.name}.` : `${greet}.`;
  document.body.dataset.time = part; // drives the fallback gradient in CSS

  // A new day started while the tab was open: reset focus and change the quote.
  const key = todayKey(now);
  if (key !== currentDay) {
    currentDay = key;
    renderFocus();
    renderQuote();
    renderPhoto();
  }
}

/* ---------- First run: name ---------- */
function renderNamePrompt() {
  const needName = !settings.name;
  $("name-form").hidden = !needName;
  $("focus").hidden = needName;
  if (needName) $("name-input").focus();
}

$("name-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = cleanText($("name-input").value, 40);
  if (!name) return;
  settings.name = name;
  await store.set({ settings });
  renderClock();
  renderNamePrompt();
  renderFocus();
});

/* ---------- Main focus ---------- */
function renderFocus() {
  const valid = focus && focus.date === todayKey() && focus.text;
  $("focus-form").hidden = !!valid;
  $("focus-view").hidden = !valid;
  if (valid) {
    $("focus-text").textContent = focus.text;
    $("focus-done").checked = !!focus.done;
    $("focus-view").classList.toggle("done", !!focus.done);
  } else {
    $("focus-input").value = "";
  }
}

$("focus-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = cleanText($("focus-input").value, 120);
  if (!text) return;
  focus = { date: todayKey(), text, done: false };
  await store.set({ focus });
  renderFocus();
});

$("focus-done").addEventListener("change", async () => {
  if (!focus) return;
  focus.done = $("focus-done").checked;
  await store.set({ focus });
  renderFocus();
});

$("focus-clear").addEventListener("click", async () => {
  focus = null;
  await store.set({ focus: null });
  renderFocus();
  $("focus-input").focus();
});

/* ---------- To-do list ---------- */
function renderTodos() {
  const list = $("todo-list");
  list.replaceChildren();
  for (const item of todos) {
    const li = document.createElement("li");
    li.className = item.done ? "done" : "";

    const label = document.createElement("label");
    const box = document.createElement("input");
    box.type = "checkbox";
    box.checked = item.done;
    box.addEventListener("change", () => updateTodo(item.id, { done: box.checked }));
    const span = document.createElement("span");
    span.textContent = item.text;
    label.append(box, span);

    const del = document.createElement("button");
    del.type = "button";
    del.className = "icon-btn";
    del.textContent = "×";
    del.setAttribute("aria-label", `Delete "${item.text}"`);
    del.addEventListener("click", () => deleteTodo(item.id));

    li.append(label, del);
    list.append(li);
  }
  $("todo-empty").hidden = todos.length > 0;
  const open = todos.filter((t) => !t.done).length;
  $("todo-toggle").textContent = open ? `Todo (${open})` : "Todo";
}

async function saveTodos() {
  await store.set({ todos });
  renderTodos();
}

function updateTodo(id, patch) {
  todos = todos.map((t) => (t.id === id ? { ...t, ...patch } : t));
  saveTodos();
}

function deleteTodo(id) {
  todos = todos.filter((t) => t.id !== id);
  saveTodos();
}

$("todo-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const text = cleanText($("todo-input").value, 200);
  if (!text) return;
  if (todos.length >= MAX_TODOS) {
    $("todo-input").setCustomValidity(`Limit of ${MAX_TODOS} to-dos reached.`);
    $("todo-input").reportValidity();
    return;
  }
  todos.push({ id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), text, done: false });
  $("todo-input").value = "";
  saveTodos();
});
$("todo-input").addEventListener("input", () => $("todo-input").setCustomValidity(""));

/* ---------- Quote of the day ---------- */
function renderQuote() {
  if (typeof QUOTES === "undefined" || !QUOTES.length) return;
  // Same quote all day: index = days since 1970 (local date) modulo list length.
  const [y, mo, d] = todayKey().split("-").map(Number);
  const day = Math.floor(Date.UTC(y, mo - 1, d) / 86400000);
  const q = QUOTES[day % QUOTES.length];
  $("quote-text").textContent = `“${q.text}”`;
  $("quote-author").textContent = q.author;
}

/* ---------- Background photo ---------- */
function renderPhoto() {
  const bg = $("bg");
  if (!settings.showPhoto) {
    bg.classList.remove("loaded");
    $("photo-credit").hidden = true;
    return;
  }
  // Lorem Picsum: the same seed returns the same photo, so one photo per day.
  const url = `https://picsum.photos/seed/${todayKey()}/1920/1080`;
  const img = new Image();
  img.referrerPolicy = "no-referrer";
  img.onload = () => {
    if (!settings.showPhoto) return;
    bg.style.backgroundImage = `url("${url}")`;
    bg.classList.add("loaded");
    $("photo-credit").hidden = false;
  };
  img.onerror = () => { /* offline: keep the gradient */ };
  img.src = url;
}

/* ---------- Weather (optional) ---------- */
const WEATHER_CODES = {
  0: "Clear", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
  45: "Fog", 48: "Fog", 51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
  56: "Freezing drizzle", 57: "Freezing drizzle", 61: "Light rain", 63: "Rain", 65: "Heavy rain",
  66: "Freezing rain", 67: "Freezing rain", 71: "Light snow", 73: "Snow", 75: "Heavy snow",
  77: "Snow grains", 80: "Rain showers", 81: "Rain showers", 82: "Heavy showers",
  85: "Snow showers", 86: "Snow showers", 95: "Thunderstorm", 96: "Thunderstorm", 99: "Thunderstorm"
};

async function fetchJson(url) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 8000);
  try {
    const res = await fetch(url, { signal: ctrl.signal, credentials: "omit", referrerPolicy: "no-referrer" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } finally {
    clearTimeout(timer);
  }
}

async function loadWeather() {
  const city = settings.city;
  if (!city) { $("weather").hidden = true; return; }

  const { weatherCache, weatherError } = await store.get(["weatherCache", "weatherError"]);
  let data = weatherCache;
  const fresh = data && data.city === city && Date.now() - data.fetchedAt < WEATHER_TTL_MS;
  // After a failure (offline, unknown city), wait 5 minutes before trying again.
  const recentlyFailed = weatherError && weatherError.city === city && Date.now() - weatherError.at < 5 * 60 * 1000;

  if (!fresh && recentlyFailed && !(data && data.city === city)) { $("weather").hidden = true; return; }
  if (!fresh && !recentlyFailed) {
    try {
      // 1) City name -> coordinates
      const geo = await fetchJson(
        `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(city)}&count=1&language=en&format=json`
      );
      const place = geo && Array.isArray(geo.results) ? geo.results[0] : null;
      const lat = Number(place && place.latitude);
      const lon = Number(place && place.longitude);
      if (!place || !Number.isFinite(lat) || !Number.isFinite(lon)) throw new Error("City not found");

      // 2) Coordinates -> current temperature and weather code
      const fc = await fetchJson(
        `https://api.open-meteo.com/v1/forecast?latitude=${lat.toFixed(4)}&longitude=${lon.toFixed(4)}&current=temperature_2m,weather_code`
      );
      const temp = Number(fc && fc.current && fc.current.temperature_2m);
      const code = Number(fc && fc.current && fc.current.weather_code);
      if (!Number.isFinite(temp)) throw new Error("Bad forecast response");

      data = {
        city,
        place: cleanText(place.name, 60),
        temp: Math.round(temp),
        code: Number.isInteger(code) ? code : -1,
        fetchedAt: Date.now()
      };
      await store.set({ weatherCache: data });
      await store.remove(["weatherError"]); // a success clears any earlier failure
    } catch (err) {
      // Fail quietly: show the last cached value for this city if there is one, else nothing.
      console.info("Weather unavailable:", err.message);
      await store.set({ weatherError: { city, at: Date.now() } });
      if (!(data && data.city === city)) { $("weather").hidden = true; return; }
    }
  }

  $("weather-temp").textContent = `${data.temp}°C`;
  $("weather-desc").textContent = WEATHER_CODES[data.code] || "";
  $("weather-place").textContent = data.place;
  $("weather").hidden = false;
}

/* ---------- Panels ---------- */
function setPanel(panelId, toggleId, open) {
  $(panelId).hidden = !open;
  $(toggleId).setAttribute("aria-expanded", String(open));
}

function fillSettingsForm() {
  $("set-name").value = settings.name;
  $("set-city").value = settings.city;
  $("set-24h").checked = settings.use24h;
  $("set-photo").checked = settings.showPhoto;
  $("settings-status").textContent = "";
}

$("settings-toggle").addEventListener("click", () => {
  const open = $("settings-panel").hidden;
  if (open) fillSettingsForm();
  setPanel("settings-panel", "settings-toggle", open);
  if (open) $("set-name").focus();
});

$("todo-toggle").addEventListener("click", () => {
  const open = $("todo-panel").hidden;
  setPanel("todo-panel", "todo-toggle", open);
  if (open) $("todo-input").focus();
});

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    setPanel("settings-panel", "settings-toggle", false);
    setPanel("todo-panel", "todo-toggle", false);
  }
});

$("settings-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const cityChanged = cleanText($("set-city").value, 80) !== settings.city;
  settings = {
    name: cleanText($("set-name").value, 40),
    city: cleanText($("set-city").value, 80),
    use24h: $("set-24h").checked,
    showPhoto: $("set-photo").checked
  };
  await store.set({ settings });
  $("settings-status").textContent = "Saved";
  renderClock();
  renderNamePrompt();
  renderPhoto();
  if (cityChanged) {
    // Forget weather cached for the previous city (it contains that city's name)
    await store.remove(["weatherCache", "weatherError"]);
    loadWeather();
  }
});

$("reset-data").addEventListener("click", async () => {
  if (!confirm("Delete your name, focus, to-dos and settings from this browser?")) return;
  await store.clear();
  location.reload();
});

/* ---------- Keep several open tabs in sync ---------- */
if (hasChromeStorage && chrome.storage.onChanged) {
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area !== "local") return;
    if (changes.todos) { todos = Array.isArray(changes.todos.newValue) ? changes.todos.newValue : []; renderTodos(); }
    if (changes.focus) { focus = changes.focus.newValue || null; renderFocus(); }
  });
}

/* ---------- Start ---------- */
async function init() {
  const data = await store.get(["settings", "focus", "todos"]);
  if (data.settings && typeof data.settings === "object") {
    settings = { ...DEFAULT_SETTINGS, ...data.settings };
  }
  focus = data.focus && typeof data.focus === "object" ? data.focus : null;
  todos = Array.isArray(data.todos)
    ? data.todos.filter((t) => t && typeof t.text === "string").slice(0, MAX_TODOS)
    : [];

  renderClock();
  renderNamePrompt();
  renderFocus();
  renderTodos();
  renderQuote();
  renderPhoto();
  loadWeather();
  setInterval(renderClock, 1000);
}

init();
