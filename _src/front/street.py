# The street in front of the house (8 windows wide), the roof, and what stands on the window sills, for every season.
# python street.py ground|roof|sill winter|spring|summer|autumn day|night <pixels> <samples> <threads>
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from toys import *; import toys, windows as W
from windows import TW,BW,BH
def bare():  # no snow on anything
    G=lambda: mat('#24352f',.45,metal=.3); toys.SNOW=G; toys.snow=W.snow=globals().__setitem__('snow',lambda *a,**k: None) or (lambda *a,**k: None)
def wall(x0,x1,r0,r1,holes=()):  # rows r0..r1 (row 0 = lowest row of a window tile)
    rnd=random.Random(9); reds=['#a5472f','#b4523a','#984028','#bd6044','#8d3b27','#ad4d35']; P=[bmesh.new() for _ in reds]; n=round(TW/BW)*4
    tone={(r,c):(rnd.randrange(6),rnd.uniform(-.006,.006)) for r in range(r0,r1) for c in range(n)}
    for r in range(r0,r1):
        z=(r+.5)*BH
        for c in range(round(x0/BW)-1,round(x1/BW)+2):
            x=(c+(.5 if r%2 else 0))*BW; lo,hi=x-BW/2+.008,x+BW/2-.008; m=16; ok=[lo+(hi-lo)*k/m for k in range(m+1) if not any(f(lo+(hi-lo)*k/m,z) for f in holes)]
            if len(ok)<5: continue
            lo,hi=min(ok),max(ok); i,dy=tone[(r,c%n)]; bm=P[i]; g=bmesh.ops.create_cube(bm,size=1)['verts']; bmesh.ops.scale(bm,vec=(hi-lo,.1,BH-.016),verts=g); bmesh.ops.translate(bm,vec=((lo+hi)/2,dy,z),verts=g); bmesh.ops.bevel(bm,geom=list({e for v in g for e in v.link_edges}),offset=.008,segments=2,affect='EDGES')
    for c,bm in zip(reds,P): obj(bm,mat(c,.82,bump=.5,bscale=30))
    box((x1-x0+2,.06,(r1-r0)*BH),(0,.06,(r0+r1)/2*BH),mat('#b9a998',.95,bump=.6,bscale=50),0)
def light(night):
    if night: world('#2f4a80',.8); lamp('SUN',(0,0,9),.9,'#9fbcff',.15,rot=(.75,-.45,0))
    else: world('#dfe9f7',.95); lamp('SUN',(0,0,9),2.3,'#fff0db',.09,rot=(.72,-.62,0))
def snowy_roof(night):
    wall(-TW*1.5,TW*1.5,0,5); T=mat('#d5cab9',.75,bump=.25); [box((TW*3,d,h),(0,y,z),T,.012) for d,h,y,z in((.24,.09,-.05,.60),(.36,.08,-.11,.68),(.5,.09,-.17,.76))]
    for k in range(-14,15): box((.09,.1,.08),(k*TW/9,-.1,.545),T,.01)
    per=lambda x,s: .5*math.sin(2*math.pi*x/TW+s)+.3*math.sin(4*math.pi*x/TW+2.1*s)+.2*math.sin(6*math.pi*x/TW+s*3.3)
    bm=bmesh.new(); nx,ny=300,30; g=[]
    for i in range(nx+1):
        x=-TW*1.5+TW*3*i/nx; row=[]
        for j in range(ny+1):
            t=j/ny; a=t*math.pi*.62; h=.24+.05*per(x,1); low=.055+.05*per(x*2,2.4) if abs(per(x*2,2.4))<2 else 0
            y=-.46-.02*per(x,.4)+.9*(1-math.cos(a))/(1-math.cos(math.pi*.62)); z=.80-low*max(0,1-t*6)+h*math.sin(min(a,math.pi/2)); row.append(bm.verts.new((x,y,z)))
        g.append(row)
    for i in range(nx):
        for j in range(ny): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    obj(bm,SNOW(),smooth=180)
    for k in range(-18,19):  # icicles, the same in every tile
        i=k%12; L=[.12,.05,.16,.08,.0,.1,.19,.06,.0,.13,.07,.15][i]; x=k*TW/12+[.02,-.03,.0,.04,0,-.02,.03,0,0,-.04,.02,0][i]
        if L: lathe([(.001,-L),(.012,-L*.5),(.024,0),(.01,.02)],(x,-.43,.735),mat('#e4f2ff',.06,alpha=.55,coat=1),seg=12)
    n=10
    for k in range(-n*2,n*2+1): x=k*TW/n; ball(.026,(x,-.27,.60-.05*abs(math.sin(math.pi*k/2+.0))),mat(['#ffcf7d','#ffcf7d'][k%2],.4,emit=26 if night else 8),seg=12)
def door(x, y, z=0, w=.62, h=1.02, col='#2b5a49', season='winter'):
    F=mat('#e9dfce',.8); r=w/2; W.arch_ring(r,r+.09,y-.07,y+.05,F,h0=h-r,sill=z); o=bpy.context.scene.collection.objects[-1]; o.location.x=x
    bm=bmesh.new(); pts=[(-r,z)]+[(-r*math.cos(math.pi*k/30),z+h-r+r*math.sin(math.pi*k/30)) for k in range(31)]+[(r,z)]; f=bm.faces.new([bm.verts.new((a,y+.02,b)) for a,b in pts]); obj(bm,mat(col,.4,coat=.3),(x,0,0),smooth=None)
    for s in(-1,1): box((w*.36,.03,h*.34),(x+s*w*.22,y,z+h*.24),mat(col,.35,coat=.4),.02); box((w*.36,.03,h*.24),(x+s*w*.22,y,z+h*.58),mat('#ffdc96',.3,emit=1.8),.01)
    box((.012,.035,h*.93),(x,y,z+h*.46),mat('#1c3a30',.5),0); ball(.022,(x+.045,y-.035,z+h*.43),mat('#e2b74c',.25,metal=1)); torus(.1,.032,(x-.0,y-.05,z+h*.72),mat('#2f6b45',.8,bump=1.5,bscale=30),rot=(math.pi/2,0,0)); [ball(.016 if season=='winter' else .024,(x+.1*math.cos(a),y-.085,z+h*.72+.1*math.sin(a)),mat(c,.35 if season=='winter' else .6,coat=.5 if season=='winter' else 0),scale=(1,1 if season=='winter' else .6,1),seg=10) for a,c in zip((0,1.2,2.4,3.6,4.9),{'winter':('#d3343a',)*5,'spring':('#f3b6cf','#fff6e8','#f3b6cf','#fff6e8','#e98bb0'),'summer':('#f2c230','#fff6e8','#f2c230','#f08a3c','#fff6e8'),'autumn':('#e8892b','#b5532a','#f2c230','#e8892b','#b5532a')}[season])]
    box((w+.5,.3,.07),(x,y-.15,z-.03),mat('#c9c1b4',.8,bump=.3),.012)
def leafy(loc,h,cols,seed=0,spread=1,blossom=None):  # a round tree
    g=group(loc); rnd=random.Random(seed); tube([(0,0,0),(.02*h,0,h*.25),(0,0,h*.55)],h*.035,mat('#6b4a30',.85,bump=.5),parent=g); [tube([(0,0,h*.36),(s*.1*h,.02,h*.5),(s*.19*h,0,h*.62)],h*.018,mat('#6b4a30',.85),parent=g) for s in(-1,1)]
    for k in range(13):
        a=k*2.4; r=h*.2*spread*(k/13)**.5; z=h*(.66+.2*math.sin(k*1.7)*(1-k/15)); ball(h*(.17-.03*rnd.random()),(r*math.cos(a),r*.7*math.sin(a),z),mat(cols[k%len(cols)],.85,bump=1.6,bscale=22,sheen=.2),parent=g,seg=28)
    if blossom:
        for k in range(70): a=rnd.uniform(0,6.28); u=rnd.uniform(-.4,1); r=h*.34*spread*(1-u*u*.5)**.5; ball(h*.02,(r*math.cos(a)*.95,-abs(r*.75*math.sin(a))-.03,h*(.68+.24*u)),mat(rnd.choice(blossom),.7),parent=g,seg=10)
def tulip(x,y,z,h,col): cyl(.008,h,(x,y,z),mat('#4d8f55',.6),seg=10); lathe([(.012,0),(.036,.02),(.042,.055),(.03,.09),(.012,.095)],(x,y,z+h-.01),mat(col,.5,coat=.2),seg=14); [ball(.03,(x+s*.035,y-.01,z+h*.32),mat('#5a9c5e',.6),scale=(.35,.5,2.3),rot=(0,s*.4,0),seg=12) for s in(-1,1)]
def sunflower(x,y,z,h): cyl(.014,h,(x,y,z),mat('#4d8f55',.6),seg=10); [ball(.07,(x+s*.07,y-.01,z+h*(.35+.18*(s>0))),mat('#5a9c5e',.6),scale=(1,.4,.45),seg=14) for s in(-1,1)]; [ball(.045,(x+.085*math.cos(a),y-.05,z+h+.085*math.sin(a)),mat('#f2b92c',.6),scale=(1.1,.3,.6),rot=(0,-a,0),seg=12) for a in(k*.5236 for k in range(12))]; ball(.066,(x,y-.055,z+h),mat('#5b3a22',.9,bump=1.5,bscale=60),scale=(1,.45,1),seg=20)
def pumpkin(x,y,z,s=1): 
    for k in range(9): a=k*.698; ball(.09*s,(x+.055*s*math.cos(a),y+.055*s*math.sin(a),z+.075*s),mat('#e07a24' if k%2 else '#d86d1c',.5,coat=.2),scale=(1,1,.9),seg=18)
    tube([(x,y,z+.14*s),(x+.01,y,z+.2*s),(x+.035*s,y,z+.225*s)],.014*s,mat('#5f7a3a',.8))
def bench(x,y,z,w=1.25,snowy=True):
    I=mat('#24352f',.45,metal=.3); S=mat('#c08a4e',.6,bump=.2); [box((w,.075,.028),(x,y-.14+k*.1,z+.31),S,.01) for k in range(3)]; [box((w,.024,.08),(x,y+.18+.02*k,z+.44+k*.11),S,.01) for k in range(2)]; [tube([(x+s*w*.4,y-.16,z),(x+s*w*.4,y-.14,z+.29),(x+s*w*.4,y+.12,z+.3),(x+s*w*.4,y+.2,z+.62)],.018,I) for s in(-1,1)]; [tube([(x+s*w*.4,y+.13,z+.3),(x+s*w*.4,y+.2,z)],.018,I) for s in(-1,1)]
def bike(x,y,z,s=1,col='#4F82C0',rot=0):
    g=group((x,y,z),math.radians(rot),s); B=mat('#262b2d',.7); C_=mat(col,.35,coat=.6); M=mat('#b9c0c4',.3,metal=1)
    for cx in(-.33,.33): torus(.2,.022,(cx,0,.22),B,rot=(math.pi/2,0,0),parent=g); torus(.18,.008,(cx,0,.22),M,rot=(math.pi/2,0,0),parent=g); [tube([(cx-.18*math.cos(a),0,.22-.18*math.sin(a)),(cx+.18*math.cos(a),0,.22+.18*math.sin(a))],.0035,M,parent=g) for a in(0,.52,1.05,1.57,2.1,2.6)]
    P=dict(r=(-.33,0,.22),b=(-.03,0,.2),s=(-.12,0,.5),h=(.24,0,.52),f=(.33,0,.22)); [tube([P[a],P[b]],.017,C_,parent=g) for a,b in('rb','bs','sh','hb','rs','hf')]; tube([P['s'],(-.14,0,.58)],.012,M,parent=g); ball(.05,(-.145,0,.6),B,scale=(1.6,.8,.5),parent=g); tube([P['h'],(.22,0,.61),(.17,-.1,.63)],.012,M,parent=g); tube([(.22,0,.61),(.17,.1,.63)],.012,M,parent=g); box((.2,.17,.13),(.37,0,.55),mat('#b98a52',.9,bump=1),.03,parent=g)
def wcan(x,y,z): lathe([(.09,0),(.1,.01),(.09,.18),(.05,.2)],(x,y,z),mat('#4F82C0',.35,coat=.5)); tube([(x-.09,y,z+.06),(x-.2,y,z+.16),(x-.26,y,z+.2)],.014,mat('#4F82C0',.35)); tube([(x+.06,y,z+.19),(x+.14,y,z+.2),(x+.1,y,z+.07)],.011,mat('#4F82C0',.35))
def surface(season):
    col={'spring':'#8fbf5e','summer':'#7fb04d','autumn':'#9aa24d'}.get(season); bm=bmesh.new(); nx,ny=360,60; w=11.4
    g=[[bm.verts.new((-w+2*w*i/nx,.05-6*j/ny,.02+.05*noise.noise(Vector(((-w+2*w*i/nx)*1.5,j*.09,1)))+(.09*max(0,1-j/5)*(0 if abs(-w+2*w*i/nx)<1.3 else 1) if season=='winter' else .012*noise.noise(Vector((i*.6,j*.6,4)))))) for j in range(ny+1)] for i in range(nx+1)]
    for i in range(nx):
        for j in range(ny): bm.faces.new((g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]))
    obj(bm,SNOW() if season=='winter' else mat(col,.95,bump=1.4,bscale=60,sheen=.5),smooth=180)
    if season!='winter':  # stone slabs: along the house and up to the door
        rnd=random.Random(3); T=[mat(c,.85,bump=.35,bscale=20) for c in('#cfc6b6','#c4baa9','#d8d0c1','#bfb5a5')]
        for k in range(-25,26):
            for r in range(2): x=(k+.5*(r%2))*.42; box((.4,.36,.06),(x,-.24-.38*r,.045),rnd.choice(T),.015)
        for r in range(2,15): [box((.4,.36,.06),((k+.5*(r%2)-.25)*.42,-.24-.38*r,.045),rnd.choice(T),.015) for k in(-1,0,1,2)[:4]]
def people(season):
    w=season=='winter'; H=lambda c: c if w else None
    neighbour((-1.02,-1.15,.03),1.0,'#3f6ea5',0,'#6b4a2f',beard='#8a5a34',hat=H('#C8463D'),scarf=H('#C8463D'),apron=None if w else '#e2a83b',arms=((35,45),(30,60)),rot=20)
    if w: tube([(-1.28,-1.62,.1),(-1.02,-1.52,.55),(-.82,-1.45,.96)],.02,mat('#c98d53',.5)); box((.3,.05,.25),(-1.33,-1.68,.13),mat('#C8463D',.4,coat=.3),.02,rot=(.5,0,.3))
    elif season=='autumn': tube([(-1.34,-1.66,.1),(-1.04,-1.52,.55),(-.82,-1.45,.98)],.018,mat('#c98d53',.5)); [tube([(-1.34,-1.66,.13),(-1.36+s*.04,-1.72,.05)],.007,mat('#3b4a42',.5)) for s in range(-3,4)]
    else: wcan(-1.24,-1.5,.52)
    neighbour((1.02,-1.0,.03),1.0,'#8E4FA0',3,'#e8e3da','bun',glasses=True,scarf=H('#E8892B'),arms=((28,40),(150,10)),rot=-12); lathe([(.13,0),(.17,.02),(.2,.2),(.19,.2),(.02,.05)],(.86,-1.42,.36),mat('#c79a63',.8,bump=.8),seg=30); torus(.15,.014,(.86,-1.42,.56),mat('#a97c48',.8),rot=(math.pi/2,0,0))
    if season=='spring': [tulip(.86+.1*math.cos(a),-1.42+.08*math.sin(a),.5,.2+.03*math.sin(a*3),c) for a,c in((0,'#e5484d'),(1.2,'#f2b92c'),(2.4,'#e86aa0'),(3.7,'#e5484d'),(5,'#f7f1e4'))]
    else: [ball(.055,(.86+.08*math.cos(a),-1.42+.08*math.sin(a),.56),mat('#d23b36',.35,coat=.6),seg=16) for a in(0,1.6,3.1,4.6)]
    kid=lambda x,y,s,c,sk,hr,st,h,**k: neighbour((x,y,.03),s,c,sk,hr,st,hat=H(h),scarf=H(h),**k)
    if w:
        snowman((1.92,-1.35,.02),1.15,-14); kid(2.72,-1.3,.72,'#E2BE34',1,'#5a321d','bob','#D2378F',arms=((140,15),(40,45)),rot=-24)
        k=group((-2.75,-1.7,.05),math.radians(12)); [tube([(-.34,s*.12,.02),(.28,s*.12,.02),(.4,s*.12,.12),(.36,s*.12,.2)],.016,mat('#C8463D',.4),parent=k) for s in(-1,1)]; [box((.09,.32,.022),(x,0,.13),mat('#c98d53',.5),.006,parent=k) for x in(-.26,-.13,0,.13,.26)]; neighbour((-.02,0,.13),.6,'#4F82C0',2,'#20150f','short',hat='#2E9A84',scarf='#2E9A84',arms=((130,10),(130,10)),rot=25,parent=k)
    else:
        kid(2.62,-1.35,.72,'#E2BE34',1,'#5a321d','bob',None,arms=((140,15),(40,45)),rot=-24); ball(.15,(2.12,-1.75,.17),mat('#C8463D',.4,coat=.5)); torus(.149,.012,(2.12,-1.75,.17),mat('#fbf6ea',.4),rot=(1.2,.3,0)); kid(-2.6,-1.75,.7,'#4F82C0',2,'#20150f','short',None,arms=((135,10),(120,10)),rot=28); cat((-1.95,-1.95,.04),'#d98a3d' if season!='autumn' else '#55535a',rot=20,scale=1.05,sleep=False)
    # the ends of the street, only seen on wide screens
    bench(-6.55,-.95,.03); neighbour((-6.85,-1.02,.31),.92,'#2E9A84',4,'#d8d2c6','short',beard='#e4dfd4',hat=H('#26457D'),scarf=H('#E2BE34'),arms=((25,50),(20,30)),rot=8); neighbour((-6.25,-1.02,.31),.9,'#C8463D',0,'#cfc8bb','bun',glasses=True,hat=H('#8E4FA0'),scarf=H('#8E4FA0'),arms=((20,40),(140,15)),rot=-10)
    bike(6.0,-.55,.04,1.25,'#2E9A84',4); neighbour((6.95,-1.25,.03),1.05,'#26457D',2,'#1d130e','short',hat=H('#E8892B'),scarf=H('#E8892B'),arms=((20,30),(145,10)),rot=14); neighbour((7.75,-1.2,.03),1.0,'#E8892B',5,'#2a1a12','bob',hat=H('#4F82C0'),scarf=H('#4F82C0'),arms=((40,30),(20,20)),rot=-22); kid(-8.1,-1.6,.7,'#8E4FA0',0,'#c98d53','bob','#E2BE34',arms=((60,50),(60,50)),rot=20)
def green(season):
    w=season=='winter'
    if w:
        tree((3.72,-.95,.02),2.0,lights=['#ffcf7d','#ff8d6b','#9ad3ff'],star=True,seed=3); tree((-4.75,-1.0,.02),1.5,seed=6,lights=['#ffcf7d']); tree((4.95,-1.5,.02),1.1,seed=8); tree((-9.0,-.9,.02),2.0,seed=12); tree((-5.45,-1.9,.02),.8,seed=14); tree((8.9,-.95,.02),2.1,seed=15,lights=['#ffcf7d','#ff8d6b']); tree((9.6,-1.9,.02),1.1,seed=17); return
    cols={'spring':(['#f3b9cb','#f7cfdb','#eda5bd'],['#ffffff','#fbe3ea']),'summer':(['#5f9c4c','#6fae57','#4f8a43'],None),'autumn':(['#e08a2c','#d9702a','#e8a83a','#c9582a'],None)}[season]
    for x,y,h,s in((3.75,-1.0,2.15,1),(-4.75,-1.0,2.0,2),(-9.0,-.95,2.2,5),(8.95,-1.0,2.2,6)): leafy((x,y,.02),h,cols[0],s,1.05,cols[1])
    rnd=random.Random(5)
    for x0,x1 in((-9.4,-8.0),(-6.0,-5.1),(-3.0+.0,-1.55),(1.5,3.1),(4.5,5.4),(6.8,8.2)):
        n=round((x1-x0)/.13)
        for k in range(n):
            x=x0+(x1-x0)*(k+.5)/n
            if season=='spring': tulip(x,-.86-.09*(k%2),.04,.27+.05*rnd.random(),['#e5484d','#f2b92c','#e86aa0','#f7f1e4'][k%4])
            elif season=='summer': (k%2==0) and sunflower(x,-.88,.04,.62+.22*rnd.random()); (k%2) and [ball(.04,(x+rnd.uniform(-.04,.04),-.95,.1+.03*q),mat(['#e86aa0','#ffffff','#C8463D'][q],.6),seg=12) for q in range(3)]
            elif k%4==0: pumpkin(x,-.95,.05,1+.35*rnd.random())
    if season=='autumn':
        L=[mat(c,.8) for c in('#e08a2c','#c9582a','#e8b03a','#a8482a')]
        for k in range(420): x=rnd.uniform(-9.7,9.7); y=rnd.uniform(-3.9,-.4); ball(.045,(x,y,.075 if abs(x)<.6 or y>-.8 else .055),L[k%4],scale=(1,.65,.12),rot=(rnd.uniform(-.3,.3),rnd.uniform(-.3,.3),rnd.uniform(0,3)),seg=8)
        for k in range(120): a=rnd.uniform(0,6.28); r=.34*rnd.random()**.5; ball(.05,(-1.75+r*math.cos(a),-1.95+r*.6*math.sin(a),.06+.2*(1-(r/.34)**2)*rnd.uniform(.6,1)),L[k%4],scale=(1,.7,.15),rot=(rnd.uniform(-.8,.8),rnd.uniform(-.8,.8),rnd.uniform(0,3)),seg=8)
        [pumpkin(x,-.62,.13,s) for x,s in((-.86,1.25),(.86,1.4))]
def ground(season,night):
    w=season=='winter'; top=22*BH; dr=.62; hole=lambda x,z:(abs(x)<dr and z<1.15) or (x*x+(z-1.15)**2<dr*dr and z>=1.15)
    cel=[s*x for x in(2.0,3.6,5.2,6.8,8.4) for s in(-1,1)]; wall(-10.4,10.4,-2,22,[hole]+[(lambda cx:(lambda x,z:abs(x-cx)<.42 and .28<z<.86))(cx) for cx in cel])
    for cx in cel: box((.8,.05,.55),(cx,.05,.57),mat('#ffd48a',.4,emit=3.2 if night else 1.3),0); [box((.022,.03,.55),(cx+k*.16,-.03,.57),mat('#2f3a38',.4,metal=.4),.004) for k in range(-2,3)]; box((.96,.16,.07),(cx,-.06,.26),mat('#cfc6b8',.8),.01); w and snow(.98,.17,.055,(cx,-.06,.292),seed=cx)
    door(0,.0,.12,w=1.16,h=1.62,col='#2b5a49',season=season); [box((2.1+.3*k,.42+.3*k,.09),(0,-.2-.12*k,.09-.075*k),mat('#c9c1b4',.8,bump=.3),.015) for k in range(2)]
    for s in(-1,1): lathe([(.02,0),(.075,.03),(.09,.19),(.1,.2),(.02,.29)],(s*.92,-.16,1.28),mat('#ffdf9e',.3,emit=9 if night else 4),seg=6,smooth=10); box((.03,.16,.03),(s*.92,-.08,1.6),mat('#24352f',.45,metal=.3),.006); lamp('POINT',(s*.92,-.34,1.4),9 if night else 2,'#ffc27a',.08)
    for x in(-1.75,-7.45,5.35): street_lamp((x,-.85,.03),2.05); lamp('POINT',(x,-1.1,1.9),16 if night else 3,'#ffc27a',.12)
    [bin_(x,-.5,c,.03,1.3) for x,c in((-3.72,'#3b4a9c'),(-3.2,'#e2a41f'),(-2.68,'#7a5230'))]; surface(season); green(season); people(season)
def tiled_roof(night):  # without snow: red tiles
    wall(-TW*1.5,TW*1.5,0,5); T=mat('#d5cab9',.75,bump=.25); [box((TW*3,d,h),(0,y,z),T,.012) for d,h,y,z in((.24,.09,-.05,.60),(.36,.08,-.11,.68),(.5,.09,-.17,.76))]; [box((.09,.1,.08),(k*TW/9,-.1,.545),T,.01) for k in range(-14,15)]
    cyl(.05,TW*3,(-TW*1.5,-.44,.83),mat('#8f9a9b',.35,metal=.8),rot=(0,math.pi/2,0)); rnd=random.Random(2); C_=[mat(c,.7,bump=.3) for c in('#b4523a','#a5472f','#bd6044','#984028')]; n=12; tone=[[rnd.randrange(4) for _ in range(n)] for _ in range(6)]
    for r in range(6):
        for k in range(-n*3//2-1,n*3//2+2): x=(k+.5*(r%2))*TW/n; cyl(.098,.26,(x,-.34+r*.13,.80+r*.095),C_[tone[r][k%n]],.02,seg=20,rot=(-.93,0,0))
    [cyl(.07,TW/6-.01,(k*TW/6,.42,1.37),C_[k%2],.02,seg=20,rot=(0,math.pi/2,0)) for k in range(-10,11)]
def sill(season,night):
    box((W.W+.36,.34,.09),(0,-.1,W.SILL-.05),mat('#cfc6b8',.8,bump=.4),.015); z=W.SILL-.005; B=mat({'spring':'#4F82C0','summer':'#2b5a49','autumn':'#b5673a'}[season],.5,coat=.3); box((1.5,.2,.15),(0,-.16,z+.075),B,.025); rnd=random.Random(7); G=[mat(c,.7) for c in('#4d8f55','#62a565','#3f7d49')]
    for k in range(46): ball(.045,(rnd.uniform(-.7,.7),-.16+rnd.uniform(-.09,.05),z+.16+rnd.uniform(-.01,.05)),G[k%3],scale=(1,.8,.7),seg=12)
    if season=='spring': [tulip(-.66+k*.102,-.17+.05*(k%2),z+.13,.17+.05*math.sin(k*2.1),['#e5484d','#f2b92c','#e86aa0','#f7f1e4','#9b6bc0'][k%5]) for k in range(14)]
    elif season=='summer':
        for k in range(11): x=-.65+k*.13; q=['#d8343c','#e8506a','#d8343c','#f28fb0'][k%4]; zz=z+.24+.05*math.sin(k*1.9); [ball(.032,(x+.04*math.cos(a),-.19+.025*math.sin(a*2),zz+.035*math.sin(a)),mat(q,.6),seg=12) for a in(0,1.05,2.1,3.14,4.2,5.2,.5)]
        for k in range(26): x=rnd.uniform(-.72,.72); ball(.036,(x,-.28,z+.12-.16*rnd.random()),G[k%3],scale=(1,.5,1),seg=12)
        [ball(.03,(x,-.3,z+.03-.05*(k%2)),mat('#e8506a',.6),seg=12) for k,x in enumerate((-.6,-.33,-.05,.24,.52))]
    else:
        for k in range(9): x=-.64+k*.16; (k%3!=1) and [ball(.03,(x+.05*math.cos(a),-.19+.03*math.sin(a*2),z+.22+.04*math.sin(a)),mat(['#e8a83a','#c9582a','#8E4FA0'][k//3],.8,bump=1),seg=12) for a in(0,.8,1.6,2.4,3.2,4,4.8,5.6)]
        [pumpkin(x,-.17,z+.15,.8) for x in(-.47,.01,.49)]
if __name__=='__main__':
    n,season,night,px,spp,thr=sys.argv[1],sys.argv[2],sys.argv[3]=='night',int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]); m='night' if night else 'day'; reset(); ex=.3 if night else 0
    if season!='winter': bare()
    if n=='sill': sill(season,night); W.light(night); w,z0,z1,cz,d=TW,.78,1.56,1.65,9.0
    elif n=='roof': light(night); (snowy_roof if season=='winter' else tiled_roof)(night); w,z0,z1,cz,d=TW,0,1.32 if season=='winter' else 1.5,1.65,9.0
    else: light(night); ground(season,night); w,z0,z1,cz,d=TW*8,-1.21,22*BH,5.4,20.0
    c=camera((0,-d,cz),(0,0,cz),50); c.data.sensor_fit='HORIZONTAL'; c.data.lens=36*(d-.05)/w; c.data.shift_y=((z0+z1)/2-cz)/w; c.data.clip_end=200
    render(f'out/{n}-{season}-{m}.png',px,round(px*(z1-z0)/w),spp,n!='ground',exposure=ex,threads=thr)
