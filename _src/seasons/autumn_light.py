# Autumn: morning mist over the river.
#   mist.webp  a band of mist that repeats sideways; the page lays two of them over the photo and
#              lets them drift past each other.
# Mist has no surface of its own to look at, so it can be rendered convincingly where a leaf, drawn
# as an object, could not.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *

OUT = sys.argv[1] + '/autumn'
os.makedirs(OUT, exist_ok=True)

# ---- mist: soft banks of it, long and low, repeating sideways
rng = np.random.default_rng(53)
W, H = 1200, 300
m = fbm(H, W, (3, 9), 5, rng, pers=0.55)
m = smoothstep(0.38, 0.78, m) * (0.55 + 0.45 * fbm(H, W, (2, 5), 2, rng))
y = np.linspace(0, 1, H)[:, None]
m *= smoothstep(0.0, 0.35, y) * smoothstep(1.0, 0.6, y)          # a band, thinning at its edges
save_rgba(OUT + '/mist.webp', np.dstack([np.full((H, W), 0.97), np.full((H, W), 0.95), np.full((H, W), 0.92), m]), quality=78, alpha_quality=70)
