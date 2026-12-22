# Ten landmarks as wooden toys on a turntable, one for each language of the site (_data/languages.yml): they show up for
# a moment when somebody changes the language.   python landmarks.py <codes or all> <px> <samples> <threads> [first last]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from toys import *
FRAMES=108; cos,sin,pi=math.cos,math.sin,math.pi  # one turn: 1.8 seconds, 60 pictures a second
def turned(x,r=.22):  # how much of the turn is done: it starts softly and comes to rest slowly
    return x-r/pi*sin(pi*x/r) if x<r else x+(1-r)/pi*sin(pi*(x-r)/(1-r))
GOLD=lambda: mat('#e2b13c',.22,metal=1); ST=lambda c,**k: mat(c,.62,coat=.08,**k); GLASS=lambda: mat('#2f4358',.2,coat=.6); LEAF='#3f7d4a'
def foot(top='#8fb96a',rim='#8a5636'):  # the round wooden stand
    lathe([(1.27,-.17),(1.33,-.155),(1.345,-.10),(1.32,-.05),(1.27,-.03),(1.2,-.03)],(0,0,0),mat(rim,.4,coat=.35,bump=.1,bscale=9),seg=96,smooth=50); torus(1.325,.013,(0,0,-.1),GOLD())
    lathe([(1.24,-.06),(1.24,-.012),(1.225,0),(.01,0)],(0,0,0),mat(top,.75,bump=.25,bscale=30),seg=96)
def water(c='#4f9fb8'):
    bm=bmesh.new(); seg=96; rows=[]
    for t in range(1,31): r=1.23*t/30; rows.append([bm.verts.new((r*cos(2*pi*k/seg),r*sin(2*pi*k/seg),.016+.012*noise.noise(Vector((r*5*cos(2*pi*k/seg),r*9*sin(2*pi*k/seg),1)))*(t<30))) for k in range(seg)])
    for a,b in zip(rows,rows[1:]):
        for k in range(seg): bm.faces.new((a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]))
    c0=bm.verts.new((0,0,.016)); [bm.faces.new((c0,rows[0][k],rows[0][(k+1)%seg])) for k in range(seg)]; obj(bm,mat(c,.1,coat=1),smooth=180)
def prism(pts,h,loc,m,bevel=.012,**k):  # an outline seen from above, pulled up
    bm=bmesh.new(); a=[bm.verts.new((x,y,0)) for x,y in pts]; b=[bm.verts.new((x,y,h)) for x,y in pts]; n=len(pts); bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if bevel: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bevel,segments=2,affect='EDGES',profile=.5)
    return obj(bm,m,loc,**k)
def pyramid(w,h,loc,m,d=None,top=.0,n=4,**k):  # four sides (or n) up to a point
    d=d or w; bm=bmesh.new(); A=[]; B=[]
    for i in range(n): t=2*pi*(i+.5)/n; q=1/cos(pi/n)/2; A.append(bm.verts.new((w*q*cos(t),d*q*sin(t),0))); B.append(bm.verts.new((w*q*cos(t)*max(top,.004),d*q*sin(t)*max(top,.004),h)))
    bm.faces.new(A[::-1]); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
    return obj(bm,m,loc,smooth=None,**k)
def gable(w,d,h,loc,m,**k):  # a saddle roof, ridge along y
    bm=bmesh.new(); v=[bm.verts.new(p) for p in((-w/2,-d/2,0),(w/2,-d/2,0),(0,-d/2,h),(-w/2,d/2,0),(w/2,d/2,0),(0,d/2,h))]
    for f in((0,1,2),(5,4,3),(0,2,5,3),(1,4,5,2),(0,3,4,1)): bm.faces.new([v[i] for i in f])
    return obj(bm,m,loc,smooth=None,**k)
def arch(w,h,loc,m,depth=.02,rot=0,point=0,parent=None):  # a flat arch (window, door) facing -y; point: pointed instead of round
    bm=bmesh.new(); r=w/2; pts=[(-r,0),(r,0)]+[(r*cos(a)*(1 if not point else 1-.12*sin(a)),h-r+r*sin(a)*(1+point)) for a in(pi*i/14 for i in range(15))]
    a=[bm.verts.new((x,-depth/2,z)) for x,z in pts]; b=[bm.verts.new((x,depth/2,z)) for x,z in pts]; n=len(pts); bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return obj(bm,m,loc,(0,0,rot),smooth=30,parent=parent)
def around(n,r,f,start=0):
    for i in range(n): a=start+2*pi*i/n; f(r*cos(a),r*sin(a),a+pi/2,i)   # f(x, y, turn so that -y looks outwards, i)
def finial(loc,h=.12,parent=None): lathe([(.012,0),(.03,h*.25),(.012,h*.45),(.018,h*.6),(.001,h)],loc,GOLD(),parent=parent,seg=16)
def bush(loc,r=.07,c=LEAF): ball(r,loc,mat(c,.8,bump=.7,bscale=30),scale=(1,1,.85),seg=20)
def round_tree(x,y,h=.36,c=LEAF): cyl(h*.06,h*.5,(x,y,0),mat('#6b4327',.8)); ball(h*.3,(x,y,h*.68),mat(c,.8,bump=.7,bscale=25),seg=24); ball(h*.2,(x+h*.13,y-h*.08,h*.52),mat(c,.8,bump=.7,bscale=25),seg=20)
def cypress(x,y,h=.4): lathe([(.01,0),(h*.13,h*.12),(h*.15,h*.35),(h*.1,h*.7),(.004,h)],(x,y,0),mat('#2f6644',.8,bump=.7,bscale=30),seg=20,smooth=180)
def wave(x,y,c,skin,rot=0,h=.36,left=False,**k): neighbour((x,y,0),h,c,skin,rot=rot,arms=((150,12),(28,0)) if left else ((28,0),(150,12)),**k)

def en():
    foot('#8fb96a'); S=ST('#dcbc85'); D=ST('#c7a469'); R=ST('#4d5f63'); lathe([(.62,0),(.62,.02),(.6,.03),(.01,.03)],(0,.1,0),mat('#cfc6b6',.8)); g=group((0,.1,0),0,.93)
    box((.56,.56,.2),(0,0,.12),D,.02,parent=g); box((.48,.48,1.12),(0,0,.76),S,.012,parent=g)
    for s in range(4):
        q=group((0,0,0),s*pi/2,parent=g)
        for x in(-.225,-.09,.09,.225): box((.035 if abs(x)<.2 else .06,.03,1.1),(x,-.243,.77),D,.008,parent=q)
        for z in(.33,.56,.79,1.02): 
            for x in(-.155,0,.155): arch(.055,.16,(x,-.241,z),GLASS(),.012,point=.4,parent=q)
            box((.47,.02,.018),(0,-.243,z-.03),D,.004,parent=q)
        lathe([(.235,0),(.235,.02),(.01,.02)],(0,-.292,1.565),mat('#fffaf0',.3,coat=.5),rot=(pi/2,0,0),parent=q,seg=48); torus(.232,.016,(0,-.31,1.565),GOLD(),rot=(pi/2,0,0),parent=q)
        for k in range(12): a=k*pi/6; box((.012,.008,.04),(.19*sin(a),-.314,1.565+.19*cos(a)),mat('#22262b',.4),.002,parent=q,rot=(0,a,0))
        box((.018,.008,.17),(.0,-.32,1.565+.07),mat('#22262b',.3),.003,parent=q); box((.022,.008,.12),(.045,-.322,1.565-.025),mat('#22262b',.3),.003,parent=q,rot=(0,pi*.66,0))
        for x in(-.15,-.05,.05,.15): arch(.06,.15,(x,-.246,1.86),GLASS(),.014,point=.4,parent=q)
        box((.05,.05,.12),(-.28,-.28,1.92),D,.01,parent=q); pyramid(.06,.14,(-.28,-.28,1.98),GOLD(),parent=q)
    box((.60,.60,.52),(0,0,1.565),S,.02,parent=g); box((.64,.64,.04),(0,0,1.31),D,.012,parent=g); box((.64,.64,.04),(0,0,1.83),D,.012,parent=g); box((.50,.50,.2),(0,0,1.94),S,.012,parent=g); box((.56,.56,.03),(0,0,2.05),GOLD(),.008,parent=g)
    pyramid(.52,.24,(0,0,2.06),R,top=.56,parent=g); box((.25,.25,.09),(0,0,2.34),GOLD(),.01,parent=g); pyramid(.27,.36,(0,0,2.385),R,parent=g); finial((0,0,2.72),.14,parent=g)
    b=group((.80,-.42,.0),math.radians(62)); red=mat('#c8322b',.3,coat=.6)  # the red bus
    box((.62,.24,.36),(0,0,.26),red,.05,parent=b)
    for z in(.2,.35):
        for x in(-.21,-.07,.07,.21): [box((.105,.012,.085),(x,y,z),GLASS(),.01,parent=b) for y in(-.121,.121)]
        box((.012,.17,.085),(-.311,0,z),GLASS(),.01,parent=b); box((.012,.17,.085),(.311,0,z),GLASS(),.01,parent=b)
    box((.6,.246,.018),(0,0,.275),mat('#f6e9d0',.5),.004,parent=b)
    for x in(-.19,.19): cyl(.06,.26,(x,.13,.06),mat('#23201f',.6),parent=b,rot=(pi/2,0,0)); cyl(.028,.266,(x,.133,.06),mat('#d9d3c8',.4),parent=b,rot=(pi/2,0,0))
    p=group((-.62,-.62,0),.3); box((.2,.2,.42),(0,0,.21),red,.015,parent=p); box((.22,.22,.05),(0,0,.44),red,.02,parent=p)  # the telephone box
    for s in range(4): q=group((0,0,0),s*pi/2,parent=p); box((.14,.01,.28),(0,-.1,.21),mat('#dfeaf0',.2,coat=.5),.004,parent=q); [box((.15,.014,.01),(0,-.102,z),red,.002,parent=q) for z in(.12,.18,.24,.3)]; [box((.01,.014,.28),(x,-.102,.21),red,.002,parent=q) for x in(-.025,.025)]
    wave(-.28,-.92,'#4F82C0',0,-8,scarf='#E2BE34'); wave(.2,-.98,'#2E9A84',4,10,style='bun',hair='#1c1512',left=True); round_tree(-.85,.45,.5); round_tree(.62,.8,.42)

def de():
    foot('#d8cdb8'); S=ST('#e6cf9f'); D=ST('#d3b880'); cop=mat('#5f9d86',.45,metal=.3); g=group((0,.12,0)); box((2.02,.78,.06),(0,0,.03),D,.015,parent=g)
    for x in(-.9,-.54,-.18,.18,.54,.9):
        box((.05,.5,.92),(x,0,.52),S,.01,parent=g)
        for y in(-.29,.29): 
            cyl(.085,.05,(x,y,.06),D,parent=g); lathe([(.068,0),(.066,.5),(.056,.84)],(x,y,.1),S,parent=g,seg=28); cyl(.082,.035,(x,y,.93),D,parent=g); box((.18,.18,.035),(x,y,.985),D,.006,parent=g)
            for k in range(10): a=2*pi*k/10; tube([(x+.067*cos(a),y+.067*sin(a),.13),(x+.056*cos(a),y+.056*sin(a),.92)],.005,D,parent=g,res=1)
    box((2.0,.76,.1),(0,0,1.05),S,.012,parent=g)
    for k in range(17): [box((.05,.02,.07),(-.92+k*.115,y,1.13),D,.004,parent=g) for y in(-.375,.375)]
    box((2.0,.74,.08),(0,0,1.13),S,.008,parent=g); box((2.1,.86,.045),(0,0,1.195),D,.014,parent=g); box((1.9,.68,.14),(0,0,1.28),S,.012,parent=g); box((1.35,.62,.12),(0,0,1.4),S,.012,parent=g); box((.9,.62,.09),(0,0,1.5),D,.012,parent=g)
    for i,x in enumerate((-.24,-.08,.08,.24)):  # the four horses and the chariot
        h=group((x,-.17+abs(x)*.2,1.545),0,parent=g); ball(.062,(0,0,.17),cop,scale=(.8,1.6,.9),parent=h,seg=20); tube([(0,-.07,.19),(0,-.12,.27),(0,-.14,.31)],.03,cop,parent=h); ball(.032,(0,-.165,.315),cop,scale=(.8,1.6,.85),parent=h,seg=16); tube([(0,.09,.19),(0,.13,.14),(0,.13,.07)],.014,cop,parent=h)
        for a,b in((-.03,-.07),(.03,-.07),(-.03,.07),(.03,.07)): tube([(a,b,.14),(a,b-(.05 if b<0 and a*(1 if i%2 else -1)>0 else 0),.08),(a,b-(.02 if b<0 and a*(1 if i%2 else -1)>0 else 0),.0)],.012,cop,parent=h)
    box((.17,.15,.12),(0,.14,1.66),cop,.03,parent=g); [cyl(.075,.02,(x,.15,1.62),cop,parent=g,rot=(0,pi/2,0)) for x in(-.12,.10)]
    lathe([(.055,0),(.05,.12),(.035,.22),(.02,.26)],(0,.14,1.7),cop,parent=g,seg=20,smooth=180); ball(.036,(0,.13,1.98),cop,parent=g,seg=18)
    for s in(-1,1): 
        bm=bmesh.new(); v=[bm.verts.new(p) for p in((s*.02,.17,1.84),(s*.09,.2,2.02),(s*.15,.21,2.1),(s*.14,.21,1.95),(s*.09,.2,1.8),(s*.03,.17,1.74))]; bm.faces.new(v); w=obj(bm,cop,parent=g); m=w.modifiers.new('s','SOLIDIFY'); m.thickness=.02
    tube([(.05,.1,1.9),(.1,.02,1.95)],.012,cop,parent=g); cyl(.008,.34,(.1,.02,1.82),cop,parent=g); torus(.04,.009,(.1,.02,2.2),cop,parent=g,rot=(pi/2,0,0)); ball(.018,(.1,.02,2.2),cop,parent=g,seg=12)
    wave(-.42,-.82,'#C8463D',0,-6,hat='#26457D'); wave(.0,-.98,'#E2BE34',2,0,style='bob',hair='#2b1a12',left=True); wave(.42,-.86,'#4F82C0',3,8,hair='#c9c3bb',style='bun',glasses=True); round_tree(-1.0,.5,.44); round_tree(1.0,.5,.44,'#5d8f4a')

def tr():
    foot('#cbb79a'); S=ST('#d9c4a0',bump=.35,bscale=16); D=ST('#bfa57d'); g=group((0,.12,0)); lathe([(.50,0),(.47,.10),(.45,.12),(.43,1.24),(.45,1.26),(.45,1.3)],(0,0,0),S,parent=g,seg=64)
    for z,n in((.3,8),(.62,8),(.94,12)): around(n,.442 if z<.9 else .437,lambda x,y,a,i:(arch(.105,.2,(x,y,z),D,.03,a,parent=g),arch(.07,.165,(x*1.02,y*1.02,z+.012),GLASS(),.03,a,parent=g)),.2)
    for z in(.24,.56,.88,1.16): torus(.449-.012*z,.012,(0,0,z),D,parent=g)
    lathe([(.45,0),(.55,.05),(.56,.07),(.45,.07)],(0,0,1.26),D,parent=g,seg=64); torus(.55,.009,(0,0,1.44),mat('#3b3f45',.4),parent=g); around(36,.55,lambda x,y,a,i:cyl(.005,.12,(x,y,1.33),mat('#3b3f45',.4),parent=g,seg=6))
    lathe([(.40,0),(.40,.30),(.43,.32)],(0,0,1.32),S,parent=g,seg=64); around(12,.402,lambda x,y,a,i:(arch(.12,.23,(x,y,1.35),D,.03,a,parent=g),arch(.085,.195,(x*1.02,y*1.02,1.355),GLASS(),.03,a,parent=g)))
    lathe([(.47,0),(.48,.02),(.44,.06),(.30,.3),(.15,.55),(.035,.74),(.02,.76)],(0,0,1.64),ST('#5f7484'),parent=g,seg=64,smooth=60); around(16,1,lambda x,y,a,i:tube([(x*.452,y*.452,1.7),(x*.308,y*.308,1.94),(x*.155,y*.155,2.2)],.006,ST('#4d606f'),parent=g,res=1)); finial((0,0,2.39),.22,parent=g)
    for x,y,r,w,h,c in((-.82,.3,.5,.34,.5,'#e08f6f'),(-.72,-.18,.9,.3,.38,'#f0cf83'),(.82,.24,-.5,.34,.44,'#8fb9c9'),(.45,.86,-2.6,.34,.5,'#e5a3a0'),(-.4,.9,2.7,.36,.42,'#a9c08a')):  # the houses of Beyoğlu
        q=group((x,y,0),r); box((w,.3,h),(0,0,h/2),ST(c),.012,parent=q); gable(.33,w+.05,.13,(0,0,h),ST('#b5573a'),parent=q,rot=(0,0,pi/2)); 
        for k in(-1,1): [ (box((.075,.012,.1),(k*w*.24,s*.152,z),mat('#fff7e8',.5),.004,parent=q),box((.05,.014,.075),(k*w*.24,s*.154,z),GLASS(),.003,parent=q)) for z in(h*.42,h*.76) for s in(-1,1)]
        box((.07,.014,.13),(0,-.152,.065),mat('#6b3f27',.5),.004,parent=q)
    wave(-.24,-.92,'#2E9A84',1,-8,hair='#241812',beard='#241812'); wave(.2,-.96,'#C8463D',0,6,style='long',hair='#5a3520',left=True); cat((.56,-.78,0),'#e0913f',-20,.55,sleep=False); cat((-.68,-.72,0),'#8d8a86',30,.5)

def uk():
    foot('#93bd6b'); W=mat('#fbf8f1',.5,coat=.1); G=ST('#3f8f63'); Y=GOLD(); g=group((0,.15,0)); T=ST('#e8e2d2')
    box((1.62,1.0,.52),(0,.05,.26),W,.015,parent=g); box((1.2,1.06,.72),(0,.05,.36),W,.015,parent=g); box((1.68,1.06,.035),(0,.05,.525),T,.008,parent=g); box((1.25,1.12,.035),(0,.05,.73),T,.008,parent=g)
    pyramid(1.66,.12,(0,.05,.54),G,d=1.04,top=.6,parent=g); pyramid(1.23,.12,(0,.05,.745),G,d=1.1,top=.5,parent=g)
    for x,r in((-.4,.17),(0,.23),(.4,.17)): lathe([(r,0),(r,.6),(r*1.06,.62),(r*.6,.72),(.01,.78)],(x,-.48,0),W,parent=g,seg=40); lathe([(r*1.07,0),(r*.6,.12),(.01,.18)],(x,-.48,.615),G,parent=g,seg=40); [arch(.07,.24,(x+(r+.003)*sin(a),-.48-(r+.003)*cos(a),.25),GLASS(),.014,a,parent=g) for a in(-.65,0,.65)]
    for x in(-.7,.7): arch(.1,.24,(x,-.452,.18),GLASS(),.014,parent=g)
    for s in(-1,1): [arch(.1,.26,(s*.813,y,.16),GLASS(),.014,s*pi/2,parent=g) for y in(-.25,.05,.35)]
    [arch(.1,.3,(x,.582,.2),GLASS(),.014,pi,parent=g) for x in(-.42,-.14,.14,.42)]
    def dome(x,y,z,r,h,c):
        q=group((x,y,z),parent=g); lathe([(r,0),(r,h),(r*1.13,h+.015),(r*1.13,h+.04)],(0,0,0),W,parent=q,seg=36); around(8,r+.002,lambda a,b,t,i:arch(r*.36,h*.68,(a,b,h*.15),GLASS(),.012,t,parent=q)); z1=h+.04
        lathe([(r*1.1,0),(r*1.24,r*.32),(r*1.2,r*.62),(r*.86,r*1.0),(r*.42,r*1.28),(r*.24,r*1.42)],(0,0,z1),c,parent=q,seg=40,smooth=180); z2=z1+r*1.42; lathe([(r*.2,0),(r*.2,r*.32),(r*.27,r*.36),(r*.3,r*.55),(r*.1,r*.85),(.004,r*1.1)],(0,0,z2),Y,parent=q,seg=24,smooth=60); z3=z2+r*1.1; box((.012,.012,r*.7),(0,0,z3+r*.25),Y,.003,parent=q); box((r*.4,.012,.012),(0,0,z3+r*.36),Y,.003,parent=q)
    dome(0,.05,.82,.24,.32,Y); [dome(x,y,.74,.13,.24,G) for x,y in((-.4,-.3),(.4,-.3),(-.4,.4),(.4,.4))]; [dome(x,y,.58,.105,.17,G) for x,y in((-.7,-.28),(.7,-.28),(-.7,.38),(.7,.38))]
    for x,y,h in((-.86,-.62,.3),(-.74,-.76,.34),(-.95,-.45,.26),(.84,-.66,.32),(.95,-.48,.27)):  # sunflowers
        tube([(x,y,0),(x+.01,y,h*.6),(x,y-.01,h)],.009,mat('#4d8a44',.7)); f=group((x,y-.02,h),math.degrees(0)); cyl(.03,.025,(0,-.0,0),mat('#5a3517',.8),parent=f,rot=(pi/2,0,0)); [ball(.024,(.05*cos(a),-.01,.05*sin(a)),mat('#f3c02c',.5),scale=(1.2,.35,.7),parent=f,rot=(0,-a,0),seg=12) for a in(2*pi*k/10 for k in range(10))]; ball(.03,(x+.03,y,h*.45),mat('#4d8a44',.7),scale=(1.3,.6,.25),seg=12)
    wave(-.3,-.95,'#f6f0e4',0,-8,scarf='#c8322b',style='long',hair='#b98a4a'); wave(.18,-1.0,'#3f78c4',3,6,hair='#5a3d25',scarf='#f0c22f',left=True); wave(.52,-.88,'#E2BE34',0,14,h=.27,style='bob',hair='#8a5a30')

def ar():
    foot('#e9c98d'); 
    def pyr(x,y,w,h,r,cap=False):
        q=group((x,y,0),r); n=round(h/.052)
        for k in range(n): t=k/n; s=w*(1-t); box((s,s,h/n*1.02),(0,0,h*(k+.5)/n),mat('#e2bb78',.8,bump=.3,bscale=22) if not(cap and t>.8) else mat('#f6e7c8',.6),.006,seg=1,parent=q)
    pyr(.10,.26,1.42,1.2,.35,True); pyr(-.74,-.08,.70,.56,.5); pyr(.90,-.12,.42,.34,.2)
    def camel(x,y,r,s):
        q=group((x,y,0),r,s); c=mat('#c98f4e',.8,bump=.4,bscale=30); ball(.16,(0,0,.36),c,scale=(1.5,.8,.85),parent=q); ball(.09,(.0,0,.5),c,scale=(1.1,.8,1.1),parent=q); tube([(-.2,0,.38),(-.31,0,.40),(-.34,0,.52),(-.35,0,.62)],.045,c,parent=q); ball(.06,(-.4,0,.645),c,scale=(1.5,.9,.85),parent=q); [ball(.018,(-.33,k*.045,.70),c,parent=q,seg=10) for k in(-1,1)]; [ball(.01,(-.41,k*.052,.665),mat('#1d1613',.2),parent=q,seg=10) for k in(-1,1)]
        [tube([(a,b,.3),(a+.01,b,.15),(a,b,.02)],.026,c,parent=q) for a in(-.14,.14) for b in(-.06,.06)]; tube([(.22,0,.4),(.27,0,.3),(.26,0,.22)],.012,c,parent=q); box((.2,.27,.1),(0,0,.47),mat('#c8322b',.8,bump=.6),.04,parent=q); box((.1,.275,.102),(0,0,.472),mat('#E2BE34',.8,bump=.6),.03,parent=q); [ball(.018,(a,b*.138,.41),mat('#2E9A84',.7),parent=q,seg=10) for a in(-.07,0,.07) for b in(-1,1)]
    camel(.52,-.72,.25,.92)
    def palm(x,y,h,l=.05):
        tube([(x,y,0),(x+l*.4,y,h*.5),(x+l,y,h)],.028,mat('#8a5f38',.9,bump=1,bscale=40)); [tube([(x+l,y,h),(x+l+.13*cos(a),y+.13*sin(a),h+.06),(x+l+.25*cos(a),y+.25*sin(a),h-.05)],.017,mat('#3f8a4c',.7)) for a in(2*pi*k/9 for k in range(9))]; [ball(.022,(x+l+.04*cos(a),y+.04*sin(a),h-.045),mat('#a5532a',.4),seg=10) for a in(0,1.6,3.1,4.7)]
    palm(-.98,-.42,.66,-.05); palm(-.82,-.56,.5,.04); palm(1.02,.36,.6,.04); palm(-.7,.84,.55,.0)
    wave(-.42,-.92,'#2E9A84',1,-10,hair='#1d1410',beard='#1d1410'); wave(-.02,-1.02,'#D2378F',5,0,style='long',hair='#23140e',left=True)

def pl():
    foot('#cfc4b2'); B=mat('#b4553a',.75,bump=.4,bscale=24); S=ST('#ead9b8'); R=ST('#4f6b66'); g=group((0,.2,0)); L=ST('#6d4a3a')
    box((.86,1.3,.66),(0,.3,.33),B,.012,parent=g); gable(.98,1.34,.46,(0,.3,.66),ST('#a34a33'),parent=g); [arch(.09,.4,(s*.437,y,.16),GLASS(),.014,s*pi/2,.4,parent=g) for s in(-1,1) for y in(-.02,.2,.42,.64)]; [box((.05,.07,.6),(s*.45,y,.3),B,.01,parent=g) for s in(-1,1) for y in(.09,.31,.53,.75)]
    gable(.44,.06,.36,(0,-.36,.74),B,parent=g); arch(.24,.56,(0,-.356,.3),S,.03,point=.4,parent=g); arch(.18,.49,(0,-.362,.33),GLASS(),.036,point=.4,parent=g); box((.3,.16,.22),(0,-.42,.11),S,.02,parent=g); pyramid(.32,.12,(0,-.42,.22),R,d=.2,parent=g); arch(.13,.18,(0,-.505,0),mat('#5a331f',.6),.02,parent=g)
    for x,h,tall in((-.36,1.42,True),(.36,1.16,False)):
        q=group((x,-.22,0),parent=g); box((.38,.38,h),(0,0,h/2),B,.012,parent=q)
        for z in([.3,.58,.86,1.12,1.41] if tall else [.3,.58,.86,1.15]): box((.41,.41,.028),(0,0,z),S,.006,parent=q)
        for s in range(4):
            w=group((0,0,0),s*pi/2,parent=q); [ (arch(.07,.2,(k,-.192,z),S,.014,point=.3,parent=w),arch(.045,.17,(k,-.195,z+.01),GLASS(),.018,point=.3,parent=w)) for z in((.34,.62,.9,1.16) if tall else (.34,.62,.9)) for k in(-.085,.085)]; [box((.045,.03,h),(k,-.195,h/2),B,.008,parent=w) for k in(-.17,.17)]
        if tall:  # the trumpeter's tower with its crown
            prism([(.185*cos(a),.185*sin(a)) for a in(pi/8+k*pi/4 for k in range(8))],.2,(0,0,1.42),B,parent=q); around(8,.178,lambda a,b,t,i:arch(.055,.14,(a,b,1.45),GLASS(),.02,t,point=.3,parent=q),0); cyl(.2,.02,(0,0,1.62),S,parent=q,seg=8)
            pyramid(.3,.66,(0,0,1.64),R,n=8,parent=q); around(8,.185,lambda a,b,t,i:(cyl(.022,.1,(a,b,1.62),R,parent=q,seg=10),pyramid(.055,.16,(a,b,1.72),R,n=6,parent=q)),pi/8); torus(.075,.012,(0,0,1.99),GOLD(),parent=q); around(6,.078,lambda a,b,t,i:ball(.013,(a,b,2.015),GOLD(),parent=q,seg=8)); finial((0,0,2.28),.15,parent=q)
        else: 
            cyl(.16,.05,(0,0,1.16),S,parent=q); lathe([(.17,0),(.18,.07),(.15,.16),(.08,.22),(.065,.24)],(0,0,1.21),R,parent=q,seg=32,smooth=180); cyl(.055,.1,(0,0,1.45),S,parent=q); lathe([(.07,0),(.075,.04),(.04,.09),(.004,.18)],(0,0,1.55),R,parent=q,seg=24,smooth=180); finial((0,0,1.7),.12,parent=q); [lathe([(.035,0),(.04,.03),(.004,.13)],(a,b,1.17),R,parent=q,seg=12) for a in(-.16,.16) for b in(-.16,.16)]
    for x,y in((.62,-.72),(.72,-.6),(.86,-.68),(.78,-.8)): ball(.045,(x,y,.045),mat('#aab0b8',.6),scale=(.8,1.3,.8),seg=16); ball(.022,(x-.01,y-.055,.095),mat('#7f8790',.5),seg=12)  # the pigeons on the square
    wave(-.36,-.9,'#C8463D',0,-8,style='bob',hair='#c99a55',scarf='#f6efe2'); wave(.12,-1.0,'#26457D',3,4,hair='#7a5230',left=True); round_tree(-.92,.35,.5); round_tree(.92,.3,.44)
    c=group((-.84,-.52,0),.5); box((.24,.14,.12),(0,0,.17),mat('#2f6fa8',.4,coat=.4),.02,parent=c); [torus(.05,.01,(a,b,.055),mat('#3a2a20',.6),parent=c,rot=(pi/2,0,0)) for a in(-.08,.08) for b in(-.08,.08)]; box((.3,.2,.02),(0,0,.42),mat('#C8463D',.6),.008,parent=c); [cyl(.006,.2,(a,b,.22),GOLD(),parent=c,seg=6) for a in(-.11,.11) for b in(-.06,.06)]; [torus(.022,.009,(a,-.02,.245),mat('#b87333',.6),parent=c) for a in(-.06,0,.06)]  # obwarzanki

def ru():
    foot(); water('#5b8fb5'); I=ST('#7d8f94'); S=ST('#d9cfc0'); D=ST('#5b6b70')
    for s in(-1,1):
        box((.30,.62,.34),(s*.60,0,.17),S,.03); box((.34,.66,.05),(s*.60,0,.36),ST('#c4b8a6'),.012); g=group((s*.50,0,.40)); L=group((0,0,0),parent=g); L.rotation_euler=(0,s*math.radians(50),0)
        # the leaf that swings up: a deck with ribs under it and a railing with lanterns
        box((.48,.46,.05),(-s*.24,0,0),I,.012,parent=L); box((.48,.36,.02),(-s*.24,0,.03),D,.004,parent=L); [box((.45,.03,.09),(-s*.225,y,-.06),D,.008,parent=L) for y in(-.17,0,.17)]
        for y in(-.225,.225): tube([(-s*.02,y,.13),(-s*.47,y,.13)],.009,D,parent=L); [cyl(.006,.1,(-s*(.04+k*.085),y,.03),D,parent=L,seg=6) for k in range(6)]; [ (cyl(.008,.2,(-s*x,y,.03),D,parent=L,seg=8),ball(.026,(-s*x,y,.25),mat('#ffe3a0',.3,emit=3),parent=L,seg=12)) for x in(.15,.38)]
        box((.55,.46,.05),(s*.93,0,.40),I,.012); box((.55,.36,.02),(s*.93,0,.43),D,.004)
        bm=bmesh.new(); n=16; a=[]; 
        for y in(-.2,.2): a.append([bm.verts.new((s*(.75+.42*t/n),y,.12+.24*sin(pi/2*t/n)**.7*0+.24*(1-(1-t/n)**2)**.5)) for t in range(n+1)]+[bm.verts.new((s*1.17,y,.375)),bm.verts.new((s*.75,y,.375))])
        bm.faces.new(a[0]); bm.faces.new(a[1][::-1]); [bm.faces.new((a[0][i],a[1][i],a[1][(i+1)%len(a[0])],a[0][(i+1)%len(a[0])])) for i in range(len(a[0]))]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj(bm,D,smooth=40)
        for y in(-.225,.225): tube([(s*.66,y,.53),(s*1.19,y,.53)],.009,D); [cyl(.006,.1,(s*(.68+k*.085),y,.43),D,seg=6) for k in range(7)]; [(cyl(.008,.2,(s*x,y,.43),D,seg=8),ball(.026,(s*x,y,.65),mat('#ffe3a0',.3,emit=3),seg=12)) for x in(.72,1.05)]
    q=group((0,.72,0),0,1.12); lathe([(.42,0),(.42,.05),(.4,.07),(.01,.07)],(0,0,0),S,parent=q); Y=ST('#f1cf7a'); W=mat('#fbf6ea',.5)  # the Peter and Paul cathedral behind it
    box((.5,.3,.3),(0,.02,.2),Y,.01,parent=q); box((.54,.34,.025),(0,.02,.355),W,.006,parent=q); pyramid(.52,.1,(0,.02,.365),ST('#5c7f73'),d=.32,top=.5,parent=q); [arch(.06,.17,(x,-.133,.13),GLASS(),.012,parent=q) for x in(-.18,.18)]; [arch(.06,.17,(x,.173,.13),GLASS(),.012,pi,parent=q) for x in(-.18,0,.18)]
    box((.2,.2,.62),(0,-.05,.36),Y,.01,parent=q); [box((.23,.23,.022),(0,-.05,z),W,.005,parent=q) for z in(.4,.68)]; box((.15,.15,.2),(0,-.05,.78),Y,.008,parent=q); [arch(.06,.14,(0,-.05-(.101 if z<.6 else .077),z),GLASS(),.012,parent=q) for z in(.48,.71)]; lathe([(.09,0),(.085,.05),(.06,.12),(.05,.2),(.042,.22),(.006,.86)],(0,-.05,.88),GOLD(),parent=q,seg=24); box((.05,.008,.008),(0,-.05,1.8),GOLD(),.002,parent=q); box((.008,.008,.1),(0,-.05,1.78),GOLD(),.002,parent=q)
    b=group((0,-.42,.0),.0); W2=mat('#fffaf0',.35,coat=.4)  # a small ship that waits for the bridge
    prism([(-.16,.2),(-.16,-.12),(-.1,-.3),(0,-.4),(.1,-.3),(.16,-.12),(.16,.2)],.13,(0,0,-.02),mat('#26457D',.35,coat=.5),parent=b); prism([(-.15,.19),(-.15,-.12),(-.09,-.28),(0,-.37),(.09,-.28),(.15,-.12),(.15,.19)],.03,(0,0,.105),W2,parent=b); box((.2,.26,.13),(0,.04,.19),W2,.02,parent=b); box((.16,.14,.1),(0,.05,.3),W2,.02,parent=b); [box((.012,.05,.05),(s*.101,y,.2),GLASS(),.006,parent=b) for s in(-1,1) for y in(-.04,.04,.12)]; [box((.045,.012,.05),(x,-.021,.3),GLASS(),.006,parent=b) for x in(-.045,.045)]; cyl(.035,.13,(0,.09,.35),mat('#C8463D',.4),parent=b)
    neighbour((-.6,-.12,.385),.33,'#C8463D',0,style='bob',hair='#b07b3f',scarf='#f6efe2',rot=-6,arms=((150,12),(28,0))); neighbour((.6,-.12,.385),.33,'#2E9A84',3,hair='#4a2f20',rot=6,arms=((28,0),(150,12)))

def vi():
    foot(); water('#3fa394')
    def rock(x,y,w,h,seed):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=26,radius=1)
        for v in bm.verts:
            c=v.co.copy(); z=max(c.z,-.15); prof=(1-max(0,z)**3.2)**.5; a=math.atan2(c.y,c.x); q=(c.x**2+c.y**2)**.5 or 1; k=prof*(1+.16*noise.noise(Vector((cos(a)*1.6+seed,sin(a)*1.6,z*2.2+seed)))+.07*noise.noise(Vector((cos(a)*5+seed,sin(a)*5,z*7)))); v.co=(c.x/q*k*w*(1 if q>.02 else 0),c.y/q*k*w*.8*(1 if q>.02 else 0),(z+.0)*h*(1+.12*noise.noise(Vector((c.x*2+seed,c.y*2,1)))))
        obj(bm,mat('#a9aa9c',.85,bump=1,bscale=14),(x,y,0),smooth=60); rnd=random.Random(seed)
        for k in range(34):
            a=rnd.uniform(0,6.28); t=1-.75*rnd.random()**1.5 if k%4 else rnd.uniform(.8,1); r=w*(1-t**3.2)**.5*rnd.uniform(.75,1); ball(rnd.uniform(.03,.06)*(.7+1.1*t**4)*(w/.3)**.5,(x+r*cos(a),y+.8*r*sin(a),h*t*.97),mat(rnd.choice(['#3f8a4c','#5a9f4f','#2f7348']),.85,bump=.9,bscale=30),scale=(1.15,1.15,.85),seg=16)
    rock(-.52,.45,.36,1.75,1); rock(.12,.72,.30,1.25,4); rock(.72,.42,.33,1.5,7); rock(-.98,.05,.17,.75,9); rock(1.02,-.08,.14,.55,12)
    b=group((.0,-.22,-.01),-.32,1.12); w=mat('#7a4526',.55,coat=.2); bm=bmesh.new(); rows=[]  # the junk
    for t in range(13):
        u=t/12*2-1; ww=.17*(1-abs(u)**2.6)**.5+.012; zz=.17+.12*u*u*(1.25 if u>0 else .8); rows.append([bm.verts.new((u*.52,y*ww,z)) for y,z in((-1,zz),(-.86,zz*.45),(-.35,.0),(.35,.0),(.86,zz*.45),(1,zz))])
    for p,q in zip(rows,rows[1:]): [bm.faces.new((p[i],q[i],q[i+1],p[i+1])) for i in range(5)]
    [bm.faces.new((p[5],q[5],q[0],p[0])) for p,q in zip(rows,rows[1:])]; bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj(bm,w,parent=b,smooth=50); box((.26,.2,.12),(.24,0,.27),ST('#d8a060'),.02,parent=b); box((.32,.25,.025),(.24,0,.345),ST('#8a3b24'),.01,parent=b)
    for x,h,wd in((-.28,.78,.32),(.02,1.02,.42),(.36,.66,.24)):  # sails with battens
        cyl(.014,h+.12,(x,0,.15),w,parent=b,seg=10); bm=bmesh.new(); n=8; m=6; G=[]
        for i in range(n+1):
            t=i/n; l=-wd*.30*(1-.25*t); r=wd*.75*(1-t*.55)*(1+.25*sin(pi*t)); G.append([bm.verts.new((x+l+(r-l)*j/m,-.02-.07*sin(pi*j/m)*(1-.4*t),.3+(h-.12)*t+.05*(j/m)*t)) for j in range(m+1)])
        [bm.faces.new((G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j])) for i in range(n) for j in range(m)]; o=obj(bm,mat('#d9632f',.75,bump=.3,bscale=30),parent=b,smooth=180); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.008
        for i in range(0,n+1,1): t=i/n; l=-wd*.30*(1-.25*t); r=wd*.75*(1-t*.55)*(1+.25*sin(pi*t)); tube([(x+l+(r-l)*j/m,-.028-.07*sin(pi*j/m)*(1-.4*t),.3+(h-.12)*t+.05*(j/m)*t) for j in(0,3,6)],.007,ST('#8a3b24'),parent=b,res=2)
    def conical(x,y,z,s,c,skin,rot,left):
        neighbour((x,y,z),s,c,skin,rot=rot,style='long',hair='#17110e',arms=((150,12),(28,0)) if left else ((28,0),(150,12))); lathe([(.30,0),(.305,.008),(.02,.19),(.003,.2)],(x,y,z+s*.80),mat('#ecd9a4',.8,bump=.5,bscale=40),seg=40,smooth=60).scale=(s,)*3
    p=group((-.5,-.86,.0),.1); [cyl(.03,.42,(-.21,y,.03),mat('#c9a45c',.6),parent=p,rot=(0,pi/2,0),seg=12) for y in(-.09,-.03,.03,.09)]; conical(-.5,-.86,.055,.36,'#C8463D',5,-8,True)
    p=group((.5,-.86,.0),-.1); [cyl(.03,.42,(-.21,y,.03),mat('#c9a45c',.6),parent=p,rot=(0,pi/2,0),seg=12) for y in(-.09,-.03,.03,.09)]; conical(.5,-.86,.055,.36,'#E2BE34',0,8,False)

def hi():
    foot('#8fbd72'); W=mat('#fdf9f2',.35,coat=.25); T=mat('#eadfd0',.5); N=mat('#cdbba6',.5); g=group((0,.22,0)); box((1.72,1.5,.1),(0,0,.05),T,.015,parent=g); box((1.62,1.4,.03),(0,0,.11),W,.01,parent=g)
    q=.17; r=.46; prism([(-r+q,-r),(r-q,-r),(r,-r+q),(r,r-q),(r-q,r),(-r+q,r),(-r,r-q),(-r,-r+q)],.6,(0,0,.12),W,parent=g); prism([(x*1.03,y*1.03) for x,y in[(-r+q,-r),(r-q,-r),(r,-r+q),(r,r-q),(r-q,r),(-r+q,r),(-r,r-q),(-r,-r+q)]],.03,(0,0,.70),T,.006,parent=g)
    for s in range(4):
        w=group((0,0,0),s*pi/2,parent=g); box((.42,.03,.70),(0,-.462,.47),W,.008,parent=w); box((.45,.04,.025),(0,-.465,.82),T,.006,parent=w); arch(.28,.56,(0,-.478,.13),N,.014,point=.45,parent=w); arch(.23,.5,(0,-.482,.13),mat('#a9947f',.7),.016,point=.45,parent=w); arch(.09,.22,(0,-.488,.13),mat('#4a3a35',.6),.02,point=.45,parent=w); [cyl(.014,.76,(x,-.47,.12),W,parent=w,seg=10) for x in(-.215,.215)]; [ball(.02,(x,-.47,.9),W,parent=w,seg=10) for x in(-.215,.215)]
        c=group((0,0,0),s*pi/2+pi/4,parent=g); [(arch(.13,.22,(0,-.531,z),N,.014,point=.45,parent=c),arch(.095,.18,(0,-.536,z),mat('#a9947f',.7),.016,point=.45,parent=c)) for z in(.15,.43)]; [(arch(.1,.2,(x,-.455,z),N,.012,point=.45,parent=w)) for x in(-.25,.25) for z in(.16,.43)]
        a=pi/4+s*pi/2; x,y=.4*cos(a),.4*sin(a); around(6,.075,lambda p,v,t,i:cyl(.011,.12,(x+p,y+v,.73),W,parent=g,seg=8)); cyl(.1,.02,(x,y,.85),W,parent=g); lathe([(.088,0),(.1,.05),(.075,.11),(.02,.16),(.004,.18)],(x,y,.87),W,parent=g,seg=28,smooth=180); finial((x,y,1.04),.07,parent=g)
        X,Y=.76*(1 if cos(a)>0 else -1),.64*(1 if sin(a)>0 else -1); lathe([(.075,0),(.052,.88)],(X,Y,.11),W,parent=g,seg=24); [lathe([(.05,0),(.078,.02),(.078,.035),(.05,.035)],(X,Y,z),T,parent=g,seg=24) for z in(.4,.68,.96)]; around(6,.042,lambda p,v,t,i:cyl(.007,.08,(X+p,Y+v,1.0),W,parent=g,seg=6)); lathe([(.062,0),(.062,.012),(.055,.05),(.02,.1),(.004,.115)],(X,Y,1.08),W,parent=g,seg=24,smooth=60); finial((X,Y,1.18),.06,parent=g)
    lathe([(.29,0),(.28,.2),(.30,.215),(.30,.235)],(0,0,.72),W,parent=g,seg=48); lathe([(.285,0),(.335,.09),(.345,.17),(.315,.28),(.23,.39),(.12,.46),(.045,.505),(.03,.53)],(0,0,.955),W,parent=g,seg=64,smooth=180); lathe([(.06,0),(.09,-.012),(.02,.03)],(0,0,1.47),T,parent=g,seg=24); finial((0,0,1.485),.24,parent=g)
    box((.2,.62,.02),(0,-.86,.008),T,.006); box((.14,.56,.02),(0,-.86,.016),mat('#6fb7cf',.05,coat=1),.003); [cypress(x,y,.3) for x in(-.2,.2) for y in(-.68,-.9)]; [bush((x,y,.03),.045,'#4f9450') for x in(-.62,.62,-.5,.5) for y in(-.72,)]
    neighbour((-.44,-.95,0),.36,'#D2378F',5,style='long',hair='#17110e',scarf='#f3a72c',rot=-8,arms=((150,12),(28,0))); neighbour((.44,-.95,0),.36,'#2E9A84',2,hair='#17110e',beard='#17110e',rot=8,arms=((28,0),(150,12)))

def es():
    foot('#cdd3a4'); S=mat('#dcb27a',.75,bump=.5,bscale=18); D=mat('#c3945b',.75,bump=.5,bscale=18); g=group((0,.16,0)); K=mat('#59402c',.8)
    def tower(x,y,r,h,tip,col='#f3c02c',n=7):
        q=group((x,y,0),parent=g); prof=[(r,0),(r*1.0,h*.3),(r*.95,h*.55),(r*.75,h*.78),(r*.42,h*.93),(r*.2,h)]; lathe(prof,(0,0,0),S,parent=q,seg=28,smooth=60)
        def R(z):
            for (a,b),(c,d) in zip(prof,prof[1:]):
                if b<=z<=d: return a+(c-a)*(z-b)/(d-b)
            return r*.2
        for k in range(12): a=2*pi*k/12; tube([(R(z)*1.02*cos(a),R(z)*1.02*sin(a),z) for z in(h*.42,h*.55,h*.68,h*.8,h*.92)],r*.055,D,parent=q,res=1)
        rows=int(h*.5/.062)
        for i in range(rows):
            z=h*.42+i*.062
            for k in range(6): a=2*pi*(k*2+1+(i%2)*2*0)/12+(i%2)*pi/6*2; box((R(z)*.26,R(z)*.12,.032),(R(z)*.985*cos(a),R(z)*.985*sin(a),z),K,.003,seg=1,parent=q,rot=(0,0,a+pi/2))
        ball(r*.34,(0,0,h+r*.1),mat(col,.35,coat=.4),parent=q,seg=16); 
        if tip=='cross': box((.03,.03,.24),(0,0,h+.14),mat('#fbf3dc',.3,emit=.6),.006,parent=q); box((.15,.03,.03),(0,0,h+.18),mat('#fbf3dc',.3,emit=.6),.006,parent=q); box((.03,.15,.03),(0,0,h+.18),mat('#fbf3dc',.3,emit=.6),.006,parent=q)
        else: lathe([(r*.2,0),(r*.34,.03),(r*.1,.06),(r*.26,.09),(.004,.14)],(0,0,h+r*.3),mat(tip,.35,coat=.4),parent=q,seg=12)
    box((1.0,1.05,.52),(0,.08,.26),S,.03,parent=g); box((.8,.86,.3),(0,.08,.62),S,.03,parent=g)
    for x in(-.47,.47): [ (arch(.13,.34,(x*1.075,y,.1),D,.02,pi/2 if x>0 else -pi/2,.4,parent=g),arch(.09,.28,(x*1.08,y,.12),mat(c,.15,coat=.6,emit=.35),.024,pi/2 if x>0 else -pi/2,.4,parent=g)) for y,c in((-.2,'#4F82C0'),(.08,'#2E9A84'),(.36,'#e8892b'))]
    for s in(1,-1):
        f=group((0,.08 if s<0 else .08,0),0 if s>0 else pi,parent=g); [(gable(w,.1,h,(x,-.56,z),D,parent=f),arch(w*.55,z+h*.42,(x,-.612,0),K,.02,point=.5,parent=f)) for x,w,z,h in((-.31,.28,.24,.3),(0,.36,.32,.42),(.31,.28,.24,.3))]; box((.92,.08,.26),(0,-.55,.13),S,.02,parent=f); [ball(.05,(x,-.6,z),mat(c,.6),seg=12,parent=f) for x,z,c in((-.16,.52,'#5a9f4f'),(.16,.52,'#5a9f4f'),(0,.8,'#5a9f4f'))]
    for y in(-.42,.62): tower(-.36,y,.12,1.42,'#C8463D'); tower(-.13,y,.125,1.66,'#E8892B'); tower(.13,y,.125,1.66,'#E8892B'); tower(.36,y,.12,1.42,'#C8463D')
    tower(0,.1,.19,2.12,'cross','#fbf3dc'); [tower(x,y,.105,1.55,'#4F82C0','#fbf3dc') for x,y in((-.26,-.08),(.26,-.08),(-.26,.3),(.26,.3))]
    for x,y in((-.95,.2),(.95,.25),(-.8,-.45)): round_tree(x,y,.42,'#6aa04c')
    [ball(.03,(x,y,z),mat('#f08a24',.4),seg=12) for x,y,z in((-.84,-.56,.32),(-.72,-.52,.27),(-.9,-.5,.24))]
    wave(-.3,-.95,'#E8892B',1,-8,style='bun',hair='#241610'); wave(.14,-1.0,'#8E4FA0',0,4,hair='#3a2418',glasses=True,left=True); wave(.62,-.8,'#2E9A84',5,16,h=.27,style='bob',hair='#1c120d')

ALL=['de','en','tr','uk','ar','pl','ru','vi','hi','es']
if __name__=='__main__':
    codes=ALL if sys.argv[1]=='all' else sys.argv[1].split(','); px,spp,thr=map(int,sys.argv[2:5]); a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>6 else (0,1); os.makedirs('out/landmarks',exist_ok=True)
    for code in codes:
        reset(); globals()[code](); piv=bpy.data.objects.new('p',None); C.scene.collection.objects.link(piv)
        for o in list(C.scene.collection.objects):
            if o is not piv and o.parent is None: o.parent=piv
        world('#e9eef7',.95); lamp('SUN',(0,0,9),3.1,'#fff0db',.12,rot=(.80,-.35,.3)); lamp('AREA',(-4,-5,3),90,'#ffe2bd',3,rot=(1.15,0,-.68)); camera((0,-12,3.7),(0,0,1.07),130); START=math.radians({'ru':0}.get(code,-14))
        for k in range(a,b):
            to=f'out/landmarks/{code}-{k:03d}.png'
            if not os.path.exists(to): piv.rotation_euler=(0,0,START+2*pi*turned(k/FRAMES)); render(to,px,px,spp,True,threads=thr)
