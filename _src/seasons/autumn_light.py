# Autumn: a low sun. Two pictures:
#   branches.webp  the shadow a tree's branches throw across a wall when the sun is low: a limb
#                  comes in from the side and splits into twigs with a few last leaves on them,
#                  stretched long and slanting by the low light, sharper where the wood is thick
#                  and close to the wall, softer at the fine twigs further off.
#   mist.webp      morning mist over the river, a band of it that repeats sideways.
# Shadows and mist have no surface of their own to look at, so they can be rendered convincingly
# where a leaf, drawn as an object, could not.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
from PIL import ImageDraw

OUT = sys.argv[1] + '/autumn'
os.makedirs(OUT, exist_ok=True)

# ---- the branches' shadow, drawn large and brought down, at the size it is shown (it is soft)
W, H, SS = 1100, 760, 3
rnd = random.Random(52)
wood = Image.new('L', (W * SS, H * SS), 0)    # thick, near: sharp shadow
twig = Image.new('L', (W * SS, H * SS), 0)    # thin, further off: softer
dw, dt = ImageDraw.Draw(wood), ImageDraw.Draw(twig)

def limb(x, y, ang, length, width, depth):
    pts, n = [(x, y)], max(4, int(length / 14))
    for _ in range(n):
        ang += rnd.gauss(0, 0.09)
        x += math.cos(ang) * length / n; y += math.sin(ang) * length / n
        pts.append((x, y))
    d = dw if width > 3.5 else dt
    for (x0, y0), (x1, y1), k in zip(pts, pts[1:], range(n)):
        w = width * (1 - 0.35 * k / n)
        d.line([(x0 * SS, y0 * SS), (x1 * SS, y1 * SS)], fill=255, width=max(1, int(w * SS)))
        d.ellipse([(x1 - w / 2) * SS, (y1 - w / 2) * SS, (x1 + w / 2) * SS, (y1 + w / 2) * SS], fill=255)
    if depth == 0 or width < 1.1:
        # a few last leaves hang on at the ends
        for _ in range(1 if rnd.random() < 0.35 else 0):
            lx, ly = x + rnd.gauss(0, 6), y + rnd.gauss(4, 5)
            a, b, t = rnd.uniform(5, 9), rnd.uniform(3, 5), rnd.uniform(0, math.pi)
            poly = [(lx + a * math.cos(s) * math.cos(t) - b * math.sin(s) * math.sin(t), ly + a * math.cos(s) * math.sin(t) + b * math.sin(s) * math.cos(t)) for s in np.linspace(0, 2 * math.pi, 14)]
            dt.polygon([(px * SS, py * SS) for px, py in poly], fill=255)
        return
    for k in range(rnd.randint(2, 3)):
        t = rnd.uniform(0.35, 1.0)
        bx, by = pts[int(t * n)]
        limb(bx, by, ang + rnd.choice((-1, 1)) * rnd.uniform(0.3, 0.75), length * rnd.uniform(0.5, 0.72), width * rnd.uniform(0.55, 0.7), depth - 1)
    limb(x, y, ang + rnd.gauss(0, 0.15), length * 0.6, width * 0.66, depth - 1)

limb(W + 40, 70, math.pi * 0.93, 520, 22, 6)       # from the right, reaching left and a little down
limb(W + 30, 330, math.pi * 1.04, 380, 12, 5)

def soft(im, r):
    a = np.asarray(im.resize((W, H), Image.LANCZOS), float) / 255
    return ndi.gaussian_filter(a, r)
shadow = np.clip(np.maximum(soft(wood, 1.6), soft(twig, 3.2) * 0.85), 0, 1)
shadow = np.clip(shadow * 1.15, 0, 1)
# the low sun lays it down long and slanting
im = Image.fromarray((shadow * 255).astype(np.uint8))
im = im.transform((W, H), Image.AFFINE, (0.82, 0.36, 0, 0, 1.0, 0), resample=Image.BICUBIC)
shadow = np.asarray(im, float) / 255
# it fades out before the picture ends, where the tree's shadow is lost in the shade of others
yy, xx = np.mgrid[0:H, 0:W]
shadow *= smoothstep(0, 220, xx) * smoothstep(H, H - 200, yy)
col = np.dstack([np.full((H, W), 0.22), np.full((H, W), 0.12), np.full((H, W), 0.07)])   # warm, as shade in low sun is
save_rgba(OUT + '/branches.webp', np.dstack([col, shadow]), quality=80, alpha_quality=70)

# ---- mist: soft banks of it, long and low, repeating sideways
rng = np.random.default_rng(53)
W, H = 1200, 300
m = fbm(H, W, (3, 9), 5, rng, pers=0.55)
m = smoothstep(0.38, 0.78, m) * (0.55 + 0.45 * fbm(H, W, (2, 5), 2, rng))
y = np.linspace(0, 1, H)[:, None]
m *= smoothstep(0.0, 0.35, y) * smoothstep(1.0, 0.6, y)          # a band, thinning at its edges
save_rgba(OUT + '/mist.webp', np.dstack([np.full((H, W), 0.97), np.full((H, W), 0.95), np.full((H, W), 0.92), m]), quality=78, alpha_quality=70)
