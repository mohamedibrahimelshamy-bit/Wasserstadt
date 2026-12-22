# A small toy set for Blender: bricks, snow, furniture and wooden neighbours.
import bpy, bmesh, math, random, sys, time
from mathutils import Vector, Matrix, noise
C = bpy.context
_m = {}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()
def lin(h):
    h = h.lstrip('#'); f = lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
    return tuple(f(int(h[i:i+2], 16)/255) for i in (0, 2, 4)) + (1,)
def mat(color, rough=.5, metal=0, emit=0, bump=0, bscale=60, sheen=0, coat=0, sss=0, var=0, trans=0, ior=1.45, alpha=1):
    k = (color, rough, metal, emit, bump, bscale, sheen, coat, sss, var, trans, ior, alpha)
    if k in _m: return _m[k]
    m = bpy.data.materials.new(str(len(_m))); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF'] if 'Principled BSDF' in t.nodes else next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    c = lin(color); I = b.inputs
    I['Base Color'].default_value = c; I['Roughness'].default_value = rough; I['Metallic'].default_value = metal
    I['Coat Weight'].default_value = coat; I['Sheen Weight'].default_value = sheen; I['Transmission Weight'].default_value = trans; I['IOR'].default_value = ior; I['Alpha'].default_value = alpha
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (.1, .06, .04); I['Subsurface Scale'].default_value = .3
    if emit: I['Emission Color'].default_value = c; I['Emission Strength'].default_value = emit
    if var:  # every object a slightly different shade
        o = t.nodes.new('ShaderNodeObjectInfo'); h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value = c
        r = t.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = 1-var; r.inputs['To Max'].default_value = 1+var*.6
        t.links.new(o.outputs['Random'], r.inputs['Value']); t.links.new(r.outputs['Result'], h.inputs['Value']); t.links.new(h.outputs['Color'], I['Base Color'])
    if bump:
        x = t.nodes.new('ShaderNodeTexCoord'); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bscale; n.inputs['Detail'].default_value = 4; u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .02
        t.links.new(x.outputs['Object'], n.inputs['Vector']); t.links.new(n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0], u.inputs['Height']); t.links.new(u.outputs['Normal'], I['Normal'])
    _m[k] = m; return m
def obj(bm, m, loc=(0,0,0), rot=(0,0,0), smooth=35, parent=None, sub=0):
    me = bpy.data.meshes.new('x'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('x', me); C.scene.collection.objects.link(o)
    me.materials.append(m); o.location = loc; o.rotation_euler = rot; o.parent = parent
    if smooth is not None: me.shade_smooth(); (smooth < 180) and me.set_sharp_from_angle(angle=math.radians(smooth))
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return o
def group(loc=(0,0,0), rot=0, scale=1, parent=None):
    e = bpy.data.objects.new('g', None); C.scene.collection.objects.link(e); e.location = loc; e.rotation_euler = (0,0,rot); e.scale = (scale,)*3; e.parent = parent; return e
def box(size, loc, m, bevel=.02, seg=3, **k):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size)*.49), segments=seg, affect='EDGES', profile=.5)
    return obj(bm, m, loc, **k)
def ball(r, loc, m, scale=(1,1,1), seg=32, **k):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2, radius=r); bmesh.ops.scale(bm, vec=scale, verts=bm.verts); return obj(bm, m, loc, smooth=180, **k)
def lathe(profile, loc, m, seg=40, smooth=40, **k):  # profile: [(radius, z)...] bottom to top
    bm = bmesh.new(); rings = []
    for r, z in profile: rings.append([bm.verts.new((max(r,1e-4)*math.cos(a), max(r,1e-4)*math.sin(a), z)) for a in (2*math.pi*i/seg for i in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i+1)%seg], b[(i+1)%seg], b[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); return obj(bm, m, loc, smooth=smooth, **k)
def cyl(r, h, loc, m, bevel=.01, seg=32, r2=None, **k):
    r2 = r if r2 is None else r2; b = min(bevel, r*.45, h*.45)
    return lathe([(r-b, 0), (r-b*.3, b*.3), (r, b), (r2, h-b), (r2-b*.3, h-b*.3), (r2-b, h)], loc, m, seg=seg, **k)
def tube(pts, r, m, loc=(0,0,0), closed=False, res=6, **k):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u = closed
    for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    s.resolution_u = 12; cu.materials.append(m); o = bpy.data.objects.new('t', cu); C.scene.collection.objects.link(o); o.location = loc; o.parent = k.get('parent'); o.rotation_euler = k.get('rot', (0,0,0)); return o
def torus(R, r, loc, m, rot=(0,0,0), **k):
    return tube([(R*math.cos(a), R*math.sin(a), 0) for a in (2*math.pi*i/12 for i in range(12))], r, m, loc, closed=True, rot=rot, **k)
SNOW = lambda: mat('#f4f8ff', .55, sss=.6, bump=.25, bscale=25)
def snow(w, d, h, loc, seed=0, parent=None, res=.035, lump=.35, rot=(0,0,0), droop=0):  # a soft cap of snow
    nx, ny = max(6, int(w/res)), max(5, int(d/res)); bm = bmesh.new(); g = []
    for i in range(nx+1):
        row = []
        for j in range(ny+1):
            x, y = i/nx*2-1, j/ny*2-1; e = (1-abs(x)**6)*(1-abs(y)**4); e = max(e, 0)**.5
            n = noise.noise(Vector((x*w*2.2+seed*7.3, y*d*2.2, seed)))*.6+noise.noise(Vector((x*w*6+seed, y*d*6, 3+seed)))*.25
            wob = 1+.06*noise.noise(Vector((x*w*3+seed, y*4, 9))); z = h*e*(1+lump*n)
            row.append(bm.verts.new((x*w/2*(1+.02*n), y*d/2*wob, z-(droop*(1-e)))))
        g.append(row)
    for i in range(nx):
        for j in range(ny): bm.faces.new((g[i][j], g[i+1][j], g[i+1][j+1], g[i][j+1]))
    return obj(bm, SNOW(), loc, rot, smooth=180, parent=parent)
def tree(loc, h=1.2, m='#23563a', snowy=True, lights=False, seed=0, parent=None, star=False):
    g = group(loc, parent=parent); cyl(h*.045, h*.2, (0,0,0), mat('#6b4327', .8), parent=g); random.seed(seed); n = 5
    for i in range(n):
        t = i/n; r = h*.31*(1-t*.82); z = h*(.14+t*.72); hh = h*.3*(1-t*.35)
        bm = bmesh.new(); seg = 44; rows = []
        for a, (rr, zz) in enumerate([(.2, .02), (1, -.02), (.97, .06), (.62, .42), (.28, .8), (.02, 1)]):
            rows.append([bm.verts.new((r*rr*(1+(.10*math.cos(k*math.pi)+.05*random.random() if a in (1,2) else 0))*math.cos(2*math.pi*k/seg), r*rr*(1+(.10*math.cos(k*math.pi) if a in (1,2) else 0))*math.sin(2*math.pi*k/seg), z+hh*zz-(.05*h*(1-t) if a in (1,2) else 0))) for k in range(seg)])
        for a, b in zip(rows, rows[1:]):
            for k in range(seg): bm.faces.new((a[k], a[(k+1)%seg], b[(k+1)%seg], b[k]))
        obj(bm, mat(m, .75, bump=.6, bscale=30), parent=g, smooth=50)
        if snowy:
            bm = bmesh.new(); rows = []
            for a, (rr, zz) in enumerate([(.9, .1), (.88, .17), (.6, .5), (.28, .87), (.02, 1.05)]):
                rows.append([bm.verts.new((r*rr*(1+(.17*noise.noise(Vector((k*.45, i*3+seed, a))) if a < 2 else 0))*math.cos(2*math.pi*k/seg), r*rr*(1+(.17*noise.noise(Vector((k*.45, i*3+seed, a))) if a < 2 else 0))*math.sin(2*math.pi*k/seg), z+hh*zz+(.06*h*noise.noise(Vector((k*.5, i+seed, 5))) if a < 2 else 0))) for k in range(seg)])
            for a, b in zip(rows, rows[1:]):
                for k in range(seg): bm.faces.new((a[k], a[(k+1)%seg], b[(k+1)%seg], b[k]))
            obj(bm, SNOW(), parent=g, smooth=180)
        if lights:
            cols = lights if isinstance(lights, (list, tuple)) else ['#ffd27a']
            for k in range(int(11*(1-t*.7))): a = k/(11*(1-t*.7))*6.283+i; ball(h*.016, (r*1.02*math.cos(a), r*1.02*math.sin(a), z+.0*h), mat(cols[k%len(cols)], .4, emit=14), seg=10, parent=g)
    if star: ball(h*.05, (0,0,h*1.02), mat('#ffd56b', .3, emit=9), parent=g)
    return g
SKIN = ['#f2c9a5', '#e0a878', '#a9704a', '#f6d7bd', '#7a4a30', '#d39a6b']
RIG = {}  # what can move: the name of a figure -> its joints (used by windows.py for the short films)
def joint(g, p, parts):  # a turning point at p for some parts of g, which stay where they are
    e = bpy.data.objects.new('j', None); C.scene.collection.objects.link(e); e.location = p; e.parent = g; e.rotation_mode = 'QUATERNION'
    for o in parts: o.parent = e; o.matrix_parent_inverse = Matrix.Translation(-Vector(p))
    return e
def reach(x, lift, fwd):  # the way an arm points: x is -1 (left in the picture) or 1
    a, f = math.radians(lift), math.radians(fwd); return Vector((x*math.sin(a)*math.cos(f), -math.sin(f), -math.cos(a)*math.cos(f)))
def neighbour(loc, h=1, coat='#C8463D', skin=0, hair='#4a2f20', style='short', hat=None, scarf=None, rot=0, parent=None, arms=((25,0),(25,0)), glasses=False, apron=None, smile=1, beard=None):
    """A wooden peg doll, looking towards -y. arms: ((lift, forward), (lift, forward)) in degrees, left and right."""
    g = group(loc, math.radians(rot), h, parent); S = mat(SKIN[skin] if isinstance(skin, int) else skin, .42, sss=.15, coat=.1); K = mat(coat, .55, bump=.12, bscale=40, coat=.05)
    lathe([(.17,0),(.195,.012),(.205,.05),(.2,.18),(.178,.34),(.145,.48),(.105,.565),(.05,.6)], (0,0,0), K, parent=g, smooth=60)
    body = set(g.children); ball(.185, (0,0,.735), S, parent=g); eyes = []
    for x in (-1, 1):
        eyes.append(ball(.017, (x*.062, -.172, .755), mat('#1d1613', .2), scale=(1,.6,1.25), seg=16, parent=g))
        ball(.034, (x*.108, -.146, .70), mat('#ef8f7c', .6), scale=(1,.3,.75), seg=16, parent=g, rot=(0,0,x*.62))
    ball(.02, (0,-.19,.722), S, seg=16, parent=g)
    if smile: tube([(-.042,-.178,.688), (0,-.188,.672), (.042,-.178,.688)], .0055, mat('#8c3b30', .5), parent=g)
    H = mat(hair, .6, bump=.5, bscale=35)
    if style != 'bald':
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=20, radius=.198)
        low = {'short': .02, 'bob': -.12, 'long': -.2, 'bun': .02}.get(style, .02)
        kill = [v for v in bm.verts if v.co.y < -.03 and v.co.z < .085+abs(v.co.x)*-.25 or v.co.z < low]
        bmesh.ops.delete(bm, geom=kill, context='VERTS'); o = obj(bm, H, (0,.008,.742), smooth=180, parent=g); s = o.modifiers.new('s','SOLIDIFY'); s.thickness = .02; s.offset = 1
    if style == 'bun': ball(.075, (0,.06,.955), H, parent=g)
    if beard: ball(.12, (0,-.095,.655), mat(beard, .8, bump=.8, bscale=25), scale=(1.05,.75,.8), parent=g); ball(.022, (0,-.2,.722), S, seg=16, parent=g)
    if glasses:
        for x in (-1, 1): torus(.043, .006, (x*.062,-.187,.755), mat('#2b2b2b', .3), rot=(math.pi/2,0,0), parent=g)
        tube([(-.02,-.192,.757),(0,-.196,.762),(.02,-.192,.757)], .005, mat('#2b2b2b', .3), parent=g)
    if hat:
        W = mat(hat, .9, bump=1, bscale=45, sheen=.5); lathe([(.196,.0),(.207,.03),(.2,.09),(.165,.17),(.1,.225),(.02,.245)], (0,.012,.79), W, parent=g, smooth=180, rot=(-.12,0,0)); torus(.198, .032, (0,.012,.81), mat('#f6efe2', .95, bump=1, bscale=45), parent=g, rot=(-.12,0,0)); ball(.058, (0,.045,1.055), mat('#f6efe2', .95, bump=1.5, bscale=40), parent=g)
    head = joint(g, (0,0,.61), [o for o in g.children if o not in body]); limbs = []
    if scarf:
        W = mat(scarf, .9, bump=1, bscale=45, sheen=.5); torus(.118, .045, (0,0,.575), W, parent=g); tube([(.07,-.12,.56),(.1,-.18,.47),(.095,-.205,.36)], .036, W, parent=g)
    if apron: lathe([(.172,.05),(.21,.06),(.207,.18),(.186,.33),(.17,.36)], (0,-.006,0), mat(apron, .7), parent=g, seg=40)
    for x, (lift, fwd) in zip((-1, 1), arms):
        d = reach(x, lift, fwd); p0 = Vector((x*.135, 0, .5)); p1 = p0+d*.13+Vector((x*.012,0,0)); p2 = p0+d*.27
        limbs.append((joint(g, p0, [tube([p0, p1, p2], .043, K, parent=g), ball(.05, p2+d*.02, S if not hat else mat(scarf or hat, .9, bump=.6), parent=g, seg=20)]), x, d))
    RIG[g.name] = {'head': head, 'arms': limbs, 'eyes': eyes}; return g
def cat(loc, col='#d98a3d', rot=0, scale=1, parent=None, sleep=True):
    g = group(loc, math.radians(rot), scale, parent); F = mat(col, .85, bump=.7, bscale=40, sheen=.4); W = mat('#fbf3e6', .85)
    if sleep:
        ball(.2, (0,0,.1), F, scale=(1.25,.8,.62), parent=g); body = set(g.children); ball(.105, (-.2,-.05,.13), F, scale=(1,.95,.88), parent=g)
        for x in (-1,1): lathe([(.036,0),(.02,.035),(.002,.07)], (-.2+x*.055,-.04,.2), F, parent=g, seg=12, rot=(0,x*.2,0))
        for x in (-1,1): tube([(-.2+x*.04-.018,-.148,.135),(-.2+x*.04,-.153,.127),(-.2+x*.04+.018,-.148,.135)], .004, mat('#2a1a12',.5), parent=g)
        ball(.012, (-.2,-.153,.112), mat('#e08a80',.5), parent=g, seg=10); head = joint(g, (-.12,-.02,.1), [o for o in g.children if o not in body]); tail = joint(g, (.22,0,.06), [tube([(.22,.0,.06),(.24,-.12,.05),(.1,-.19,.05),(-.05,-.17,.05)], .032, F, parent=g)]); eyes = []
    else:
        lathe([(.11,0),(.135,.05),(.12,.16),(.08,.27),(.05,.31)], (0,0,0), F, parent=g, smooth=180); [ball(.035, (x*.05,-.1,.02), W, parent=g, seg=14) for x in (-1,1)]; body = set(g.children); ball(.1, (0,-.02,.36), F, parent=g); eyes = []
        for x in (-1,1): lathe([(.036,0),(.02,.04),(.002,.075)], (x*.055,-.01,.43), F, parent=g, seg=12, rot=(0,x*.2,0)); eyes.append(ball(.013, (x*.038,-.108,.375), mat('#1c140f',.2), parent=g, seg=12))
        ball(.035, (0,-.1,.34), W, scale=(1.2,.7,.8), parent=g, seg=14); ball(.011, (0,-.128,.352), mat('#e08a80',.5), parent=g, seg=10); head = joint(g, (0,-.01,.29), [o for o in g.children if o not in body]); tail = joint(g, (.1,.05,.03), [tube([(.1,.05,.03),(.22,.02,.05),(.25,-.05,.16),(.2,-.03,.24)], .026, F, parent=g)])
    RIG[g.name] = {'head': head, 'tail': tail, 'eyes': eyes, 'arms': []}; return g
def lamp(kind, loc, energy, color='#ffb765', size=.3, rot=(0,0,0), sizey=None):
    l = bpy.data.lights.new('l', kind); l.energy = energy; l.color = lin(color)[:3]
    if kind == 'AREA': l.size = size; (sizey and (setattr(l, 'shape', 'RECTANGLE'), setattr(l, 'size_y', sizey)))
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l); C.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
def world(color, strength):
    w = bpy.data.worlds.new('w'); C.scene.world = w; w.use_nodes = True; b = next((n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), None); b.inputs[0].default_value = lin(color); b.inputs[1].default_value = strength; return w
def camera(loc, look, lens=50, ortho=None):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); C.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    C.scene.camera = o; return o
def render(path, w, h, samples=96, transparent=False, exposure=0, look='AgX - Medium High Contrast', threads=0, denoise=True):
    s = C.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02; s.cycles.use_denoising = denoise; s.cycles.max_bounces = 7; s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100; s.render.film_transparent = transparent; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure
    if threads: s.render.threads_mode = 'FIXED'; s.render.threads = threads
    s.render.use_persistent_data = True; s.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDERED', path, round(time.time()-t, 1), 's', flush=True)
# things that stand in the street
def bin_(x, y, col, z=.05, s=1, open_=False):
    g=group((x,y,z),scale=s); bm=bmesh.new(); 
    v=[bm.verts.new(p) for p in ((-.13,-.13,.04),(.13,-.13,.04),(.13,.13,.04),(-.13,.13,.04),(-.16,-.17,.46),(.16,-.17,.46),(.16,.16,.46),(-.16,.16,.46))]; [bm.faces.new([v[i] for i in q]) for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]; bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.02,segments=3,affect='EDGES'); obj(bm,mat('#3a3f42',.5,coat=.2),parent=g); box((.35,.37,.045),(0,0,.48),mat(col,.42,coat=.25),.02,parent=g); box((.3,.05,.03),(0,.19,.47),mat(col,.42),.012,parent=g); [cyl(.05,.03,(s_*.12,.15,.05),mat('#1f2224',.6),parent=g,rot=(0,math.pi/2,0)) for s_ in(-1,1)]; o=snow(.35,.36,.05,(0,0,.5),seed=x*3,parent=g); return g
def street_lamp(loc, h=1.7, on=True):
    G=mat('#24352f',.45,metal=.3); g=group(loc); lathe([(.09,0),(.07,.06),(.035,.12),(.025,.3),(.02,h-.2)],(0,0,0),G,parent=g); lathe([(.05,0),(.1,.03),(.12,.22),(.13,.23),(.02,.34)],(0,0,h-.2),mat('#ffe0a0',.3,emit=9 if on else .4),parent=g,seg=6,smooth=10); lathe([(.14,0),(.02,.12)],(0,0,h+.03),G,parent=g,seg=6,smooth=10); ball(.09,(0,0,h+.1),SNOW(),scale=(1.2,1.2,.6),parent=g); return g
def snowman(loc, s=1, rot=0):
    g=group(loc,math.radians(rot),s); S=SNOW(); ball(.24,(0,0,.2),S,scale=(1,1,.92),parent=g); ball(.17,(0,0,.5),S,parent=g); ball(.125,(0,0,.74),S,parent=g); lathe([(.026,0),(.002,.15)],(0,-.11,.735),mat('#ee7d2c',.6),parent=g,rot=(math.pi/2,0,0),seg=14); [ball(.014,(x*.045,-.115,.78),mat('#1b1b1b',.4),parent=g,seg=10) for x in(-1,1)]; [ball(.017,(0,-.168,.43+k*.09),mat('#1b1b1b',.4),parent=g,seg=10) for k in range(2)]; torus(.115,.035,(0,0,.625),mat('#C8463D',.9,bump=1,bscale=45),parent=g); tube([(.06,-.1,.61),(.09,-.17,.5)],.03,mat('#C8463D',.9,bump=1,bscale=45),parent=g); lathe([(.13,0),(.135,.015),(.085,.02),(.085,.16),(.02,.165)],(0,0,.83),mat('#2b2f33',.6),parent=g); [tube([(x*.15,0,.52),(x*.3,-.03,.62),(x*.37,-.03,.72)],.011,mat('#5d3f28',.8),parent=g) for x in(-1,1)]; return g
