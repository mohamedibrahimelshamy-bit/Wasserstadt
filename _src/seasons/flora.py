# Leaves, petals and grass, rendered: each leaf is a lit, veined, mottled surface, and the
# pictures the seasons use are built by scattering many of them with their shadows.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
from PIL import ImageDraw, ImageFilter

PAL = {  # (main colour, deeper colour, vein, edge)
    'yellow': ((0.93, 0.74, 0.17), (0.80, 0.50, 0.09), (0.98, 0.86, 0.45), (0.55, 0.33, 0.10)),
    'orange': ((0.89, 0.49, 0.12), (0.67, 0.27, 0.07), (0.97, 0.72, 0.35), (0.45, 0.20, 0.07)),
    'red': ((0.74, 0.17, 0.11), (0.46, 0.08, 0.07), (0.90, 0.45, 0.30), (0.30, 0.07, 0.06)),
    'brown': ((0.59, 0.39, 0.19), (0.37, 0.22, 0.11), (0.74, 0.56, 0.33), (0.25, 0.15, 0.08)),
    'olive': ((0.66, 0.63, 0.20), (0.47, 0.40, 0.12), (0.84, 0.80, 0.42), (0.40, 0.28, 0.10)),
    'green': ((0.22, 0.44, 0.16), (0.10, 0.27, 0.10), (0.48, 0.66, 0.32), (0.07, 0.18, 0.07)),
    'spring': ((0.50, 0.72, 0.24), (0.32, 0.56, 0.18), (0.74, 0.88, 0.50), (0.24, 0.42, 0.14)),
    'wine': ((0.76, 0.13, 0.13), (0.52, 0.06, 0.10), (0.93, 0.50, 0.36), (0.30, 0.04, 0.07)),
}


def leaf(n, shape, pal, seed):
    """One leaf as RGBA (n x n), stem at the bottom, tip at the top."""
    rng = np.random.default_rng(seed)
    N = n * 2
    yy, xx = np.mgrid[0:N, 0:N] / N
    main, deep, vein_c, edge_c = [np.array(c) for c in PAL[pal]]
    if shape == 'ovate':                                  # linden, beech, birch: an oval with a toothed edge
        u = 1 - (yy - 0.07) / 0.86
        mid = 0.5 + 0.035 * np.sin(u * 3.0 + rng.uniform(0, 3)) * rng.choice([-1, 1])
        v = (xx - mid) / 0.5
        uc = np.clip(u, 0, 1)
        half = 0.60 * np.sin(np.pi * uc ** 0.7) ** 0.85 * (1 - 0.22 * uc)
        half *= 1 + 0.05 * (np.abs((u * 24) % 1 - 0.5) * 2) + 0.02 * (fbm(N, N, (6, 6), 2, rng) - 0.5)
        s = np.where((u > 0) & (u < 1), half - np.abs(v), -1.0)
        rib = np.abs(v) < 0.022 * (1.15 - uc)
        side = np.abs(((u * 8.5 - np.abs(v) * 3.6) % 1) - 0.5) < 0.045
        cup = 1 - (np.abs(v) / np.maximum(half, 1e-3)) ** 2
    else:                                                 # maple and creeper: lobes around a centre
        cy = 0.60
        dx, dy = xx - 0.5, yy - cy
        th, r = np.arctan2(dx, -dy), np.hypot(dx, dy)
        if shape == 'maple': dirs, lens, p = [0, 0.98, -0.98, 1.95, -1.95, 0.46, -0.46, 1.45, -1.45], [1, 0.88, 0.84, 0.52, 0.5, 0.6, 0.62, 0.5, 0.48], 15
        else:                dirs, lens, p = [0, 0.8, -0.8, 1.7, -1.7], [1, 0.84, 0.84, 0.6, 0.6], 4.5
        R = np.zeros_like(r); near = np.full(r.shape, 9.0)
        lens = [ln * rng.uniform(0.9, 1.08) for ln in lens]
        for dgr, ln in zip(dirs, lens):
            dth = np.abs((th - dgr + np.pi) % (2 * np.pi) - np.pi)
            R = np.maximum(R, ln * np.clip(np.cos(dth), 0, 1) ** p)
            near = np.minimum(near, dth)
        R = 0.45 * (0.2 + 0.8 * R) * (1 + (0.11 if shape == 'maple' else 0.05) * (np.abs((th * 9) % 1 - 0.5) * 2) + 0.05 * (fbm(N, N, (5, 5), 2, rng) - 0.5))
        s = R - r
        rib = (near < 0.035 * (0.12 / np.maximum(r, 0.05))) & (r < R * 0.94)
        side = (np.abs(((r * 26 - near * 9) % 1) - 0.5) < 0.05) & (near < 0.5)
        cup = 1 - (r / np.maximum(R, 1e-3)) ** 2
        stem = (np.abs(dx) < 0.012) & (yy > cy) & (yy < 0.97)
    a = smoothstep(0, 0.012, s)
    mott = fbm(N, N, (5, 5), 4, rng)
    t = np.clip(0.5 + (mott - 0.5) * 2.4 + 0.4 * (1 - np.clip(cup, 0, 1)) - 0.15, 0, 1)
    col = main[None, None] * (1 - t[..., None]) + deep[None, None] * t[..., None]
    patch = smoothstep(0.52, 0.7, fbm(N, N, (3, 3), 3, rng))[..., None] * 0.55
    col = col * (1 - patch) + (vein_c * 0.72)[None, None] * patch
    grey = col.mean(axis=2, keepdims=True); col = grey + (col - grey) * 0.9
    rim = smoothstep(0.07, 0.0, s) * (0.35 + 0.65 * fbm(N, N, (8, 8), 2, rng))
    col = col * (1 - rim[..., None] * 0.7) + edge_c[None, None] * (rim[..., None] * 0.7)
    spots = ndi.gaussian_filter((rng.random((N, N)) < 0.0009).astype(float), N / 110) * 60
    col *= (1 - np.clip(spots, 0, 0.5))[..., None]
    veins = np.clip(rib * 1.0 + side * 0.5 * smoothstep(0.0, 0.1, s), 0, 1)
    veins = ndi.gaussian_filter(veins.astype(float), N / 260)
    col = col * (1 - veins[..., None] * 0.55) + vein_c[None, None] * (veins[..., None] * 0.55)
    h = np.clip(cup, 0, 1) * 0.05 * N + veins * 0.012 * N + (mott - 0.5) * 0.02 * N
    h = ndi.gaussian_filter(h, N / 150)
    gy, gx = np.gradient(h)
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    L = np.array([-0.45, -0.7, 0.55]); L /= np.linalg.norm(L)
    ndl = (-gx * L[0] - gy * L[1] + L[2]) * nz
    col = np.clip(col * (0.62 + 0.62 * ndl)[..., None] + 0.10 * np.clip(ndl - 0.78, 0, 1)[..., None] * 4, 0, 1)
    if shape != 'ovate':
        col = np.where(stem[..., None] & (a[..., None] < 0.5), edge_c[None, None] * 1.3, col); a = np.maximum(a, stem * 0.95)
    else:
        st = (np.abs(xx - 0.5) < 0.012) & (yy > 0.9)
        col = np.where(st[..., None] & (a[..., None] < 0.5), edge_c[None, None] * 1.3, col); a = np.maximum(a, st * 0.95)
    im = Image.fromarray((np.dstack([col, a]) * 255 + 0.5).astype(np.uint8), 'RGBA')
    return im.resize((n, n), Image.LANCZOS)


def petal(n, seed, tint=(1.0, 0.80, 0.86)):
    """A blossom petal: a soft heart-topped drop, pale at the edge, deeper toward its base."""
    rng = np.random.default_rng(seed)
    N = n * 2
    yy, xx = np.mgrid[0:N, 0:N] / N
    u = 1 - (yy - 0.08) / 0.84
    v = (xx - 0.5) / 0.5
    uc = np.clip(u, 0, 1)
    half = 0.62 * np.sin(np.pi * uc ** 0.62) ** 0.9 * (0.55 + 0.45 * uc)
    notch = 0.10 * np.exp(-(v / 0.16) ** 2) * smoothstep(0.8, 1.0, u)
    s = np.where((u > 0) & (u < 1 - notch), half - np.abs(v), -1.0)
    a = smoothstep(0, 0.02, s) * (0.86 + 0.1 * uc)
    base = np.array(tint)
    t = np.clip(1.1 - uc * 1.15 + (fbm(N, N, (4, 4), 3, rng) - 0.5) * 0.3, 0, 1)
    col = np.array([1.0, 0.975, 0.985])[None, None] * (1 - t[..., None] * 0.9) + base[None, None] * (t[..., None] * 0.9)
    lines = (np.abs(((v * 9 * (0.4 + uc)) % 1) - 0.5) < 0.06) * 0.06 * (1 - uc)
    col = col * (1 - lines[..., None])
    cup = 1 - (np.abs(v) / np.maximum(half, 1e-3)) ** 2
    h = ndi.gaussian_filter(np.clip(cup, 0, 1) * 0.07 * N, N / 120)
    gy, gx = np.gradient(h)
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    ndl = (gx * 0.45 + gy * 0.7 + 0.55) / 0.997 * nz
    col = np.clip(col * (0.72 + 0.42 * ndl)[..., None], 0, 1)
    im = Image.fromarray((np.dstack([col, a]) * 255 + 0.5).astype(np.uint8), 'RGBA')
    return im.resize((n, n), Image.LANCZOS)


def put(canvas, sprite, x, y, size, rot, shadow=(3, 6, 4.0, 0.42), flip=False, wrap=None):
    """Lays one sprite on the canvas at (x, y), its soft shadow first. wrap=(x0, period) also lays
    it a period to either side, so a strip that repeats stays whole at its seams."""
    tilt = 0.55 + 0.45 * ((x * 12.9898 + y * 78.233 + rot) % 1.0) if size > 20 else 1.0
    sp = sprite.resize((max(2, int(size)), max(2, int(size * tilt))), Image.LANCZOS)
    if flip: sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    xs = [x] if not wrap else [x - wrap, x, x + wrap]
    for px in xs:
        ox, oy = int(px - sp.width / 2), int(y - sp.height / 2)
        if shadow:
            dx, dy, blur, strength = shadow
            pad = int(blur * 3)
            al = Image.new('L', (sp.width + pad * 2, sp.height + pad * 2), 0)
            al.paste(sp.getchannel('A'), (pad, pad))
            al = al.filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * strength))
            sh = Image.new('RGBA', al.size, (26, 16, 14, 0)); sh.putalpha(al)
            canvas.alpha_composite(sh, (ox - pad + dx, oy - pad + dy)) if 0 <= ox - pad + dx and 0 <= oy - pad + dy and ox - pad + dx + sh.width <= canvas.width and oy - pad + dy + sh.height <= canvas.height else _safe(canvas, sh, ox - pad + dx, oy - pad + dy)
        _safe(canvas, sp, ox, oy)


def _safe(canvas, im, ox, oy):
    """alpha_composite that tolerates a sprite hanging over the canvas edge."""
    x0, y0 = max(0, ox), max(0, oy)
    x1, y1 = min(canvas.width, ox + im.width), min(canvas.height, oy + im.height)
    if x1 <= x0 or y1 <= y0: return
    canvas.alpha_composite(im.crop((x0 - ox, y0 - oy, x1 - ox, y1 - oy)), (x0, y0))


def save(path, im, quality=86):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, 'WEBP', quality=quality, alpha_quality=90, method=6)
    print(path, im.size, os.path.getsize(path), 'bytes')


def ledge_strip(sprites, seed, count, size=(70, 120), spread=(-16, 20), y0=118, shadow=(3, 6, 4.0, 0.42), clumps=0):
    """Things lying along a ledge: [end 200][repeating middle 800][end 200] x 200, ledge at y0."""
    rnd = random.Random(seed)
    im = Image.new('RGBA', (1200, 200), (0, 0, 0, 0))
    if clumps:                                             # a few loose clumps with gaps between them
        centres = [rnd.uniform(0, 800) for _ in range(clumps)]
        xs = [(rnd.choice(centres) + rnd.gauss(0, 34)) % 800 for _ in range(count)]
    else:
        xs = [rnd.uniform(0, 800) for _ in range(count)]
    spots = sorted(((x, rnd.uniform(*spread), rnd.uniform(*size), rnd.uniform(0, 360), rnd.random() < 0.5, rnd.choice(sprites)) for x in xs), key=lambda s: s[1])
    for x, dy, sz, rot, flip, sp in spots:
        for copy in (-800, 0, 800):                       # the ends continue the middle
            px = 200 + x + copy
            if not -80 < px < 1280: continue
            end = min(px, 1200 - px)
            if end < 150 and rnd.random() > (end - 20) / 130: continue   # thinning out toward both ends
            put(im, sp, px, y0 + dy, sz, rot, shadow, flip)
    return im


def bank(sprites, seed, count, width=1400, height=170, size=(70, 130), y0=96, depth=(-34, 30), shadow=(3, 6, 4.0, 0.42)):
    """A band of things heaped along the top of a wall; repeats sideways."""
    rnd = random.Random(seed)
    im = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    spots = sorted(((rnd.uniform(0, width), rnd.uniform(*depth), rnd.uniform(*size), rnd.uniform(0, 360), rnd.random() < 0.5, rnd.choice(sprites)) for _ in range(count)), key=lambda s: s[1])
    for x, dy, sz, rot, flip, sp in spots:
        put(im, sp, x, y0 + dy, sz, rot, shadow, flip, wrap=width)
    return im


def arch_scatter(sprites, seed, W, rise, count, size, lift, smax=0.6, shadow=(3, 6, 4.0, 0.42)):
    """Things resting on the crown of an arch (an ellipse W wide that rises `rise`)."""
    rnd = random.Random(seed)
    M = int(lift)
    xmax = smax * (W / 2) ** 2 / math.hypot(rise, smax * W / 2)        # where the arch gets too steep
    Hc = int(M + rise * (1 - math.sqrt(1 - (xmax / (W / 2)) ** 2)) + size[1] * 0.75)
    im = Image.new('RGBA', (W, Hc), (0, 0, 0, 0))
    for _ in range(count):
        xr = rnd.triangular(-xmax, xmax, 0)
        ya = M + rise * (1 - math.sqrt(1 - (xr / (W / 2)) ** 2))
        put(im, rnd.choice(sprites), W / 2 + xr, ya + rnd.uniform(-size[0] * 0.25, size[0] * 0.2), rnd.uniform(*size), rnd.uniform(0, 360), shadow, rnd.random() < 0.5)
    print(f'   aspect {W} / {Hc}, lift {100 * M / Hc:.2f}%')
    return im


def vine(leaves, seed, W=1000, H=820, origin=(1010, 300), reach=640, shoots=7, density=1.0, stem=(58, 40, 30), leaf_size=(54, 104)):
    """A creeper on a wall: it comes in over the right-hand edge and wanders left, drooping a
    little, with leaves along every stem and each leaf's shadow on the wall. Thick where it
    comes in, thinning out into single shoots."""
    rnd = random.Random(seed)
    stems = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(stems)
    spots = []

    def grow(x, y, ang, length, width, gen):
        n = max(5, int(length / 15))
        pts = [(x, y)]
        for i in range(n):
            ang += rnd.gauss(0, 0.12) - 0.012 * math.cos(ang)          # a slow droop toward the ground
            x += math.cos(ang) * 15; y += math.sin(ang) * 15
            if not (40 < x and 40 < y < H - 40): break
            pts.append((x, y))
            t = i / n
            if rnd.random() < min(0.95, 0.8 * density):
                side = rnd.choice([-1, 1])
                spots.append((x + side * rnd.uniform(4, 20), y + rnd.uniform(-10, 10), rnd.uniform(*leaf_size) * (1 - 0.5 * t) * (0.72 if gen else 1), math.degrees(-ang) + 90 + side * rnd.uniform(25, 85)))
            if gen < 2 and rnd.random() < 0.13 and i > 1:
                grow(x, y, ang + rnd.choice([-1, 1]) * rnd.uniform(0.5, 1.0), length * rnd.uniform(0.3, 0.55), width * 0.6, gen + 1)
        if len(pts) > 1: draw.line(pts, fill=stem + (255,), width=max(1, int(width)), joint='curve')

    for k in range(shoots):
        grow(origin[0], origin[1] + rnd.uniform(-70, 70), math.radians(rnd.uniform(150, 212)), reach * rnd.uniform(0.35, 1.0), rnd.uniform(3, 5.5), 0)
    im = _with_shadow(stems)
    spots.sort(key=lambda sp: -sp[2])                         # small young leaves lie over the big ones
    for x, y, sz, rot in spots:
        put(im, rnd.choice(leaves), x, y, sz, rot + rnd.uniform(-20, 20), (4, 7, 5.0, 0.5), rnd.random() < 0.5)
    return im


def _with_shadow(layer, dx=3, dy=5, blur=3.5, strength=0.45):
    al = layer.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda p: int(p * strength))
    out = Image.new('RGBA', layer.size, (26, 16, 14, 0)); out.putalpha(al)
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0)); sh.alpha_composite(out.crop((0, 0, layer.width - dx, layer.height - dy)), (dx, dy))
    sh.alpha_composite(layer)
    return sh


def grass(seed, width=1400, height=170, y0=120, blades=1500, tall=(26, 96), greens=((0.20, 0.42, 0.13), (0.42, 0.66, 0.22), (0.62, 0.80, 0.34)), flowers=()):
    """A band of grass standing on the top of a wall; repeats sideways. flowers: (count, kind)."""
    rnd = random.Random(seed)
    SS = 2
    im = Image.new('RGBA', (width * SS, height * SS), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    lo, mid, hi = [np.array(g) for g in greens]
    order = sorted((rnd.random(), i) for i in range(blades))
    for depth, _ in order:                                # far blades first: darker, shorter
        x = rnd.uniform(0, width); h = rnd.uniform(*tall) * (0.55 + 0.45 * depth)
        lean = rnd.gauss(0, 0.22); w = rnd.uniform(1.6, 3.6)
        c = (lo * (1 - depth) + mid * depth) * rnd.uniform(0.85, 1.15)
        tip = (mid * (1 - depth) + hi * depth) * rnd.uniform(0.9, 1.1)
        base_y = y0 + rnd.uniform(-4, 14)
        for copy in (-width, 0, width):
            px = x + copy
            if not -60 < px < width + 60: continue
            n = 6; prev = None
            for k in range(n + 1):
                t = k / n
                cx = px + lean * h * t ** 1.8; cy = base_y - h * t
                ww = w * (1 - t) ** 0.8
                cc = tuple(int(255 * v) for v in np.clip(c * (1 - t) + tip * t, 0, 1)) + (255,)
                if prev: draw.polygon([(prev[0] - prev[2]) * SS, prev[1] * SS, (prev[0] + prev[2]) * SS, prev[1] * SS, (cx + ww) * SS, cy * SS, (cx - ww) * SS, cy * SS], fill=cc)
                prev = (cx, cy, ww)
    for count, kind in flowers:
        for _ in range(count):
            x, y = rnd.uniform(0, width), y0 - rnd.uniform(18, 62)
            r = rnd.uniform(5, 8.5)
            for copy in (-width, 0, width):
                px = x + copy
                if not -20 < px < width + 20: continue
                draw.line([px * SS, y * SS, (px + rnd.uniform(-3, 3)) * SS, (y0 + 6) * SS], fill=(70, 120, 50, 255), width=2)
                if kind == 'daisy':
                    for a in range(0, 360, 30):
                        ex, ey = px + math.cos(math.radians(a)) * r, y + math.sin(math.radians(a)) * r * 0.86
                        draw.ellipse([(ex - r * 0.36) * SS, (ey - r * 0.36) * SS, (ex + r * 0.36) * SS, (ey + r * 0.36) * SS], fill=(252, 252, 246, 255))
                    draw.ellipse([(px - r * 0.42) * SS, (y - r * 0.4) * SS, (px + r * 0.42) * SS, (y + r * 0.4) * SS], fill=(244, 196, 48, 255))
                else:
                    col = {'buttercup': (246, 208, 40, 255), 'poppy': (214, 52, 40, 255), 'cornflower': (72, 104, 204, 255)}[kind]
                    for a in range(0, 360, 72):
                        ex, ey = px + math.cos(math.radians(a)) * r * 0.55, y + math.sin(math.radians(a)) * r * 0.5
                        draw.ellipse([(ex - r * 0.55) * SS, (ey - r * 0.55) * SS, (ex + r * 0.55) * SS, (ey + r * 0.55) * SS], fill=col)
                    draw.ellipse([(px - r * 0.24) * SS, (y - r * 0.24) * SS, (px + r * 0.24) * SS, (y + r * 0.24) * SS], fill=(60, 44, 20, 255))
    im = im.resize((width, height), Image.LANCZOS)
    # the light catches the tops; the foot of the grass stands in its own shade
    arr = np.asarray(im, float) / 255
    yy = np.mgrid[0:height, 0:width][0]
    shade = 0.62 + 0.38 * smoothstep(y0 + 10, y0 - 60, yy)
    arr[..., :3] *= shade[..., None]
    return Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')
