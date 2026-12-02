# Autumn, spring and summer: leaves, petals, grass and creepers, rendered and composed.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flora import *

OUT = sys.argv[1]
SP = 150

# ---- autumn: fallen leaves everywhere, a wine-red creeper (Wilder Wein) on the wall
A = OUT + '/autumn'
kinds = [('maple', 'yellow'), ('maple', 'orange'), ('maple', 'red'), ('ovate', 'brown'), ('ovate', 'yellow'), ('ovate', 'orange'), ('maple', 'olive')]
leaves = [leaf(SP, shape, pal, 10 + i) for i, (shape, pal) in enumerate(kinds)]
for i, im in enumerate(leaves[:5]): save(f'{A}/leaf-{i + 1}.webp', im.resize((96, 96), Image.LANCZOS))
save(A + '/ledge.webp', ledge_strip(leaves, 3, 11, size=(64, 108), spread=(-20, 12), clumps=3))
save(A + '/bank.webp', bank(leaves, 4, 190, size=(60, 118), depth=(-40, 34)))
save(A + '/arch-wide.webp', arch_scatter(leaves, 5, 1800, 292, 46, (70, 120), 60, smax=0.42))
save(A + '/arch-tall.webp', arch_scatter(leaves, 6, 1200, 288, 30, (56, 96), 48, smax=0.5))
save(A + '/cap-1.webp', arch_scatter(leaves, 7, 220, 110, 3, (58, 80), 34, smax=0.5, shadow=(2, 4, 3.0, 0.4)))
save(A + '/cap-2.webp', arch_scatter(leaves, 8, 220, 110, 4, (48, 72), 32, smax=0.6, shadow=(2, 4, 3.0, 0.4)))
wine = [leaf(SP, 'creeper', pal, 30 + i) for i, pal in enumerate(['wine', 'wine', 'red', 'orange', 'wine'])]
save(A + '/creeper.webp', vine(wine, 9, density=1.0), quality=84)

# ---- spring: blossom petals, young creeper shoots, a strip of fresh grass with daisies
P = OUT + '/spring'
petals = [petal(64, 40 + i, t) for i, t in enumerate([(1.0, 0.78, 0.86), (1.0, 0.84, 0.90), (0.99, 0.72, 0.82), (1.0, 0.90, 0.93)])]
for i, im in enumerate(petals[:3]): save(f'{P}/petal-{i + 1}.webp', im.resize((48, 48), Image.LANCZOS))
save(P + '/ledge.webp', ledge_strip(petals, 13, 54, size=(24, 42), spread=(-12, 10), shadow=(2, 3, 2.2, 0.3), clumps=5))
save(P + '/arch-wide.webp', arch_scatter(petals, 15, 1800, 292, 150, (26, 46), 40, smax=0.42, shadow=(2, 3, 2.2, 0.3)))
save(P + '/arch-tall.webp', arch_scatter(petals, 16, 1200, 288, 100, (22, 38), 34, smax=0.5, shadow=(2, 3, 2.2, 0.3)))
save(P + '/cap-1.webp', arch_scatter(petals, 17, 220, 110, 9, (26, 40), 24, smax=0.6, shadow=(1, 2, 1.6, 0.3)))
save(P + '/cap-2.webp', arch_scatter(petals, 18, 220, 110, 7, (26, 42), 24, smax=0.6, shadow=(1, 2, 1.6, 0.3)))
g = grass(19, blades=1700, tall=(24, 78), greens=((0.24, 0.48, 0.14), (0.46, 0.72, 0.24), (0.68, 0.86, 0.38)), flowers=((26, 'daisy'), (7, 'buttercup')))
for sp, x, y, sz in [(random.Random(20 + k).choice(petals), random.Random(50 + k).uniform(0, 1400), random.Random(80 + k).uniform(96, 128), 30) for k in range(46)]:
    put(g, sp, x, y, sz, random.Random(x).uniform(0, 360), (1, 2, 1.6, 0.25), wrap=1400)
save(P + '/bank.webp', g)
young = [leaf(SP, 'creeper', 'spring', 60 + i) for i in range(4)]
save(P + '/creeper.webp', vine(young, 21, shoots=6, density=0.6, stem=(86, 96, 50), leaf_size=(32, 66)), quality=84)

# ---- summer: tall grass with poppies and cornflowers, ivy in full leaf, and leaf shade
U = OUT + '/summer'
g = grass(23, blades=2300, tall=(34, 112), greens=((0.16, 0.38, 0.10), (0.36, 0.60, 0.18), (0.60, 0.76, 0.30)), flowers=((12, 'poppy'), (12, 'cornflower'), (14, 'buttercup'), (10, 'daisy')))
save(U + '/bank.webp', g)
ivy = [leaf(SP, 'creeper', 'green', 70 + i) for i in range(5)]
save(U + '/creeper.webp', vine(ivy, 24, shoots=9, density=1.2, stem=(52, 44, 30), leaf_size=(58, 112)), quality=84)
# the shade of leaves overhead, as a picture that repeats: soft-edged, with flecks of sun between
rng = np.random.default_rng(25)
n = fbm(1024, 1024, (7, 7), 4, rng)
gaps = smoothstep(0.50, 0.60, n) * (0.65 + 0.35 * smoothstep(0.3, 0.7, fbm(1024, 1024, (3, 3), 2, rng)))
shade = ndi.gaussian_filter(1 - gaps, 11, mode='wrap')
rgba = np.dstack([np.full((1024, 1024), 0.16), np.full((1024, 1024), 0.10), np.full((1024, 1024), 0.09), shade * 0.27])
save_rgba(U + '/dapple.webp', rgba, quality=70)
