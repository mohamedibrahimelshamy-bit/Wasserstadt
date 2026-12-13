# Helpers for rendering the seasons' pictures (assets/img/seasons): noise that repeats seamlessly,
# and saving. Everything is drawn at twice the size it is shown at. Needs Python with numpy, scipy
# and Pillow.
import sys, os, math
import numpy as np
from scipy import ndimage as ndi
from PIL import Image


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tnoise(h, w, cy, cx, rng):
    """Smooth noise in about [0, 1] that repeats seamlessly in both directions."""
    g = rng.random((max(1, int(cy)), max(1, int(cx))))
    z = ndi.zoom(g, (h / g.shape[0], w / g.shape[1]), order=3, mode='grid-wrap', grid_mode=True)
    return z[:h, :w]


def fbm(h, w, cells, octaves, rng, pers=0.5):
    acc, amp, tot = np.zeros((h, w)), 1.0, 0.0
    cy, cx = cells
    for _ in range(octaves):
        acc += amp * tnoise(h, w, cy, cx, rng)
        tot += amp; amp *= pers; cy *= 2; cx *= 2
    return acc / tot


def noise1(w, cells, octaves, rng, pers=0.5):
    """1-D periodic noise in about [0, 1]."""
    acc, amp, tot, c = np.zeros(w), 1.0, 0.0, cells
    for _ in range(octaves):
        g = rng.random(max(2, int(c)))
        acc += amp * ndi.zoom(g, w / len(g), order=3, mode='grid-wrap', grid_mode=True)[:w]
        tot += amp; amp *= pers; c *= 2
    return acc / tot


def save_rgba(path, rgba, quality=88, alpha_quality=92):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im = Image.fromarray(np.clip(rgba * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBA' if rgba.shape[2] == 4 else 'RGB')
    im.save(path, 'WEBP', quality=quality, alpha_quality=alpha_quality, method=6)
    print(path, im.size, os.path.getsize(path), 'bytes')
    return im
