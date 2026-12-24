# construye el salón detallado en Blender (coordenadas del juego: Y hacia arriba) -> /tmp/salon.blend + /tmp/tex + /tmp/mats.json
import bpy,bmesh,json,math,random,os,numpy as np
from mathutils import Matrix,Vector,Euler,noise
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
d=json.load(open('/tmp/room.json'));FL,FXX,TX,TZ=d['FLOOR'],d['FXX'],d['TX'],d['TZ'];TAU=math.pi*2
OUT='/home/claude/bingo/';A='/tmp/ast/';R=random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
MATS={};OBJ=[]
def save(im,name,q=86):im.save(OUT+name,'WEBP',quality=q,method=5);return name
def lin(c):return [((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in c]
def hx(h):return lin([int(h[i:i+2],16)/255 for i in(1,3,5)])
def avg(im):
    a=np.asarray(im.convert('RGBA').resize((32,32),Image.BOX),'f')/255;w=a[...,3:]+1e-4;return lin(((a[...,:3]*w).sum((0,1))/w.sum()).tolist())
def mat(name,color=(1,1,1),tex=None,im=None,gloss=0,rough=.5,bump=0,tint=None,alpha=False,two=False):
    if name in MATS:return MATS[name]['b']
    c=list(color);b=c
    if tex and im is not None:b=[x*y for x,y in zip(c,avg(im))]
    if tint=='wall':b=[.2,.085,.06]
    if tint=='cort':b=[.3,.03,.04]
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*[min(.85,max(.004,x)) for x in b],1);n.inputs['Roughness'].default_value=1;n.inputs['Specular IOR Level'].default_value=0
    MATS[name]=dict(b=m,c=c,tex=tex,gloss=gloss,rough=rough,bump=bump,tint=tint,alpha=alpha,two=two,ri=None);return m
def add(name,me,ms,M=None,smooth=.7):
    if M is not None:me.transform(M)
    me.materials.clear()
    for m in(ms if isinstance(ms,(list,tuple)) else [ms]):me.materials.append(m)
    if not me.uv_layers:me.uv_layers.new(name='uv')
    me.uv_layers[0].name='uv'
    while len(me.uv_layers)>1:me.uv_layers.remove(me.uv_layers[-1])
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);OBJ.append((o,smooth));return o
def bme(f):
    b=bmesh.new();f(b);bmesh.ops.recalc_face_normals(b,faces=b.faces);me=bpy.data.meshes.new('x');b.to_mesh(me);b.free();return me
def cubeuv(me,S=(1,1),grain=None,off=(0,0)):
    """proyección en unidades reales; grain: eje (0,1,2) por el que corre la veta (u)"""
    uv=(me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='uv')).data
    for p in me.polygons:
        a=max(range(3),key=lambda i:abs(p.normal[i]));ax=[i for i in range(3) if i!=a]
        if grain is not None and grain in ax:ax=[grain]+[i for i in ax if i!=grain]
        elif grain is None and ax[0]==1:ax=[ax[1],1]
        for li in p.loop_indices:
            v=me.vertices[me.loops[li].vertex_index].co;uv[li].uv=((v[ax[0]]+off[0])/S[0],(v[ax[1]]+off[1])/S[1])
    return me
def box(w,h,dp,bev=.05,seg=3):
    def f(b):
        bmesh.ops.create_cube(b,size=1);bmesh.ops.scale(b,vec=(w,h,dp),verts=b.verts)
        if bev:bmesh.ops.bevel(b,geom=b.edges[:],offset=min(bev,.45*min(w,h,dp)),segments=seg,profile=.5,affect='EDGES')
    return bme(f)
def lathe(prof,n=40):
    def f(b):
        rs=[[b.verts.new((r*math.sin(k*TAU/n),y,r*math.cos(k*TAU/n))) for k in range(n)] if r>1e-4 else [b.verts.new((0,y,0))] for r,y in prof]
        for p,q in zip(rs[:-1],rs[1:]):
            for k in range(n):
                k1=(k+1)%n;v=[p[k%len(p)],p[k1%len(p)],q[k1%len(q)],q[k%len(q)]];v=list(dict.fromkeys(v))
                if len(v)>2:
                    try:b.faces.new(v)
                    except ValueError:pass
    return bme(f)
T=lambda x,y,z,ry=0,rx=0,rz=0,s=1:Matrix.Translation((x,y,z))@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(s,4)
def smoothprof(pts,k=6):
    P=[Vector((*p,0)) for p in pts];o=[]
    for i in range(len(P)-1):
        a,b,c,e=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for j in range(k):
            t=j/k;q=.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3);o.append((max(0,q.x),q.y))
    return o+[(P[-1].x,P[-1].y)]

# ---------- texturas ----------
hw=Image.open(A+'hardwood2_diffuse.jpg').convert('RGB')
fl=ImageEnhance.Color(hw).enhance(.95);save(fl,'t-suelo.webp',84);Mfloor=mat('suelo',(.36,.205,.12),'t-suelo.webp',fl,gloss=1.0,rough=.34,bump=.9)
pl=hw.crop((990,10,2044,122));w2=Image.new('RGB',(pl.width*2,pl.height*2));w2.paste(pl,(0,0));w2.paste(pl.transpose(0),(pl.width,0));w2.paste(w2.crop((0,0,w2.width,pl.height)).transpose(1),(0,pl.height));w2=w2.resize((1024,256),Image.LANCZOS);save(w2,'t-madera.webp',86)
Mwal=mat('nogal',(.165,.083,.048),'t-madera.webp',w2,gloss=.55,rough=.45,bump=.5);Moak=mat('roble',(.30,.16,.085),'t-madera.webp',w2,gloss=.45,rough=.5,bump=.5);Mbeam=mat('viga',(.125,.066,.04),'t-madera.webp',w2,bump=.9)
br=Image.open(A+'brick_diffuse.jpg').convert('RGB');save(br,'t-ladrillo.webp',82);Mbrk=mat('ladrillo',(.62,.42,.34),'t-ladrillo.webp',br,bump=1.5);Msoot=mat('ladrillo_hollin',(.10,.07,.06),'t-ladrillo.webp',br,bump=1.5)
def weave(S,base,var,n=2):
    r=np.random.default_rng(3);y,x=np.mgrid[0:S,0:S];p=S/64*n/2;a=.5+.5*np.sin(x*TAU/p)*np.sign(np.sin(y*TAU/p/2+.01));b=.5+.5*np.sin(y*TAU/p)*np.sign(np.sin(x*TAU/p/2+.01));v=.62+.38*np.maximum(a,b)*1.0+r.normal(0,.035,(S,S))
    return Image.fromarray((np.clip(np.array(base)[None,None]*v[...,None],0,1)*255).astype('u1'))
kn=None
def knit(S):
    y,x=np.mgrid[0:S,0:S];p=S/10;u=(x%p)/p-.5;v=((y+np.abs(u)*p*1.3)%(p*.75))/(p*.75)-.5;h=np.clip(1-(u*1.0)**2*3.4-(v*1.55)**2,0,1)**.5;h*=.75+.25*np.abs(np.sin(u*math.pi*2));v_=.35+.65*h+np.random.default_rng(1).normal(0,.03,(S,S));return Image.fromarray((np.clip(v_,0,1)*255).astype('u1')).convert('RGB')
kn=knit(256);save(kn,'t-punto.webp',85);li=weave(256,(1,1,1),0);save(li,'t-tela.webp',85)
Mst=[mat('punto_rojo',hx('#b3202c'),'t-punto.webp',kn,bump=1.3),mat('punto_verde',hx('#24573c'),'t-punto.webp',kn,bump=1.3)];Mwool=mat('lana',(.80,.75,.66),'t-punto.webp',kn,bump=1.2)
Mcur=mat('cortina',(1,1,1),'t-tela.webp',li,tint='cort',two=True)
bk=hw.crop((100,650,1000,1000)).resize((512,256)).convert('L');bk=np.asarray(bk,'f')/255;yy,xx=np.mgrid[0:256,0:512];cr=np.abs(np.sin(yy*.14+3*np.sin(xx*.02)+2.2*np.sin(xx*.053+yy*.02)));bkI=Image.fromarray((np.clip((.25+.75*cr**.55)*(.55+.6*bk),0,1)*255).astype('u1')).convert('RGB');save(bkI,'t-corteza.webp',84);Mbark=mat('corteza',(.20,.125,.08),'t-corteza.webp',bkI,bump=1.8)
S=256;rg=Image.new('RGB',(S,S),'#d9b27c');q=ImageDraw.Draw(rg)
for i in range(18,0,-1):e=i*7.1;q.ellipse((S/2-e,S/2-e*.97,S/2+e,S/2+e*.97),fill=('#c99a60' if i%2 else '#deb985'))
save(rg,'t-anillos.webp',84);Mend=mat('corte',(.55,.42,.30),'t-anillos.webp',rg)
Mgold=mat('dorado',(.62,.36,.09),gloss=-1.0,rough=.25);Mcream=mat('crema',(.70,.62,.50));Mwax=mat('cera',(.86,.74,.55));Mpage=mat('paginas',(.62,.52,.36));Msnow=mat('nieve',(.82,.86,.92))
Mwall=mat('papel',(1,1,1),tint='wall');Mceil=mat('techo',(.42,.33,.24))

# alfombra: dibujo del juego con pelo tejido y flecos
W=1024;rug=Image.new('RGB',(W,W),'#3a0f14');q=ImageDraw.Draw(rug);C=W/2
for col,r in [('#e6d6ba',1),('#7d1826',.965),('#d8c49c',.845),('#1d4a38',.815),('#d8c49c',.585),('#7d1826',.56),('#d8c49c',.2),('#1d4a38',.18)]:q.ellipse((C-C*r,C-C*r,C+C*r,C+C*r),fill=col)
for n,r,s in [(30,.905,24),(20,.70,44),(9,.385,62),(1,0,56)]:
    for i in range(n):
        a=i*TAU/n;cx,cy=C+C*r*math.cos(a),C+C*r*math.sin(a)
        for k in range(6):
            t=a+k*TAU/6;P=lambda u,v:(cx+s*(u*math.cos(t)-v*math.sin(t)),cy+s*(u*math.sin(t)+v*math.cos(t)));w=max(2,int(s*.1));q.line([P(0,0),P(1,0)],fill='#e6d6ba',width=w)
            for g in(.45,.7):q.line([P(g,0),P(g+.22,.26)],fill='#e6d6ba',width=w);q.line([P(g,0),P(g+.22,-.26)],fill='#e6d6ba',width=w)
rn=np.random.default_rng(5);a=np.asarray(rug.filter(ImageFilter.GaussianBlur(.8)),'f')/255;y,x=np.mgrid[0:W,0:W];pile=.80+.13*np.sin(x*1.57)*np.sin(y*1.57)+rn.normal(0,.085,(W,W))+.07*np.sin(x*.013+y*.02);rug=Image.fromarray((np.clip(a*pile[...,None],0,1)*255).astype('u1'));save(rug,'t-alfombra.webp',84);Mrug=mat('alfombra',(.85,.85,.85),'t-alfombra.webp',rug,bump=1.1)
def rugm(b):
    n=96;v=[[b.verts.new((r*math.sin(k*TAU/n),h,r*math.cos(k*TAU/n))) for k in range(n)] for r,h in((11.5,.0),(11.5,.13),(11.38,.2),(8,.21),(4,.21),(1,.21))];c=b.verts.new((0,.21,0))
    for p,q_ in zip(v[:-1],v[1:]):
        for k in range(n):b.faces.new((p[k],p[(k+1)%n],q_[(k+1)%n],q_[k]))
    for k in range(n):b.faces.new((v[-1][k],v[-1][(k+1)%n],c))
me=bme(rugm);uv=me.uv_layers.new(name='uv').data
for l in me.loops:v=me.vertices[l.vertex_index].co;uv[l.index].uv=(.5+v.x/23.02,.5+v.z/23.02)
add('alfombra',me,Mrug,T(0,FL+.01,4))
def fringe(b):
    for i in range(300):
        a=i*TAU/300;c,s=math.cos(a),math.sin(a);r1=11.45;r2=12.0+R.random()*.16;w=.055;t=R.uniform(-.06,.06)
        P=lambda r,o,y:b.verts.new((r*s+o*c,y,r*c-o*s));b.faces.new((P(r1,-w,.1),P(r1,w,.1),P(r2,w+t,.03),P(r2,-w+t,.03)))
add('flecos',bme(fringe),mat('flecos',(.62,.52,.38),two=True),T(0,FL+.01,4))

# ---------- caja ----------
def plane(w,h,M,m,S=(1,1),off=(0,0),flip=False):
    me=bpy.data.meshes.new('p');me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]);uv=me.uv_layers.new(name='uv').data
    for i,(a,b) in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv[i].uv=(a*w/S[0]+off[0],b*h/S[1]+off[1])
    return add('plano',me,m,M)
plane(44.2,43.2,T(0,FL,5.5)@Matrix.Rotation(-math.pi/2,4,'X'),Mfloor,(18,9))
plane(44.2,43.2,T(0,15,5.5)@Matrix.Rotation(math.pi/2,4,'X'),Mceil)
WL=[(0,-16,44,0),(-22,5.5,43,math.pi/2),(22,5.5,43,-math.pi/2),(0,27,44,math.pi)]
def B(name,w,h,dp,M,m,grain=None,bev=.05,S=(7,1.75),seg=2):
    me=box(w,h,dp,bev,seg);cubeuv(me,S,grain,(R.random()*7,R.random()*2));return add(name,me,m,M)
PH=7.7
for x,z,w,a in WL:
    G=T(x,0,z,a);plane(w,29,G@T(0,2.5,0),Mwall,(44,29),(0,0))
    plane(w,PH,G@T(0,FL+PH/2,.06),Mwal,(7,1.75))
    def bar(w_,h_,d_,X,Y,Z,g=0,b=.05):B('mold',w_,h_,d_,G@T(X,Y,Z),Mwal,g,b)
    bar(w,1.0,.42,0,FL+.5,.21);bar(w,.16,.56,0,FL+1.06,.24,b=.07);bar(w,.62,.3,0,FL+PH-.55,.2);bar(w,.2,.72,0,FL+PH-.12,.32,b=.08);bar(w,.14,.5,0,FL+PH-.3,.26,b=.06)
    bar(w,.62,.26,0,FL+1.36,.17);bar(w,.5,.26,0,FL+PH-1.02,.17)
    n=round(w/3.6);st=w/n
    for i in range(n+1):
        X=-w/2+i*st;bar(.62,PH-2.75,.22,max(-w/2+.31,min(w/2-.31,X)),FL+PH/2+.16,.17,1)
    for i in range(n):
        X=-w/2+(i+.5)*st;yb,yt=FL+1.5,FL+PH-1.2;cw,ch=st-1.02,yt-yb-.35
        me=bme(lambda b:None)
        def pan(b):
            r=[((cw+.36)/2,(ch+.36)/2,.05),(cw/2,ch/2,.13),((cw-.2)/2,(ch-.2)/2,.13),((cw-.9)/2,(ch-.9)/2,.25)];V=[[b.verts.new((sx*x_,sy*y_,z_)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for x_,y_,z_ in r]
            for p,q_ in zip(V[:-1],V[1:]):
                for k in range(4):b.faces.new((p[k],p[(k+1)%4],q_[(k+1)%4],q_[k]))
            b.faces.new(V[-1])
        me=bme(pan);cubeuv(me,(7,1.75),1,(R.random()*7,R.random()*2));add('panel',me,Mwal,G@T(X,(yb+yt)/2,.05),.3)
    for hh,dd,yy_ in((.9,.35,14.45),(.35,.8,14.05),(.25,.5,13.75)):bar(w,hh,dd,0,yy_,dd/2,b=.1)
for i in range(-3,4):B('viga',1.1,1.3,43,T(i*7,14.3,5.5),Mbeam,2,.09,(7,1.75))

# ---------- chimenea ----------
BS=(9.5,9.5)
def brk(w,h,dp,x,y,z,m=None):me=box(w,h,dp,.06,2);me.transform(T(x,y,z));cubeuv(me,BS);add('ladrillo',me,m or Mbrk)
brk(3,9.6,3.2,FXX-3.9,FL+4.8,-14.4);brk(3,9.6,3.2,FXX+3.9,FL+4.8,-14.4);brk(4.9,3,3.2,FXX,FL+8.1,-14.4);brk(6.6,17.5,2.2,FXX,6.3,-14.9)
brk(4.9,6.7,.2,FXX,FL+3.4,-15.6,Msoot);brk(.12,6.6,2.9,FXX-2.42,FL+3.3,-14.3,Msoot);brk(.12,6.6,2.9,FXX+2.42,FL+3.3,-14.3,Msoot)
for i in range(9): # arco adovelado
    t=(i-4)*.115;me=box(.56,1.3,.5,.05,2);me.transform(T(0,0,0,0,0,-t));me.transform(T(FXX+math.sin(t)*5.3,FL+6.05+(math.cos(t)-1)*5.3+1.05,-12.72));cubeuv(me,BS,1,(i*1.7,i*.9));add('dovela',me,Mbrk)
me=box(12.4,.55,5.2,.09,3);me.transform(T(FXX,FL+.27,-13.5));cubeuv(me,(9.5,9.5));add('hogar',me,mat('piedra',(.30,.25,.21),'t-ladrillo.webp',br,bump=1.1,gloss=.25,rough=.6))
for w,h,dp,y in((12.2,.42,4.9,10.15),(11.6,.3,4.5,9.8),(11.1,.26,4.1,9.53),(10.7,.5,3.7,9.15)):B('repisa',w,h,dp,T(FXX,FL+y,-14.1),Mwal,0,.1,seg=3)
for sx in(-1,1):
    me=lathe(smoothprof([(0,0),(.42,0),(.42,.25),(.2,.5),(.33,1.0),(.17,1.5),(.3,1.75),(0,1.8)]),18);me.transform(T(FXX+sx*4.95,FL+7.15,-12.35,s=.98));cubeuv(me,(7,1.75),1);add('mensula',me,Mwal)
# leños con corteza, brasas y morillos
def log(L,r,M,seed):
    n,k=26,22
    def f(b):
        V=[]
        for i in range(k+1):
            u=i/k
            V.append([b.verts.new(((u-.5)*L,*(lambda a,rr:(rr*math.sin(a),rr*math.cos(a)))(j*TAU/n,r*(1+.10*noise.noise(Vector((u*5,math.cos(j*TAU/n)*1.4,seed+math.sin(j*TAU/n)*1.4)))+.055*abs(math.sin(j*TAU/n*6.5+3*noise.noise(Vector((u*3,j*.3,seed))))))))) for j in range(n)])
        for p,q_ in zip(V[:-1],V[1:]):
            for j in range(n):b.faces.new((p[j],p[(j+1)%n],q_[(j+1)%n],q_[j])).material_index=0
        for v in(V[0],V[-1]):
            c=b.verts.new((v[0].co.x,0,0))
            for j in range(n):b.faces.new((v[j],v[(j+1)%n],c)).material_index=1
    me=bme(f);uv=me.uv_layers.new(name='uv').data
    for p in me.polygons:
        js=[]
        for li_ in p.loop_indices:
            v=me.vertices[me.loops[li_].vertex_index].co
            if p.material_index:uv[li_].uv=(.5+v.y/r*.42,.5+v.z/r*.42)
            else:js.append((li_,v.x/L*1.5,(math.atan2(v.y,v.z)/TAU)%1))
        if js:
            wrap=max(j[2] for j in js)-min(j[2] for j in js)>.5
            for li_,a_,b_ in js:uv[li_].uv=(a_,(b_+1 if wrap and b_<.5 else b_)*2)
    add('leno',me,[Mbark,Mend],M)
for (L,r,x,y,z,ry,rz),s in zip([(3.7,.46,-.1,1.15,-14.7,.06,.02),(3.4,.42,.25,1.12,-13.6,-.1,-.02),(3.1,.38,.0,1.85,-14.15,.28,.10),(2.7,.3,.2,2.42,-14.3,-.35,-.12)],range(4)):log(L,r,T(FXX+x,FL+y,z,ry,0,rz),s*7)
Miron=mat('hierro',(.035,.033,.032),gloss=.5,rough=.4)
for x in(-1.35,1.35):
    B('morillo',.12,.12,2.4,T(FXX+x,FL+.75,-13.9),Miron,bev=.03);me=lathe(smoothprof([(0,0),(.3,0),(.1,.12),(.09,.7),(.17,.85),(.09,1.0),(.09,1.5),(.2,1.7),(.17,1.9),(0,2.0)],4),18);add('morillo',me,Miron,T(FXX+x,FL+.5,-12.65))

# ---------- velas ----------
def candle(x,y,z,h,r):
    s=R.random()*9
    def f(b):
        n=26;ys=[0,.04]+[h*k/9 for k in range(1,9)]+[h-.05,h,h-.02,h-.09];V=[]
        for i,yy_ in enumerate(ys):
            row=[]
            for j in range(n):
                a=j*TAU/n;rr=r*(1.05 if i<2 else 1)
                if 2<=i<=11:rr+=r*.13*max(0,noise.noise(Vector((math.sin(a)*2.2,math.cos(a)*2.2,s)))*2.2)*min(1,(yy_/h)*1.3)
                if i==12:rr=r*.8
                if i==13:rr=r*.25
                row.append(b.verts.new((rr*math.sin(a),yy_+(.05*noise.noise(Vector((math.sin(a)*1.5,math.cos(a)*1.5,s+4))) if i in(10,11) else 0),rr*math.cos(a))))
            V.append(row)
        for p,q_ in zip(V[:-1],V[1:]):
            for j in range(n):b.faces.new((p[j],p[(j+1)%n],q_[(j+1)%n],q_[j]))
        b.faces.new(V[-1])
    add('vela',bme(f),Mwax,T(x,y,z));add('platito',lathe(smoothprof([(0,0),(r*1.2,0),(r*1.75,.09),(r*1.7,.13),(r*1.1,.06),(0,.06)],2),20),Mgold,T(x,y-.02,z))
    me=lathe([(0,0),(.018,0),(.014,.13),(0,.14)],6);add('mecha',me,Miron,T(x,y+h-.09,z))
for x,y,z in d['CD']:
    h=y-(FL+10.4);candle(x,FL+10.36,-13.4,h-.0,.24)

# ---------- calcetines: forma blanda de punto ----------
for i in range(4):
    x=FXX-4.6+i*2.35
    path=[((.5,0),.56),((.5,-.8),.55),((.5,-1.5),.54),((.55,-2.0),.58),((.95,-2.42),.56),((1.45,-2.55),.5),((1.85,-2.6),.36),((2.02,-2.6),.08)]
    def f(b):
        P=[];K=5
        for k in range(len(path)-1):
            for j in range(K):
                t=j/K;p0,p1,p2,p3=[Vector((*path[max(0,min(len(path)-1,k+o_))][0],0)) for o_ in(-1,0,1,2)];q_=.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3);P.append((q_,path[k][1]*(1-t)+path[k+1][1]*t))
        P.append((Vector((*path[-1][0],0)),path[-1][1]));V=[];n=22
        for k,(c,r) in enumerate(P):
            tg=(P[min(k+1,len(P)-1)][0]-P[max(k-1,0)][0]).normalized();nn=Vector((-tg.y,tg.x,0))
            V.append([b.verts.new(c+nn*(r*math.cos(j*TAU/n)*(1+.05*noise.noise(Vector((k*.3,j*.5,i*9)))))+Vector((0,0,1))*(r*.5*math.sin(j*TAU/n)+.04*noise.noise(Vector((k*.4,j*.4,i*5))))) for j in range(n)])
        for p,q_ in zip(V[:-1],V[1:]):
            for j in range(n):b.faces.new((p[j],p[(j+1)%n],q_[(j+1)%n],q_[j]))
        b.faces.new(V[-1])
    me=bme(f);cubeuv(me,(1.5,1.5),0);M=T(x,FL+9.25,-12.02,0,R.uniform(-.03,.03),R.uniform(-.05,.05));add('calcetin',me,Mst[i%2],M)
    def cuff(b):
        n,k=40,9
        V=[[b.verts.new(((.5+(.66+.09*math.sin(j/k*math.pi)+.035*noise.noise(Vector((a_*2.2,j*1.3,i*3))))*math.cos(a_*TAU/n)),-.42+.62*j/k,(.40+.09*math.sin(j/k*math.pi)+.035*noise.noise(Vector((a_*2.9,j*1.7,i*3+5))))*math.sin(a_*TAU/n))) for a_ in range(n)] for j in range(k+1)]
        for p,q_ in zip(V[:-1],V[1:]):
            for j in range(n):b.faces.new((p[j],p[(j+1)%n],q_[(j+1)%n],q_[j]))
        b.faces.new(V[-1]);b.faces.new(V[0])
    me=bme(cuff);cubeuv(me,(1.1,1.1),0);add('vuelta',me,Mwool,M)
    me=bme(lambda b:bmesh.ops.create_uvsphere(b,u_segments=12,v_segments=8,radius=.1));add('gancho',me,Mgold,T(x+.5,FL+9.62,-12.05))

# ---------- ventanas ----------
for k,m in enumerate(d['ms']):
    if m['sec']!='ventanas' or m['t'] not in('BoxGeometry','SphereGeometry'):continue
    M=Matrix(np.array(m['mw']).reshape(4,4).T.tolist())
    if m['par']:me=box(*m['par'],.055,2);add('marco',me,Mcream,M)
    else:
        me=bme(lambda b:bmesh.ops.create_uvsphere(b,u_segments=12,v_segments=7,radius=.6))
        for v in me.vertices:v.co*=1+.16*noise.noise(v.co*2.4+Vector((k,0,0)))
        add('nieve',me,Msnow,M)
def curtain(M,side,seed):
    nx,ny=54,16;Wd=2.5
    def f(b):
        V=[]
        for j in range(ny+1):
            v=j/ny;row=[];ga=1-.30*math.exp(-((v-.60)/.16)**2) # recogida con lazo
            for i in range(nx+1):
                u=i/nx;ph=u*TAU*6.5+noise.noise(Vector((u*4,seed,0)))*2.6+v*.7*noise.noise(Vector((u*3,seed+3,v)));am=(.20+.17*v)*(1-.25*(1-ga)/.3);X=(u-.5)*Wd*ga+side*(1-ga)*1.0*1.2+.05*math.sin(ph*2);row.append(b.verts.new((X,-v*10.6-.10*noise.noise(Vector((u*7,seed,2)))*(v>.97),am*math.sin(ph)+.12*noise.noise(Vector((u*2,v*3,seed)))+.04*math.sin(ph*2.1))))
            V.append(row)
        for p,q_ in zip(V[:-1],V[1:]):
            for i in range(nx):b.faces.new((p[i],p[i+1],q_[i+1],q_[i]))
    me=bme(f);uv=me.uv_layers.new(name='uv').data
    for l in me.loops:i=l.vertex_index;uv[l.index].uv=((i%(nx+1))/nx*4,(i//(nx+1))/ny*8)
    add('cortina',me,Mcur,M,2.5)
    me=bme(lambda b:None)
    def tie(b):
        n,m_=24,6
        V=[[b.verts.new((side*.36+(.98+.10*math.cos(t*TAU/m_))*math.cos(a*TAU/n),-6.35+.17*math.sin(t*TAU/m_)-.12*math.cos(a*TAU/n)*side,(.42+.10*math.cos(t*TAU/m_))*math.sin(a*TAU/n))) for t in range(m_)] for a in range(n)]
        for a in range(n):
            for t in range(m_):b.faces.new((V[a][t],V[(a+1)%n][t],V[(a+1)%n][(t+1)%m_],V[a][(t+1)%m_]))
    add('alzapano',bme(tie),Mgold,M)
for x,z,a,_ in d['WIN']:
    G=T(x,3.2,z,a)
    for s in(-1,1):curtain(G@T(s*5.75,4.72,.95),s,R.random()*50)
    me=bme(lambda b:bmesh.ops.create_cone(b,cap_ends=True,segments=20,radius1=.12,radius2=.12,depth=15.6));me.transform(Matrix.Rotation(math.pi/2,4,'Y'));add('barra',me,Mgold,G@T(0,4.8,.95))
    for s in(-1,1):add('remate',lathe(smoothprof([(0,-.3),(.13,-.28),(.13,-.15),(.26,.1),(.2,.32),(.06,.45),(0,.5)],2),14),Mgold,G@T(s*7.95,4.8,.95)@Matrix.Rotation(-s*math.pi/2,4,'Z'))

# ---------- estantería y libros ----------
Bc=[mat('cuero%d'%i,hx(c),gloss=.35,rough=.5) for i,c in enumerate(['#5b1f1a','#1f3a2e','#23304d','#6b4a23','#3a2418','#7a5a2e','#4a1c2e','#2f4a4a','#8a6d45'])]
B('lib_fondo',.3,17,10.2,T(21.75,FL+8.5,14),Mwal,1)
for z in(8.95,19.05):B('lib_lado',2.3,17.2,.42,T(20.85,FL+8.6,z),Mwal,1,.07)
B('lib_top',2.7,.5,11,T(20.7,FL+17.3,14),Mwal,2,.14,seg=3);B('lib_zoc',2.4,.9,10.6,T(20.8,FL+.45,14),Mwal,2,.09)
def book(w,h,dp,M,m):
    def f(b):
        c=.05 # tapa con lomo redondeado hacia -X
        n=7;prof=[(dp/2,-w/2),(-dp/2+.1,-w/2)]+[(-dp/2+.1-.16*math.sin((k+1)*math.pi/(n+1)),-w/2+w*(k+1)/(n+1)) for k in range(n)]+[(-dp/2+.1,w/2),(dp/2,w/2)]
        lo=[b.verts.new((x_,0,z_)) for x_,z_ in prof];hi=[b.verts.new((x_,h,z_)) for x_,z_ in prof]
        for i in range(len(prof)-1):b.faces.new((lo[i],lo[i+1],hi[i+1],hi[i]))
        # hojas
        W_=w/2-.045;V=[b.verts.new(p) for p in((-dp/2+.12,.06,-W_),(dp/2-.07,.06,-W_),(dp/2-.07,.06,W_),(-dp/2+.12,.06,W_),(-dp/2+.12,h-.07,-W_),(dp/2-.07,h-.07,-W_),(dp/2-.07,h-.07,W_),(-dp/2+.12,h-.07,W_))]
        for q_ in((4,5,6,7),(0,3,2,1),(1,2,6,5)):b.faces.new([V[i] for i in q_]).material_index=1
        for yb in((.13,.17),(.80,.84),(.87,.89)) if w>.3 else((.15,.18),(.84,.87)):
            r=[[b.verts.new((x_-.012,h*yy_,z_*1.01)) for x_,z_ in prof[1:-1]] for yy_ in yb]
            for i in range(len(prof)-3):b.faces.new((r[0][i],r[0][i+1],r[1][i+1],r[1][i])).material_index=2
    me=bme(f);add('libro',me,[m,Mpage,Mgold],M,.9)
for s in range(5):
    y=FL+1.0+s*3.2;B('balda',2.2,.28,9.8,T(20.85,y-.14,14),Mwal,2,.05);z=9.35;run=R.choice(Bc);left=0
    while z<18.5:
        if R.random()<.07:z+=.7+R.random()*.8;continue
        if left<=0:run=R.choice(Bc);left=R.choice([1,1,2,4,5]);hh=1.75+R.random()*.85;ww=.26+R.random()*.32
        left-=1;w=ww+R.random()*.03
        if z+w>18.6:break
        t=.13 if R.random()<.08 else 0;book(w,hh-R.random()*.05,1.45,T(20.55+R.random()*.08,y,z+w/2+t*.8,0,t),run);z+=w+.02+t*1.9
for i in range(3):book(.36,2.0,1.5,T(20.6,FL+17.62+i*.4,12.2+i*.05,.2*i-.2)@Matrix.Rotation(math.pi/2,4,'X'),Bc[(i*4+1)%9])

# ---------- regalos ----------
def paper(name,c1,c2,kind):
    S=256;im=Image.new('RGB',(S,S),c1);q=ImageDraw.Draw(im)
    if kind=='rayas':
        for i in range(8):q.rectangle((i*32,0,i*32+11,S),fill=c2)
    if kind=='lunares':
        for i in range(8):
            for j in range(8):x,y=i*32+(j%2)*16,j*32+8;q.ellipse((x-6,y-6,x+6,y+6),fill=c2);q.ellipse((x-6-S,y-6,x+6-S,y+6),fill=c2)
    if kind=='copos':
        for x,y,s in((64,64,38),(192,192,38),(192,64,17),(64,192,17)):
            for k in range(6):
                a=k*TAU/6;q.line((x,y,x+s*math.cos(a),y+s*math.sin(a)),fill=c2,width=3)
                for g in(.5,.78):
                    for o_ in(-.7,.7):px,py=x+s*g*math.cos(a),y+s*g*math.sin(a);q.line((px,py,px+s*.28*math.cos(a+o_),py+s*.28*math.sin(a+o_)),fill=c2,width=3)
    if kind=='escoces':
        o=Image.new('RGBA',(S,S));q=ImageDraw.Draw(o);r=int(c2[1:3],16),int(c2[3:5],16),int(c2[5:7],16)
        for i in range(4):q.rectangle((i*64,0,i*64+22,S),fill=(*r,110));q.rectangle((i*64+40,0,i*64+43,S),fill=(240,220,160,150))
        p=Image.new('RGBA',(S,S));p=o.transpose(Image.ROTATE_90);im.paste(o,(0,0),o);im.paste(p,(0,0),p)
    a=np.asarray(im,'f')+np.random.default_rng(2).normal(0,3,(S,S,1));im=Image.fromarray(np.clip(a,0,255).astype('u1'));save(im,f't-{name}.webp',84);return mat(name,(.9,.9,.9),f't-{name}.webp',im,gloss=.3,rough=.4)
Pp=[paper('papel1','#8e1b26','#d8b56a','copos'),paper('papel2','#efe4cf','#a3212d','rayas'),paper('papel3','#1f4a37','#e9dcc0','lunares'),paper('papel4','#9a2029','#17382b','escoces'),paper('papel5','#b08a5c','#f1e6d2','copos'),paper('papel6','#22324f','#d8b56a','lunares')]
Rb=[mat('cinta_oro',(.60,.36,.09),gloss=.8,rough=.3,two=True),mat('cinta_roja',(.42,.02,.03),gloss=.6,rough=.35,two=True),mat('cinta_crema',(.78,.68,.52),gloss=.5,rough=.4,two=True)]
def bow(r):
    def f(b):
        w=r*.30
        def strip(P):
            V=[(b.verts.new(p-n*w/2),b.verts.new(p+n*w/2)) for p,n in P]
            for (a,c),(e,g) in zip(V[:-1],V[1:]):b.faces.new((a,c,g,e))
        for k in range(8):
            a=k*TAU/8+(.2 if k%2 else 0);D=Vector((math.cos(a),0,math.sin(a)));N=Vector((-math.sin(a),0,math.cos(a)));H=r*(.55 if k%2 else .95);O=r*(.75 if k%2 else 1.05);P=[]
            for i in range(11):
                t=i/10;P.append((D*(O*math.sin(t*math.pi)**.8*(1 if t<.5 else .92))+Vector((0,H*math.sin(t*math.pi)*(.35+.65*(t))+.02,0)),N*(.35+.65*math.sin(t*math.pi))))
            strip(P)
        for a in(.6,3.6):
            D=Vector((math.cos(a),0,math.sin(a)));N=Vector((-math.sin(a),0,math.cos(a)));strip([(D*(r*.2+r*1.5*i/8)+Vector((0,.03+r*.16*abs(math.sin(i*.9)),0)),N*.9) for i in range(9)])
    return bme(f)
i=0
for k,m in enumerate(d['ms']):
    if m['sec']!='regalos':continue
    if k%1==0 and (sum(1 for q_ in d['ms'][:k] if q_['sec']=='regalos')%3)==0:
        w,h,_=m['par'];M=Matrix(np.array(m['mw']).reshape(4,4).T.tolist());me=box(w,h,w,.05,2);cubeuv(me,(2.1,2.1),None,(i*.3,i*.2));add('regalo',me,Pp[i%6],M);rb=Rb[(i*2+(i//6))%3];rw=w*.13
        for a in(0,1):
            me=box(w*1.012,h*1.012,rw,.02,1) if a else box(rw,h*1.012,w*1.012,.02,1);add('cinta',me,rb,M)
        add('lazo',bow(w*.27),rb,M@T(0,h/2,0,i*.7));i+=1

# ---------- lámparas y mesitas ----------
Mcer=mat('ceramica',(.05,.16,.13),gloss=1.3,rough=.16)
for x,z in d['LP']:
    me=lathe(smoothprof([(0,5.15),(1.62,5.15),(1.78,5.06),(1.72,4.93),(1.5,4.86),(.5,4.8),(.32,4.55),(.46,4.1),(.6,3.6),(.4,3.0),(.25,2.5),(.33,2.1),(.27,1.6),(.5,1.2),(.62,.9),(.0,.8)],3),26);cubeuv(me,(7,1.75),1);add('mesita',me,Moak,T(x,FL,z))
    for k in range(3):
        a=k*TAU/3+.5;P=[(0.35,1.15,.17),(.85,1.05,.15),(1.3,.6,.12),(1.62,.16,.12),(1.85,.13,.13)]
        def f(b):
            V=[]
            for (r_,y_,w_) in smoothleg:V.append([b.verts.new((r_+w_*math.cos(t*TAU/10)*.6,y_+w_*math.sin(t*TAU/10),w_*math.cos(t*TAU/10+math.pi/2))) for t in range(10)])
            for p,q_ in zip(V[:-1],V[1:]):
                for t in range(10):b.faces.new((p[t],p[(t+1)%10],q_[(t+1)%10],q_[t]))
            b.faces.new(V[-1])
        smoothleg=[tuple(np.interp(s,range(len(P)),[p[c] for p in P]) for c in range(3)) for s in np.linspace(0,len(P)-1,14)]
        me=bme(f);cubeuv(me,(7,1.75),0);add('pata',me,Moak,T(x,FL,z,a))
    add('jarron',lathe(smoothprof([(0,5.15),(.5,5.15),(.55,5.25),(.42,5.35),(.75,5.75),(.86,6.15),(.7,6.55),(.32,6.85),(.24,7.0),(.3,7.08),(0,7.1)],3),30),Mcer,T(x,FL,z));add('cuello',lathe(smoothprof([(0,7.05),(.2,7.05),(.12,7.2),(.08,7.4),(.08,8.6),(.13,8.7),(0,8.75)],3),18),Mgold,T(x,FL,z))
    for y_,r_ in((7.42,1.7),(9.38,1.0)):
        me=lathe([(r_-.03,y_-.05),(r_+.035,y_-.05),(r_+.035,y_+.05),(r_-.03,y_+.05),(r_-.03,y_-.05)],44);add('aro',me,Mcream,T(x,FL,z))

# ---------- modelos fotorrealistas ----------
def tracetex(m):
    n=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None);s=n.inputs['Base Color'];q=[l.from_node for l in s.links];fac=[1,1,1];
    for _ in range(6):
        for x in q:
            if x.type=='TEX_IMAGE':
                mp=[l.from_node for l in x.inputs['Vector'].links];mp=mp[0] if mp and mp[0].type=='MAPPING' else None
                return x.image,(tuple(mp.inputs['Location'].default_value)[:2],tuple(mp.inputs['Scale'].default_value)[:2],mp.inputs['Rotation'].default_value[2]) if mp else None,bool(n.inputs['Alpha'].links)
        q=[l.from_node for x in q for i_ in x.inputs for l in i_.links]
    return None,None,False
def model(name,M,opts,unit,drop=(),ylo=True,imgs={}):
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{A}{name}.glb');new=[o for o in bpy.data.objects if o not in before];ms=[o for o in new if o.type=='MESH'];bpy.context.view_layer.update();res=[]
    pts=[o.matrix_world@v.co for o in ms if not any(x in o.name for x in drop) for v in o.data.vertices];lo=Vector(map(min,zip(*pts)));hi=Vector(map(max,zip(*pts)));C_=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));Z=Matrix.Rotation(-math.pi/2,4,'X')
    for o in ms:
        if any(x in o.name for x in drop):continue
        mt=o.data.materials[0];key=mt.name.split('.0')[0];op=opts.get(key,{});img,mp,al=tracetex(mt);mn=name+'_'+key+op.get('suf','')
        me=o.data.copy();me.transform(o.matrix_world)
        if me.uv_layers and mp:
            (lx,ly),(sx,sy),rot=mp;u=np.empty(len(me.loops)*2,'f');me.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2)*[sx,sy];c_,s_=math.cos(rot),math.sin(rot);u=np.stack([u[:,0]*c_-u[:,1]*s_,u[:,0]*s_+u[:,1]*c_],1)+[lx,ly];me.uv_layers[0].data.foreach_set('uv',u.astype('f').ravel())
        if mn not in MATS:
            tex=im=None
            if img:
                sz=op.get('px',512);a_=np.empty(img.size[0]*img.size[1]*4,'f');img.pixels.foreach_get(a_);a_=a_.reshape(img.size[1],img.size[0],4)[::-1]
                if img.colorspace_settings.name!='sRGB':pass
                im=Image.fromarray((np.clip(a_,0,1)*255+.5).astype('u1'));im=im if al else im.convert('RGB');im=im.resize((min(sz,im.width),max(1,min(sz,im.width)*im.height//im.width)),Image.LANCZOS)
                if op.get('gray'):g_=im.convert('L');g_=Image.fromarray(np.clip(np.asarray(g_,'f')/max(1,np.asarray(g_).mean())*165,0,255).astype('u1'));im=g_.convert('RGB')
                fn='m-'+(name[:8]+'-'+key[:9]).lower().replace(' ','')+'.webp'
                if fn not in imgs:save(im,fn,84);imgs[fn]=im
                tex=fn;im=imgs[fn]
            mat(mn,op.get('c',(1,1,1) if img else (.3,.28,.24)),tex,im,gloss=op.get('gloss',0),rough=op.get('rough',.5),bump=op.get('bump',.6 if img else 0),alpha=al,two=al or op.get('two',False))
        no=bpy.data.objects.new('m',me);sc.collection.objects.link(no)
        tg=op.get('tris');n_=sum(len(p.vertices)-2 for p in me.polygons)
        if tg and n_>tg:
            w_=no.modifiers.new('w','WELD');w_.merge_threshold=(hi-lo).length*2e-5;dm=no.modifiers.new('d','DECIMATE');dm.ratio=tg/n_;dg=bpy.context.evaluated_depsgraph_get();me2=bpy.data.meshes.new_from_object(no.evaluated_get(dg));me=me2
        sc.collection.objects.unlink(no);bpy.data.objects.remove(no)
        add(name,me,MATS[mn]['b'],M@Matrix.Scale(unit,4)@Z@Matrix.Translation(-C_),op.get('sm',.8))
    for o in new:bpy.data.objects.remove(o)
U=6.3
model('SheenWoodLeatherSofa',T(-17.6,FL,9.2,math.pi/2),{'Fringe':dict(tris=4500,px=256),'Frame':dict(tris=11000,px=1024,gloss=.7,rough=.38,bump=.9),'Paisley':dict(tris=4000,px=512),'Brown':dict(px=512),'Striped':dict(px=256),'Frame_Fabric':dict(px=512)},U*1.03)
ch=lambda c,s:{'fabric Mystere Mango Velvet':dict(tris=8000,px=512,c=c,suf=s,gray=True,sm=2),'wood Brown':dict(tris=2500,px=256,gloss=.5,c=(.20,.10,.055),gray=True),'metal':dict(tris=700,c=(.35,.22,.09)),}
model('SheenChair',T(-15.6,FL,-6.6,.95),ch((.42,.045,.05),'r'),U*1.55,drop=('label',));model('SheenChair',T(16.2,FL,3.6,-1.25),ch((.05,.17,.12),'v'),U*1.55,drop=('label',))
model('SpecularSilkPouf',T(12.6,FL,7.4,.4),{'shot silk':dict(tris=9000,c=(.46,.20,.05),gloss=.35,rough=.42,sm=2)},U*.92)
model('DiffuseTransmissionPlant',T(-19.2,FL,-1.0,.7),{'leaves':dict(px=512,tris=9000,sm=2),'base':dict(px=512,tris=4500,sm=1)},U*1.05,drop=('firefly',))
model('AntiqueCamera',T(17.6,FL,-13.2+7.6,-1.9),{'camera':dict(px=512,tris=8000,gloss=.4),'tripod':dict(px=512,tris=4000,gloss=.3)},1.25)
model('DiffuseTransmissionTeacup',T(-16.7,FL+5.15,-11.7,.5),{'tea_cup':dict(px=512,tris=3000,gloss=.8,rough=.2,sm=1.2),'tea_saucer':dict(px=512,tris=1600,gloss=.8,rough=.2,sm=1.2)},U*1.35)
model('ToyCar',T(6.6,FL+.21,10.6,2.3),{'ToyCar':dict(px=1024,tris=14000,gloss=.9,rough=.2,bump=0,sm=.6)},46,drop=('Fabric','Glass'))
model('PotOfCoals',T(FXX,FL+.42,-14.2)@Matrix.Diagonal((1.5,.6,1.05,1)),{'HotCoals':dict(px=512,tris=4500,c=(.55,.5,.5),bump=1)},42,drop=('Pot',))
# guirnalda de repisa: bolitas y piñas las pone el juego
# ---------- abeto, corona y guirnalda: ramitas de agujas repetidas ----------
rr=random.Random(3);tw=[];tc=[]
def tri(a,b,c,k):tw.extend([a,b,c]);tc.extend(k)
for k in range(3):a=k*TAU/3;b_=a+TAU/3;tri((.014*math.cos(a),.014*math.sin(a),0),(.014*math.cos(b_),.014*math.sin(b_),0),(0,0,1.0),(.35,.35,.6))
for i in range(34):
    z=.05+.93*i/34;a=(i*2.399)%TAU;up=math.sin(a);L=(.24+.05*rr.random())*(1-.45*z)*(1.0 if up>-.3 else .7);dx,dy=math.cos(a),math.sin(a)*.62;w=.018;n=(-math.sin(a)*w,math.cos(a)*w)
    tri((n[0],n[1],z),(-n[0],-n[1],z),(dx*L,dy*L,z+L*.72),(.55,.55,1.18))
SPR=[]
def spray(p,dr,s,roll):
    dr=dr.normalized();q=dr.to_track_quat('Z','Y');SPR.append(Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Rotation(roll,4,'Z')@Matrix.Scale(s,4))
Mtr=mat('tronco',(.16,.10,.065),'t-corteza.webp',bkI,bump=1.5)
me=lathe([(.34,0),(.30,3),(.2,9),(.06,15.6),(0,15.7)],14);cubeuv(me,(3,1.5),1);add('tronco',me,Mtr,T(TX,FL,TZ))
def stem(b,a,e,r):
    d_=(e-a).normalized();s_=d_.orthogonal().normalized();t_=d_.cross(s_);V=[b.verts.new(a+(s_*math.cos(k*TAU/4)+t_*math.sin(k*TAU/4))*r) for k in range(4)];c=b.verts.new(e)
    for k in range(4):b.faces.new((V[k],V[(k+1)%4],c))
stems=[];O=Vector((TX,FL,TZ));tiers=27
for t in range(tiers):
    u=1-(t+.3)/tiers;y=1.15+14.2*(t/tiers)**.94;L0=5.15*u**.92+.25;n=max(5,int(6+11*u))
    for k in range(n):
        a=k*TAU/n+t*1.3+rr.uniform(-.15,.15);L=L0*rr.uniform(.82,1.06);el=.30-.42*u+rr.uniform(-.06,.06);D=Vector((math.sin(a)*math.cos(el),math.sin(el),math.cos(a)*math.cos(el)));S_=Vector((math.cos(a),0,-math.sin(a)));p0=O+Vector((0,y,0));stems.append((p0,p0+D*L-Vector((0,.05*L*L*.35,0))))
        m_=max(2,int(L/.345))
        for j in range(m_):
            f=.22+.78*(j+.5)/m_;P=p0+D*L*f-Vector((0,.0175*(L*f)**2,0));dn=Vector((0,-.10*f,0));sz=rr.uniform(.95,1.25)*(1.02-.25*f)*(.72+.28*u)
            for sd in((-1,1) if f<.93 else (0,)):spray(P,D+S_*sd*rr.uniform(.65,.95)+dn+Vector((0,rr.uniform(-.05,.16),0)),sz,rr.uniform(-.4,.4))
        spray(p0+D*L*.93-Vector((0,.0175*L*L*.86,0)),D+Vector((0,.05,0)),.85*(.72+.28*u),0)
for k in range(5):spray(O+Vector((0,14.7+k*.12,0)),Vector((math.sin(k*1.26)*.5,1,math.cos(k*1.26)*.5)),.8,0)
add('ramas',bme(lambda b:[stem(b,a,e,.045) for a,e in stems]),Mtr)
NT=len(SPR);WR=Vector((FXX,3.6,-13.45));Mber=mat('baya',(.42,.015,.02),gloss=1.2,rough=.14);Mpin=mat('pina',(.20,.105,.05),gloss=.15)
for i in range(190):
    a=i/190*TAU*6;o_=rr.uniform(-.28,.28);t_=Vector((-math.sin(a),math.cos(a),0));rd=Vector((math.cos(a),math.sin(a),0));spray(WR+rd*(1.6+o_)+Vector((0,0,rr.uniform(0,.25))),t_+rd*o_*2.6+Vector((0,0,rr.uniform(0,.7))),rr.uniform(.5,.75),rr.random()*6)
def ball(p,r,m):add('bola',bme(lambda b:bmesh.ops.create_uvsphere(b,u_segments=14,v_segments=10,radius=r)),m,Matrix.Translation(p),3)
def cone(p,s,rot):
    def f(b):
        for i in range(46):
            z=i/46;a=i*2.399;rad=.30*math.sin(min(1,z*1.15+.12)*math.pi*.93)+.04;c=Vector((math.cos(a),math.sin(a),0));t_=Vector((-math.sin(a),math.cos(a),0));h=z*.95;V=[b.verts.new(v) for v in(c*rad*.35+t_*.05+Vector((0,0,h)),c*rad*.35-t_*.05+Vector((0,0,h)),c*rad-t_*.085+Vector((0,0,h+.08)),c*rad*1.12+Vector((0,0,h+.15)),c*rad+t_*.085+Vector((0,0,h+.08)))];b.faces.new(V)
    add('pina',bme(f),MATS['pina']['b'],Matrix.Translation(p)@rot@Matrix.Scale(s,4))
MATS['pina']['two']=True
for i in range(9):a=i*TAU/9+.2;ball(WR+Vector((math.cos(a)*1.6,math.sin(a)*1.6,.42)),.17 if i%3 else .24,[Mber,Mgold][i%3==0])
for i in range(5):a=i*TAU/5+.6;cone(WR+Vector((math.cos(a)*1.62,math.sin(a)*1.62,.3)),.75,Matrix.Rotation(a*2,4,'Z')@Matrix.Rotation(.5,4,'X'))
add('lazo_corona',bow(.95),mat('cinta_roja'),Matrix.Translation(WR+Vector((0,-1.6,.5)))@Matrix.Rotation(math.pi/2,4,'X'),2)
for i in range(230):
    u=i/229;x=(u-.5)*12.2;yy_=FL+10.05-.5*abs(math.sin(u*math.pi*3))+rr.uniform(-.12,.12);sl=rr.choice((-1,1));spray(Vector((FXX+x,yy_,-11.72+rr.uniform(-.1,.12))),Vector((sl,rr.uniform(-.55,.35),rr.uniform(-.1,.7))),rr.uniform(.55,.8),rr.random()*6)
for i in range(16):
    u=(i+.5)/16;p=Vector((FXX+(u-.5)*12,FL+9.98-.5*abs(math.sin(u*math.pi*3)),-11.42))
    if i%4==1:cone(p,.8,Matrix.Rotation(i,4,'Z')@Matrix.Rotation(1.2,4,'X'))
    else:ball(p,.13+.09*(i%3==0),[Mber,Mgold][i%3==0])
np.savez('/tmp/fir.npz',tw=np.array(tw,'f'),tc=np.array(tc,'f'),M=np.array([np.array(m) for m in SPR],'f'),NT=NT);print('ramitas',len(SPR),NT)
# ---------- unir ----------
for o,sm in OBJ:
    for p in o.data.polygons:p.use_smooth=True
    bpy.context.view_layer.objects.active=o
    b=bmesh.new();b.from_mesh(o.data)
    for e in b.edges:e.smooth=not(len(e.link_faces)==2 and e.calc_face_angle(0)>sm)
    b.to_mesh(o.data);b.free()
T_=[(o.name.split('.')[0],sum(len(p.vertices)-2 for p in o.data.polygons)) for o,_ in OBJ];import collections;cn=collections.Counter()
for n,t in T_:cn[n]+=t
print('TRIS',sum(cn.values()),cn.most_common(40))
LMAP=('plano','mold','panel','viga','ladrillo','dovela','hogar','repisa','alfombra','regalo','balda','lib','marco','flecos')
for nm,sel in(('room',[o for o,_ in OBJ if o.name.startswith(LMAP)]),('dense',[o for o,_ in OBJ if not o.name.startswith(LMAP)])):
    bpy.ops.object.select_all(action='DESELECT')
    for o in sel:o.select_set(True)
    bpy.context.view_layer.objects.active=sel[0];bpy.ops.object.join();r_=bpy.context.object;r_.name=nm;print(nm,sum(len(p.vertices)-2 for p in r_.data.polygons))
json.dump({k:{a:b for a,b in v.items() if a!='b'} for k,v in MATS.items()},open('/tmp/mats.json','w'))
bpy.ops.wm.save_as_mainfile(filepath='/tmp/salon.blend');print('MATS',len(MATS))
