# Escarcha, el hada de Navidad, esculpida en Blender (diseño propio)
import sys
src=open('/home/claude/work/actores.py').read();exec(src[:src.index("for r in(.1,.5,1.0)")])
rs=np.random.RandomState(4)
def on(me,x,y,k):
    z,n=onf(me,x,y);return Vector((x,y,z))-n*k,n
def lathe(prof,n=72,nf=0):
    """prof: (radio, y, pliegue)"""
    b=bmesh.new();R=[]
    for r,y,a in prof:R.append([b.verts.new((r*(1+a*math.cos(nf*t))*math.sin(t),y,r*(1+a*math.cos(nf*t))*math.cos(t))) for t in[k*math.tau/n for k in range(n)]])
    for A,B in zip(R[:-1],R[1:]):
        for k in range(n):b.faces.new((A[k],B[k],B[(k+1)%n],A[(k+1)%n]))
    b.faces.new(R[0][::-1]);b.faces.new(R[-1]);bmesh.ops.recalc_face_normals(b,faces=b.faces);bmesh.ops.triangulate(b,faces=b.faces);me=bpy.data.meshes.new('l');b.to_mesh(me);b.free();return me
def star(c,R,r,d):
    b=bmesh.new();q=[b.verts.new((c[0]+(R if i%2==0 else r)*math.sin(i*math.pi/5),c[1]+(R if i%2==0 else r)*math.cos(i*math.pi/5),c[2])) for i in range(10)];f=b.verts.new((c[0],c[1],c[2]+d));k=b.verts.new((c[0],c[1],c[2]-d))
    for i in range(10):b.faces.new((f,q[i],q[(i+1)%10]));b.faces.new((k,q[(i+1)%10],q[i]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces);bmesh.ops.split_edges(b,edges=b.edges[:]);me=bpy.data.meshes.new('s');b.to_mesh(me);b.free();return me
def curva(P,R,n=14):
    """tubo suave que pasa por tres puntos"""
    a,b,c=[Vector(p) for p in P];k=2*b-(a+c)/2;Q=[];W=[]
    for i in range(n+1):
        t=i/n;Q.append((1-t)**2*a+2*t*(1-t)*k+t*t*c);W.append(R[0]+(R[1]-R[0])*t*2 if t<.5 else R[1]+(R[2]-R[1])*(t-.5)*2)
    return tube(Q,W,12)
mixc=lambda a,b,t:[x+(y-x)*max(0,min(1,t)) for x,y in zip(a,b)]
SK,SK2,BL=lin('#c98b62'),lin('#a96a48'),lin('#d4654f')
RED,RED2,WH,GO=lin('#b5141f'),lin('#7c0b15'),lin('#fff8ee'),lin('#f2b632')
HA,HA2,BO,DK=lin('#2a130b'),lin('#70401f'),lin('#40200f'),lin('#160b08')
A='hada'
# ---------- cabeza ----------
hm=blob([(0,1.975,0,.345,.36,.335),(-.125,1.845,.14,.165,.15,.16),(.125,1.845,.14,.165,.15,.16),(0,1.725,.14,.115,.10,.12)],.03,smooth=3)
def skin(v,n):
    c=mixc(SK,SK2,.5-n.y*.5-.25)
    for s in(-1,1):c=mixc(c,BL,(.7-((v.x-s*.2)**2+(v.y-1.835)**2)*70)*(v.z>.05))
    return c
pc=[(hm,skin,0)]
nq,_=on(hm,0,1.875,.012);pc.append((blob([(nq.x,nq.y,nq.z,.042,.036,.046)],.012),mixc(SK,BL,.25),0))
# sonrisa
sm=[on(hm,x,1.765+.045*(x/.1)**2,-.004)[0] for x in np.linspace(-.1,.1,13)];pc.append((tube(sm,[.006+.008*math.sin(i/12*math.pi) for i in range(13)],8),lin('#7a1a22'),0))
for s in(-1,1):
    q,_=on(hm,s*.112,1.812,-.002);pc.append((blob([(q.x,q.y,q.z,.012,.012,.008)],.006,smooth=0),mixc(SK,SK2,.8),0))
# orejas de punta
for s in(-1,1):pc.append((blob([(s*.345,1.93,-.02,.05,.08,.045),(s*.40,2.0,-.04,.04,.07,.035),(s*.455,2.085,-.06,.022,.05,.02)],.02),lambda v,n:mixc(SK,BL,.3*(n.z>.2)),0))
# ojos: van en una pieza aparte para que brillen
EY=[];ojo=[];lid=[]
for s in(-1,1):
    e,n=on(hm,s*.14,1.965,.03);EY.append(e)
    ojo+=[(blob([(e.x,e.y,e.z,.078,.094,.046)],.017),lin('#fffdf8'),0),(blob([(e.x-s*.006,e.y-.004,e.z+.03,.052,.062,.024)],.012),lambda v,n,e=e:mixc(lin('#2c5a3c'),lin('#7fc08a'),(e.y-v.y)*9+.35),0),
          (blob([(e.x-s*.006,e.y-.004,e.z+.047,.028,.035,.012)],.008),DK,0),(blob([(e.x-s*.006+.022,e.y+.028,e.z+.056,.014,.014,.008)],.004,smooth=0),WH,0),(blob([(e.x-s*.006-.016,e.y-.026,e.z+.055,.007,.007,.004)],.003,smooth=0),WH,0)]
    # línea de pestañas y cejas
    L=[Vector((e.x+s*.092*math.cos(a),e.y+.012+.092*math.sin(a),e.z+.034-.03*abs(math.cos(a))**2)) for a in np.linspace(.12,math.pi-.02,11)];pc.append((tube(L,[.006+.008*math.sin(i/10*math.pi) for i in range(11)],6),DK,0))
    for a,l in((.25,.05),(.55,.045)):
        p0=Vector((e.x+s*.092*math.cos(a),e.y+.012+.092*math.sin(a),e.z+.02));pc.append((tube([p0,p0+Vector((s*l*math.cos(a-.2),l*math.sin(a+.25),-.004))],[.006,.001],5),DK,0))
    B=[on(hm,e.x+s*t,e.y+.165+.03*math.sin((t+.09)/.2*math.pi*.8),-.004)[0] for t in np.linspace(-.085,.11,8)];pc.append((tube(B,[.007,.011,.012,.012,.011,.009,.007,.004],6),HA,0))
    lid.append((blob([(e.x,e.y+.004,e.z+.012,.086,.102,.052)],.022),mixc(SK,SK2,.3),0))
# melena rizada
el=[(0,2.1,-.07,.37,.31,.36)]
for i in range(150):
    a,b=rs.uniform(0,math.tau),math.acos(rs.uniform(-.25,1));d=Vector((math.sin(b)*math.cos(a),math.cos(b),math.sin(b)*math.sin(a)))
    if d.z>.38 and d.y<.6:continue
    r=rs.uniform(.062,.09);el.append((d.x*.40,2.1+d.y*.34,-.07+d.z*.385,r,r,r))
for x in(-.21,-.075,.075,.21):el.append((x,2.25-abs(x)*.12,.2-abs(x)*.1,.08,.07,.08))
el+=[(0,1.82,-.17,.3,.2,.2),(0,1.68,-.14,.2,.12,.14)]
def hair(v,n):return mixc(HA,HA2,n.y*.4+.1+.45*noise.noise(v*9))
pc.append((blob(el,.034,smooth=1),hair,.04))
# tirabuzones por detrás y a los lados
for i,a in enumerate(np.linspace(-2.25,2.25,12)):
    bx_,bz_=math.sin(a)*.37,-.07-math.cos(a)*.35;L=rs.uniform(.5,.68)-(abs(a)>1.9)*.12;y0=2.0-(abs(a)>1.9)*.08;ph=rs.uniform(0,6);tw=(1 if i%2 else -1)*rs.uniform(15,19)
    Q=[Vector((bx_+.045*math.cos(ph+tw*t)*(.4+t),y0-t*L,bz_+.045*math.sin(ph+tw*t)*(.4+t))) for t in np.linspace(0,1,34)];pc.append((tube(Q,[.062-.03*t**2 for t in np.linspace(0,1,34)],8),hair,.012))
part(A,'cabeza',(0,1.66,0),pc,'cuerpo')
part(A,'ojos',(0,1.66,0),ojo,'cabeza');part(A,'parpados',(0,1.66,0),lid,'cabeza')
# corona
D=lambda a:Vector((.395*math.sin(a),2.03+.40*math.cos(a),.05+.2*math.cos(a)))
cr=[(tube([D(a) for a in np.linspace(-1.5,1.5,33)],[.022]*33,8),GO,0)]
for a in np.linspace(-1.2,1.2,7):
    if abs(a)>.25:cr.append((blob([(*(D(a)+Vector((0,.03,.012))),.03,.03,.03)],.012),GO,0))
cr.append((star(tuple(D(0)+Vector((0,.085,.03))),.13,.054,.036),GO,0))
part(A,'oro_corona',(0,1.66,0),cr,'cabeza')
# ---------- cuerpo ----------
tm=blob([(0,1.46,0,.2,.19,.155),(0,1.31,0,.165,.16,.135),(0,1.2,0,.15,.1,.13),(-.17,1.5,0,.085,.08,.085),(.17,1.5,0,.085,.08,.085)],.03)
NF=9
def falda(v,n):
    if n.y<-.3:return WH
    a=math.atan2(v.x,v.z);return mixc(RED,RED2,(.35-.5*math.cos(NF*a))*min(1,(1.15-v.y)*3.5)+(n.y<-.05)*.4)
sk=lathe([(.15,1.2,0),(.17,1.15,.0),(.215,1.08,.02),(.3,.98,.045),(.4,.87,.07),(.47,.79,.085),(.5,.745,.09),(.49,.725,.09),(.4,.76,.05),(.25,.8,0),(.1,.83,0),(.01,.84,0)],90,NF)
pc=[(tm,RED,0),(sk,falda,0),(tube([(0,1.58,0),(0,1.72,.01)],[.07,.066],12),SK,0)]
pc.append((blob([(.165*math.sin(a),1.6+.012*math.cos(a),.15*math.cos(a)+.0,.075,.058,.075) for a in np.linspace(0,math.tau,13)[:-1]],.022),WH,.06))
pc.append((blob([(.5*(1+.09*math.cos(NF*a))*math.sin(a),.745,.5*(1+.09*math.cos(NF*a))*math.cos(a),.062,.058,.062) for a in np.linspace(0,math.tau,37)[:-1]],.026),WH,.06))
pc.append((tube([(.158*math.sin(a),1.185,.136*math.cos(a)) for a in np.linspace(0,math.tau,33)],[.026]*33,8),DK,0))
part(A,'cuerpo',(0,1.15,0),pc)
go=[(bx((0,1.185,.158),(.1,.085,.03),.012,2),GO,0)]
for y in(1.44,1.32):
    q,_=on(tm,0,y,-.004);go.append((blob([(q.x,q.y,q.z,.026,.026,.016)],.008),GO,0))
part(A,'oro_cuerpo',(0,1.15,0),go,'cuerpo')
# piernas con medias de bastón de caramelo
def media(v,n):return RED if int((v.y+abs(v.x)*.5)*13)%2 else WH
lg=[]
for s,kz in((-1,.03),(1,.1)):
    lg+=[(curva([(s*.085,.9,0),(s*.092,.58,kz),(s*.088,.26,kz-.07)],[.072,.06,.05],26),media,0),(blob([(s*.088,.17,kz-.075,.066,.1,.075),(s*.088,.085,kz+.0,.056,.05,.105),(s*.088,.075,kz+.09,.04,.036,.05)],.02),BO,0),(blob([(s*.088,.27,kz-.07,.082,.042,.085)],.02),WH,.05)]
part(A,'piernas',(0,.86,0),lg,'cuerpo')
# brazos
def arm(s,P,nm,extra=()):
    d=(Vector(P[2])-Vector(P[1])).normalized();h=Vector(P[2])+d*.07;pc=[(curva(P,[.078,.066,.06]),RED,0),(blob([(*(Vector(P[2])+d*.005),.082,.06,.082)],.02),WH,.06),(blob([(*h,.056,.066,.054),(h.x-s*.03,h.y+.035,h.z+.04,.022,.034,.022)],.014),SK,0)]
    part(A,nm,P[0],pc+list(extra),'cuerpo');return h
h=arm(1,[(.2,1.5,0),(.39,1.46,.06),(.5,1.68,.16)],'brazod')
tip=h+Vector((.17,.42,.1))
part(A,'oro_varita',(.2,1.5,0),[(tube([h-Vector((.02,.05,.012)),tip],[.013,.009],8),GO,0)],'brazod')
part(A,'estrella',tuple(tip+Vector((.012,.03,.008))),[(star(tip+Vector((.012,.03,.008)),.115,.048,.034),lin('#ffe9a8'),0)],'brazod')
arm(-1,[(-.2,1.5,0),(-.37,1.36,.04),(-.47,1.17,.12)],'brazoi')
json.dump(OUT,open('/home/claude/bingo/hada.json','w'));import os;print(os.path.getsize('/home/claude/bingo/hada.json')/1e3,'KB')
