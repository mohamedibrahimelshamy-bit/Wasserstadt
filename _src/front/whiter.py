import numpy as np
from PIL import Image
def bright(im):  # snow by day: rendered a soft grey, but on a light page it has to be as white as the page
    a = np.asarray(im.convert('RGBA')).astype(float); c = a[..., :3]/255; top, low = c.max(-1), c.min(-1)
    step = lambda x, lo, hi: np.clip((x-lo)/(hi-lo), 0, 1)**2*(3-2*np.clip((x-lo)/(hi-lo), 0, 1))
    w = (step(top, .5, .78)*(1-step((top-low)/np.maximum(top, .01), .07, .2)))[..., None]
    a[..., :3] = 255*(c*(1-w)+(1-(1-c)**1.75)*w); out = Image.fromarray(a.clip(0, 255).astype('uint8')); return out if im.mode == 'RGBA' else out.convert('RGB')
