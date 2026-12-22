# The windows come alive: every scene of windows.py as a film of four seconds with 60 pictures a second. Only what moves
# is rendered again; film_files.py puts it into the still picture. Every picture is rendered once, with the lights kept
# apart, and saved twice: mixed for the day and for the night.
#   python films.py <scenes> <px> <samples> <threads> [every nth, first, last]   ->   out/films/<scene>-<day or night>/<number>-<left>-<top>.png
#   python films.py <scenes> snow   ->   out/snow-<scene>.png, the snow on the sill alone: it lies in front of the film
import windows; from windows import *
def view(): d = 9.0; cam = camera((0, -d, TH/2), (0, 0, TH/2), 50); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = cam.data.sensor_width*(d-.05)/TW
if sys.argv[2] == 'snow':
    for n in sys.argv[1].split(','):
        reset(); caps = []; real = windows.snow; windows.snow = lambda *a, **k: caps.append(real(*a, **k)) or caps[-1]; outside(False, len(n)*3+ord(n[0]), garland=False); windows.snow = real; view(); world('#ffffff', 1)
        for o in C.scene.collection.objects: o.hide_render = o.type == 'MESH' and o is not caps[0]
        render(f'out/snow-{n}.png', 576, 792, 16, True, threads=1)
    sys.exit()
names, px, spp, thr = sys.argv[1].split(','), *map(int, sys.argv[2:5]); step, first, last = map(int, sys.argv[5:8]) if len(sys.argv) > 5 else (1, 0, 240)
windows.snow = lambda *a, **k: None; D = 9.0; ph = round(px*TH/TW); F = px/576
GLASS = [round(v*F) for v in (124, 108, 452, 548)]  # left, top, right, bottom in the picture
def seen(o):  # where a thing is in the picture
    for c in o.bound_box: v = o.matrix_world @ Vector(c); f = (D-.05)/(D+v.y)/TW*px; yield px/2+v.x*f, ph/2-(v.z-TH/2)*f
def lights():  # as light() in windows.py, day and night at once: what each light does goes into a group of its own
    groups = {'glow': (1, 1), 'ceiling': (26/35, 44/35), 'strip': (0, 1), 'sun': (1, 0), 'moon': (0, 1), 'sky': ([v*.95 for v in lin('#dfe9f7')[:3]], [v*.8 for v in lin('#2f4a80')[:3]])}
    for g in groups: C.view_layer.lightgroups.add(name=g)
    for o in C.scene.collection.objects: o.lightgroup = 'glow'  # lamps and other things that shine
    def add(g, *a, **k): lamp(*a, **k).lightgroup = g
    add('ceiling', 'AREA', (0, .85, SILL+H0+R+.08), 35, '#ffc488', .9); add('glow', 'AREA', (0, .35, SILL+H0+.45), 7, '#ffd9ae', .7, rot=(-.9,0,0)); add('strip', 'AREA', (0, -.75, .98), 13, '#ffd9a0', 1.5, rot=(-.55,0,0), sizey=.1)
    add('moon', 'SUN', (0,0,9), .9, '#9fbcff', .15, rot=(.75,-.45,0)); add('sun', 'SUN', (0,0,9), 2.3, '#fff0db', .09, rot=(.72,-.62,0)); world('#ffffff', 1).lightgroup = 'sky'
    return groups
def mixer(groups):  # the compositor: adds up the lights, takes the noise out, writes both pictures
    C.scene.render.engine = 'CYCLES'; C.scene.render.compositor_device = 'CPU'; v = C.view_layer; v.cycles.denoising_store_passes = True; t = bpy.data.node_groups.new('mix', 'CompositorNodeTree'); C.scene.compositing_node_group = t; C.scene.render.use_compositing = True; N = t.nodes; L = t.links; r = N.new('CompositorNodeRLayers'); r.scene = C.scene; files = []
    def blend(kind, a, b):
        m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = kind; I = [i for i in m.inputs if i.enabled]; I[0].default_value = 1; L.new(a, I[1])
        if isinstance(b, tuple): I[2].default_value = b
        else: L.new(b, I[2])
        return next(o for o in m.outputs if o.enabled)
    for i, name in enumerate(('day', 'night')):
        total = None
        for g, share in groups.items():
            k = share[i]
            if k == 0: continue
            k = [k]*3 if not isinstance(k, list) else k; k = [c*(2**.3 if i else 1) for c in k]; one = blend('MULTIPLY', r.outputs['Combined_'+g], (*k, 1)); total = blend('ADD', total, one) if total else one
        d = N.new('CompositorNodeDenoise'); L.new(total, d.inputs['Image']); L.new(r.outputs['Denoising Albedo'], d.inputs['Albedo']); L.new(r.outputs['Denoising Normal'], d.inputs['Normal'])
        f = N.new('CompositorNodeOutputFile'); f.file_output_items.new('RGBA', 'x'); f.format.media_type = 'IMAGE'; f.format.file_format = 'PNG'; f.format.color_mode = 'RGB'; L.new(d.outputs[0], f.inputs[0]); files.append((name, f))
    return files
for n in names:
    reset(); f, paper, stripe = SC[n]; wall(); z, y = room(paper, stripe=stripe); act = f(z, y); outside(False, len(n)*3+ord(n[0]), garland=False); files = mixer(lights()); shown = {}
    view()
    things = [o for o in C.scene.collection.objects if o.type in ('MESH', 'CURVE')]; act(0); C.view_layer.update(); rest = {o: (o.matrix_world.copy(), list(seen(o))) for o in things}; s = C.scene.render; s.use_crop_to_border = s.use_border = True
    for name, _ in files: os.makedirs(f'out/films/{n}-{name}', exist_ok=True)
    def shoot(k, box, samples):
        x0, y0, x1, y1 = box; s.border_min_x, s.border_max_x, s.border_min_y, s.border_max_y = (x0+.01)/px, (x1+.01)/px, 1-(y1-.01)/ph, 1-(y0-.01)/ph
        for name, f in files: f.directory = os.path.abspath(f'out/films/{n}-{name}'); f.file_name = f'part-{k:03d}-{x0}-{y0}-'
        render(f'out/films/{n}.png', px, ph, samples, threads=thr, denoise=False)
        for name, _ in files:
            d = f'out/films/{n}-{name}'
            for p in os.listdir(d):
                if p.startswith(f'part-{k:03d}-'): os.replace(f'{d}/{p}', f'{d}/{k:03d}-{x0}-{y0}.png')
    have = {int(p[:3]) for p in os.listdir(f'out/films/{n}-night') if p[:3].isdigit()}
    if first == 0 and 0 not in have: shoot(0, GLASS, max(spp, 64))  # the still picture
    for k in range(max(first, step), last, step):
        if k in have: continue
        lit = act(k/60); C.view_layer.update(); pts = []
        for o in things:
            if max(abs(a-b) for r, q in zip(o.matrix_world, rest[o][0]) for a, b in zip(r, q)) > 2e-4: pts += rest[o][1]+(list(seen(o)) if o.matrix_world.median_scale > .01 else [])
        if n == 'door': pts += [(px*.24, ph*.46), (px*.72, ph*.52)]  # its windows shine
        if not pts and not lit: continue
        x, y_ = zip(*pts) if pts else ((0,), (0,)); m = lambda v: int(v*F)  # with some room for the shadows, which fall downwards
        shoot(k, GLASS if lit else [max(GLASS[0], int(min(x))-m(20)), max(GLASS[1], int(min(y_))-m(14)), min(GLASS[2], int(max(x))+m(20)), min(GLASS[3], int(max(y_))+m(56))], spp)
    open(f'out/films/{n}-done-{first}-{last}-{step}', 'w').write(str(px))
