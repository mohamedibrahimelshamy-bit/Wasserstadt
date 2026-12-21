// Santa comes to life: the small Santa in the Christmas photo lifts out of it, flies round to whoever is
// looking, waves, and flies away over the roofs until he is the small Santa in the photo again.
// Loaded by site/santa.js, only on the home page and only while he is around.
import {
  BufferAttribute, BufferGeometry, CatmullRomCurve3, Color, DirectionalLight, DynamicDrawUsage, HemisphereLight, MathUtils, Matrix4,
  NeutralToneMapping, PCFShadowMap, PerspectiveCamera, PMREMGenerator, Points, Scene, ShaderMaterial, Vector3, WebGLRenderer,
} from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { load, createTeam, PLACES, FRONT, BACK } from './model.js';

const { clamp, lerp, smoothstep } = MathUtils;

// The painted Santa in the photo (hero-winter, 1536 × 1024): the middle of the team, and how long it is
export const PAINTED = { x: 1170, y: 232, length: 220, width: 1536, height: 1024 };

// Where the painted Santa is on the screen. The photo is cropped to its frame (object-fit: cover, 40% 50%).
export function painted(img) {
  const box = img.getBoundingClientRect(), k = Math.max(box.width / PAINTED.width, box.height / PAINTED.height);
  return {
    x: box.left + (box.width - PAINTED.width * k) * 0.4 + PAINTED.x * k,
    y: box.top + (box.height - PAINTED.height * k) * 0.5 + PAINTED.y * k,
    length: PAINTED.length * k,
  };
}

const FOV = 28;
const LONG = FRONT - BACK, MIDDLE = (FRONT + BACK) / 2;

// The way he flies. Each stop is a place on the screen and how large he is there (pixels per unit; the
// whole team is seven units long), which the camera turns into how far away he is.
function route(W, H, home) {
  const s0 = home.length / LONG, wide = smoothstep(W, 420, 1200);
  // as large as the screen allows: the wide screen fits the whole team, on a phone Santa counts
  const big = lerp(W / 4.3, Math.min(W / 11.5, H / 6.2), wide);
  const x = home.x - MIDDLE * s0, y = home.y + 0.45 * s0; // the sleigh, when the middle of the team is on the spot
  const px = (part) => part * W, py = (part) => part * H;
  return [
    [x - 9 * s0, y, s0],
    [x, y, s0],
    [x + lerp(5, 13, wide) * s0, y - 1.2 * s0, s0 * 1.12],
    [px(lerp(0.84, 0.9, wide)), Math.min(y, py(0.4)) + py(0.02), lerp(s0, big, 0.2)],
    [px(lerp(0.9, 0.88, wide)), py(lerp(0.5, 0.52, wide)), big * 0.62],
    [px(lerp(0.66, 0.6, wide)), py(lerp(0.6, 0.63, wide)), big],
    [px(lerp(0.3, 0.36, wide)), py(lerp(0.55, 0.56, wide)), big * 0.86],
    [px(lerp(0.12, 0.08, wide)), py(lerp(0.42, 0.36, wide)), big * lerp(0.42, 0.5, wide)],
    [px(lerp(0.16, 0.1, wide)), Math.min(y - 2 * s0, py(0.3)), lerp(s0, big, 0.13)],
    [x - 14 * s0, y - 2.4 * s0, s0 * 1.1],
    [x, y, s0],
    [x + 9 * s0, y, s0],
  ];
}
// [seconds, which stop]: he sets off, comes round, slows down to wave, and flies away
const CLOCK = [[0, 1], [0.7, 1.25], [3.9, 4.1], [5.2, 4.86], [8.8, 5.2], [10.6, 6.5], [12.6, 7.95], [16.2, 10]];
const END = CLOCK[CLOCK.length - 1][0];
const OFF = 0.3; // he is already moving when he appears

// a smooth curve through the clock that never runs backwards
function clock(t) {
  const n = CLOCK.length, slope = (i) => (CLOCK[i + 1][1] - CLOCK[i][1]) / (CLOCK[i + 1][0] - CLOCK[i][0]);
  const m = (i) => { if (i === 0 || i === n - 1) return 0.05; const a = slope(i - 1), b = slope(i); return (2 * a * b) / (a + b); };
  if (t <= 0) return CLOCK[0][1];
  for (let i = 0; i < n - 1; i++) {
    const [t0, y0] = CLOCK[i], [t1, y1] = CLOCK[i + 1];
    if (t > t1) continue;
    const h = t1 - t0, k = (t - t0) / h, k2 = k * k, k3 = k2 * k;
    return (2 * k3 - 3 * k2 + 1) * y0 + (k3 - 2 * k2 + k) * h * m(i) + (3 * k2 - 2 * k3) * y1 + (k3 - k2) * h * m(i + 1);
  }
  return CLOCK[n - 1][1];
}
const between = (t, a, b, c, d) => smoothstep(t, a, b) * (1 - smoothstep(t, c, d));

const N = 420;
// snow off the runners and the hooves
function powder(dark) {
  const geo = new BufferGeometry();
  const pos = new BufferAttribute(new Float32Array(N * 3), 3).setUsage(DynamicDrawUsage);
  const look = new BufferAttribute(new Float32Array(N * 2), 2).setUsage(DynamicDrawUsage); // size, how solid
  geo.setAttribute('position', pos); geo.setAttribute('look', look);
  const mat = new ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { focal: { value: 1 }, tint: { value: new Color(dark ? 0xffffff : 0xdbe7f3) }, edge: { value: new Color(dark ? 0xcfe0f5 : 0xa9bfd8) } },
    vertexShader: 'uniform float focal; attribute vec2 look; varying float a; void main() { vec4 p = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * p; gl_PointSize = max(look.x * focal / -p.z, 1.5); a = look.y; }',
    fragmentShader: 'uniform vec3 tint, edge; varying float a; void main() { float r = length(gl_PointCoord - .5) * 2.; float s = a * smoothstep(1., .25, r); if (s < .01) discard; gl_FragColor = vec4(mix(tint, edge, r), s); \n#include <colorspace_fragment>\n }',
  });
  const points = new Points(geo, mat);
  points.frustumCulled = false;
  const flakes = Array.from({ length: N }, () => ({ life: 0, span: 1, size: 0, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0 }));
  let next = 0;
  return {
    points, mat,
    add(p, v, spread) {
      const f = flakes[next = (next + 1) % N], j = () => (Math.random() - 0.5) * spread;
      Object.assign(f, { life: 0, span: 0.9 + Math.random() * 1.3, size: 0.05 + Math.random() ** 3 * 0.16, x: p.x + j() * 0.3, y: p.y + j() * 0.12, z: p.z + j() * 0.3, vx: v.x + j(), vy: v.y + j() * 0.7, vz: v.z + j() });
    },
    step(dt) {
      flakes.forEach((f, i) => {
        f.life += dt;
        const k = f.life / f.span, drag = Math.exp(-2.4 * dt);
        f.vx *= drag; f.vz *= drag; f.vy = f.vy * drag - 0.75 * dt;
        f.x += f.vx * dt; f.y += f.vy * dt; f.z += f.vz * dt;
        pos.setXYZ(i, f.x, f.y, f.z);
        look.setXY(i, f.size * (1 + k * 0.6), k < 1 ? 0.95 * Math.min(1, k * 8) * (1 - k) : 0);
      });
      pos.needsUpdate = look.needsUpdate = true;
    },
  };
}

/** One flight. img is the photo, gone the picture that hides the painted Santa. He gets ready, and sets off after `when`. */
export async function fly({ img, gone, model, dark = false, when, onend }) {
  const data = await load(model);
  const canvas = document.createElement('canvas');
  canvas.className = 'santa-flight';
  canvas.setAttribute('aria-hidden', 'true');
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
  renderer.toneMapping = NeutralToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  let sharp = Math.min(devicePixelRatio || 1, 2);

  const scene = new Scene(), camera = new PerspectiveCamera(FOV, 1, 1, 400);
  const env = new PMREMGenerator(renderer), room = new RoomEnvironment();
  scene.environment = env.fromScene(room, 0.04).texture;
  scene.environmentIntensity = 0.5;
  room.dispose(); env.dispose();
  scene.add(new HemisphereLight(0xffffff, 0xe0bfa4, 1.25));
  const sun = new DirectionalLight(0xfff0dc, 2.5), from = new Vector3(3.5, 8, 7);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  sun.shadow.normalBias = 0.025;
  Object.assign(sun.shadow.camera, { left: -5.5, right: 5.5, top: 5.5, bottom: -5.5, near: 1, far: 24 });
  scene.add(sun, sun.target);

  const T = createTeam(data), snow = powder(dark);
  scene.add(T.team, snow.points);

  let W, H, focal, start, curve, lengths;
  const SAMPLES = 900;
  function lay() {
    W = innerWidth; H = innerHeight;
    renderer.setPixelRatio(sharp);
    renderer.setSize(W, H, false);
    camera.aspect = W / H;
    focal = H / 2 / Math.tan(MathUtils.degToRad(FOV / 2));
    snow.mat.uniforms.focal.value = focal * sharp;
    start = painted(img);
    curve = new CatmullRomCurve3(route(W, H, start).map(([sx, sy, s]) => new Vector3((sx - W / 2) / s, (H / 2 - sy) / s, -focal / s)), false, 'centripetal');
    lengths = curve.getLengths(SAMPLES);
  }
  lay();
  const stops = curve.points.length - 1;
  const lengthAt = (stop) => { const k = clamp(stop / stops, 0, 1) * SAMPLES, i = Math.min(Math.floor(k), SAMPLES - 1); return lerp(lengths[i], lengths[i + 1], k - i); };
  function placeAt(len, p, ahead) {
    len = clamp(len, 0, lengths[SAMPLES]);
    let lo = 0, hi = SAMPLES;
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (lengths[mid] <= len) lo = mid; else hi = mid; }
    const u = (lo + (len - lengths[lo]) / Math.max(lengths[hi] - lengths[lo], 1e-6)) / SAMPLES;
    curve.getPoint(u, p);
    if (ahead) curve.getTangent(clamp(u, 0.001, 0.999), ahead);
  }

  // puts one thing on the way, facing along it and leaning into the turns
  const p = new Vector3(), f = new Vector3(), f1 = new Vector3(), f2 = new Vector3(), up = new Vector3(), side = new Vector3(), q = new Vector3(), m = new Matrix4();
  function put(thing, len, lift, aside) {
    placeAt(len - 1.6, q, f1); placeAt(len + 1.6, q, f2); placeAt(len, p, f);
    f.add(f1).add(f2).normalize();
    f.y *= 0.75; f.normalize();
    const lean = clamp((f1.z * f2.x - f1.x * f2.z) * 1.5, -0.5, 0.5);
    side.set(-f.z, 0, f.x).normalize();
    up.crossVectors(side, f).normalize().addScaledVector(side, -lean).normalize();
    side.crossVectors(f, up).normalize();
    m.makeBasis(f, up, side);
    thing.quaternion.setFromRotationMatrix(m);
    thing.position.copy(p).addScaledVector(up, lift).addScaledVector(side, aside);
  }

  let stride = 0, last = 0, speed = 0, look = 0, view = 0;
  const here = new Vector3(), was = new Vector3(), move = new Vector3(), eye = new Vector3(), tail = new Vector3();
  function frame(t, dt, draw = true) {
    const at = lengthAt(clock(t));
    speed = dt ? lerp(speed, (at - last) / dt, 1 - Math.exp(-6 * dt)) : speed;
    last = at;
    const run = smoothstep(speed, 0.8, 7), hover = 1 - run;
    stride += dt * lerp(0.62, 1.75, run);
    put(T.sleigh, at, 0.1 * Math.sin(t * 1.9) * hover + 0.03 * Math.sin(t * 5.1), 0);
    T.deer.forEach((d, i) => put(d, at + PLACES[i][0], 0.28 + 0.08 * Math.sin(t * 2.1 - i * 0.8) * hover, PLACES[i][1]));
    T.sleigh.rotateZ(0.05 * run + 0.03 * Math.sin(t * 2.3));

    // he turns to look at you
    T.team.updateMatrixWorld(true);
    eye.set(0, 0, 0);
    T.sleigh.worldToLocal(eye);
    const want = clamp(Math.atan2(-eye.z, eye.x), -1.95, 1.95) * Math.max(between(t, 3.6, 4.8, 8.6, 9.6), between(t, 9.6, 10.6, 13.4, 14.4));
    look = dt ? lerp(look, want, 1 - Math.exp(-5 * dt)) : want;
    T.pose({
      t, stride, run, look,
      wave: Math.max(between(t, 4.6, 5.4, 8.5, 9.1), between(t, 10.3, 11, 13.2, 13.9)),
      greet: between(t, 4.9, 5.9, 8.4, 9.2),
      laugh: Math.max(between(t, 5.7, 5.95, 7, 7.4), 0.8 * between(t, 7.8, 8, 8.5, 8.8)),
      wind: 0.25 + 0.75 * run,
      blink: between(t % 2.9, 0, 0.06, 0.1, 0.18),
    });
    T.tie();

    // snow
    here.copy(T.sleigh.position);
    if (dt) move.copy(here).sub(was).divideScalar(dt).multiplyScalar(0.25);
    was.copy(here);
    if (dt && t < END - 0.6) for (let i = Math.random() < dt * lerp(20, 130, run) % 1 ? 1 : 0, c = i + Math.floor(dt * lerp(20, 130, run)); i <= c; i++) {
      if (Math.random() < 0.7) T.sleigh.localToWorld(tail.set(-1.2 + Math.random() * 1.6, -0.47, Math.random() < 0.5 ? 0.4 : -0.4));
      else T.deer[i % 3].localToWorld(tail.set(Math.random() - 0.5, -0.8, 0.12));
      snow.add(tail, move, 0.9);
    }
    snow.step(dt);

    sun.target.position.copy(T.deer[1].position).add(T.sleigh.position).multiplyScalar(0.5);
    sun.position.copy(sun.target.position).add(from);

    // Far away he belongs to the photo and moves with it when the page is scrolled; close by he stays with you
    if (!draw) return;
    const now = painted(img), s = focal / -here.z, s0 = start.length / LONG;
    view = 1 - smoothstep(s, s0 * 1.15, s0 * 3);
    camera.setViewOffset(W, H, (start.x - now.x) * view, (start.y - now.y) * view, W, H);
    renderer.render(scene, camera);
  }

  // get everything ready before he sets off, but do not wait for ever
  await Promise.race([renderer.compileAsync(scene, camera).catch(() => {}), new Promise((ok) => setTimeout(ok, 4000))]);
  await when;
  lay(); // the photo has found its place by now
  document.body.append(canvas);

  let done = false, request = 0, before = 0, t = OFF, slow = 0, count = 0, hurry = 0;
  function end() {
    if (done) return;
    done = true;
    cancelAnimationFrame(request);
    removeEventListener('resize', lay);
    canvas.remove();
    T.dispose(); snow.points.geometry.dispose(); snow.mat.dispose(); scene.environment.dispose();
    renderer.dispose();
    onend?.();
  }
  function tick(ms) {
    const dt = before ? Math.min((ms - before) / 1000, 0.05) : 0;
    before = ms; t += dt;
    // a slow phone gets a coarser picture rather than a stuttering one
    if (dt && ++count <= 40) {
      slow += dt;
      if (count === 40 && slow / 40 > 0.03 && sharp > 1) { sharp = 1; renderer.shadowMap.enabled = false; sun.castShadow = false; lay(); }
    }
    if (hurry) hurry -= dt;
    canvas.style.opacity = Math.min(smoothstep(t, OFF, OFF + 0.2), 1 - smoothstep(t, END - 0.35, END + 0.25), hurry ? Math.max(hurry / 0.4, 0) : 1);
    if (gone) gone.style.opacity = hurry ? Math.max(hurry / 0.4, 0) : Math.min(smoothstep(t, OFF + 0.05, OFF + 0.25), 1 - smoothstep(t, END - 0.4, END));
    frame(Math.min(t, END), dt);
    if (t > END + 0.3 || hurry < 0) end();
    else request = requestAnimationFrame(tick);
  }
  canvas.addEventListener('webglcontextlost', end);
  addEventListener('resize', lay);
  request = requestAnimationFrame(tick);
  // for a still picture of a moment (used for testing): runs the flight up to it without waiting
  const still = (to) => { cancelAnimationFrame(request); for (; t < to; t += 1 / 30) frame(t, 1 / 30, t + 1 / 30 >= to); canvas.style.opacity = 1; if (gone) gone.style.opacity = 1; };
  return { end, still, hurry: () => { if (!hurry && !done) hurry = 0.4; } };
}
