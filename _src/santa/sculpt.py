"""Sculpts Santa, his sleigh, the sack and a reindeer, and writes them to one file.

Every piece is a distance field: round shapes that melt into each other, like modelling clay. The
surface is traced from the field, thinned out, and each point gets its colour, the shade it lies in
(how much of the sky the shapes around it hide) and the bones that move it.

    pip install numpy scipy scikit-image pyfqmr
    python3 _src/santa/sculpt.py assets/js/santa.bin

Santa and the reindeer face +x, y is up. The bones are named again in model.js.
"""
import gzip
import json
import multiprocessing
import struct
import sys

import numpy as np
import pyfqmr
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

# --- shapes -------------------------------------------------------------------------------------------

def v(*a):
    return np.array(a, np.float32)


def ball(c, r):
    c = v(*c)
    return lambda p: np.linalg.norm(p - c, axis=-1) - r


def egg(c, r, turn=None):
    """An ellipsoid; turn = (axis, degrees)."""
    c, r = v(*c), v(*r)
    R = rot(*turn) if turn else np.eye(3, dtype=np.float32)

    def f(p):
        q = (p - c) @ R
        k0 = np.linalg.norm(q / r, axis=-1)
        k1 = np.linalg.norm(q / (r * r), axis=-1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
    return f


def limb(a, b, ra, rb):
    """A cone with round ends."""
    a, b = v(*a), v(*b)
    ab = b - a
    n = float(ab @ ab)

    def f(p):
        t = np.clip((p - a) @ ab / n, 0, 1)
        return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
    return f


def path(points, radii, k=0.0):
    segs = [limb(points[i], points[i + 1], radii[i], radii[i + 1]) for i in range(len(points) - 1)]
    return blend(segs, k) if k else lambda p: np.min([s(p) for s in segs], 0)


def ring(c, r, t, turn=None, squash=1.0):
    c = v(*c)
    R = rot(*turn) if turn else np.eye(3, dtype=np.float32)

    def f(p):
        q = (p - c) @ R
        return np.hypot(np.hypot(q[..., 0], q[..., 2] / squash) - r, q[..., 1]) - t
    return f


def box(c, h, r, turn=None):
    c, h = v(*c), v(*h)
    R = rot(*turn) if turn else np.eye(3, dtype=np.float32)

    def f(p):
        q = np.abs((p - c) @ R) - h + r
        return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    return f


def rot(axis, deg):
    a = v(*axis)
    a = a / np.linalg.norm(a)
    t = np.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]], np.float32)
    return (np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K).astype(np.float32)


def melt(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def blend(fs, k):
    ks = k if isinstance(k, (list, tuple)) else [k] * len(fs)

    def f(p):
        d = fs[0](p)
        for g, kk in zip(fs[1:], ks[1:]):
            d = melt(d, g(p), kk)
        return d
    return f


def cut(f, g, k=0.02):
    return lambda p: -melt(-f(p), g(p), k)


def both(f, g):
    return lambda p: np.maximum(f(p), g(p))


def shell(f, out):
    return lambda p: f(p) - out


def fluff(f, amount=0.014, size=0.105, seed=0):
    """Fur: soft tufts pushed out of the surface."""
    rng = np.random.default_rng(seed)
    d = rng.normal(size=(9, 3)).astype(np.float32)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    ph = rng.uniform(0, 6.28, 9).astype(np.float32)
    s = (2 * np.pi / size * rng.uniform(0.7, 1.25, 9)).astype(np.float32)

    def g(p):
        n = np.zeros(p.shape[:-1], np.float32)
        for i in range(9):
            n += np.sin((p @ d[i]) * s[i] + ph[i])
        n = n / 3
        return f(p) - amount * np.sqrt(n * n + 0.12)
    return g


# --- from a field to a mesh ---------------------------------------------------------------------------

def grad(f, p, e=2e-3):
    g = np.zeros_like(p)
    for i in range(3):
        o = np.zeros(3, np.float32)
        o[i] = e
        g[:, i] = f(p + o) - f(p - o)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def mesh(f, lo, hi, step, points):
    lo, hi = v(*lo), v(*hi)
    n = np.ceil((hi - lo) / step).astype(int) + 1
    ax = [lo[i] + step * np.arange(n[i], dtype=np.float32) for i in range(3)]
    d = np.empty(n, np.float32)
    Y, Z = np.meshgrid(ax[1], ax[2], indexing='ij')
    for i, x in enumerate(ax[0]):
        d[i] = f(np.stack([np.full_like(Y, x), Y, Z], -1))
    vs, fs, _, _ = marching_cubes(d, 0.0, spacing=(step,) * 3, gradient_direction='ascent')
    vs = vs.astype(np.float32) + lo
    s = pyfqmr.Simplify()
    s.setMesh(vs, fs)
    s.simplify_mesh(target_count=points * 2, aggressiveness=4, preserve_border=True, verbose=0)
    vs, fs, _ = s.getMesh()
    vs = vs.astype(np.float32)
    for _ in range(2):  # back onto the surface
        vs = vs - grad(f, vs) * np.clip(f(vs), -step, step)[:, None]
    # the winding, checked against the field
    a, b, c = vs[fs[:, 0]], vs[fs[:, 1]], vs[fs[:, 2]]
    if (np.einsum('ij,ij->i', np.cross(b - a, c - a), grad(f, (a + b + c) / 3)) < 0).mean() > 0.5:
        fs = fs[:, ::-1]
    return vs, fs.astype(np.int64)


def shade(world, p, n):
    """How open the sky is above a point: steps out along the normal and looks how near things are."""
    occ = np.zeros(len(p), np.float32)
    for i, h in enumerate([0.02, 0.05, 0.1, 0.18, 0.3]):
        occ += np.maximum(h - world(p + n * h), 0) / h * 0.62 ** i
    return np.clip(1 - 0.62 * occ, 0.16, 1)


def srgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def mix(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[:, None]


JOBS = {}


def _run(job):
    return JOBS[job[0]](JOBS['items'][job[1]])


def spread(fn, items):
    """fn over items, one per processor core (the shapes are closures, so the workers are forks)."""
    JOBS.update(fn=fn, items=items)
    with multiprocessing.get_context('fork').Pool() as pool:
        return pool.map(_run, [('fn', i) for i in range(len(items))], chunksize=1)


class Piece:
    def __init__(self, f, colour, lo, hi, step, points, bones=0):
        self.f, self.colour, self.lo, self.hi, self.step, self.points, self.bones = f, colour, lo, hi, step, points, bones


def build(name, pieces, world=None, skin=None, tau=0.045, deep=1.0):
    """skin: {bone number: field}: which bone a point follows is which of these it is nearest to."""
    world = world or (lambda p: np.min([q.f(p) for q in pieces], 0))
    P, N, C, W, F, off = [], [], [], [], [], 0

    def one(q):
        p, f = mesh(q.f, q.lo, q.hi, q.step, q.points)
        n = grad(q.f, p)
        col = q.colour(p, n) if callable(q.colour) else np.repeat(srgb(q.colour)[None], len(p), 0)
        ao = shade(world, p, n)[:, None] ** deep
        # shade is warm, not black: the light that gets in has bounced off something red or brown
        col = col * (ao + (1 - ao) * np.array([0.34, 0.20, 0.17]))
        w = np.zeros((len(p), max(skin) + 1 if skin else 1), np.float32)
        if skin and callable(q.bones):
            w = q.bones(p, w)
        elif skin and isinstance(q.bones, int):
            w[:, q.bones] = 1
        elif skin:
            for b in q.bones:
                w[:, b] = np.exp(-np.maximum(skin[b](p), -0.02) / tau)
        return p, n, col, w, f

    for p, n, col, w, f in spread(one, pieces):
        P.append(p); N.append(n); C.append(col); W.append(w); F.append(f + off); off += len(p)
    out = dict(name=name, p=np.concatenate(P), n=np.concatenate(N), c=np.concatenate(C), f=np.concatenate(F))
    if skin:
        w = np.concatenate(W)
        top = np.argsort(-w, 1)[:, :3]
        ww = np.take_along_axis(w, top, 1)
        ww /= ww.sum(1, keepdims=True)
        out['b'], out['w'] = top, ww
    return out


# --- the reindeer -------------------------------------------------------------------------------------
# bones: 0 body, 1 neck, 2 head, 3-4 front right leg (upper, lower), 5-6 front left, 7-8 hind right, 9-10 hind left

def reindeer():
    body = blend([
        limb((-0.40, 0.03, 0), (0.30, 0.03, 0), 0.205, 0.225),
        egg((0.34, 0.03, 0), (0.22, 0.27, 0.20)),
        egg((-0.42, 0.05, 0), (0.21, 0.235, 0.20)),
        limb((-0.58, 0.16, 0), (-0.70, 0.25, 0), 0.05, 0.045),
    ], [0, 0.12, 0.12, 0.05])
    neck = limb((0.44, 0.14, 0), (0.70, 0.56, 0), 0.165, 0.115)
    head = blend([
        egg((0.76, 0.70, 0), (0.165, 0.155, 0.145)),
        limb((0.86, 0.66, 0), (1.05, 0.585, 0), 0.105, 0.082),
        egg((0.82, 0.62, 0), (0.15, 0.10, 0.11)),
    ], [0, 0.09, 0.06])
    ear = lambda s: cut(egg((0.655, 0.80, 0.215 * s), (0.055, 0.062, 0.145), ((1, 0, 0), -24 * s)),
                        egg((0.70, 0.80, 0.225 * s), (0.035, 0.036, 0.11), ((1, 0, 0), -24 * s)), 0.02)
    fr = lambda s: (limb((0.33, -0.06, 0.115 * s), (0.345, -0.40, 0.12 * s), 0.105, 0.052),
                    limb((0.345, -0.40, 0.12 * s), (0.335, -0.74, 0.12 * s), 0.050, 0.042))
    hi = lambda s: (limb((-0.42, -0.03, 0.12 * s), (-0.47, -0.40, 0.125 * s), 0.135, 0.056),
                    limb((-0.47, -0.40, 0.125 * s), (-0.43, -0.74, 0.125 * s), 0.054, 0.042))
    legs = [fr(1), fr(-1), hi(1), hi(-1)]
    hide = blend([body, neck, head, ear(1), ear(-1)] + [s for l in legs for s in l],
                 [0, 0.16, 0.10, 0.035, 0.035] + [0.075, 0.04] * 4)

    def horn(s):
        main = [(0.70, 0.82, 0.055 * s), (0.63, 0.96, 0.12 * s), (0.53, 1.10, 0.21 * s), (0.50, 1.26, 0.27 * s), (0.56, 1.40, 0.27 * s)]
        return blend([
            path(main, [0.036, 0.034, 0.031, 0.028, 0.017], 0.02),
            path([(0.66, 0.91, 0.10 * s), (0.78, 0.97, 0.13 * s), (0.84, 1.06, 0.13 * s)], [0.029, 0.026, 0.015], 0.02),
            path([(0.55, 1.07, 0.19 * s), (0.66, 1.15, 0.23 * s), (0.70, 1.25, 0.23 * s)], [0.028, 0.025, 0.015], 0.02),
            path([(0.52, 1.12, 0.22 * s), (0.42, 1.19, 0.29 * s), (0.39, 1.29, 0.31 * s)], [0.026, 0.023, 0.014], 0.02),
        ], 0.03)
    horns = lambda p: np.minimum(horn(1)(p), horn(-1)(p))
    hoof = lambda x, z: limb((x, -0.755, z), (x + 0.025, -0.80, z), 0.052, 0.058)
    hooves = [hoof(0.335, 0.12), hoof(0.335, -0.12), hoof(-0.43, 0.125), hoof(-0.43, -0.125)]
    # the harness follows the body it lies on
    tilt = v(0.60, 0.80, 0) / 1.0
    collar = both(shell(blend([body, neck], 0.16), 0.024), lambda p: np.abs((p - v(0.505, 0.235, 0)) @ tilt) - 0.045)
    girth = both(shell(body, 0.017), lambda p: np.abs(p[..., 0] - 0.10) - 0.042)

    fur, cream, dark = srgb('#9a6238'), srgb('#ecd3ae'), srgb('#5d3820')

    def coat(p, n):
        c = np.repeat(fur[None], len(p), 0)
        c = mix(c, dark, np.clip((p[:, 1] - 0.05) * 2.2, 0, 1) * np.clip(1 - (p[:, 0] + 0.1) * 2, 0, 1) * 0.30)      # the back
        c = mix(c, cream, np.clip((-n[:, 1] - 0.25) * 1.5, 0, 1) * (p[:, 1] > -0.32) * (p[:, 0] < 0.6))              # the belly
        c = mix(c, cream, np.clip(1.25 - egg((0.55, 0.14, 0), (0.12, 0.26, 0.15))(p) * 9, 0, 1) * np.clip(n[:, 0] * 1.8, 0, 1) * 0.9)  # the chest
        c = mix(c, cream, np.clip((p[:, 0] - 0.955) * 11, 0, 1) * (p[:, 1] < 0.8) * 0.85)                            # the muzzle
        for s in (1, -1):
            c = mix(c, cream, np.clip(1 - ball((0.885, 0.735, 0.115 * s), 0.052)(p) * 26, 0, 1) * 0.75)              # round the eyes
            c = mix(c, srgb('#e8b79a'), np.clip(1 - egg((0.70, 0.80, 0.225 * s), (0.035, 0.036, 0.11), ((1, 0, 0), -24 * s))(p) * 45, 0, 1) * 0.9)
        c = mix(c, cream, np.clip((-p[:, 0] - 0.60) * 14, 0, 1) * np.clip(0.4 - n[:, 1], 0, 1))                      # under the tail
        c = mix(c, dark, np.clip((-p[:, 1] - 0.52) * 4.5, 0, 1) * 0.75)                                               # the socks
        return c

    skin = {0: body, 1: neck, 2: head}
    for i, (a, b) in enumerate(legs):
        skin[3 + 2 * i], skin[4 + 2 * i] = a, b
    L, H = (-0.85, -0.95, -0.5), (1.25, 1.55, 0.5)
    leg = lambda i: Piece(hooves[i], '#2c211c', L, H, 0.02, 60, 4 + 2 * i)
    return build('reindeer', [
        Piece(hide, coat, L, H, 0.0135, 2300, list(range(11))),
        Piece(horns, lambda p, n: mix(np.repeat(srgb('#b98d5b')[None], len(p), 0), srgb('#f3e3c3'), (p[:, 1] - 0.88) * 2.4), L, H, 0.0115, 820, 2),
        leg(0), leg(1), leg(2), leg(3),
        Piece(collar, '#b3241c', L, H, 0.0125, 330, [0, 1]),
        Piece(girth, '#b3241c', L, H, 0.0125, 260, 0),
    ], skin=skin)


# --- Santa, sitting ------------------------------------------------------------------------------------
# bones: 0 body, 1 head, 2-3 the arm that waves (his left), 4-5 the arm with the reins, 6-8 the hat, from the brim to the bobble

SHOULDER, ELBOW, WRIST = (0.0, 0.80, -0.27), (0.05, 0.70, -0.56), (0.12, 0.93, -0.74)
SHOULDER2, ELBOW2, WRIST2 = (0.02, 0.78, 0.27), (0.17, 0.50, 0.45), (0.46, 0.56, 0.30)


def santa():
    belly = egg((0.05, 0.36, 0), (0.43, 0.42, 0.44))
    chest = egg((-0.01, 0.70, 0), (0.29, 0.29, 0.32))
    seat = egg((-0.02, 0.10, 0), (0.40, 0.24, 0.41))
    knee = lambda s: limb((0.10, 0.06, 0.19 * s), (0.58, 0.10, 0.21 * s), 0.19, 0.155)
    torso = blend([belly, chest, seat, knee(1), knee(-1)], [0, 0.20, 0.14, 0.10, 0.10])
    upper = limb(SHOULDER, ELBOW, 0.155, 0.128)
    lower = limb(ELBOW, WRIST, 0.128, 0.112)
    upper2 = limb(SHOULDER2, ELBOW2, 0.155, 0.128)
    lower2 = limb(ELBOW2, WRIST2, 0.128, 0.110)
    coat = blend([torso, upper, lower, upper2, lower2], [0, 0.10, 0.03, 0.10, 0.03])

    along = lambda a, b, t: tuple(np.array(a) + (np.array(b) - np.array(a)) * t)
    cuff = fluff(limb(along(ELBOW, WRIST, 0.90), along(ELBOW, WRIST, 1.10), 0.125, 0.125), 0.013, seed=1)
    cuff2 = fluff(limb(along(ELBOW2, WRIST2, 0.90), along(ELBOW2, WRIST2, 1.08), 0.122, 0.122), 0.013, seed=2)

    # mittens: the waving one is open, its thumb towards the head; the other one is closed round the reins
    d = np.array(WRIST) - np.array(ELBOW)
    d = d / np.linalg.norm(d)
    thumbway = np.cross(d, (1, 0, 0)); thumbway = thumbway / np.linalg.norm(thumbway)
    if thumbway[2] < 0:
        thumbway = -thumbway
    w = np.array(WRIST)
    palm = limb(w + d * 0.10, w + d * 0.245, 0.093, 0.10)
    flat = both(palm, lambda p: np.abs(p[..., 0] - (w + d * 0.17)[0]) - 0.066)
    mitten = blend([shell(flat, 0.006), limb(w + d * 0.10 + thumbway * 0.05, w + d * 0.20 + thumbway * 0.155, 0.046, 0.043)], 0.035)
    e = np.array(WRIST2)
    mitten2 = blend([egg(e + v(0.115, 0.02, -0.02), (0.115, 0.098, 0.092)), limb(e + v(0.09, 0.09, -0.03), e + v(0.185, 0.098, -0.03), 0.042, 0.04)], 0.03)

    skull = egg((0.05, 1.06, 0), (0.245, 0.255, 0.245))
    face = blend([
        skull,
        egg((0.205, 1.015, 0.125), (0.085, 0.078, 0.085)), egg((0.205, 1.015, -0.125), (0.085, 0.078, 0.085)),
        ball((0.312, 1.052, 0), 0.066),
        egg((0.02, 1.05, 0.245), (0.045, 0.062, 0.032)), egg((0.02, 1.05, -0.245), (0.045, 0.062, 0.032)),
    ], [0, 0.05, 0.05, 0.022, 0.025, 0.025])

    def strands(f, amount=0.013, waves=15):
        def g(p):
            a = np.arctan2(p[..., 2], p[..., 0] + 0.16)
            return f(p) + amount * np.sin(a * waves + np.sin(p[..., 1] * 15) * 0.9) * np.clip((1.02 - p[..., 1]) * 5, 0, 1)
        return g
    beard = strands(cut(blend([
        egg((0.155, 0.835, 0), (0.205, 0.215, 0.235)),
        limb((0.23, 0.76, 0), (0.33, 0.53, 0), 0.155, 0.045),
        limb((0.055, 1.10, 0.215), (0.10, 0.88, 0.17), 0.048, 0.10), limb((0.055, 1.10, -0.215), (0.10, 0.88, -0.17), 0.048, 0.10),
    ], [0, 0.10, 0.06, 0.06]), egg((0.415, 0.905, 0), (0.085, 0.042, 0.072)), 0.018))
    mouth = egg((0.325, 0.905, 0), (0.04, 0.05, 0.075))
    tache = lambda s: path([(0.345, 0.985, 0.018 * s), (0.345, 0.955, 0.085 * s), (0.285, 0.955, 0.165 * s), (0.235, 0.995, 0.215 * s)], [0.046, 0.052, 0.036, 0.012], 0.03)
    moustache = strands(lambda p: melt(tache(1)(p), tache(-1)(p), 0.012), 0.004, 34)
    brow = lambda s: path([(0.290, 1.208, 0.040 * s), (0.272, 1.222, 0.095 * s), (0.222, 1.186, 0.162 * s)], [0.018, 0.024, 0.014], 0.01)
    brows = lambda p: np.minimum(brow(1)(p), brow(-1)(p))
    hair = strands(blend([egg((-0.04, 1.02, 0), (0.22, 0.21, 0.262)), egg((-0.10, 0.90, 0), (0.155, 0.12, 0.20))], 0.08), 0.01)

    brim = fluff(ring((0.030, 1.285, 0), 0.212, 0.066, ((0, 0, 1), 8), 1.02), 0.013, seed=3)
    H = [(0.02, 1.28, 0), (-0.02, 1.46, 0), (-0.15, 1.63, 0.02), (-0.33, 1.66, 0.05), (-0.46, 1.56, 0.07)]
    hat = path(H, [0.222, 0.172, 0.115, 0.075, 0.05], 0.05)
    bobble = fluff(ball((-0.49, 1.50, 0.075), 0.088), 0.017, seed=4)

    def hem(p):  # the fur down the front of the coat, and along its lower edge
        band = np.where(p[..., 1] > 0.02, np.abs(p[..., 2]) - 0.066, 1.0)
        return np.maximum(shell(torso, 0.026)(p), np.maximum(band, -p[..., 0]))
    front = fluff(hem, 0.010, seed=5)
    collar = fluff(ring((0.03, 0.885, 0), 0.205, 0.062, ((0, 0, 1), -8), 1.1), 0.012, seed=6)
    belt = both(shell(torso, 0.030), lambda p: np.abs(p[..., 1] - 0.335 - 0.02 * p[..., 0]) - 0.052)

    skin_c, blush = srgb('#f3c3a0'), srgb('#e8705f')

    def faces(p, n):
        c = np.repeat(skin_c[None], len(p), 0)
        for s in (1, -1):
            c = mix(c, blush, np.exp(-(np.linalg.norm(p - v(0.27, 1.01, 0.135 * s), axis=1) / 0.075) ** 2) * 0.72)
        return mix(c, blush, np.exp(-(np.linalg.norm(p - v(0.365, 1.045, 0), axis=1) / 0.062) ** 2) * 0.80)

    def hatbones(p, w):
        # from the head to the bobble the hat gets looser
        q = np.array(H, np.float32)
        t = np.argmin(np.linalg.norm(p[:, None] - (q[:-1] + q[1:])[None] / 2, axis=2), 1)
        for b, c in [(1, q[0]), (6, (q[1] + q[2]) / 2), (7, (q[2] + q[3]) / 2), (8, (q[3] + q[4]) / 2)]:
            w[:, b] = np.exp(-np.linalg.norm(p - c, axis=1) / 0.06)
        w[p[:, 1] < 1.33] *= 0
        w[p[:, 1] < 1.33, 1] = 1
        return w

    skin = {0: torso, 1: skull, 2: upper, 3: lower, 4: upper2, 5: lower2, 6: ball(H[2], .1), 7: ball(H[3], .1), 8: ball(H[4], .1)}
    L, U = (-0.75, -0.25, -1.15), (0.90, 1.90, 0.85)
    A = (-0.35, 0.60, -1.12), (0.40, 1.40, -0.40)
    B = (0.0, 0.30, 0.0), (0.85, 0.80, 0.65)
    h = (-0.40, 0.40, -0.45), (0.55, 1.45, 0.45)
    red, white, green = '#b8221b', '#f6f1e6', '#1f5b3d'
    return build('santa', [
        Piece(coat, red, L, U, 0.017, 1150, [0, 2, 3, 4, 5]),
        Piece(front, white, L, U, 0.0145, 520, 0),
        Piece(belt, '#241a17', L, U, 0.0155, 330, 0),
        Piece(collar, white, *h, 0.0125, 330, 0),
        Piece(cuff, white, *A, 0.011, 340, 3), Piece(cuff2, white, *B, 0.011, 280, 5),
        Piece(mitten, green, *A, 0.011, 300, 3), Piece(mitten2, green, *B, 0.011, 200, 5),
        Piece(face, faces, *h, 0.0105, 620, 1), Piece(hair, white, *h, 0.0125, 300, 1),
        Piece(beard, white, *h, 0.0105, 900, 1), Piece(mouth, '#6d1512', *h, 0.0105, 60, 1),
        Piece(moustache, '#fffaf0', *h, 0.009, 360, 1), Piece(brows, '#fffaf0', *h, 0.008, 140, 1),
        Piece(hat, red, L, U, 0.0125, 430, hatbones), Piece(brim, white, *h, 0.011, 620, 1),
        Piece(bobble, white, (-0.7, 1.3, -0.15), (-0.3, 1.7, 0.3), 0.010, 260, 8),
    ], skin=skin, tau=0.05), coat


# --- the sleigh ----------------------------------------------------------------------------------------

def spline(pts, n=14):
    p = np.array(pts, np.float32)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = q[i - 1:i + 3]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]], np.float32)


def near(line):
    """Distance to a line in the xy plane, by its nearest points."""
    tree = cKDTree(np.vstack([line[:-1] + (line[1:] - line[:-1]) * t for t in np.linspace(0, 1, 8, endpoint=False)] + [line[-1:]]))
    return lambda p: tree.query(p[..., :2].reshape(-1, 2))[0].reshape(p.shape[:-1]).astype(np.float32)


def inside(loop):
    from matplotlib.path import Path
    shape = Path(loop)
    d = near(np.vstack([loop, loop[:1]]))
    return lambda p: d(p) * np.where(shape.contains_points(p[..., :2].reshape(-1, 2)).reshape(p.shape[:-1]), -1, 1)


def sleigh():
    # the top edge from the back of the seat to the curl at the front, then the belly back again
    top = spline([(-0.98, 1.02), (-0.90, 0.74), (-0.66, 0.47), (-0.20, 0.35), (0.30, 0.36), (0.72, 0.52), (0.93, 0.83), (1.17, 0.95), (1.33, 0.80), (1.25, 0.65)])
    belly = spline([(1.25, 0.65), (1.17, 0.73), (1.12, 0.62), (1.03, 0.28), (0.72, 0.00), (0.10, -0.10), (-0.52, -0.06), (-0.86, 0.18), (-1.03, 0.62), (-1.08, 0.98), (-0.98, 1.02)])
    side = inside(np.vstack([top, belly[1:-1]]))
    W = 0.50
    bulge = lambda p: W + 0.05 * np.clip(1 - ((p[..., 1] - 0.3) / 0.75) ** 2, 0, 1)
    outer = lambda p: -melt(-side(p), bulge(p) - np.abs(p[..., 2]), 0.10)
    room = lambda p: np.maximum(np.maximum(side(p) + 0.055, np.abs(p[..., 2]) - bulge(p) + 0.055), -0.0 * p[..., 0])
    sky = lambda p: np.where((p[..., 0] > -0.93) & (p[..., 0] < 0.92), np.abs(p[..., 2]) - bulge(p) + 0.055, 1.0)
    edge_d = near(top)
    mouth = lambda p: np.maximum(sky(p), edge_d(p) - 0.10)  # open at the top
    body = lambda p: np.maximum(np.maximum(outer(p), -room(p)), -mouth(p)) - 0.012

    def edge(p):
        q = np.hypot(edge_d(p), np.abs(p[..., 2]) - bulge(p) + 0.022)
        ends = np.maximum(np.hypot(p[..., 0] + 0.985, p[..., 1] - 1.02), np.abs(p[..., 2]) - W)      # across the back
        curl = np.maximum(np.hypot(p[..., 0] - 1.265, p[..., 1] - 0.735) - 0.055, np.abs(p[..., 2]) - W - 0.03)
        return np.minimum(np.minimum(q - 0.040, ends - 0.042), curl)

    run = spline([(-1.32, -0.44), (-0.80, -0.47), (0.20, -0.47), (0.95, -0.44), (1.36, -0.26), (1.52, 0.05), (1.40, 0.28), (1.22, 0.22), (1.24, 0.08)])
    run_d = near(run)
    Z = 0.40
    runner = lambda p: np.hypot(run_d(p), np.abs(p[..., 2]) - Z) - 0.036

    def struts(p):
        q = np.stack([p[..., 0], p[..., 1], np.abs(p[..., 2])], -1)
        legs = [path([(x, -0.45, Z), (x + 0.06, -0.24, Z - 0.02), (x - 0.02, 0.0, Z - 0.04)], [0.030, 0.024, 0.036], 0.03) for x in (-0.62, 0.02, 0.66)]
        bars = [lambda p, x=x: np.maximum(np.hypot(p[..., 0] - x - 0.05, p[..., 1] + 0.26) - 0.022, np.abs(p[..., 2]) - Z) for x in (-0.62, 0.02, 0.66)]
        return np.min([l(q) for l in legs] + [b(p) for b in bars], 0)
    gold = lambda p: np.minimum(melt(runner(p), struts(p), 0.03), edge(p))
    # a painted curl on each side
    scroll_d = near(spline([(-0.78, 0.40), (-0.55, 0.16), (-0.10, 0.06), (0.40, 0.09), (0.74, 0.28), (0.72, 0.42), (0.60, 0.40), (0.61, 0.31)]))
    scroll = lambda p: np.hypot(scroll_d(p), np.abs(p[..., 2]) - bulge(p) - 0.012) - 0.017
    cushion = box((-0.30, 0.18, 0), (0.42, 0.11, 0.42), 0.07)
    back = box((-0.78, 0.50, 0), (0.06, 0.30, 0.42), 0.05, ((0, 0, 1), 14))

    # the sack behind him, and what looks out of it
    sack = blend([egg((-0.86, 0.86, 0), (0.30, 0.42, 0.40)), limb((-0.88, 1.12, 0), (-0.90, 1.30, 0), 0.26, 0.24)], 0.12)
    wall = lambda p: np.interp(p[..., 1], [0.0, 0.18, 0.62, 0.98, 1.10, 1.3], [-0.70, -0.80, -0.96, -1.00, -1.2, -2]).astype(np.float32) - p[..., 0]  # the sleigh's back holds it in
    folds = lambda p: np.maximum(sack(p), wall(p)) + 0.014 * np.sin(np.arctan2(p[..., 2], p[..., 0] + 0.88) * 13 + p[..., 1] * 5) * np.clip((p[..., 1] - 0.75) * 2.2, 0, 1)
    sackcloth = cut(folds, egg((-0.90, 1.44, 0), (0.20, 0.20, 0.20)), 0.03)
    rim = fluff(ring((-0.90, 1.30, 0), 0.232, 0.045), 0.010, seed=8)
    gift = box((-0.80, 1.44, -0.105), (0.105, 0.125, 0.105), 0.016, ((1, 0.4, 0.3), 16))
    gift2 = box((-1.00, 1.42, 0.085), (0.085, 0.145, 0.085), 0.016, ((0.6, 0.3, -1), 14))
    gr, gr2 = rot((1, 0.4, 0.3), 16), rot((0.6, 0.3, -1), 14)

    def ribbon(f, c, R, w=0.026):
        def g(p):
            q = np.abs((p - v(*c)) @ R)
            return np.maximum(shell(f, 0.007)(p), np.minimum(q[..., 0], q[..., 2]) - w)
        return g
    r1, r2 = ribbon(gift, (-0.80, 1.44, -0.105), gr), ribbon(gift2, (-1.00, 1.42, 0.085), gr2)
    # a teddy
    T = np.array([-0.76, 1.47, 0.115])
    at = lambda x, y, z: tuple(T + (x, y, z))
    teddy = blend([egg(at(0, 0, 0), (0.095, 0.092, 0.10)), egg(at(0, -0.15, 0), (0.09, 0.11, 0.10)),
                   ball(at(-0.01, 0.085, 0.075), 0.036), ball(at(-0.01, 0.085, -0.075), 0.036),
                   egg(at(0.08, -0.022, 0), (0.045, 0.036, 0.043)),
                   limb(at(0.04, -0.10, 0.08), at(0.12, -0.06, 0.12), 0.038, 0.036)], [0, 0.03, 0.02, 0.02, 0.015, 0.02])
    cane = path([tuple(v(-1.02, 1.30, -0.10)), (-1.05, 1.62, -0.13), (-1.02, 1.70, -0.14), (-0.95, 1.71, -0.14), (-0.91, 1.65, -0.13)], [0.023] * 5, 0.0)

    def stripes(p, n):
        t = np.where(p[:, 1] < 1.62, p[:, 1], 1.62 + (p[:, 0] + 1.05))
        return np.where((np.sin((t + p[:, 2] * 0.6) * 72) > 0)[:, None], srgb('#c8281f'), srgb('#fbf6ec'))

    def bear(p, n):
        c = np.repeat(srgb('#b9793f')[None], len(p), 0)
        c = mix(c, srgb('#e9c897'), np.clip(1 - egg(at(0.08, -0.022, 0), (0.045, 0.036, 0.043))(p) * 60, 0, 1))
        return mix(c, srgb('#2a1a12'), (np.linalg.norm(p - v(*at(0.122, -0.008, 0)), axis=1) < 0.02) * 1.0)
    world = lambda p: np.min([body(p), gold(p), cushion(p), back(p), sackcloth(p), rim(p), gift(p), gift2(p), teddy(p)], 0)
    return world, dict(body=body, gold=gold, scroll=scroll, cushion=cushion, back=back, sack=sackcloth, rim=rim, gift=gift, gift2=gift2, r1=r1, r2=r2, teddy=teddy, cane=cane, bear=bear, stripes=stripes)


SEAT = (-0.36, 0.30, 0)  # where Santa sits in the sleigh


def main(out):
    deer = reindeer()
    figure, coat = santa()
    world, s = sleigh()
    seat = v(*SEAT)
    full = lambda p: np.minimum(world(p), coat(p - seat))
    L, U = (-1.45, -0.60, -0.70), (1.65, 1.95, 0.70)
    sleigh_paint = build('sleigh', [
        Piece(s['body'], '#a51d18', (-1.25, -0.25, -0.66), (1.45, 1.15, 0.66), 0.0165, 1500),
    ], full)
    sleigh_gold = build('gold', [
        Piece(s['gold'], '#e8b04c', L, U, 0.0150, 2300),
        Piece(s['scroll'], '#e8b04c', (-0.9, -0.05, -0.66), (0.9, 0.55, 0.66), 0.0105, 420),
    ], full, deep=0.8)
    S = (-1.30, 0.40, -0.55), (-0.50, 1.85, 0.55)
    load = build('load', [
        Piece(s['cushion'], '#1f4d38', (-0.95, 0.0, -0.55), (0.1, 0.4, 0.55), 0.02, 110),
        Piece(s['back'], '#1f4d38', (-1.1, 0.1, -0.55), (-0.6, 1.0, 0.55), 0.02, 110),
        Piece(s['sack'], '#8a6238', *S, 0.0165, 620), Piece(s['rim'], '#caa06a', *S, 0.0125, 260),
        Piece(s['gift'], '#2e6f8f', *S, 0.011, 130), Piece(s['gift2'], '#d9a441', *S, 0.011, 130),
        Piece(s['r1'], '#f7efe0', *S, 0.011, 160), Piece(s['r2'], '#a51d18', *S, 0.011, 160),
        Piece(s['teddy'], s['bear'], *S, 0.0105, 380), Piece(s['cane'], s['stripes'], *S, 0.0075, 560),
    ], full)
    write(out, [deer, figure, sleigh_paint, sleigh_gold, load])


# --- the file ------------------------------------------------------------------------------------------
# A line of JSON, then each part's numbers, all of it gzipped. To pack well, the triangles walk over the
# surface from neighbour to neighbour, each new point is written as how far it is from where the last
# triangle suggests it would be, and numbers are kept no finer than the eye can tell.

def walk(f):
    """The triangles in an order where each one (nearly always) shares an edge with an earlier one."""
    edges = {}
    for i, t in enumerate(f):
        for k in range(3):
            edges[(t[k], t[(k + 1) % 3])] = i
    seen, order = np.zeros(len(f), bool), []
    for first in range(len(f)):
        if seen[first]:
            continue
        seen[first] = True
        todo = [(first, 0)]
        while todo:
            i, k = todo.pop()
            t = f[i]
            order.append((t[k], t[(k + 1) % 3], t[(k + 2) % 3]))
            for m in (0, 2, 1):
                a, b = t[(k + m) % 3], t[(k + m + 1) % 3]
                j = edges.get((b, a))
                if j is not None and not seen[j]:
                    seen[j] = True
                    todo.append((j, int(np.flatnonzero(f[j] == b)[0])))
    return np.array(order)


def write(out, parts):
    head, blob = [], b''
    zig = lambda a: ((a << 1) ^ (a >> 63))
    planes = lambda a: (a & 255).astype(np.uint8).tobytes() + (a >> 8).astype(np.uint8).tobytes()
    for m in parts:
        f = walk(m['f'])
        _, first = np.unique(f.reshape(-1), return_index=True)
        order = f.reshape(-1)[np.sort(first)]
        new = np.empty(len(m['p']), np.int64)
        new[order] = np.arange(len(order))
        f = new[f]
        p, n, c = m['p'][order], m['n'][order], m['c'][order]
        lo, span = p.min(0), float((p.max(0) - p.min(0)).max())
        q = np.round((p - lo) / span * 4095).astype(np.int64)
        # a new point is expected across the edge from the corner it doesn't share: a + b - c
        guess, across, top, back = np.zeros_like(q), {}, 0, []
        for a, b, d in f:
            for i, (x, y) in ((a, (b, d)), (b, (d, a)), (d, (a, b))):
                back.append(top - i)
                if i == top:
                    if x < top and y < top and (y, x) in across:
                        guess[i] = q[x] + q[y] - q[across[(y, x)]]
                    elif top:
                        guess[i] = q[top - 1]
                    top += 1
            across[(a, b)], across[(b, d)], across[(d, a)] = d, a, b
        arrays = [planes(zig(q - guess).T)]
        n = np.where(np.isfinite(n).all(1, keepdims=True) & (np.abs(n).sum(1, keepdims=True) > 1e-6), n, v(0, 1, 0))
        # normals folded onto a square
        o = n / np.abs(n).sum(1, keepdims=True)
        xy = np.where(o[:, 2:] < 0, (1 - np.abs(o[:, [1, 0]])) * np.where(o[:, :2] >= 0, 1, -1), o[:, :2])
        step = lambda a: np.diff(a.astype(np.int64), axis=0, prepend=0).astype(np.uint8).T.tobytes()
        arrays.append(step(np.round((xy * 0.5 + 0.5) * 63)))
        arrays.append(step(np.round(np.clip(c, 0, 1) * 63)))
        if 'b' in m:
            w = np.round(m['w'][order] * 15).astype(np.int64)
            w[:, 0] += 15 - w.sum(1)
            b = np.where(w > 0, m['b'][order], 0)
            arrays += [b.astype(np.uint8).T.tobytes(), w.astype(np.uint8).T.tobytes()]
        arrays.append(planes(np.array(back)))
        data = b''.join(arrays)
        head.append(dict(name=m['name'], points=len(p), corners=f.size, lo=[round(float(x), 5) for x in lo], span=round(span, 5), skin='b' in m, at=len(blob)))
        blob += data
        print(f"{m['name']}: {len(p)} points, {len(f)} triangles, {len(gzip.compress(data, 9)) // 1024} KB")
    h = json.dumps(head, separators=(',', ':')).encode()
    with open(out, 'wb') as fh:
        fh.write(gzip.compress(struct.pack('<I', len(h)) + h + blob, 9, mtime=0))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'santa.bin')
