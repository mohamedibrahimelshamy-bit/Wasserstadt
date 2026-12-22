// The snow globe on the home page: a small model of the building that you can turn and shake.
// The building was rendered from all sides (_src/front/globe.py): 36 pictures in a full turn, on four
// sheets of 3 x 3, once by day and once at night. The snow is drawn here, between the building and the glass.
// Typing a door number in the door search turns the building until that wing is in front, and names it.
import { parseDoor } from '../building-3d/door.js';
import { say } from './words.js';

const FRAMES = 36, SHEET = 9, SIDE = 640;
const BASE = 0.62; // how far the building was already turned in the first picture (radians)
const TURN = 0.42; // degrees per pixel you drag
// Where each wing is on the floor plan (_src/building-3d/geometry.js), and the middle of the plan
const WINGS = { 1: [151, 354], 2: [217, 360], 3: [313, 355], 4: [476, 357], 5: [312, 498], 6: [475, 562], 7: [396, 636], 8: [228, 636], 9: [150, 638] };
const CENTRE = [313.5, 497], METRES = 98;
const { atan2, cos, sin, hypot, PI, min, max, round, random, sqrt } = Math;

export function startGlobe(globe, input) {
  const view = globe.querySelector('.globe-view'), house = globe.querySelector('.globe-house'), pin = globe.querySelector('.globe-pin'), button = globe.querySelector('.globe-shake');
  const { pictures } = globe.dataset, wings = JSON.parse(globe.dataset.wings), entrances = JSON.parse(globe.dataset.entrances);
  const page = document.documentElement, dusk = matchMedia('(prefers-color-scheme: dark)'), calm = matchMedia('(prefers-reduced-motion: reduce)');
  const canvas = () => { const c = document.createElement('canvas'); c.setAttribute('aria-hidden', 'true'); return c; };
  const model = canvas(), air = canvas();
  house.append(model);
  house.after(air);
  const m = model.getContext('2d'), a = air.getContext('2d');

  // the pictures ------------------------------------------------------------------------------------
  const sheets = {};
  const light = () => ((page.dataset.theme || (dusk.matches ? 'dark' : 'light')) === 'dark' ? 'night' : 'day');
  const sheet = (mode) => (sheets[mode] ||= Array.from({ length: FRAMES / SHEET }, (_, n) => {
    const img = new Image();
    img.onload = () => { stale = true; };
    img.src = `${pictures}turn-${mode}-${n}.webp`;
    return img;
  }));
  const ready = (img) => img.complete && img.naturalWidth > 0;

  // degrees, and degrees per millisecond. When somebody comes near, the building turns into view once and rests.
  let angle = calm.matches ? 0 : -150, speed = 0, goal = 0;
  let held = null, storm = 0, marked = null, stale = true, px = 0, seen = false, last = 0, running = false;

  function size() {
    px = view.clientWidth;
    const side = round(px * min(2, devicePixelRatio || 1));
    [model, air].forEach((c) => { c.width = side; c.height = side; });
    stale = true;
    wake();
  }

  function drawHouse() {
    const pics = sheet(light());
    if (!pics.every(ready)) return; // until then the still picture shows
    house.classList.add('is-live');
    const at = (((angle / 360) * FRAMES) % FRAMES + FRAMES) % FRAMES, n = Math.floor(at), between = at - n;
    const put = (k, alpha) => {
      const cell = k % SHEET;
      m.globalAlpha = alpha;
      m.drawImage(pics[(k - cell) / SHEET], (cell % 3) * SIDE, ((cell / 3) | 0) * SIDE, SIDE, SIDE, 0, 0, model.width, model.height);
    };
    m.clearRect(0, 0, model.width, model.height);
    put(n, 1);
    if (between > 0.02) put((n + 1) % FRAMES, between);
  }

  // the camera of the pictures: 13.5 away, 7.4 up, looking at a point 1.3 above the ground
  function onScreen(x, y, z) {
    const t = (angle * PI) / 180 + BASE, wx = x * cos(t) - y * sin(t), wy = x * sin(t) + y * cos(t);
    const far = hypot(13.5, 6.1), fy = 13.5 / far, fz = -6.1 / far, dy = wy + 13.5, dz = z - 7.4;
    const depth = dy * fy + dz * fz, up = dz * fy - dy * fz, k = 84 / 36 / depth;
    return [(0.5 + wx * k) * px, (0.5 - up * k) * px];
  }
  function drawPin() {
    pin.hidden = !marked || !house.classList.contains('is-live');
    if (pin.hidden) return;
    const [x, y] = onScreen((marked[0] - CENTRE[0]) / METRES, (CENTRE[1] - marked[1]) / METRES, 0.82), half = pin.offsetWidth / 2;
    const cx = max(half, min(px - half, x)); // the label stays inside, its tip stays on the wing
    pin.style.setProperty('--off', `${cx - x}px`);
    pin.style.transform = `translate(${round(cx - half)}px, ${round(y)}px) translateY(calc(-100% - 12px))`;
  }

  // the snow: flakes in a ball of water. Places are in units of the ball's radius, from its middle. Each flake
  // falls at its own depth, so it lands further back or further to the front on the round ground.
  const ground = (x, depth) => 0.37 + 0.43 * depth * sqrt(max(0, 1 - (x / 0.93) ** 2));
  const flakes = Array.from({ length: 380 }, () => {
    const t = random() * 2 * PI, r = sqrt(random());
    return { x: r * cos(t), y: r * sin(t), depth: random() * 2 - 1, size: 0.6 + random() * 1.5, vx: 0, vy: 0, sway: random() * 6 };
  });
  function drawSnow(dt) {
    const s = air.width, cx = s * 0.5, cy = s * 0.545, R = s * 0.44, grain = s / 560;
    a.clearRect(0, 0, s, s);
    a.fillStyle = '#fff';
    for (const f of flakes) {
      if (dt) {
        f.sway += dt * 0.002;
        const slow = 0.985 ** (dt / 16), sink = 0.00005 + f.size * 0.00003;
        f.vx = (f.vx + (random() - 0.5) * storm * 0.00042) * slow;
        f.vy = (f.vy + (random() - 0.56) * storm * 0.00042) * slow + sink * (1 - slow);
        f.x += f.vx * dt + sin(f.sway) * 0.00002 * dt;
        f.y += f.vy * dt;
        const out = hypot(f.x, f.y);
        if (out > 1) { f.x /= out; f.y /= out; f.vx *= -0.4; f.vy *= -0.4; }
        if (f.y > ground(f.x, f.depth)) {
          if (storm > 0.2) { f.y = ground(f.x, f.depth); f.vy = -Math.abs(f.vy) * 0.5; } // still stirred up
          else { f.x = (random() * 2 - 1) * 0.95; f.y = -sqrt(1 - f.x * f.x); f.vx = 0; f.vy = sink; } // landed: another one starts at the top
        }
      }
      if (f.y > ground(f.x, f.depth)) continue;
      a.globalAlpha = min(1, 0.55 + f.size * 0.25);
      a.beginPath();
      a.arc(cx + f.x * R, cy + f.y * R, f.size * grain, 0, 7);
      a.fill();
    }
    storm = storm < 0.02 ? 0 : storm * 0.9982 ** dt;
  }

  // one step -----------------------------------------------------------------------------------------
  function step(now) {
    running = false;
    const dt = min(50, now - last), before = angle;
    last = now;
    if (held === null && goal === null && speed) {
      angle += speed * dt;
      speed *= 0.996 ** dt;
      if (Math.abs(speed) < 0.03) rest();
    } else if (held === null && goal !== null) {
      const fast = 0.17 * dt;
      angle += max(-fast, min(fast, (goal - angle) * min(1, dt * 0.006)));
      if (Math.abs(goal - angle) < 0.15) { angle = goal; goal = null; }
    }
    if (angle !== before || stale) { stale = false; drawHouse(); drawPin(); }
    if (!calm.matches || storm) drawSnow(dt);
    if (!calm.matches || storm || goal !== null || held !== null || speed) wake();
  }
  function wake() {
    if (running || !seen) return;
    running = true;
    requestAnimationFrame((now) => { if (now - last > 200) last = now - 16; step(now); });
  }

  // it only ever rests on one of the pictures, never between two
  const whole = (a) => round(a / (360 / FRAMES)) * (360 / FRAMES);
  function rest() { goal = whole(angle + speed * 120); speed = 0; if (calm.matches) { angle = goal; goal = null; stale = true; } wake(); }

  // turning ------------------------------------------------------------------------------------------
  let at = 0;
  view.addEventListener('pointerdown', (e) => {
    if (e.button) return;
    held = e.clientX; at = e.timeStamp; goal = null; speed = 0;
    view.setPointerCapture(e.pointerId);
    wake();
  });
  view.addEventListener('pointermove', (e) => {
    if (held === null) return;
    const by = (e.clientX - held) * TURN, dt = max(1, e.timeStamp - at);
    held = e.clientX; at = e.timeStamp;
    angle += by;
    speed = max(-0.5, min(0.5, by / dt));
    if (!calm.matches && Math.abs(by) > 6) storm = min(2.5, storm + Math.abs(by) * 0.02); // a quick turn stirs up the snow
  });
  const drop = (e) => { if (held === null) return; held = null; if (calm.matches || e.timeStamp - at > 80) speed = 0; if (Math.abs(speed) < 0.03) rest(); else wake(); };
  view.addEventListener('pointerup', drop);
  view.addEventListener('pointercancel', drop);

  // shaking: the button, or (where the phone allows it without asking) the phone itself ----------------
  function shake() {
    storm = 5;
    if (!calm.matches) {
      view.classList.remove('is-shaken');
      void view.offsetWidth;
      view.classList.add('is-shaken');
    }
    wake();
  }
  button.hidden = false;
  button.addEventListener('click', shake);
  view.addEventListener('animationend', () => view.classList.remove('is-shaken'));
  if ('DeviceMotionEvent' in window && typeof DeviceMotionEvent.requestPermission !== 'function') {
    let quiet = 0;
    addEventListener('devicemotion', ({ acceleration: g, timeStamp }) => {
      if (!seen || calm.matches || !g || timeStamp < quiet || hypot(g.x || 0, g.y || 0, g.z || 0) < 16) return;
      quiet = timeStamp + 900;
      shake();
    });
  }

  // looking for a door ---------------------------------------------------------------------------------
  function find() {
    const door = input.value.trim() ? parseDoor(input.value) : { error: true };
    marked = door.error ? null : WINGS[door.wing];
    stale = true;
    if (marked) {
      const w = wings.find((o) => o.n === door.wing), has = (o) => (o.doors || []).some((d) => d.wing === door.wing && d.door === door.door);
      const entrance = entrances.find(has) || entrances.find((o) => o.wings.includes(door.wing));
      pin.textContent = `${say('wing')} ${door.wing}${entrance ? ` · ${entrance.label}` : ''}`;
      pin.style.setProperty('--dye', w.color);
      pin.style.setProperty('--dye-ink', w.ink);
      const towards = (atan2(CENTRE[1] - marked[1], marked[0] - CENTRE[0]) * 180) / PI, want = -90 - towards - (BASE * 180) / PI + (door.wing === 5 ? 40 : 0);
      goal = whole(angle + ((((want - angle) % 360) + 540) % 360) - 180);
      speed = 0;
      if (calm.matches) { angle = goal; goal = null; }
    }
    wake();
  }
  if (input) { input.addEventListener('input', find); if (input.value) find(); }

  // day and night, and resting while off the screen -----------------------------------------------------
  const relight = () => { if (!sheet(light()).every(ready)) house.classList.remove('is-live'); m.clearRect(0, 0, model.width, model.height); stale = true; wake(); };
  dusk.addEventListener('change', relight);
  new MutationObserver(relight).observe(page, { attributes: true, attributeFilter: ['data-theme'] });
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; wake(); }).observe(view);
  new ResizeObserver(size).observe(view);
  drawSnow(0);
}
