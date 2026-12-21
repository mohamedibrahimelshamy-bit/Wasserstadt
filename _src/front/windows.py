# The house front, one window per tile. All tiles share the same bricks at their edges, so they fit together in any grid.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from toys import *
TW, TH, BW, BH = 2.4, 3.3, .3, .11  # tile, brick (rows: 30)
W, H0 = 1.52, 1.14; R = W/2; SILL = 1.02  # window: width, height of the straight part; radius of the arch; sill above the tile's bottom
def inside(x, z, m=0): return abs(x) < R+m and (SILL-m < z < SILL+H0 or (z >= SILL+H0 and x*x+(z-SILL-H0)**2 < (R+m)**2))
def mortar(m):  # the wall behind the bricks, with the opening left out
    n = 40; r = R+.09; arc = [(-r, SILL-.02)]+[(-r*math.cos(math.pi*k/n), SILL+H0+r*math.sin(math.pi*k/n)) for k in range(n+1)]+[(r, SILL-.02)]
    X, Z = TW*.7, TH*1.2; bm = bmesh.new(); V = lambda x, z: bm.verts.new((x, .03, z)); q = lambda *p: bm.faces.new([V(*c) for c in p])
    q((-X,-.6),(X,-.6),(X,SILL-.02),(-X,SILL-.02)); q((-X,SILL-.02),(-r,SILL-.02),(-r,SILL+H0),(-X,SILL+H0)); q((r,SILL-.02),(X,SILL-.02),(X,SILL+H0),(r,SILL+H0)); q((-X,SILL+H0),(-r,SILL+H0),(-r,Z),(-X,Z)); q((r,SILL+H0),(X,SILL+H0),(X,Z),(r,Z))
    for k in range(n): a, b = arc[k+1], arc[k+2]; q(a, b, (b[0], Z), (a[0], Z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); obj(bm, m, smooth=None)
def wall():
    rnd = random.Random(4); rows = round(TH/BH); cols = round(TW/BW); reds = ['#a5472f','#b4523a','#984028','#bd6044','#8d3b27','#ad4d35']
    B = [mat(c, .82, bump=.5, bscale=30) for c in reds]; mortar(mat('#b9a998', .95, bump=.6, bscale=50))
    tone = {(r, c): (rnd.randrange(6), rnd.uniform(-.006, .006)) for r in range(rows) for c in range(cols)}
    parts = {i: bmesh.new() for i in range(6)}
    for r in range(-2, rows+2):
        for c in range(-2, cols+3):
            x = -TW/2+(c+(.5 if r%2 else 0))*BW; z = (r+.5)*BH; i, dy = tone[(r%rows, c%cols)]; lo, hi = x-BW/2+.008, x+BW/2-.008
            if any(inside(px, z, .13) for px in (lo, hi, x)):  # cut the brick at the arch
                if all(inside(px, z, .13) for px in (lo, hi)): continue
                n = 24; ok = [lo+(hi-lo)*k/n for k in range(n+1) if not inside(lo+(hi-lo)*k/n, z, .13)]
                if len(ok) < 5: continue
                lo, hi = min(ok), max(ok)
                if any(inside(lo+(hi-lo)*k/6, z, .13) for k in range(7)): continue
            bm = parts[i]; g = bmesh.ops.create_cube(bm, size=1)['verts']; bmesh.ops.scale(bm, vec=(hi-lo, .1, BH-.016), verts=g); bmesh.ops.translate(bm, vec=((lo+hi)/2, dy, z), verts=g)
            bmesh.ops.bevel(bm, geom=list({e for v in g for e in v.link_edges}), offset=.008, segments=2, affect='EDGES')
    for i, bm in parts.items(): obj(bm, B[i], (0,0,0))
    n = 17
    for k in range(n):  # the arch: standing bricks
        a = math.pi*(k+.5)/n; o = box((.205, .13, math.pi*(R+.1)/n-.014), (0,0,0), B[(k*5)%6], .01); o.location = ((R+.105)*math.cos(a), -.02, SILL+H0+(R+.105)*math.sin(a)); o.rotation_euler = (0, -a, 0)
    for s in (-1, 1):
        for k in range(10): box((.12+.09*(k%2), .13, BH-.012), (s*(R+.06+.045*(k%2)), -.015, SILL+(k+.55)*H0/10.2), B[(k*3+s)%6], .01)
def arch_ring(r0, r1, y0, y1, m, h0=H0, sill=SILL):  # window frame
    pts = lambda r: [(-r, sill)]+[(r*-math.cos(math.pi*k/40), sill+h0+r*math.sin(math.pi*k/40)) for k in range(41)]+[(r, sill)]
    a, b = pts(r0), pts(r1); bm = bmesh.new(); V = [[bm.verts.new((x, y, z)) for x, z in p] for p, y in ((a, y0), (b, y0), (b, y1), (a, y1))]
    for q in range(4):
        for k in range(len(a)-1): bm.faces.new((V[q][k], V[q][k+1], V[(q+1)%4][k+1], V[(q+1)%4][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj(bm, m)
def room(paper, floor='#a8703f', depth=1.7, stripe=None, wain='#efe6d6'):
    w, z0, z1 = W+.5, SILL-.12, SILL+H0+R+.14; y0, y1 = .2, .2+depth; P = mat(paper, .9)
    box((w, .05, z1-z0), (0, y1, (z0+z1)/2), P, 0); [box((.05, depth, z1-z0), (s*w/2, (y0+y1)/2, (z0+z1)/2), P, 0) for s in (-1,1)]
    box((w, depth, .06), (0, (y0+y1)/2, z0), mat(floor, .55, bump=.2), 0); box((w, depth, .06), (0, (y0+y1)/2, z1), mat('#f3ece0', .9), 0)
    if stripe: [box((.05, .01, z1-z0), (-w/2+.1+k*.19, y1-.03, (z0+z1)/2), mat(stripe, .9), 0) for k in range(int(w/.19)+1)]
    if wain: box((w, .03, .42), (0, y1-.04, z0+.21), mat(wain, .6), .005); box((w, .06, .04), (0, y1-.05, z0+.43), mat(wain, .5), .01)
    arch_ring(R-.075, R+.02, .1, .17, mat('#f5efe2', .45, coat=.2)); arch_ring(R-.01, R+.14, .06, .3, mat('#e9dfce', .8))
    return z0+.03, y1
def outside(night, seed, plate=True, garland=True):
    box((W+.36, .34, .09), (0, -.1, SILL-.05), mat('#cfc6b8', .8, bump=.4), .015); snow(W+.4, .36, .085, (0, -.1, SILL-.012), seed=seed, droop=.02)
    if garland:
        for k in range(23):
            a = math.pi*k/22; r = R+.19; x, z = -r*math.cos(a), SILL+H0+r*math.sin(a); ball(.023, (x, -.13, z+.004*math.sin(k*3)), mat('#ffcf7d', .4, emit=26 if night else 7), seg=12)
        tube([(-(R+.19)*math.cos(math.pi*k/22), -.115, SILL+H0+(R+.19)*math.sin(math.pi*k/22)) for k in range(23)], .006, mat('#24452f', .7))
    if plate:
        box((2.0, .05, .6), (0, -.1, .44), mat('#fbf6ea', .3, coat=.6), .03, 4); snow(2.0, .13, .06, (0, -.1, .735), seed=seed+5)
        [cyl(.02, .02, (sx*.93, -.125, .44+sz*.23), mat('#b9b2a4', .3, metal=1), rot=(math.pi/2,0,0), seg=14) for sx in (-1,1) for sz in (-1,1)]
def light(night, warm=1):
    lamp('AREA', (0, .85, SILL+H0+R+.08), 44*warm if night else 26*warm, '#ffc488', .9); lamp('AREA', (0, .35, SILL+H0+.45), 7*warm, '#ffd9ae', .7, rot=(-.9,0,0))
    if night: lamp('AREA', (0, -.75, .98), 13, '#ffd9a0', 1.5, rot=(-.55,0,0), sizey=.1); world('#2f4a80', .8); lamp('SUN', (0,0,9), .9, '#9fbcff', .15, rot=(.75,-.45,0))
    else: world('#dfe9f7', .95); lamp('SUN', (0,0,9), 2.3, '#fff0db', .09, rot=(.72,-.62,0))
def table(z, y=.95, w=1.0, d=.5, h=.46, m='#c98d53'):
    box((w, d, .05), (0, y, z+h), mat(m, .45, bump=.1), .02); [box((.05,.05,h), (sx*(w/2-.07), y+sy*(d/2-.07), z+h/2), mat(m, .5), .01) for sx in (-1,1) for sy in (-1,1)]; return z+h+.025
def plant(loc, h=.4, pot='#c8643d', s=1, parent=None):
    g = group(loc, scale=s, parent=parent); lathe([(.07,0),(.09,.13),(.1,.135),(.1,.16),(.085,.16)], (0,0,0), mat(pot,.7), parent=g); random.seed(int(h*100))
    for k in range(13): a = k*2.4; r = .05+.012*k; tube([(0,0,.14),(r*.6*math.cos(a), r*.6*math.sin(a), .14+h*.6*(1-k*.03)),(r*1.3*math.cos(a), r*1.3*math.sin(a), .14+h*(1-k*.045))], .006, mat('#3f7a48',.6), parent=g); ball(.05, (r*1.4*math.cos(a), r*1.4*math.sin(a), .15+h*(1-k*.045)), mat(['#4d8f55','#3f7d49','#62a565'][k%3], .55), scale=(.8,.8,1.1), seg=14, parent=g)
def picture(loc, w, h, col, y): box((w, .03, h), (loc[0], y, loc[1]), mat('#7a4d2c', .5), .008); box((w-.07, .035, h-.07), (loc[0], y-.006, loc[1]), mat(col, .7), 0)
def pendant(x, y, z, col='#f3e3c1', on=True): cyl(.006, .5, (x,y,z), mat('#333333',.5)); lathe([(.17,0),(.15,.05),(.08,.13),(.03,.16)], (x,y,z-.12), mat(col,.5,coat=.3)); ball(.055, (x,y,z-.11), mat('#ffdf9e',.4,emit=22))
def cup(loc, col): lathe([(.035,0),(.05,.01),(.055,.08),(.048,.08),(.044,.02)], loc, mat(col,.35,coat=.4), seg=24); torus(.026, .008, (loc[0]+.066, loc[1], loc[2]+.045), mat(col,.35), rot=(math.pi/2,0,0))
def washer(loc, s=1, col='#fbfbf8', wash=('#C8463D','#4F82C0','#E2BE34')):
    g = group(loc, scale=s); box((.72,.6,.86), (0,0,.43), mat(col,.35,coat=.3), .04, 4, parent=g); box((.66,.02,.12), (0,-.302,.76), mat('#e4e8ea',.4), .01, parent=g); cyl(.045, .04, (.2,-.31,.76), mat('#c3cbd0',.3,metal=.6), parent=g, rot=(math.pi/2,0,0)); box((.17,.02,.05), (-.02,-.314,.76), mat('#6fd6a5',.4,emit=2.5), .005, parent=g); box((.16,.02,.08), (-.23,-.312,.76), mat('#f7f7f2',.4), .008, parent=g)
    torus(.235, .035, (0,-.31,.38), mat('#c9d1d6',.25,metal=.8), rot=(math.pi/2,0,0), parent=g); cyl(.22, .05, (0,-.27,.38), mat('#8fa6b3',.35), rot=(math.pi/2,0,0), parent=g)
    for k in range(9): a = k*.9; ball(.075, (.115*math.cos(a), -.33, .36+.1*math.sin(a)-.02), mat(wash[k%3], .85, bump=.6), scale=(1.1,.4,.8), parent=g, rot=(0,a,0), seg=18)
    o = ball(.215, (0,-.315,.38), mat('#e9f6ff', .04, alpha=.16, coat=1), scale=(1,.35,1), parent=g); return g
def radiator(loc, w=.8, h=.5, col='#f7f4ee'): [box((.075,.1,h), (loc[0]-w/2+.05+k*.1, loc[1], loc[2]+h/2+.05), mat(col,.35,coat=.3), .03, 4) for k in range(round(w/.1))]; tube([(loc[0]-w/2,loc[1],loc[2]+.12),(loc[0]+w/2,loc[1],loc[2]+.12)], .02, mat(col,.35)); cyl(.035,.09,(loc[0]+w/2+.0,loc[1],loc[2]+h),mat('#ffffff',.3),rot=(0,math.pi/2,0)); box((.09*round(w/.1)+.1,.16,.025),(loc[0],loc[1],loc[2]+h+.065),mat('#e8dcc8',.5),.01)
# ---- the scenes: each gets the floor height and the back wall
def s_broken(z, y):  # a caretaker on a ladder with a lamp that has gone out
    for s in (-1,1): tube([(.28+s*.15,.9,z),(.28+s*.11,1.05,z+1.0)], .022, mat('#d8a35a',.5))
    for k in range(4): box((.27-.02*k,.05,.03), (.28,.93+.036*k,z+.17+k*.21), mat('#d8a35a',.5), .008)
    neighbour((.28,.9,z+.62), .95, '#3f6ea5', 0, '#6b4a2f', beard='#8a5a34', arms=((20,20),(150,18)), hat=None, apron='#e2a83b'); cyl(.006,.3,(.62,.78,z+1.56),mat('#333333',.5)); lathe([(.15,0),(.13,.05),(.05,.13)],(.62,.78,z+1.44),mat('#d9d2c2',.6)); 
    neighbour((-.38,.62,z), .98, '#2E9A84', 4, '#1b1310', 'bun', arms=((150,10),(35,30)), rot=14); box((.4,.22,.2),(-.02,.42,z+.1),mat('#c0392b',.4,coat=.3),.02); torus(.07,.014,(-.02,.42,z+.23),mat('#333333',.4),rot=(math.pi/2,0,0)); tube([(.05,.36,z+.2),(.13,.33,z+.33)],.018,mat('#e2be34',.4)); tube([(-.12,.4,z+.2),(-.15,.36,z+.36)],.016,mat('#9aa3a8',.3,metal=1)); picture((-.55,z+1.25),.34,.28,'#8fb7a0',y-.05)
def s_bins(z, y):  # sorting the rubbish
    for k,(c,l) in enumerate((('#3b4a9c','#2d3a80'),('#e2a41f','#c98f16'),('#7a5230','#643f22'))):
        x=-.44+k*.44; lathe([(.13,0),(.15,.03),(.18,.4),(.185,.42)],(x,.5,z),mat(c,.45,coat=.2)); (k!=1) and lathe([(.19,0),(.195,.03),(.15,.075),(.02,.09)],(x,.5,z+.42),mat(l,.45,coat=.2))
    for k in range(4): a=k*1.7; box((.1,.07,.1),(0+.07*math.cos(a),.5+.06*math.sin(a),z+.44+.03*k),mat(['#f3f0e6','#d94f43','#64a6d8','#f1d56b'][k],.5),.015,rot=(a,.4,a))
    neighbour((.36,.98,z), 1.12, '#2E9A84', 2, '#20150f', 'short', arms=((30,55),(140,25)), rot=-8); tube([(.68,.80,z+1.1),(.72,.77,z+1.0),(.70,.76,z+.9)],.024,mat('#f1cf3f',.5)); tube([(.68,.80,z+1.1),(.62,.77,z+1.04)],.016,mat('#f1cf3f',.5)); tube([(.68,.80,z+1.1),(.76,.74,z+1.08)],.016,mat('#f1cf3f',.5))
    neighbour((-.3,.98,z), .8, '#E2BE34', 2, '#20150f', 'bob', arms=((25,60),(25,60)), rot=10); box((.24,.03,.2),(-.27,.70,z+.42),mat('#c79a63',.8),.005,rot=(.2,0,.1)); plant((-.68,1.6,z+.44),.42); picture((.1,z+1.42),.42,.3,'#f0d9a0',y-.05)
def s_money(z, y):  # a radiator with a cat, a piggy bank
    radiator((-.32,1.52,z),.78,.52); cat((-.32,1.44,z+.59),'#55535a',rot=0,scale=1.05); t=table(z,.68,.95,.42,.42)
    P=mat('#f09aa8',.35,coat=.6); g=group((.0,.66,t),math.radians(-28),1.15); ball(.15,(0,0,.17),P,scale=(1.25,1,1),parent=g); cyl(.052,.05,(-.17,0,.18),P,rot=(0,-math.pi/2,0),parent=g); [cyl(.035,.07,(sx*.09,sy*.07,0),P,parent=g) for sx in(-1,1) for sy in(-1,1)]; [lathe([(.04,0),(.02,.04),(.002,.06)],(-.1,s*.07,.3),P,parent=g,seg=12) for s in(-1,1)]; [ball(.013,(-.155,s*.055,.215),mat('#2a1a18',.2),parent=g,seg=10) for s in(-1,1)]; [ball(.009,(-.222,s*.018,.18),mat('#b65b6b',.5),parent=g,seg=8) for s in(-1,1)]
    G=mat('#e9b93a',.25,metal=1); [cyl(.045,.014,(.32+.012*math.sin(k*2),.6,t+k*.015),G,.003) for k in range(6)]; [cyl(.045,.014,(.42,.68,t+k*.015),G,.003) for k in range(3)]; cyl(.05,.014,(.0,.655,t+.42),G,.003,rot=(math.pi/2,0,.3))
    neighbour((.46,1.12,z), 1.13, '#8E4FA0', 3, '#e8e3da', 'bun', glasses=True, scarf='#E8892B', arms=((20,40),(20,45)), rot=-12); pendant(.1,1.0,z+1.72)
def s_works(z, y):  # a washing machine and a small helper
    washer((.24,1.02,z),1.12); box((.3,.24,.16),(.42,.98,z+1.05),mat('#d9b98a',.9,bump=.8),.04); [ball(.09,(.36+k*.09,.98,z+1.15),mat(c,.9,bump=.6),scale=(1,1,.6)) for k,c in enumerate(('#C8463D','#f6efe2','#4F82C0'))]; lathe([(.05,0),(.055,.02),(.055,.14),(.025,.17),(.025,.2)],(.02,.95,z+.97),mat('#4fa3c7',.35,coat=.3))
    neighbour((-.46,.62,z), .84, '#D2378F', 1, '#5a321d', 'bob', arms=((70,40),(35,40)), rot=38); picture((-.5,z+1.2),.3,.36,'#e6d3ee',y-.05); [tube([(-.75+k*.3,1.5,z+1.62-.02*k),(-.6+k*.3,1.5,z+1.6)],.004,mat('#ddd',.5)) for k in range(0)]
def s_door(z, y):  # the post is looking for a door
    t=table(z,1.12,1.1,.5,.4); B=mat('#a9492f',.8,bump=.4); S=SNOW(); w=.11; L,D,Hh=.84,.4,.17  # the ring building as a small model on the table
    for (sx,sy,px,py) in ((L,w,0,D/2-w/2),(L,w,0,-D/2+w/2),(w,D,-L/2+w/2,0),(w,D,L/2-w/2,0),(w,.2,-.05,.08)): box((sx,sy,Hh),(px,1.12+py,t+Hh/2),B,.006); box((sx+.015,sy+.015,.035),(px,1.12+py,t+Hh+.012),S,.015)
    for k in range(9): box((.035,.01,.045),(-.36+k*.09,1.12-D/2-.003,t+.1),mat('#ffd98f',.5,emit=5),0)
    tree((.18,1.12,t),.34,lights=True); neighbour((-.36,.55,z), 1.08, '#E2BE34', 0, '#7a4a25', 'short', hat='#26457D', arms=((25,55),(155,20)), rot=16); box((.3,.24,.22),(.16,.44,z+.11),mat('#c89a62',.85,bump=.3),.012); box((.05,.245,.225),(.16,.44,z+.111),mat('#e8d3a4',.6),.004); box((.2,.17,.15),(.18,.45,z+.295),mat('#d3a873',.85,bump=.3),.012); pendant(.35,1.1,z+1.72)
def s_doctor(z, y):  # doctor, and a dog that is feeling better
    t=table(z,.92,.8,.46,.4,'#e9eef0'); F=mat('#8a5a34',.85,bump=.7,bscale=40); g=group((.16,.88,t),math.radians(-14),1.0); lathe([(.12,0),(.145,.05),(.13,.17),(.09,.28)],(0,0,0),F,parent=g,smooth=180); ball(.105,(0,-.03,.36),F,parent=g); ball(.055,(0,-.125,.335),mat('#f1e2cd',.85),scale=(1,1.1,.8),parent=g); ball(.021,(0,-.185,.352),mat('#1d1512',.25),parent=g,seg=14); [ball(.014,(s*.045,-.122,.39),mat('#1d1512',.2),parent=g,seg=12) for s in(-1,1)]; [ball(.05,(s*.1,-.02,.36),mat('#6b4226',.85),scale=(.5,.8,1.5),parent=g,rot=(0,s*-.35,0)) for s in(-1,1)]; torus(.092,.024,(0,-.005,.265),mat('#C8463D',.6),parent=g); box((.15,.05,.06),(0,-.13,.1),mat('#fbfbfb',.8),.02,parent=g)
    neighbour((-.42,.72,z), 1.12, '#fbfaf5', 4, '#1c1411', 'short', glasses=True, arms=((25,35),(62,30)), rot=16); tube([(-.52,.50,z+.68),(-.48,.46,z+.5),(-.4,.45,z+.5),(-.36,.49,z+.66)],.012,mat('#2d3a40',.4)); cyl(.03,.015,(-.44,.455,z+.44),mat('#aab4ba',.2,metal=1),rot=(math.pi/2,0,0)); box((.3,.03,.3),(.42,y-.05,z+1.25),mat('#fbfbf8',.5),.02); box((.19,.035,.06),(.42,y-.06,z+1.25),mat('#C8463D',.5),.006); box((.06,.035,.19),(.42,y-.06,z+1.25),mat('#C8463D',.5),.006); plant((.68,1.5,z+.44),.4)
def s_smart(z, y):  # a little camera, a lamp that switches itself on
    box((1.3,.3,.05),(0,1.35,z+.62),mat('#c98d53',.45,bump=.1),.015); [box((.05,.26,.6),(s*.58,1.35,z+.3),mat('#c98d53',.5),.01) for s in(-1,1)]; g=group((-.12,1.28,z+.645),scale=1.3); cyl(.07,.02,(0,0,0),mat('#fbfbf8',.35),parent=g); cyl(.014,.07,(0,0,.015),mat('#fbfbf8',.35),parent=g); ball(.085,(0,0,.15),mat('#fbfbf8',.3,coat=.5),parent=g); cyl(.052,.03,(0,-.06,.15),mat('#15191c',.1,coat=1),rot=(math.pi/2,0,0),parent=g); ball(.01,(.045,-.082,.19),mat('#58e08e',.4,emit=16),parent=g,seg=10)
    lathe([(.09,0),(.06,.03),(.02,.06),(.02,.26)],(.36,1.33,z+.645),mat('#8E4FA0',.4,coat=.3)); lathe([(.17,0),(.11,.2)],(.36,1.33,z+.86),mat('#ffe2a8',.6,emit=3.2)); [box((.05+.012*(k%2),.18,.26-.03*(k%3)),(-.55+k*.066,1.38,z+.775-.015*(k%3)),mat(c,.6),.006) for k,c in enumerate(('#C8463D','#E2BE34','#2E9A84','#4F82C0'))]
    neighbour((-.3,.6,z), .98, '#26457D', 5, '#2a1a12', 'short', arms=((25,60),(30,60)), rot=10); box((.15,.02,.26),(-.27,.30,z+.56),mat('#15191c',.2,coat=.6),.015,rot=(-.35,0,.15)); cat((.38,.45,z),'#5d5a58',rot=-20,scale=1.25,sleep=False)
def s_ask(z, y):  # two neighbours over coffee and cake
    t=table(z,.86,.62,.46,.42); neighbour((-.5,.88,z), 1.1, '#4F82C0', 1, '#c9c2b6', 'short', beard='#ded8cc', arms=((55,45),(20,30)), rot=52); neighbour((.5,.88,z), 1.06, '#E8892B', 4, '#17100d', 'bun', arms=((20,40),(130,30)), rot=-46); cup((-.17,.74,t),'#C8463D'); cup((.12,.73,t),'#2E9A84'); cyl(.14,.012,(0,.92,t),mat('#fbf7ee',.3,coat=.4)); cyl(.1,.07,(0,.92,t+.012),mat('#8a5230',.7,bump=.5)); lathe([(.103,0),(.1,.02),(.05,.03)],(0,.92,t+.08),mat('#fbf3e4',.5)); [ball(.018,(.065*math.cos(a),.92+.065*math.sin(a),t+.115),mat('#c0252f',.3,coat=.6),seg=12) for a in (0,1.05,2.1,3.14,4.2,5.2)]; pendant(0,.95,z+1.72,'#C8463D'); picture((-.5,z+1.32),.3,.24,'#bcd6e6',y-.05); picture((.5,z+1.36),.26,.32,'#f0d9a0',y-.05)
SC = {'broken':(s_broken,'#eab0a2',None),'bins':(s_bins,'#f0cf62',None),'money':(s_money,'#f4b777',None),'works':(s_works,'#b583c4','#a873b9'),'door':(s_door,'#7ca6d8',None),'doctor':(s_doctor,'#63bba7',None),'smart':(s_smart,'#e67db5',None),'ask':(s_ask,'#9db9dc','#8dabd2')}
if __name__ == '__main__':
    names, night, px, spp, thr = sys.argv[1].split(','), sys.argv[2] == 'night', int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    plain = len(sys.argv) > 6  # without snow and lights: what stands on the sill then comes from street.py
    if plain: snow = lambda *a, **k: None
    for n in names:
        reset(); f, paper, stripe = SC[n]; wall(); z, y = room(paper, stripe=stripe); f(z, y); outside(night, len(n)*3+ord(n[0]), garland=not plain); light(night)
        d = 9.0; cam = camera((0, -d, TH/2), (0, 0, TH/2), 50); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = cam.data.sensor_width*(d-.05)/TW
        render(f'out/win-{n}-{"plain-" if plain else ""}{"night" if night else "day"}.png', px, round(px*TH/TW), spp, exposure=.3 if night else 0, threads=thr)
