"""The dust of the night sky: the specks of coloured light that the reference pictures are full of.

Renders one tile that repeats seamlessly (every speck that crosses an edge comes back in on the
other side), used over the glows of the page (assets/css/site.css: --dust). Most specks are a single
pixel or two, white, ember, blue or green; a few are soft and a little larger; a handful are tiny
four-point glints; and three or four faint fibres lie across it, as on old film.
It is drawn at twice the size it is shown at, so it stays fine on sharp screens.

Usage: python3 _src/sky/dust.py assets/img/sky
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

N = 640  # shown at 320 CSS px
rng = np.random.default_rng(1873)
rgb = np.zeros((N, N, 3))
alpha = np.zeros((N, N))

# the colours of the specks, and how often each turns up
PALETTE = [
    ((1.00, 0.98, 0.94), 0.40),  # white
    ((1.00, 0.52, 0.24), 0.21),  # ember
    ((1.00, 0.33, 0.27), 0.07),  # red
    ((0.50, 0.66, 1.00), 0.19),  # blue
    ((0.52, 0.96, 0.60), 0.09),  # green
    ((1.00, 0.86, 0.50), 0.04),  # gold
]
colours = np.array([c for c, _ in PALETTE])
odds = np.array([w for _, w in PALETTE])
odds /= odds.sum()


def over(ys, xs, col, a):
    """Lays light of colour col with coverage a over the pixels (ys, xs), wrapping at the edges."""
    ys, xs = ys % N, xs % N
    a = np.clip(a, 0, 1)
    old = alpha[ys, xs]
    new = a + old * (1 - a)
    keep = new > 0
    for c in range(3):
        mixed = (col[c] * a + rgb[ys, xs, c] * old * (1 - a)) / np.where(keep, new, 1)
        rgb[ys, xs, c] = np.where(keep, mixed, rgb[ys, xs, c])
    alpha[ys, xs] = new


def speck(x, y, r, col, a):
    """A round speck of radius r (px) with a soft edge, at a point that need not sit on a pixel."""
    reach = int(np.ceil(r * 2.2)) + 1
    gy, gx = np.mgrid[-reach:reach + 1, -reach:reach + 1]
    cx, cy = int(np.floor(x)), int(np.floor(y))
    d = np.hypot(gx + cx + 0.5 - x, gy + cy + 0.5 - y)
    cover = a * np.clip(1.5 - d / max(r, 0.5), 0, 1) ** 1.6
    m = cover > 0.004
    over(gy[m] + cy, gx[m] + cx, col, cover[m])


def glint(x, y, size, col, a):
    """A tiny four-point star: a bright core and two thin rays that thin out to nothing."""
    speck(x, y, 1.1, col, a)
    for t in np.linspace(-1, 1, int(size * 4)):
        fade = (1 - abs(t)) ** 2.2
        speck(x + t * size, y, 0.55, col, a * 0.75 * fade)        # the long ray lies flat,
        speck(x, y + t * size * 0.72, 0.55, col, a * 0.7 * fade)  # the upright one is shorter


def fibre(x, y, length, a):
    """A fine hair lying across the frame, curving as it goes."""
    ang = rng.uniform(0, np.pi * 2)
    bend = rng.uniform(-0.006, 0.006)
    for _ in range(int(length * 2)):
        speck(x, y, 0.45, colours[0], a)
        x += np.cos(ang) * 0.5
        y += np.sin(ang) * 0.5
        ang += bend + rng.normal(0, 0.008)


def pick():
    return colours[rng.choice(len(colours), p=odds)]


for _ in range(520):  # pin-pricks
    speck(rng.uniform(0, N), rng.uniform(0, N), rng.uniform(0.45, 0.95), pick(), rng.uniform(0.3, 0.95))
for _ in range(60):   # soft, a little larger
    speck(rng.uniform(0, N), rng.uniform(0, N), rng.uniform(1.2, 2.2), pick(), rng.uniform(0.18, 0.45))
for _ in range(7):    # tiny glints
    glint(rng.uniform(0, N), rng.uniform(0, N), rng.uniform(4, 8), colours[rng.choice([0, 0, 3, 5])], rng.uniform(0.6, 0.9))
for _ in range(4):    # fibres
    fibre(rng.uniform(0, N), rng.uniform(0, N), rng.uniform(30, 90), rng.uniform(0.05, 0.09))

out = Path(sys.argv[1] if len(sys.argv) > 1 else 'assets/img/sky')
out.mkdir(parents=True, exist_ok=True)
pixels = np.dstack([rgb, alpha[..., None]])
Image.fromarray(np.round(pixels * 255).astype(np.uint8), 'RGBA').save(out / 'dust.png', optimize=True)
print('dust.png', N, 'px')
