# Packs the pictures from landmarks.py for the site: <code>-turn.webp (24 pictures of one turn, 6 x 4) and <code>.webp (small).
#   python landmark_pictures.py <folder with the pictures> <assets/img/landmarks>
import sys, os
import numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1:3]; COLS, ROWS, PX = 6, 4, 480; os.makedirs(out, exist_ok=True); missing = []
for code in sorted({f.split('-')[0] for f in os.listdir(src) if f.endswith('.png')}):
    names = [os.path.join(src, f'{code}-{k:02d}.png') for k in range(COLS*ROWS)]; gone = [n for n in names if not os.path.exists(n)]
    if os.path.exists(names[0]):
        first = Image.open(names[0]).convert('RGBA'); first.resize((192, 192), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8, 60, 0)).save(os.path.join(out, f'{code}.webp'), quality=86, method=6)
    if os.path.exists(names[0]):  # they all stand on the same ground, so flat ones sit low in the round button: how far up is its middle?
        a = np.asarray(first.getchannel('A')) / 255.; rows = np.nonzero((a > .15).any(1))[0]; mass = (a.sum(1) * np.arange(len(a))).sum() / a.sum()
        print(f'{code}: lift: {round(100 * (((rows[0] + rows[-1] + 1) / 2 * .9 + mass * .1) / len(a) - .5))}')
    if gone: missing.append(f'{code} ({len(gone)})'); continue
    sheet = Image.new('RGBA', (COLS*PX, ROWS*PX))
    for k, n in enumerate(names): sheet.paste(Image.open(n).convert('RGBA').resize((PX, PX), Image.LANCZOS), (k%COLS*PX, k//COLS*PX))
    sheet.save(os.path.join(out, f'{code}-turn.webp'), quality=74, alpha_quality=88, method=6)
print('missing:', ', '.join(missing) or 'nothing')
