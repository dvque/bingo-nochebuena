# perro, gato y repartidor en Blender: piezas orgánicas (metaballs) con pivotes para animarlas en el juego
import bpy,bmesh,json,math,base64,numpy as np
from mathutils import Vector,noise,Matrix
from mathutils.bvhtree import BVHTree
def lin(h):return [((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in[int(h[i:i+2],16)/255 for i in(1,3,5)]]
bpy.ops.wm.read_factory_settings(use_empty=True)
KR=1.42
def blob(el,res=.09,dec=1.0,smooth=2):
    """el: (x,y,z,rx,ry,rz) elipsoides fundidos"""
    for q in list(bpy.data.objects):bpy.data.objects.remove(q)
    mb=bpy.data.metaballs.new('m');mb.resolution=res;mb.threshold=.25;o=bpy.data.objects.new('m',mb);bpy.context.scene.collection.objects.link(o)
    for e in el:
        q=mb.elements.new(type='ELLIPSOID');q.co=e[:3];m=max(e[3:6]);q.radius=m*KR;q.size_x,q.size_y,q.size_z=[v/m for v in e[3:6]];q.stiffness=2.4
    dg=bpy.context.evaluated_depsgraph_get();dg.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));b=bmesh.new();b.from_mesh(me)
    for _ in range(smooth):bmesh.ops.smooth_vert(b,verts=b.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bmesh.ops.triangulate(b,faces=b.faces);b.to_mesh(me);b.free();return me
def tube(P,R,n=12):
    b=bmesh.new();V=[]
    for i,(p,r) in enumerate(zip(P,R)):
        p=Vector(p);t=(Vector(P[min(i+1,len(P)-1)])-Vector(P[max(i-1,0)])).normalized();s=t.orthogonal().normalized();u=t.cross(s);V.append([b.verts.new(p+(s*math.cos(k*math.tau/n)+u*math.sin(k*math.tau/n))*r) for k in range(n)])
    for a,c in zip(V[:-1],V[1:]):
        for k in range(n):b.faces.new((a[k],a[(k+1)%n],c[(k+1)%n],c[k]))
    b.faces.new(V[0]);b.faces.new(V[-1]);bmesh.ops.recalc_face_normals(b,faces=b.faces);bmesh.ops.triangulate(b,faces=b.faces);me=bpy.data.meshes.new('t');b.to_mesh(me);b.free();return me
def bx(c,s,bev=.06,seg=3):
    b=bmesh.new();bmesh.ops.create_cube(b,size=1);bmesh.ops.scale(b,vec=s,verts=b.verts);bmesh.ops.bevel(b,geom=b.edges[:],offset=min(bev,min(s)*.45),segments=seg,affect='EDGES');bmesh.ops.translate(b,vec=c,verts=b.verts);bmesh.ops.triangulate(b,faces=b.faces);me=bpy.data.meshes.new('b');b.to_mesh(me);b.free();return me
OUT={}
def ext(me):
    c=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',c);c=c.reshape(-1,3);return c.min(0),c.max(0)
def onf(me,x,y):
    """z de la superficie vista de frente en (x,y)"""
    b=BVHTree.FromPolygons([v.co[:] for v in me.vertices],[p.vertices[:] for p in me.polygons]);h=b.ray_cast(Vector((x,y,30)),Vector((0,0,-1)));return h[0].z,h[1]
def part(actor,name,pivot,pieces,parent=None,bald=()):
    """pieces: (malla, color|función(v,n)->rgb lineal, desplazamiento de pelo)"""
    P,N,C,I=[],[],[],[];b0=0;ft=0;run=True
    for me,col,fur in pieces:
        me.update();n=len(me.vertices);co=np.empty(n*3,'f');me.vertices.foreach_get('co',co);nr=np.empty(n*3,'f');me.vertices.foreach_get('normal',nr);co=co.reshape(-1,3);nr=nr.reshape(-1,3)
        if fur:
            for i in range(n):
                v=Vector(co[i]);q=noise.noise(v*7)*.5+noise.noise(Vector((v.x*17,v.y*7,v.z*17)))*.5;co[i]+=nr[i]*q*fur*.45
            me.vertices.foreach_set('co',co.ravel());me.update();me.vertices.foreach_get('normal',(t:=np.empty(n*3,'f')));nr=t.reshape(-1,3)
        c=np.array([col(Vector(a),Vector(b)) if callable(col) else col for a,b in zip(co,nr)],'f')
        if fur:c*=np.array([1+.22*noise.noise(Vector((v[0]*15,v[1]*5,v[2]*15)))+.1*noise.noise(Vector(v)*3) for v in co])[:,None]
        ix=np.array([p.vertices[:] for p in me.polygons]);run=run and bool(fur);ft+=len(ix) if run else 0;P.append(co-np.array(pivot));N.append(nr);C.append(c);I.append(ix+b0);b0+=n
    P,N,C,I=np.concatenate(P),np.concatenate(N),np.concatenate(C),np.concatenate(I);e=lambda a:base64.b64encode(a.tobytes()).decode();OUT.setdefault(actor,[]).append(dict(n=name,f=ft,x=[[float(q-r) for q,r in zip(b[:3],pivot)]+[b[3]] for b in bald],v=list(map(float,pivot)),h=parent,p=e(P.astype('f4')),q=e((N*127).round().astype('i1')),c=e((np.sqrt(np.clip(C,0,1))*255).astype('u1')),i=e(I.astype('u2'))));print(actor,name,len(P),len(I))
for r in(.1,.5,1.0):print('calibre',r,ext(blob([(0,0,0,r,r,r)],r*.15))[1])
# ---------- PERRO (golden), mirando a +Z, pies en y=0, altura de cruz ~4 ----------
G1,G2,G3,NG,WH,RD=lin('#c98a45'),lin('#e9c489'),lin('#a5682f'),lin('#17110f'),lin('#fffdf6'),lin('#b3202c')
mixc=lambda a,b,t:[x+(y-x)*max(0,min(1,t)) for x,y in zip(a,b)]
def gold(v,n):return mixc(mixc(G1,G2,(-n.y)*.8+.15),G2,(v.z-2.2)*.5 if v.y<4.4 else 0)
part('perro','cuerpo',(0,3.1,-.2),[(blob([(0,3.3,-1.5,.98,1.0,1.1),(0,3.35,-.4,.9,.95,1.1),(0,3.4,.9,1.02,1.2,1.05),(0,4.05,1.45,.72,.95,.7),(0,2.9,1.35,.72,.9,.62)],.13),gold,.10)])
for s,nm in((-1,'i'),(1,'d')):
    part('perro','pd'+nm,(s*.52,3.0,1.15),[(blob([(s*.55,2.75,1.1,.4,.75,.46),(s*.55,1.7,1.12,.27,.85,.28),(s*.55,.75,1.12,.24,.7,.25),(s*.55,.24,1.3,.32,.25,.44)],.09),gold,.05)]+[(blob([(s*.55+d,.16,1.72,.075,.09,.05)],.03),NG,0) for d in(-.16,0,.16)],'cuerpo')
    part('perro','pt'+nm,(s*.56,3.0,-1.6),[(blob([(s*.6,2.7,-1.6,.52,.95,.72),(s*.6,1.75,-1.75,.32,.6,.4),(s*.6,1.0,-2.0,.23,.62,.25),(s*.6,.24,-1.75,.31,.25,.47)],.09),gold,.05)],'cuerpo')
part('perro','cola',(0,3.75,-2.4),[(blob([(0,3.85,-2.7,.24,.25,.5),(0,4.15,-3.3,.33,.36,.5),(0,4.6,-3.85,.36,.45,.42),(0,5.1,-4.1,.24,.42,.26)],.09),lambda v,n:mixc(G1,G2,.3-n.y*.6),.11)],'cuerpo')
hd=lambda v,n:mixc(mixc(G1,G2,(v.z-2.75)*1.1),G2,-n.y*.5)
def on(me,x,y,k):
    z,n=onf(me,x,y);return Vector((x,y,z))-n*k,n
hm=blob([(0,5.35,1.95,.86,.80,.82),(0,5.68,2.1,.68,.46,.6),(0,5.10,2.75,.47,.36,.62),(0,5.08,3.15,.40,.30,.36),(-.2,4.95,3.02,.26,.25,.36),(.2,4.95,3.02,.26,.25,.36),(0,4.7,1.7,.62,.7,.62),(-.34,5.86,2.5,.22,.12,.2),(.34,5.86,2.5,.22,.12,.2)],.09)
EY=[on(hm,s_*.36,5.55,.055) for s_ in(-1,1)];nq,_=on(hm,0,5.22,-.01);pc=[(hm,hd,.05)]
for (e,n),s_ in zip(EY,(-1,1)):
    pc.append((blob([(*e,.165,.18,.13)],.03),lin('#24100a'),0));pc.append((blob([(e.x+.05,e.y+.065,e.z+.115,.04,.04,.03)],.013,smooth=0),WH,0))
pc.append((blob([(nq.x,nq.y,nq.z,.20,.15,.13)],.04),NG,0));pc.append((tube([(0,nq.y-.1,nq.z+.07),(0,nq.y-.24,nq.z+.0)],[.022,.018],6),NG,0))
part('perro','cabeza',(0,4.6,1.75),pc,'cuerpo',[(*e,.23) for e,n in EY]+[(*nq,.24)])
for s,nm in((-1,'i'),(1,'d')):part('perro','or'+nm,(s*.62,5.75,1.95),[(blob([(s*.76,5.55,2.0,.20,.34,.36),(s*.92,5.1,2.05,.16,.5,.36),(s*.92,4.72,2.08,.13,.32,.27)],.08),G3,.04)],'cabeza')
part('perro','boca',(0,4.92,2.45),[(blob([(0,4.78,2.75,.30,.12,.5),(0,4.78,3.1,.23,.11,.25)],.07),hd,.02),(blob([(0,4.87,2.95,.17,.05,.42)],.05),lin('#d2606b'),0)],'cabeza')
part('perro','collar',(0,4.35,1.55),[(tube([(.66*math.cos(a)*1.02,4.38+.2*math.sin(a)*-1,1.5+.70*math.sin(a)) for a in np.linspace(0,math.tau,33)],[.10]*33,8),RD,0),(blob([(0,4.05,2.24,.15,.17,.05)],.04),lin('#e8b23c'),0)],'cuerpo')
part('perro','garra',(0,0,0),[(blob([(0,.20,-.5,.25,.23,.7),(0,.17,.25,.31,.19,.42)],.08),gold,.03)]+[(blob([(d,.13,.66,.07,.08,.06)],.03),NG,0) for d in(-.17,0,.17)])
# ---------- GATO (atigrado gris), sentado, mirando a +Z, altura ~2.6 ----------
K1,K2,K3=lin('#8d8274'),lin('#4a4139'),lin('#f1e9dc')
def tab(v,n):
    st=math.sin(v.y*11+math.sin(v.x*3)*1.2+v.z*3.5);c=mixc(K1,K2,(st-.25)*1.6 if abs(n.z)<.85 or v.z<.2 else 0);return mixc(c,K3,(v.z-.42)*3.2*(1 if v.y<1.75 else 0))
part('gato','cuerpo',(0,0,0),[(blob([(0,.58,-.25,.60,.56,.62),(0,1.0,-.06,.47,.62,.47),(0,1.45,.10,.36,.46,.37),(-.40,.32,.12,.25,.33,.46),(.40,.32,.12,.25,.33,.46),(-.40,.11,.5,.15,.11,.24),(.40,.11,.5,.15,.11,.24)],.075),tab,.035)])
kh=lambda v,n:mixc(mixc(K1,K2,(math.sin(v.x*17)-.1)*1.3 if v.y>2.15 and v.z>.1 else (math.sin(v.y*13)-.3) if v.z<.35 else 0),K3,(v.z-.52)*5 if v.y<2.02 else 0)
def ear(s):
    b=bmesh.new();q=[b.verts.new(p) for p in((s*.10,2.34,.22),(s*.47,2.22,.10),(s*.40,2.82,.10),(s*.27,2.26,-.10))];[b.faces.new(f) for f in((q[0],q[1],q[2]),(q[1],q[3],q[2]),(q[3],q[0],q[2]),(q[0],q[3],q[1]))];bmesh.ops.recalc_face_normals(b,faces=b.faces);bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=5,use_grid_fill=True)
    for _ in range(4):bmesh.ops.smooth_vert(b,verts=b.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bmesh.ops.triangulate(b,faces=b.faces);me=bpy.data.meshes.new('e');b.to_mesh(me);b.free();return me
def inear(s):
    b=bmesh.new();q=[b.verts.new(p) for p in((s*.19,2.38,.215),(s*.39,2.32,.155),(s*.355,2.62,.125))];b.faces.new(q if s<0 else q[::-1]);b.normal_update();me=bpy.data.meshes.new('i');b.to_mesh(me);b.free();return me
cm=blob([(0,2.02,.20,.50,.42,.40),(-.13,1.88,.50,.17,.13,.13),(.13,1.88,.50,.17,.13,.13),(0,1.78,.46,.14,.09,.12)],.05)
CE=[on(cm,s_*.185,2.09,.045) for s_ in(-1,1)];nq,_=on(cm,0,1.97,.0);pc=[(cm,kh,.02),(ear(-1),kh,.008),(ear(1),kh,.008)]
print('ojos gato',[tuple(round(v-p,3) for v,p in zip(e,(0,1.65,.12))) for e,n in CE])
for (e,n),s_ in zip(CE,(-1,1)):pc+=[(blob([(*e,.112,.112,.075)],.022),lin('#c5d23e'),0),(blob([(e.x*.98,e.y,e.z+.058,.032,.088,.028)],.012,smooth=0),NG,0),(blob([(e.x+.035,e.y+.04,e.z+.078,.02,.02,.012)],.007,smooth=0),WH,0),(inear(s_),lin('#d99a98'),0)]
pc.append((blob([(*nq,.055,.038,.035)],.014),lin('#d47c86'),0))
pc+=[(tube([(s_*.17,1.90-.03*k,nq.z-.02),(s_*.45,1.94-.06*k,nq.z),(s_*.75,1.95-.11*k,nq.z-.12)],[.007,.005,.002],5),WH,0) for s_ in(-1,1) for k in range(3)]
part('gato','cabeza',(0,1.65,.12),pc,'cuerpo',[(*e,.15) for e,n in CE]+[(*nq,.08)])
for s,nm in((-1,'i'),(1,'d')):part('gato','pata'+nm,(s*.17,1.15,.28),[(blob([(s*.17,.95,.34,.155,.33,.16),(s*.17,.5,.40,.125,.42,.125),(s*.17,.11,.47,.15,.11,.20)],.055),lambda v,n:mixc(mixc(K1,K2,(math.sin(v.y*16)-.2)*1.4),K3,1.4-v.y*4),.015)],'cuerpo')
part('gato','cola',(0,.2,-.7),[(blob([(0,.18,-.85,.13,.12,.2),(.28,.15,-1.05,.2,.12,.13),(.60,.14,-.98,.2,.115,.14),(.84,.13,-.72,.13,.11,.2),(.90,.14,-.42,.105,.10,.2)],.05),lambda v,n:mixc(K1,K2,(math.sin((v.x-v.z)*9)-.1)*1.6),.03)],'cuerpo')
# ---------- REPARTIDOR, altura ~12 ----------
SK,JK,J2,PT,HR,HL=lin('#e3ad86'),lin('#a82f1f'),lin('#f4b52e'),lin('#28324a'),lin('#1b1412'),lin('#f0ede6')
jk=lambda v,n:J2 if 7.35<v.y<7.75 else JK
part('rep','cuerpo',(0,6,0),[(blob([(0,6.2,0,1.2,.8,.85),(0,7.3,.02,1.28,1.2,.88),(0,8.4,0,1.38,1.0,.86),(0,9.1,0,.75,.5,.6)],.16),jk,0),(blob([(0,5.4,0,1.15,.65,.8)],.16),PT,0),(tube([(0,9.35,0),(0,9.75,.05)],[.46,.42],16),SK,0),(tube([(.62*math.cos(a),9.36,.55*math.sin(a)) for a in np.linspace(0,math.tau,25)],[.16]*25,8),J2,0),(bx((0,7.7,-1.75),(2.9,3.0,1.9),.22,4),lin('#1f7a4d'),0),(bx((0,7.9,-2.72),(1.7,1.3,.06),.02),J2,0)]
  +[(tube([(s*.8,8.95,.35),(s*.85,8.0,.93),(s*.85,6.9,.75)],[.12,.12,.12],8),lin('#1f7a4d'),0) for s in(-1,1)])
for s,nm in((-1,'i'),(1,'d')):
    part('rep','pierna'+nm,(s*.55,5.2,0),[(tube([(s*.55,5.4,0),(s*.6,3.2,.05),(s*.6,.6,0)],[.62,.5,.42],16),PT,0),(blob([(s*.6,.32,.3,.42,.32,.8)],.12),HR,0)],'cuerpo')
    part('rep','brazo'+nm,(s*1.35,8.75,0),[(blob([(s*1.45,8.45,0,.46,.6,.46),(s*1.6,7.6,.1,.38,.8,.38),(s*1.6,6.95,.55,.36,.42,.5),(s*1.45,6.95,1.25,.32,.33,.6)],.1),lambda v,n:J2 if v.z>1.5 else JK,0),(blob([(s*1.4,6.98,1.95,.27,.24,.3),(s*1.25,7.12,1.95,.1,.18,.1)],.07),SK,0)],'cuerpo')
fm=blob([(0,10.55,.05,.80,.92,.80),(0,10.12,.2,.62,.52,.60)],.10)
nz_,_=on(fm,0,10.42,.0);pc=[(fm,lambda v,n:mixc(SK,lin('#d98a72'),1-((abs(v.x)-.42)**2+(v.y-10.26)**2)*14 if v.z>.4 else 0),0),(blob([(0,10.42,nz_.z+.02,.13,.16,.15)],.05),mixc(SK,lin('#d98a72'),.35),0)]
for s_ in(-1,1):
    e,_=on(fm,s_*.29,10.66,.05);pc+=[(blob([(s_*.82,10.45,0,.12,.22,.16)],.06),SK,0),(blob([(*e,.135,.16,.09)],.032),WH,0),(blob([(e.x*.97,e.y-.005,e.z+.055,.075,.09,.05)],.02),lin('#2b1a10'),0),(blob([(e.x+.03,e.y+.04,e.z+.1,.025,.025,.02)],.009,smooth=0),WH,0)]
    q=[on(fm,s_*x,y,-.02)[0] for x,y in((.15,10.92),(.30,10.97),(.45,10.88))];pc.append((tube(q,[.03,.045,.03],6),HR,0))
pc.append((tube([on(fm,x,y,-.01)[0] for x,y in((-.27,10.12),(-.14,10.03),(0,10.0),(.14,10.03),(.27,10.12))],[.026,.04,.045,.04,.026],8),lin('#8f2b2b'),0));pc.append((blob([(0,10.95,-.15,.86,.60,.86)],.12),HR,0))
part('rep','cabeza',(0,9.7,.05),pc,'cuerpo')
hm=[(.98*math.cos(a)*math.sin(b),10.92+.92*math.cos(b),-.04+1.02*math.sin(a)*math.sin(b)) for a in[0] for b in[0]]
b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=32,v_segments=20,radius=1);bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<-.08],context='VERTS');me=bpy.data.meshes.new('h');b.transform(Matrix.Translation((0,10.95,-.04))@Matrix.Rotation(-math.pi/2,4,'X')@Matrix.Diagonal((1.02,1.06,.92,1)));bmesh.ops.triangulate(b,faces=b.faces);b.to_mesh(me);b.free()
rim=[(1.03*math.cos(a),10.88,-.04+1.07*math.sin(a)) for a in np.linspace(0,math.tau,41)]
part('rep','casco',(0,10.9,0),[(me,lambda v,n:J2 if abs(v.x)<.2 else JK,0),(tube(rim,[.075]*41,8),HR,0),(bx((0,10.93,1.2),(1.35,.08,.55),.04,3),HR,0)],'cabeza')
part('rep','bolsa',(0,8.4,2.1),[(bx((0,7.15,2.35),(1.7,1.9,1.1),.08,2),lin('#e9dcc3'),0),(bx((0,7.1,2.92),(.8,.8,.05),.02),lin('#c4252b'),0)]+[(tube([(-.4,8.08,2.35+d),(-.36,8.5,2.35+d),(.36,8.5,2.35+d),(.4,8.08,2.35+d)],[.045]*4,6),lin('#c9b58f'),0) for d in(-.3,.3)],'cuerpo')
# figurita del belén, en cuclillas y de lado
part('caga','f',(0,0,0),[(blob([(0,.62,0,.26,.34,.24),(0,.85,.04,.25,.2,.2)],.05),lin('#f4efe6'),0),(blob([(0,.38,-.1,.27,.2,.27),(-.2,.36,.18,.13,.13,.3),(.2,.36,.18,.13,.13,.3),(-.2,.17,.3,.1,.22,.1),(.2,.17,.3,.1,.22,.1)],.05),lin('#23262e'),0),(blob([(-.2,.04,.36,.1,.06,.16),(.2,.04,.36,.1,.06,.16)],.04),lin('#5a3219'),0),(blob([(0,1.16,.04,.21,.22,.2),(0,1.13,.24,.045,.05,.05)],.045),SK,0),(tube([(.27*math.cos(a),.62,.25*math.sin(a)) for a in np.linspace(0,math.tau,25)],[.05]*25,6),RD,0),(blob([(0,1.33,0,.22,.13,.21),(.12,1.42,-.1,.13,.09,.13),(.22,1.36,-.2,.09,.08,.08)],.045),RD,0),(blob([(0,.05,-.28,.13,.05,.13),(0,.12,-.28,.09,.05,.09),(0,.19,-.28,.045,.05,.045)],.035),lin('#4a2a12'),0)]+[(blob([(s*.08,1.2,.23,.028,.036,.02)],.014,smooth=0),NG,0) for s in(-1,1)])
# zapatilla
part('zapa','z',(0,0,0),[(blob([(0,.12,0,.42,.12,1.0)],.09),lin('#6b4a2a'),0),(blob([(0,.38,.42,.42,.33,.52)],.08),lin('#3d5f8f'),.02),(tube([(.40*math.cos(a),.50-.1*math.sin(a),.05+.18*math.sin(a)) for a in np.linspace(0,math.pi,14)],[.10]*14,8),lin('#efe6d4'),.02)])
json.dump(OUT,open('/home/claude/bingo/actores.json','w'));import os;print(os.path.getsize('/home/claude/bingo/actores.json')/1e6,'MB')
