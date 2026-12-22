// Changing the language. The panel in the header lists the languages, each with a small landmark. A tap on one is a
// short trip there: the landmark flies out of the panel, turns around once and greets in its language, while the page
// is fetched behind it. The new page shows the same picture at once (_includes/voyage.html), then the landmark flies up
// into the language button and the page opens. A tap or Escape cuts it short. With reduced motion, or without this
// script, the links simply lead to the other page.
// The turn is a film with 60 pictures a second (assets/film/landmarks, made by _src/front/landmarks.py).
import { clearFilm } from './film.js';
const html = document.documentElement;
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const wait = (ms) => new Promise((ok) => { setTimeout(ok, ms); });
const EASE = 'cubic-bezier(0.2, 0.75, 0.25, 1)';

// Where somebody is on the page: the last heading they passed and how far, and which questions are open. The pages have
// the same #addresses in every language, so the new page can open at the same place.
function place() {
  const open = [...document.querySelectorAll('details.qa[open] h2[id]')].map((h) => h.id);
  let mark = null;
  if (window.scrollY > 150) {
    for (const e of document.querySelectorAll('main :is(h2, h3, section)[id]')) {
      const box = e.getBoundingClientRect();
      if (box.height && box.top < window.innerHeight * 0.4) mark = { id: e.id, top: box.top };
    }
  }
  return { open, mark, end: window.scrollY > 150 && window.scrollY + window.innerHeight > html.scrollHeight - 60 };
}
function goTo({ open, mark, end }) {
  open.forEach((id) => { const d = document.getElementById(id)?.closest('details'); if (d) d.open = true; });
  const e = mark && document.getElementById(mark.id);
  if (end) window.scrollTo({ top: html.scrollHeight, behavior: 'instant' });
  else if (e) window.scrollTo({ top: window.scrollY + e.getBoundingClientRect().top - mark.top, behavior: 'instant' });
}

// The way between a small picture (in the panel, in the button) and the landmark's place on the open sky
function between(toy, small) {
  const a = small.getBoundingClientRect(), b = toy.getBoundingClientRect();
  return `translate(${a.x + a.width / 2 - b.x - b.width / 2}px, ${a.y + a.height / 2 - b.y - b.height / 2}px) scale(${a.width / b.width})`;
}
function opening(small) {
  const a = small.getBoundingClientRect(), x = a.x + a.width / 2, y = a.y + a.height / 2;
  const far = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));
  return [`circle(${a.width / 2}px at ${x}px ${y}px)`, `circle(${far + 4}px at ${x}px ${y}px)`];
}
// Whoever is in a hurry taps, or presses Escape
const hurry = () => new Promise((ok) => {
  window.addEventListener('pointerdown', ok, { once: true });
  window.addEventListener('keydown', (e) => { if (e.key === 'Escape') ok(); });
});

const warmed = new Map();
function warm(a) { // as soon as a finger or the mouse is on a language
  if (!warmed.has(a)) {
    const picture = new Image(), film = a.dataset.turn ? clearFilm(a.dataset.turn) : null;
    picture.src = a.dataset.large;
    warmed.set(a, {
      page: fetch(a.href).then((r) => r.text()).catch(() => {}),
      picture: picture.decode().catch(() => {}),
      film,
      font: document.fonts.load(`800 48px ${getComputedStyle(a).fontFamily}`, a.dataset.hello).catch(() => {}),
    });
  }
  return warmed.get(a);
}

async function depart(a) {
  const url = new URL(a.href);
  url.hash = window.location.hash;
  const v = { to: a.hreflang, dir: a.dir, hello: a.dataset.hello, place: a.dataset.place, read: place() };
  const save = () => { try { sessionStorage.setItem('voyage', JSON.stringify({ ...v, at: Date.now() })); } catch { /* private mode: the page simply opens */ } };
  const ready = warm(a), small = a.querySelector('img');
  await Promise.race([ready.font, wait(150)]);
  const trip = window.voyage(v), sky = trip.querySelector('.voyage-sky'), toy = trip.querySelector('.voyage-toy');
  html.dataset.voyage = 'depart';
  sky.animate({ clipPath: opening(small) }, { duration: 620, easing: 'cubic-bezier(0.5, 0.05, 0.3, 1)' });
  toy.animate({ transform: [between(toy, small), 'none'] }, { duration: 820, easing: 'cubic-bezier(0.3, 0.7, 0.2, 1)' });
  // it turns as soon as the film is there; if that takes too long, it stays as it is
  const { film } = ready;
  const turned = !film ? wait(1500) : Promise.race([film.ready, wait(1000).then(() => 'late')]).then((trouble) => {
    if (trouble === 'late' || trouble === 'error') return wait(500);
    film.canvas.className = 'voyage-turn';
    toy.append(film.canvas);
    return Promise.race([film.play(() => { toy.style.backgroundImage = 'none'; }), wait(2600)]);
  });
  const quick = hurry();
  quick.then(() => { v.quick = true; });
  await Promise.race([Promise.all([wait(1500), turned, Promise.race([ready.page, wait(5000)])]), quick]);
  save();
  window.location.assign(url);
}

export async function arrive() {
  const v = window.voyage?.now;
  if (!v) return;
  goTo(v.read);
  const trip = document.querySelector('.voyage'), toy = trip.querySelector('.voyage-toy'), sky = trip.querySelector('.voyage-sky');
  const small = document.querySelector('.lang-button img');
  const done = () => { trip.remove(); delete html.dataset.voyage; };
  if (calm()) { done(); return; }
  if (!v.quick) await Promise.race([Promise.all([wait(280), Promise.race([document.fonts.ready, wait(1500)])]), hurry()]);
  if (!trip.isConnected) return;
  goTo(v.read); // the fonts may have moved things
  html.dataset.voyage = 'leave';
  const ms = v.quick ? 380 : 700;
  toy.animate({ transform: ['none', between(toy, small)] }, { duration: ms, easing: 'cubic-bezier(0.6, 0, 0.3, 1)', fill: 'forwards' });
  await sky.animate({ clipPath: opening(small).reverse() }, { duration: ms, easing: 'cubic-bezier(0.6, 0, 0.35, 1)', fill: 'forwards' }).finished.catch(() => {});
  done();
  small.animate({ scale: [1.25, 0.94, 1] }, { duration: 420, easing: EASE });
}

// Somebody whose phone speaks another of our languages gets a small hint: once a visit, until they close it or choose
function hint(menu) {
  let asked = null, closed = null;
  try { asked = localStorage.getItem('language'); closed = localStorage.getItem('language-hint'); } catch { return; }
  const has = (code) => menu.querySelector(`a[hreflang="${code}"]`);
  const code = [asked, ...navigator.languages.map((l) => l.slice(0, 2).toLowerCase())].find((c) => c && has(c));
  if (!code || code === html.lang || closed === code) return;
  try { if (sessionStorage.getItem('language-hint')) return; sessionStorage.setItem('language-hint', 'shown'); } catch { return; }
  const a = has(code), tip = document.createElement('div');
  tip.className = 'lang-hint';
  tip.innerHTML = '<a><img width="40" height="40" alt=""><b></b></a><button type="button"><svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>';
  const link = tip.querySelector('a'), close = tip.querySelector('button');
  for (const name of ['href', 'hreflang', 'lang', 'dir', 'data-hello', 'data-place', 'data-turn', 'data-large']) if (a.hasAttribute(name)) link.setAttribute(name, a.getAttribute(name));
  link.querySelector('img').src = a.querySelector('img').src;
  link.querySelector('img').style.cssText = a.querySelector('img').style.cssText;
  link.querySelector('b').textContent = a.textContent.trim();
  close.setAttribute('aria-label', menu.dataset.close);
  close.addEventListener('click', () => { tip.remove(); try { localStorage.setItem('language-hint', code); } catch { /* then it comes back */ } });
  menu.addEventListener('toggle', () => tip.remove(), { once: true });
  menu.after(tip);
}

export function startLanguages() {
  const menu = document.querySelector('.lang-menu');
  if (!menu) return;
  hint(menu);
  const link = (e) => e.target.closest?.('.lang-panel a, .lang-hint a');
  for (const type of ['pointerover', 'pointerdown', 'focusin']) document.addEventListener(type, (e) => { const a = link(e); if (a && !a.hasAttribute('aria-current') && !calm()) warm(a); }, { passive: true });
  document.addEventListener('click', (e) => {
    const a = link(e);
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (a.hasAttribute('aria-current')) { e.preventDefault(); menu.open = false; return; }
    try { localStorage.setItem('language', a.hreflang); } catch { /* private mode */ }
    if (html.dataset.voyage) { e.preventDefault(); return; }
    if (calm() || !Element.prototype.animate) { a.hash = window.location.hash; return; }
    e.preventDefault();
    depart(a);
  });
  // the usual soft change between two pages would only get in the way
  window.addEventListener('pageswap', (e) => { if (html.dataset.voyage) e.viewTransition?.skipTransition(); });
  // back with the browser's button: the page as it was, without the sky
  window.addEventListener('pageshow', (e) => { if (e.persisted) { document.querySelector('.voyage')?.remove(); delete html.dataset.voyage; menu.open = false; } });
}
