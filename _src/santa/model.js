// Santa, his sleigh and three reindeer. The shapes come from santa.bin (sculpt.py); this file reads
// them, gives them their bones and makes them move: the gallop, the wave, the hat in the wind.
// Everything faces +x, y is up, z is to the right of whoever is driving.
import {
  Bone, BoxGeometry, BufferAttribute, BufferGeometry, Color, CylinderGeometry, DynamicDrawUsage, Group, MathUtils, Mesh,
  MeshBasicMaterial, MeshStandardMaterial, PointLight, Skeleton, SkinnedMesh, SphereGeometry, Sprite, SpriteMaterial,
  CanvasTexture, PlaneGeometry, SRGBColorSpace, TorusGeometry, Vector3, Matrix4,
} from 'three';

const { lerp, smoothstep } = MathUtils;

// --- reading santa.bin (written, and explained, by write() in sculpt.py) --------------------------------
export async function load(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url}: ${res.status}`);
  return new Uint8Array(await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
}
function read(bytes) {
  const size = new DataView(bytes.buffer).getUint32(0, true), parts = {}, c = new Color();
  for (const m of JSON.parse(new TextDecoder().decode(bytes.subarray(4, 4 + size)))) {
    const n = m.points, geo = new BufferGeometry();
    let at = 4 + size + m.at;
    const take = (len) => bytes.subarray(at, at += len);
    const wide = (len) => { const lo = take(len), hi = take(len); return (i) => lo[i] | (hi[i] << 8); };
    const steps = (width) => { // numbers written as the difference from the one before
      const a = take(n * width), out = new Uint8Array(n * width);
      for (let k = 0; k < width; k++) for (let i = 0, v = 0; i < n; i++) out[i * width + k] = v = (v + a[k * n + i]) & 255;
      return out;
    };
    const move = wide(n * 3), folded = steps(2), rgb = steps(3);
    const bone = m.skin && take(n * 3), weight = m.skin && take(n * 3), back = wide(m.corners);

    const q = new Int32Array(n * 3), index = new Uint16Array(m.corners), across = new Map();
    const key = (a, b) => a * 65536 + b;
    for (let i = 0, top = 0; i < m.corners; i += 3) {
      const tri = [0, 1, 2].map((k) => { const v = top - back(i + k); if (v === top) top++; return v; });
      const start = top - tri.filter((v, k) => back(i + k) === 0).length;
      let known = start;
      tri.forEach((v, k) => {
        index[i + k] = v;
        if (v !== known) return;
        const x = tri[(k + 1) % 3], y = tri[(k + 2) % 3], z = x < known && y < known ? across.get(key(y, x)) : undefined;
        for (let e = 0; e < 3; e++) {
          const guess = z !== undefined ? q[x * 3 + e] + q[y * 3 + e] - q[z * 3 + e] : known ? q[(known - 1) * 3 + e] : 0;
          const d = move(e * n + v);
          q[v * 3 + e] = guess + ((d >> 1) ^ -(d & 1));
        }
        known++;
      });
      const [a, b, d] = tri;
      across.set(key(a, b), d); across.set(key(b, d), a); across.set(key(d, a), b);
    }
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      for (let e = 0; e < 3; e++) pos[i * 3 + e] = m.lo[e] + (q[i * 3 + e] / 4095) * m.span;
      let x = folded[i * 2] / 31.5 - 1, y = folded[i * 2 + 1] / 31.5 - 1;
      const z = 1 - Math.abs(x) - Math.abs(y);
      if (z < 0) [x, y] = [(1 - Math.abs(y)) * Math.sign(x || 1), (1 - Math.abs(x)) * Math.sign(y || 1)];
      const len = Math.hypot(x, y, z);
      nor.set([x / len, y / len, z / len], i * 3);
      c.setRGB(rgb[i * 3] / 63, rgb[i * 3 + 1] / 63, rgb[i * 3 + 2] / 63, SRGBColorSpace).toArray(col, i * 3);
    }
    geo.setAttribute('position', new BufferAttribute(pos, 3));
    geo.setAttribute('normal', new BufferAttribute(nor, 3));
    geo.setAttribute('color', new BufferAttribute(col, 3));
    if (m.skin) {
      const bones = new Uint8Array(n * 4), weights = new Float32Array(n * 4);
      for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { bones[i * 4 + k] = bone[k * n + i]; weights[i * 4 + k] = weight[k * n + i] / 15; }
      geo.setAttribute('skinIndex', new BufferAttribute(bones, 4));
      geo.setAttribute('skinWeight', new BufferAttribute(weights, 4));
    }
    geo.setIndex(new BufferAttribute(index, 1));
    parts[m.name] = geo;
  }
  return parts;
}

// --- bones: [parent, where it turns]. The numbers are those of sculpt.py --------------------------------
const DEER = [
  [-1, [0, 0, 0]], [0, [0.44, 0.16, 0]], [1, [0.72, 0.6, 0]],
  [0, [0.33, -0.04, 0.115]], [3, [0.345, -0.4, 0.12]], [0, [0.33, -0.04, -0.115]], [5, [0.345, -0.4, -0.12]],
  [0, [-0.42, 0, 0.12]], [7, [-0.47, -0.4, 0.125]], [0, [-0.42, 0, -0.12]], [9, [-0.47, -0.4, -0.125]],
];
const SANTA = [
  [-1, [0, 0, 0]], [0, [0, 0.9, 0]],
  [0, [0, 0.8, -0.27]], [2, [0.05, 0.7, -0.56]], [0, [0.02, 0.78, 0.27]], [4, [0.17, 0.5, 0.45]],
  [1, [-0.02, 1.46, 0]], [6, [-0.15, 1.63, 0.02]], [7, [-0.33, 1.66, 0.05]],
];

function rig(geo, plan, material) {
  const bones = plan.map(([, at]) => { const b = new Bone(); b.userData.at = new Vector3(...at); return b; });
  plan.forEach(([parent], i) => {
    const b = bones[i];
    b.position.copy(b.userData.at);
    if (parent >= 0) { b.position.sub(bones[parent].userData.at); bones[parent].add(b); }
  });
  const mesh = new SkinnedMesh(geo, material);
  mesh.add(bones[0]);
  mesh.updateMatrixWorld(true);
  mesh.bind(new Skeleton(bones), new Matrix4());
  mesh.frustumCulled = false;
  mesh.castShadow = mesh.receiveShadow = true;
  return { mesh, bones };
}
// puts something at a place on the figure, so that it follows a bone
function attach(r, bone, thing, x, y, z) {
  thing.position.set(x, y, z).sub(r.bones[bone].userData.at);
  r.bones[bone].add(thing);
  return thing;
}

// --- a rope between two points that hangs a little (the reins and the traces) ---------------------------
const SIDES = 5, STEPS = 14;
class Rope {
  constructor(material, radius) {
    this.radius = radius;
    const geo = new BufferGeometry(), n = (STEPS + 1) * SIDES;
    this.pos = new BufferAttribute(new Float32Array(n * 3), 3).setUsage(DynamicDrawUsage);
    this.nor = new BufferAttribute(new Float32Array(n * 3), 3).setUsage(DynamicDrawUsage);
    const index = [];
    for (let i = 0; i < STEPS; i++) for (let j = 0; j < SIDES; j++) {
      const a = i * SIDES + j, b = i * SIDES + ((j + 1) % SIDES);
      index.push(a, b, a + SIDES, b, b + SIDES, a + SIDES);
    }
    geo.setAttribute('position', this.pos);
    geo.setAttribute('normal', this.nor);
    geo.setIndex(index);
    this.mesh = new Mesh(geo, material);
    this.mesh.frustumCulled = false;
    this.mesh.castShadow = true;
  }
  set(a, b, sag) {
    const d = Rope.d.copy(b).sub(a).normalize(), side = Rope.s.set(-d.z, 0, d.x).normalize(), up = Rope.u.crossVectors(side, d);
    let k = 0;
    for (let i = 0; i <= STEPS; i++) {
      const t = i / STEPS, y = -sag * 4 * t * (1 - t);
      for (let j = 0; j < SIDES; j++, k++) {
        const g = (j / SIDES) * 2 * Math.PI, c = Math.cos(g), s = Math.sin(g);
        const nx = side.x * c + up.x * s, ny = side.y * c + up.y * s, nz = side.z * c + up.z * s;
        this.pos.setXYZ(k, lerp(a.x, b.x, t) + nx * this.radius, lerp(a.y, b.y, t) + y + ny * this.radius, lerp(a.z, b.z, t) + nz * this.radius);
        this.nor.setXYZ(k, nx, ny, nz);
      }
    }
    this.pos.needsUpdate = this.nor.needsUpdate = true;
  }
}
Rope.d = new Vector3(); Rope.s = new Vector3(); Rope.u = new Vector3();

function glow(inner, outer) {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, inner); r.addColorStop(0.35, outer.replace('A', '0.28')); r.addColorStop(1, outer.replace('A', '0'));
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  return new SpriteMaterial({ map: t, transparent: true, depthWrite: false });
}

function enamel(words) {
  const c = document.createElement('canvas');
  c.width = 352; c.height = 160;
  const g = c.getContext('2d');
  g.fillStyle = '#fdfdfb'; g.fillRect(0, 0, 352, 160);
  g.strokeStyle = '#141414'; g.lineWidth = 8; g.beginPath(); g.roundRect?.(12, 12, 328, 136, 14); g.stroke();
  g.fillStyle = '#141414'; g.font = '800 104px "D-DIN PRO", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(words, 176, 86);
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace; t.anisotropy = 4;
  return t;
}

export const SEAT = [-0.36, 0.3, 0];
// how far ahead of the sleigh each reindeer runs, and how far to the side
export const PLACES = [[4.62, 0], [2.62, 0.4], [2.62, -0.4]];
export const FRONT = 5.8, BACK = -1.35; // how far the whole team reaches

export function createTeam(data) {
  const geo = read(data);
  const soft = new MeshStandardMaterial({ vertexColors: true, roughness: 0.82, metalness: 0 });
  const paint = new MeshStandardMaterial({ vertexColors: true, roughness: 0.32, metalness: 0.05 });
  const metal = new MeshStandardMaterial({ vertexColors: true, roughness: 0.32, metalness: 0.7 });
  const brass = new MeshStandardMaterial({ color: 0xe8b04c, roughness: 0.3, metalness: 0.7 });
  const eye = new MeshStandardMaterial({ color: 0x1a0f0a, roughness: 0.12 });
  const spark = new MeshBasicMaterial({ color: 0xffffff });
  const leather = new MeshStandardMaterial({ color: 0x5b2a1a, roughness: 0.7 });
  const dot = new SphereGeometry(1, 14, 10);
  const ball = (material, r, sx = 1, sy = 1, sz = 1) => { const m = new Mesh(dot, material); m.scale.set(r * sx, r * sy, r * sz); return m; };
  const solid = (g, m) => { const x = new Mesh(g, m); x.castShadow = x.receiveShadow = true; return x; };

  const team = new Group();

  // the sleigh, with its lantern, and a string of lights like the one along the site's footer
  const sleigh = new Group();
  sleigh.add(solid(geo.sleigh, paint), solid(geo.gold, metal), solid(geo.load, soft));
  const lantern = new Group();
  lantern.position.set(1.4, 0.72, 0);
  const cap = new Mesh(new CylinderGeometry(0.03, 0.085, 0.07, 10), brass), base = new Mesh(new CylinderGeometry(0.08, 0.08, 0.03, 10), brass);
  const flame = new Mesh(new CylinderGeometry(0.058, 0.058, 0.13, 10), new MeshBasicMaterial({ color: 0xffd98a }));
  const hoop = new Mesh(new TorusGeometry(0.04, 0.009, 6, 14), brass);
  hoop.position.y = -0.02; cap.position.y = -0.085; flame.position.y = -0.18; base.position.y = -0.26;
  const shine = new Sprite(glow('rgba(255,226,150,0.9)', 'rgba(255,170,70,A)'));
  shine.position.y = -0.18; shine.scale.setScalar(0.85);
  const light = new PointLight(0xffb060, 2.2, 4.5, 1.8);
  light.position.set(-0.1, -0.05, 0);
  lantern.add(hoop, cap, flame, base, shine, light);
  sleigh.add(lantern);
  const bulbs = [];
  const bulb = new SphereGeometry(0.026, 8, 6), tints = [0xffd27a, 0xff8f6b, 0xffd27a, 0x9fe0b0].map((c) => new MeshBasicMaterial({ color: c }));
  const string = [[-0.88, 0.62], [-0.72, 0.43], [-0.5, 0.33], [-0.26, 0.27], [0, 0.25], [0.26, 0.27], [0.5, 0.34], [0.7, 0.46], [0.84, 0.64]];
  for (const s of [1, -1]) string.forEach(([x, y], i) => {
    const m = new Mesh(bulb, tints[i % 4]);
    m.position.set(x, y - (i % 2) * 0.03, s * (0.562 - 0.02 * Math.abs(x)));
    sleigh.add(m); bulbs.push(m);
  });
  // the sign on the back, like the ones on the building: his door is 24.12
  const plate = new Group(), sign = new Mesh(new BoxGeometry(0.025, 0.2, 0.44), new MeshStandardMaterial({ color: 0xfdfdfb, roughness: 0.25 }));
  const face = new Mesh(new PlaneGeometry(0.44, 0.2), new MeshStandardMaterial({ map: enamel('24.12'), roughness: 0.25 }));
  face.rotation.y = -Math.PI / 2; face.position.x = -0.0135;
  sign.castShadow = true;
  sign.add(face); sign.position.y = -0.16; plate.add(sign);
  for (const s of [1, -1]) { const hang = new Mesh(new CylinderGeometry(0.008, 0.008, 0.1, 5), brass); hang.position.set(0, -0.04, 0.15 * s); plate.add(hang); }
  plate.position.set(-1.13, 0.98, 0);
  sleigh.add(plate);
  team.add(sleigh);

  // Santa
  const santa = rig(geo.santa, SANTA, soft);
  santa.mesh.position.set(...SEAT);
  sleigh.add(santa.mesh);
  const eyes = [1, -1].map((s) => {
    const e = attach(santa, 1, new Group(), 0.268, 1.118, 0.095 * s);
    const white = ball(spark, 0.0105); white.position.set(0.026, 0.014, 0.01);
    e.add(ball(eye, 0.036, 0.75, 1.1), white);
    return e;
  });
  const buckle = attach(santa, 0, solid(new TorusGeometry(0.078, 0.017, 8, 4, 2 * Math.PI), brass), 0.507, 0.35, 0);
  buckle.rotation.set(Math.PI / 4, Math.PI / 2, 0, 'YXZ');
  const hand = attach(santa, 5, new Group(), 0.6, 0.6, 0.28);

  // the reindeer; Rudolph runs in front
  const deer = PLACES.map(([, side], i) => {
    const d = rig(geo.reindeer, DEER, soft);
    for (const s of [1, -1]) {
      const e = attach(d, 2, new Group(), 0.888, 0.735, 0.118 * s);
      const white = ball(spark, 0.0105); white.position.set(0.016, 0.018, 0.022 * s);
      e.add(ball(eye, 0.039, 0.8, 1.12, 0.75), white);
      (d.eyes ||= []).push(e);
    }
    const nose = attach(d, 2, ball(i ? eye : new MeshStandardMaterial({ color: 0xd8120c, emissive: 0xe01008, emissiveIntensity: 0.85, roughness: 0.25 }), i ? 0.05 : 0.068), 1.128, 0.605, 0);
    if (!i) {
      const halo = new Sprite(glow('rgba(255,80,50,0.55)', 'rgba(255,50,30,A)'));
      halo.scale.setScalar(7); nose.add(halo); d.halo = halo;
    }
    d.bells = [0.7, 0, -0.7].map((a) => attach(d, 1, solid(new SphereGeometry(0.036, 12, 8), brass), 0.585 + 0.075 * Math.cos(a) - 0.055, 0.09 + 0.09 * (1 - Math.cos(a)), 0.2 * Math.sin(a)));
    d.bit = attach(d, 2, new Group(), 0.93, 0.56, 0);
    d.left = attach(d, 0, new Group(), 0.1, 0.02, -0.235);
    d.right = attach(d, 0, new Group(), 0.1, 0.02, 0.235);
    d.phase = [0, 0.31, 0.62][i];
    team.add(d.mesh);
    return d;
  });

  const ropes = [];
  const rope = (r) => { const x = new Rope(leather, r); team.add(x.mesh); ropes.push(x); return x; };
  const reins = deer.map(() => rope(0.011));
  const traces = deer.map(() => [rope(0.015), rope(0.015)]);
  const a = new Vector3(), b = new Vector3();
  const at = (o, out) => team.worldToLocal(o.getWorldPosition(out));
  const hooks = [1, -1].map((s) => { const g = new Group(); g.position.set(1.3, 0.1, 0.36 * s); sleigh.add(g); return g; });

  // One leg through one stride: it reaches forward, sweeps back under the body and folds up on its way
  // forward again. swing is the upper leg, fold the lower one.
  function leg(upper, lower, p, hind, amount) {
    const g = p * 2 * Math.PI;
    upper.rotation.z = (Math.cos(g) * (hind ? 0.62 : 0.72) + (hind ? -0.1 : 0.22)) * amount;
    const lift = Math.max(0, Math.sin(-g + 0.5));
    lower.rotation.z = ((hind ? 1 : -1.5) * lift * (hind ? 0.75 : 1) + (hind ? 0.12 : -0.18)) * amount;
  }

  /**
   * Moves everything to a moment.
   * t seconds; stride strides per second so far; run 0 (standing in the air) to 1 (full gallop);
   * wave 0 to 1; look how far Santa turns his head and his body to look at you (radians); greet 0 to 1: the
   * reindeer look over too; laugh 0 to 1; wind how hard it blows at the hat
   */
  function pose({ t, stride, run = 1, wave = 0, look = 0, tip = 0, greet = 0, laugh = 0, wind = 1, blink = 0 }) {
    deer.forEach((d, i) => {
      const p = stride + d.phase, bs = d.bones, amount = 0.32 + 0.68 * run;
      leg(bs[3], bs[4], p, false, amount); leg(bs[5], bs[6], p + 0.1, false, amount);
      leg(bs[7], bs[8], p + 0.48, true, amount); leg(bs[9], bs[10], p + 0.58, true, amount);
      const g = p * 2 * Math.PI;
      bs[0].rotation.z = Math.sin(g + 0.6) * 0.075 * amount;
      bs[0].position.y = Math.sin(g * 1 + 2.2) * 0.05 * amount;
      bs[1].rotation.z = -Math.sin(g + 0.2) * 0.1 * amount - 0.1 * run;
      const over = greet * (i ? (i === 2 ? 0.55 : 0.42) : 0.8);
      bs[1].rotation.y = over * 0.45; bs[2].rotation.y = over * 0.75;
      bs[2].rotation.z = -Math.sin(g - 0.4) * 0.05 * amount + 0.08 * run;
      bs[2].rotation.x = greet * (i ? 0 : 0.14) * Math.sin(t * 1.7);
      const shut = Math.sin(t * 0.9 + i * 2.1) > 0.985 ? 0.12 : 1;
      d.eyes.forEach((e) => { e.scale.y = shut; });
      if (d.halo) d.halo.material.opacity = 0.75 + 0.25 * Math.sin(t * 2.2);
    });

    const s = santa.bones, ho = laugh * Math.sin(t * 15) * 0.5;
    s[0].rotation.set(look * 0.1, look * 0.32, -0.05 * run + 0.02 * Math.sin(t * 2.1));
    s[0].scale.set(1 + 0.012 * ho, 1 + 0.02 * ho, 1 + 0.012 * ho);
    s[1].rotation.set(0.1 * wave * Math.sin(t * 3.2) - 0.12 * look * 0.3, look * 0.72, 0.03 * ho + tip);
    // the arm goes up beside his hat and the hand swings from the elbow
    const up = smoothstep(wave, 0, 1), swing = Math.sin(t * 7.4) * up;
    s[2].rotation.set(lerp(-0.55, 0.3, up), lerp(0.55, 0, up), lerp(-0.25, 0, up));
    s[3].rotation.set(lerp(-0.75, -0.1, up) + swing * 0.34, 0, lerp(-0.35, 0, up));
    s[4].rotation.set(0, 0, 0.05 * Math.sin(stride * 2 * Math.PI));
    s[5].rotation.set(0, 0, 0.07 * Math.sin(stride * 2 * Math.PI + 0.5));
    // the hat streams back when they fly fast and flops when they stop
    const flap = Math.sin(t * 6.5) * 0.09 * wind, droop = (1 - wind) * 0.55;
    s[6].rotation.set(flap * 0.6, 0, droop * 0.35 + 0.04 * Math.sin(t * 5));
    s[7].rotation.set(flap, 0, droop * 0.8 + 0.1 * Math.sin(t * 6.5 - 0.7) * (0.4 + wind));
    s[8].rotation.set(flap * 1.4, 0, droop + 0.16 * Math.sin(t * 6.5 - 1.4) * (0.4 + wind));
    const shut = Math.max(blink, laugh * 0.72);
    eyes.forEach((e) => { e.scale.y = lerp(1, 0.16, shut); });
    plate.rotation.z = -0.1 * run + 0.06 * Math.sin(t * 2.7);
    lantern.rotation.z = 0.22 * Math.sin(t * 3.1) + 0.25 * run;
    light.intensity = 2.2 + 0.25 * Math.sin(t * 13) * Math.sin(t * 7.3);
    bulbs.forEach((m, i) => { m.scale.setScalar(0.85 + 0.35 * Math.max(0, Math.sin(t * 2.4 + i * 1.7))); });
  }

  // the ropes, once everything is where it belongs
  function tie() {
    team.updateMatrixWorld(true);
    at(hand, a);
    const from = a.clone();
    deer.forEach((d, i) => reins[i].set(from, at(d.bit, b), i ? 0.12 : 0.22));
    deer.forEach((d, i) => ['left', 'right'].forEach((side, k) => {
      const hook = i ? hooks[d === deer[1] ? 0 : 1] : null;
      if (hook) at(hook, a); else at(deer[k ? 1 : 2][k ? 'left' : 'right'], a);
      traces[i][k].set(a.clone(), at(d[side], b), 0.06);
    }));
  }

  function dispose() {
    team.traverse((o) => { o.geometry?.dispose(); for (const m of [o.material].flat()) { m?.map?.dispose(); m?.dispose(); } o.skeleton?.dispose(); });
  }
  return { team, sleigh, deer: deer.map((d) => d.mesh), pose, tie, dispose };
}
