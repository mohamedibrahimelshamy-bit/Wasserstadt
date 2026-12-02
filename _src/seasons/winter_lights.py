# Fairy lights for the Christmas weeks: a wire in swags with warm-white bulbs. Two pictures, each
# with every other bulb lit, fade into each other on the page, so the string twinkles.
import sys, os

OUT = sys.argv[1] + '/winter'
W, H = 240, 36
f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
wire = '<path d="M0,3Q40,17 80,3T160,3T240,3" fill="none" stroke="#1f2a31" stroke-width="1.1" opacity=".85"/>'
spots = [(80 * k + 80 * t, 3 + 28 * t * (1 - t)) for k in range(3) for t in (0.1625, 0.5, 0.8375)]
glow = '<defs><radialGradient id="g"><stop offset="0" stop-color="#ffd98a" stop-opacity=".85"/><stop offset=".45" stop-color="#ffc45c" stop-opacity=".3"/><stop offset="1" stop-color="#ffc45c" stop-opacity="0"/></radialGradient></defs>'
os.makedirs(OUT, exist_ok=True)
for name, odd in (('a', 0), ('b', 1)):
    bulbs = ''
    for i, (x, y) in enumerate(spots):
        lit = i % 2 == odd
        if lit: bulbs += f'<circle cx="{f(x)}" cy="{f(y + 6)}" r="12" fill="url(#g)"/>'
        bulbs += f'<rect x="{f(x - 1.6)}" y="{f(y)}" width="3.2" height="3" rx=".8" fill="#1f2a31"/>'
        bulbs += f'<ellipse cx="{f(x)}" cy="{f(y + 6.4)}" rx="3" ry="4.2" fill="{"#fff3c9" if lit else "#b89658"}"{"" if lit else " opacity=\".75\""}/>'
    path = f'{OUT}/lights-{name}.svg'
    open(path, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{glow}{wire}{bulbs}</svg>\n')
    print(path)
