# Compañeros de la bola además del hada: dragoncito, perro volador y pingüino aviador (diseños propios)
h=open('/home/claude/work/hada3d.py').read();exec(h[:h.index("# ---------- cabeza ----------")]);OUT.clear()
KN=[('#fffdf8')]
def ojos(A,me,X,Y,R,pv,iris,piel,parent='cabeza',k=.03):
    """ojos brillantes y párpados pegados a la cara"""
    o=[];l=[];c1,c2=lin(iris[0]),lin(iris[1])
    for s in(-1,1):
        e,n=on(me,s*X,Y,k);f=R/.09
        o+=[(blob([(e.x,e.y,e.z,.08*f,.094*f,.05*f)],.017*f),lin('#fffdf8'),0),(blob([(e.x-s*.008*f,e.y-.002,e.z+.032*f,.058*f,.068*f,.026*f)],.013*f),lambda v,n,e=e:mixc(c1,c2,(e.y-v.y)*8/f+.35),0),
            (blob([(e.x-s*.008*f,e.y,e.z+.05*f,.034*f,.042*f,.013*f)],.009*f),DK,0),(blob([(e.x-s*.008*f+.024*f,e.y+.03*f,e.z+.06*f,.016*f,.016*f,.009*f)],.0045*f,smooth=0),WH,0),(blob([(e.x-s*.008*f-.018*f,e.y-.026*f,e.z+.058*f,.008*f,.008*f,.005*f)],.003*f,smooth=0),WH,0)]
        l.append((blob([(e.x,e.y+.004,e.z+.012*f,.088*f,.103*f,.056*f)],.022*f),piel,0))
    part(A,'ojos',pv,o,parent);part(A,'parpados',pv,l,parent)
def boca(me,w,y,c,g=.012):return (tube([on(me,x,y+c*(x/w)**2,-.004)[0] for x in np.linspace(-w,w,15)],[.005+g*math.sin(i/14*math.pi) for i in range(15)],8),lin('#5c1420'),0)
def lamina(P,th=.012):
    """membrana: polígono con grosor; P es una lista de filas de puntos"""
    b=bmesh.new();L=[]
    for d in(th/2,-th/2):L.append([[b.verts.new((x,y,z+d)) for x,y,z in r] for r in P])
    for k,G in enumerate(L):
        for A_,B_ in zip(G[:-1],G[1:]):
            for i in range(len(A_)-1):
                f=(A_[i],A_[i+1],B_[i+1],B_[i]);b.faces.new(f if k else f[::-1])
    F,B=L
    def lado(a,c):
        for i in range(len(a)-1):b.faces.new((a[i],a[i+1],c[i+1],c[i]))
    lado(F[0],B[0]);lado(F[-1][::-1],B[-1][::-1]);lado([r[0] for r in F][::-1],[r[0] for r in B][::-1]);lado([r[-1] for r in F],[r[-1] for r in B])
    bmesh.ops.recalc_face_normals(b,faces=b.faces);bmesh.ops.triangulate(b,faces=b.faces);me=bpy.data.meshes.new('w');b.to_mesh(me);b.free();return me
def bufanda(A,c,rx,rz,col,col2,pv,parent='cuerpo',r=.075,L=.75):
    """bufanda de punto: vuelta al cuello y cola suelta que ondea"""
    f=lambda v,n:col if int((math.atan2(v.x-c[0],v.z-c[2])+math.pi)*5)%2 else col2
    part(A,'bufanda',pv,[(blob([(c[0]+rx*math.sin(a),c[1]+.02*math.sin(3*a),c[2]+rz*math.cos(a),r,r*.95,r) for a in np.linspace(0,math.tau,19)[:-1]],.026),f,.03)],parent)
    for i,s in enumerate((-1,1)):
        p=Vector((c[0]+s*.06,c[1]-.01,c[2]-rz-.02));P=[[(p.x+w*(.8+t*.5)+s*.08*t,p.y+.05*math.sin(t*5+i)-.05*t,p.z-t*L*(1-.2*i)) for w in np.linspace(-.075,.075,4)] for t in np.linspace(0,1,14)]
        # la lámina va en horizontal: se construye con grosor en y
        b=bmesh.new();me=lamina([[(x,z,y) for x,y,z in q] for q in P],.03);b.from_mesh(me)
        for v in b.verts:v.co=Vector((v.co.x,v.co.z,v.co.y))
        bmesh.ops.reverse_faces(b,faces=b.faces);b.to_mesh(me);b.free()
        part(A,'cola_b'+'ab'[i],tuple(p),[(me,lambda v,n,p=p:col if int((p.z-v.z)*9)%2 else col2,.0)],'bufanda')
# ================= DRAGONCITO =================
A='dragon';AZ,AZ2,PA,NA,NA2=lin('#2f93c9'),lin('#17588f'),lin('#ffe9bf'),lin('#ff9a34'),lin('#d8541c')
def piel(v,n):
    m=noise.noise(v*6)*.5+noise.noise(v*15)*.35;return mixc(AZ,AZ2,m+.12-n.y*.3)
bd=blob([(0,.98,0,.37,.40,.34),(0,1.28,.02,.27,.28,.25),(0,.8,-.02,.38,.3,.35),(0,.72,-.34,.24,.22,.28)],.05,smooth=3)
def cuerpo(v,n):
    q=(v.x/.27)**2+((v.y-.96)/.42)**2
    if v.z>.1 and q<1.08:return mixc(PA,lin('#f0c98e'),max(0,q-.6)*1.6)
    return piel(v,n)
def cono(p,d,r,l,n=8):p=Vector(p);d=Vector(d).normalized();return tube([p-d*.03,p+d*l*.35,p+d*l*.7,p+d*l],[r,r*.78,r*.42,r*.06],n)
esp=lambda v,n:mixc(NA,NA2,.2-n.y*.5)
pc=[(bd,cuerpo,0)]
for y,z,l in((1.34,-.24,.15),(1.17,-.33,.17),(.98,-.46,.16)):pc.append((cono((0,y,z),(0,.45,-1),.062,l),esp,0))
part(A,'cuerpo',(0,1.1,0),pc)
hm=blob([(0,1.86,.02,.41,.37,.38),(0,1.7,.3,.27,.2,.24),(-.12,1.68,.4,.13,.13,.14),(.12,1.68,.4,.13,.13,.14),(-.2,1.72,.16,.2,.18,.2),(.2,1.72,.16,.2,.18,.2)],.034,smooth=3)
def cara(v,n):
    c=mixc(piel(v,n),PA,(1.69-v.y)*9 if v.z>.12 else 0)
    for s in(-1,1):c=mixc(c,lin('#ef7d8c'),(.65-((v.x-s*.29)**2+(v.y-1.72)**2)*70)*(v.z>.1))
    return c
pc=[(hm,cara,0),boca(hm,.17,1.625,.055,.016)]
for s in(-1,1):
    q,_=on(hm,s*.085,1.77,.006);pc.append((blob([(q.x,q.y,q.z,.022,.016,.014)],.008),AZ2,0))
    pc.append((tube([(s*.2,2.14,-.05),(s*.27,2.28,-.1),(s*.27,2.41,-.18),(s*.22,2.5,-.27)],[.07,.058,.04,.008],10),lambda v,n:mixc(PA,NA,(v.y-2.18)*3.2+(.25 if int(v.y*26)%2 else 0)),0))
    # orejas de aleta
    R=[[(s*(.33+t*(.36-.05*u)),1.93+(.16-.34*u)*t+.06*t*t+.02*math.sin(u*9)*t,-.02-.18*t) for t in np.linspace(0,1,7)] for u in np.linspace(0,1,9)];pc.append((lamina(R,.03),lambda v,n:mixc(NA,NA2,abs(math.sin(v.y*26))*.5),0))
    q=[on(hm,s*x,y,-.006)[0] for x,y in((.10,2.085),(.18,2.10),(.26,2.055))];pc.append((tube(q,[.012,.02,.01],6),AZ2,0))
    f,_=on(hm,s*.1,1.632,.0);pc.append((cono((f.x,f.y+.01,f.z),(0,-1,.15),.022,.06),WH,0))
for y,z,l in((2.22,.06,.13),(2.18,-.14,.16),(2.03,-.31,.16)):pc.append((cono((0,y,z),(0,1.1-(z<0)*.6,-.3-(z<-.2)*.7),.055,l),esp,0))
part(A,'cabeza',(0,1.5,0),pc,'cuerpo');ojos(A,hm,.165,1.92,.115,(0,1.5,0),('#a34a08','#ffc53d'),mixc(AZ,AZ2,.3))
for s,nm in((-1,'i'),(1,'d')):
    part(A,'brazo'+nm,(s*.27,1.24,.1),[(blob([(s*.31,1.2,.12,.1,.12,.1),(s*.36,1.08,.24,.075,.09,.11),(s*.35,1.04,.35,.075,.07,.075)],.026),piel,0)]+[(cono((s*.35+d,1.03,.40),(d*2,-.15,1),.02,.05,6),PA,0) for d in(-.04,0,.04)],'cuerpo')
    part(A,'pata'+nm,(s*.22,.68,.06),[(blob([(s*.26,.62,.08,.17,.19,.2),(s*.27,.44,.2,.11,.1,.17)],.034),piel,0),(blob([(s*.27,.42,.33,.06,.055,.03)],.018),PA,0)]+[(cono((s*.27+d,.40,.35),(d*2,-.1,1),.026,.06,6),PA,0) for d in(-.06,0,.06)],'cuerpo')
    # alas de murciélago
    D=[(1.05,.72),(1.18,.32),(1.0,-.08),(.62,-.32)];ro=Vector((s*.13,1.3,-.27));M=Vector((ro.x+s*.42,ro.y+.42,ro.z-.05));T=[M]+[ro+Vector((s*x,y,-.14)) for x,y in D]
    F=[]
    for i in range(len(D)):
        a,c=T[1+i],(T[2+i] if i+1<len(D) else ro+Vector((s*.12,-.18,-.02)))
        for u in np.linspace(0,1,8)[:-1 if i+1<len(D) else None]:
            e=a.lerp(c,u);e=e.lerp(M,.2*math.sin(u*math.pi));F.append([tuple(M.lerp(e,t)+Vector((0,0,-.05*math.sin(t*math.pi)))) if t else tuple(M) for t in np.linspace(.02,1,8)])
    mem=lamina(F,.014);pcs=[(mem,lambda v,n,M=M:mixc(NA,lin('#ffce5e'),(Vector(v)-M).length*1.1),0),(tube([ro,ro.lerp(M,.5)+Vector((0,-.02,0)),M],[.055,.045,.042],10),AZ,0),(cono(M,(s*.1,1,0),.035,.1),PA,0)]
    pcs+=[(tube([M,M.lerp(t,.5)+Vector((0,0,-.05)),t],[.034,.024,.01],8),AZ,0) for t in T[1:]]
    # triángulo entre el brazo del ala y el cuerpo
    r2=ro+Vector((s*.12,-.18,-.02));pcs.append((lamina([[tuple(ro.lerp(M,u).lerp(r2.lerp(M,u),t)) for t in np.linspace(0,1,4)] for u in np.linspace(0,.98,6)],.014),NA,0));part(A,'ala'+nm,tuple(ro),pcs,'cuerpo')
cq=[Vector((.0,.70,-.45)),Vector((.05,.60,-.72)),Vector((.16,.58,-.98)),Vector((.32,.68,-1.18)),Vector((.45,.88,-1.26)),Vector((.48,1.08,-1.22))]
def cat(P,m=7):
    Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,m)[:-1]:a,b,c,d=Q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]
cs_=cat([Vector((0,.8,-.2))]+cq);pc=[(tube(cs_,[.27-.225*(i/(len(cs_)-1))**.8 for i in range(len(cs_))],18),piel,0)]+[(cono(c+Vector((0,r,0)),(0,1,-.3),.045,.11),esp,0) for c,r in((cq[1],.12),(cq[2],.09),(cq[3],.07))]
pc.append((lamina([[(.48+w*(.02+.17*math.sin(min(1,t*1.35)*math.pi*.74))*(1-t**6),1.12+t*.36-abs(w)*.05,-1.22) for w in np.linspace(-1,1,7)] for t in np.linspace(0,1,9)],.05),lambda v,n:mixc(NA2,lin('#ffd45e'),(v.y-1.12)*3),0));part(A,'cola',(0,.74,-.4),pc,'cuerpo')
bufanda(A,(0,1.46,.03),.23,.22,lin('#c01a26'),lin('#fff3e0'),(0,1.46,0))
# ================= PERRO VOLADOR =================
A='perrito';CA,CR,OS=lin('#b9713a'),lin('#fff4e2'),lin('#4d2814')
def pel(v,n):return mixc(CR,CA,(v.y-.98+.08*noise.noise(v*5))*14) if v.z>-.95 else CR
bd=blob([(0,1.12,-.05,.3,.29,.34),(0,1.08,-.42,.27,.26,.36),(0,1.08,-.72,.27,.26,.25),(0,1.05,.16,.25,.27,.18)],.05,smooth=3)
part(A,'cuerpo',(0,1.1,-.2),[(bd,pel,.05)])
hm=blob([(0,1.6,.3,.39,.35,.35),(0,1.44,.56,.21,.16,.2),(-.1,1.42,.62,.125,.115,.13),(.1,1.42,.62,.125,.115,.13),(-.19,1.46,.36,.18,.16,.18),(.19,1.46,.36,.18,.16,.18)],.034,smooth=3)
def cab(v,n):
    b=max((1.52-v.y)*12 if v.z>.3 else 0,(.075-abs(v.x)+.03*noise.noise(v*7))*22 if v.z>.2 else 0);c=mixc(CA,CR,b)
    if v.x>0:c=mixc(c,OS,(.7-((v.x-.17)**2+(v.y-1.66)**2)*42)*2.5*(v.z>.2))
    return c
nq,_=on(hm,0,1.515,-.012);pc=[(hm,cab,.02),(blob([(nq.x,nq.y,nq.z,.07,.052,.05)],.016),DK,0),(blob([(nq.x-.02,nq.y+.028,nq.z+.03,.016,.008,.01)],.005),lin('#8a8078'),0),(tube([(0,nq.y-.04,nq.z+.012),on(hm,0,1.40,-.004)[0]],[.008,.008],6),OS,0)]
for s in(-1,1):pc.append((tube([on(hm,s*x,y,-.004)[0] for x,y in((0,1.40),(.05,1.375),(.11,1.385),(.155,1.425))],[.011,.013,.012,.005],8),OS,0))
q,_=on(hm,0,1.335,.02);pc.append((blob([(0,1.335,q.z+.012,.052,.075,.028)],.016),lin('#e8606f'),0))
for s in(-1,1):
    q=[on(hm,s*x,y,-.004)[0] for x,y in((.1,1.80),(.17,1.825),(.23,1.80))];pc.append((tube(q,[.01,.017,.008],6),OS,0))
part(A,'cabeza',(0,1.28,.12),pc,'cuerpo');ojos(A,hm,.16,1.665,.1,(0,1.28,.12),('#3a1c0c','#8a4a1e'),mixc(CA,OS,.25))
for s,nm in((-1,'i'),(1,'d')):
    part(A,'oreja'+nm,(s*.33,1.76,.24),[(blob([(s*.40,1.71,.22,.09,.13,.16),(s*.47,1.54,.23,.07,.17,.16),(s*.48,1.36,.24,.06,.13,.12)],.034),lambda v,n:mixc(OS,CA,.15+.5*noise.noise(v*8)),.05)],'cabeza')
    part(A,'mano'+nm,(s*.17,1.0,.1),[(blob([(s*.18,.97,.12,.12,.13,.15),(s*.19,.93,.34,.085,.085,.19),(s*.2,.95,.55,.095,.085,.11)],.03),lambda v,n:CR if v.z>.32 else pel(v,n),.03)]+[(blob([(s*.2+d,.955+abs(d)*-.2,.655,.021,.024,.014)],.008),lin('#e58c8c'),0) for d in(-.045,0,.045)],'cuerpo')
    part(A,'pie'+nm,(s*.16,1.0,-.78),[(blob([(s*.18,.98,-.8,.15,.17,.18),(s*.19,.88,-1.03,.09,.09,.2),(s*.19,.88,-1.25,.09,.08,.12)],.032),lambda v,n:CR if v.z<-1.05 else pel(v,n),.03)],'cuerpo')
    # alas de plumas
    ro=Vector((s*.2,1.32,-.18));pcs=[(blob([(ro.x+s*.1,ro.y+.05,ro.z,.12,.075,.06),(ro.x+s*.3,ro.y+.16,ro.z,.15,.075,.055),(ro.x+s*.52,ro.y+.22,ro.z,.12,.065,.045)],.03),WH,.03)]
    for i in range(9):
        u=i/8;b=ro+Vector((s*(.08+.52*u),.02+.2*u,-.012*(i%2)));an=-1.35+1.5*u;L=.34+.34*u-.1*(u>.95);d=Vector((s*math.cos(an),math.sin(an),0));pcs.append((tube([b,b+d*L*.35,b+d*L*.7,b+d*L*.92,b+d*L],[.05,.068,.062,.036,.006],8),lambda v,n:mixc(lin('#fffaf0'),lin('#c9d8ea'),.35-n.y*.5),0))
    for i in range(6):
        u=i/5;b=ro+Vector((s*(.08+.46*u),.05+.19*u,.035));an=-1.25+1.3*u;d=Vector((s*math.cos(an),math.sin(an),0));pcs.append((tube([b,b+d*.12,b+d*.22,b+d*.27],[.045,.052,.036,.006],8),WH,0))
    part(A,'ala'+nm,tuple(ro),pcs,'cuerpo')
part(A,'cola',(0,1.18,-.92),[(blob([(0,1.2,-.97,.075,.08,.12),(0,1.32,-1.1,.075,.12,.08),(0,1.47,-1.12,.06,.1,.065)],.03),lambda v,n:CR if v.y>1.4 else CA,.05)],'cuerpo')
# gorro de lana con borla
RO,RO2=lin('#b5141f'),lin('#8a0d16')
ys=np.linspace(0,1,30);g=lathe([(max(.01,.385*(1-t**2.3)**.62),1.80+.5*t,0) for t in ys],144,0)
def punto(v,n):
    a=math.atan2(v.x,v.z-.22);
    if 1.95<v.y<2.06 and abs(math.sin(a*6)*.045+2.005-v.y)<.022:return WH
    if abs(v.y-1.92)<.012 or abs(v.y-2.09)<.012:return lin('#f3c24a')
    return mixc(RO,RO2,.5+.6*math.sin(a*36)*math.cos(v.y*70))
for v in g.vertices:v.co.z=v.co.z*.95+.22
pc=[(g,punto,0),(blob([(.37*math.sin(a),1.80+.05*math.cos(a),.22+.36*math.cos(a),.075,.07,.075) for a in np.linspace(0,math.tau,25)[:-1]],.028),WH,.07)]
part(A,'gorro',(0,1.28,.12),pc,'cabeza');part(A,'borla',(0,2.27,.22),[(blob([(0,2.36,.22,.12,.12,.12)]+[(.095*math.sin(a+b)*(1-b*b*.55),2.36+.1*b,.22+.095*math.cos(a+b)*(1-b*b*.55),.045,.045,.045) for a in np.linspace(0,math.tau,8)[:-1] for b in(-.8,-.3,.25,.8)],.02,smooth=1),WH,.1)],'gorro')
bufanda(A,(0,1.24,.12),.25,.2,lin('#17704a'),lin('#f3c24a'),(0,1.24,.1),r=.08,L=.85)
# ================= PINGÜINO AVIADOR =================
A='pingu';NG,NG2=lin('#1c2636'),lin('#34445c');RJ,CM,MD=lin('#c3202b'),lin('#fff0d2'),lin('#a5662e')
fu=lathe([(.01,-1.18,0),(.075,-1.15,0),(.1,-1.0,0),(.17,-.6,0),(.27,-.2,0),(.315,.15,0),(.32,.45,0),(.29,.68,0),(.27,.72,0),(.01,.72,0)],48)
for v in fu.vertices:x,y,z=v.co;v.co=(x,.88+z*1.02+.06*(y<-.3)*(-.3-y),y)
fu.flip_normals() if False else None
b=bmesh.new();b.from_mesh(fu);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(fu);b.free()
def fus(v,n):
    if .5<v.z<.6 or -.72<v.z<-.66:return lin('#f3c24a')
    return CM if v.y<.80 else RJ
def ala(x0,x1,y,z,c,th,dy=0):
    """ala de madera con bordes redondos"""
    b=bmesh.new();R=[]
    for x in list(np.linspace(x0,x1,25)):
        u=abs((x-(x0+x1)/2)/((x1-x0)/2));k=(1-max(0,(u-.8)/.2)**2.4*.92);R.append([b.verts.new((x,y+dy*u+th*math.sin(a)*(k**.5)*(1+.35*math.cos(a)),z+c*k*math.cos(a))) for a in np.linspace(0,math.tau,17)[:-1]])
    for P,Q in zip(R[:-1],R[1:]):
        for i in range(16):b.faces.new((P[i],P[(i+1)%16],Q[(i+1)%16],Q[i]))
    b.faces.new(R[0]);b.faces.new(R[-1]);bmesh.ops.recalc_face_normals(b,faces=b.faces);bmesh.ops.triangulate(b,faces=b.faces);me=bpy.data.meshes.new('a');b.to_mesh(me);b.free();return me
ray=lambda v,n:RJ if int((v.x+v.z*.6+5)*6.5)%2 else CM
pc=[(fu,fus,0),(ala(-1.2,1.2,.80,.2,.24,.045,.12),ray,0),(ala(-.48,.48,.95,-1.02,.14,.028),ray,0)]
# timón, con estrella
b=ala(-.26,.26,0,0,.15,.026)
for v in b.vertices:x,y,z=v.co;v.co=(y,1.2+x*.9,-1.06+z-.12*x)
bb=bmesh.new();bb.from_mesh(b);bmesh.ops.recalc_face_normals(bb,faces=bb.faces);bb.to_mesh(b);bb.free();pc.append((b,RJ,0))
pc.append((tube([(.24*math.sin(a),1.165+.015*math.cos(a)*-1,-.12+.27*math.cos(a)) for a in np.linspace(0,math.tau,37)],[.04]*37,8),lin('#6b3a1a'),0))
for s in(-1,1):pc+=[(tube([(s*.16,.66,.35),(s*.27,.38,.38)],[.028,.024],8),MD,0),(tube([(s*.24,.32,.38),(s*.25,.32,.38),(s*.33,.32,.38),(s*.34,.32,.38)],[.1,.13,.13,.1],24),DK,0),(tube([(s*.225,.32,.38),(s*.35,.32,.38)],[.055,.055],16),lin('#f3c24a'),0)]
pc+=[(tube([(0,.72,-.98),(0,.6,-1.08)],[.02,.018],8),MD,0),(blob([(0,.58,-1.1,.045,.045,.045)],.018),DK,0)]
part(A,'cuerpo',(0,.88,0),pc)
st=[star((s*.17,.98,.3),.0,.0,.0) for s in()]
tn=blob([(0,.88,.72,.12,.12,.06),(0,.88,.8,.09,.09,.08),(0,.88,.88,.045,.045,.05)],.024);part(A,'oro_morro',(0,.88,0),[(tn,GO,0)],'cuerpo')
hx=[]
for s in(-1,1):
    me=ala(.05,.44,0,0,.065,.02)
    for v in me.vertices:x,y,z=v.co;v.co=(s*x,.88+z*s,.83+y+z*.35)
    bb=bmesh.new();bb.from_mesh(me);bmesh.ops.recalc_face_normals(bb,faces=bb.faces);bb.to_mesh(me);bb.free();hx.append((me,lambda v,n:lin('#f3c24a') if abs(v.x)>.35 else MD,0))
part(A,'helice',(0,.88,.83),hx,'cuerpo')
tr=blob([(0,1.18,-.13,.235,.28,.21),(0,1.32,-.12,.2,.2,.18)],.04,smooth=3)
part(A,'piloto',(0,1.1,-.13),[(tr,lambda v,n:mixc(NG,WH,(.95-(v.x/.17)**2)*4 if v.z>-.05 else 0),0)],'cuerpo')
hm=blob([(0,1.68,-.08,.31,.30,.29),(-.13,1.6,.04,.16,.15,.16),(.13,1.6,.04,.16,.15,.16)],.032,smooth=3)
def cp(v,n):
    m=min(((abs(v.x)-.115)/.135)**2+((v.y-1.68)/.15)**2,(v.x/.2)**2+((v.y-1.57)/.12)**2);c=mixc(NG,WH,(1.05-m)*7) if v.z>0 else NG
    for s in(-1,1):c=mixc(c,lin('#f08a80'),(.6-((v.x-s*.2)**2+(v.y-1.58)**2)*110)*(v.z>0))
    return c
q,_=on(hm,0,1.60,.02);PI,PI2=lin('#ff9a24'),lin('#d8661a');pc=[(hm,cp,0),(blob([(0,1.612,q.z+.03,.085,.04,.06),(0,1.604,q.z+.09,.045,.026,.05)],.017),PI,0),(blob([(0,1.572,q.z+.025,.06,.026,.05)],.014),PI2,0)]
part(A,'cabeza',(0,1.45,-.1),pc,'piloto');ojos(A,hm,.115,1.70,.078,(0,1.45,-.1),('#2a1a10','#6b4424'),NG2)
# gorro de cuero con orejeras y gafas subidas
CU,CU2=lin('#7a4522'),lin('#54290f')
cu=lathe([(.335,1.74,0),(.345,1.80,0),(.325,1.9,0),(.255,2.0,0),(.14,2.065,0),(.01,2.085,0)],64)
for v in cu.vertices:
    a=math.atan2(v.co.x,v.co.z);v.co.z=v.co.z*.95-.09;v.co.y+=.055*math.cos(a)*max(0,(1.95-v.co.y)/.2)
pc=[(cu,lambda v,n:CU2 if abs(v.x)<.012 or abs(abs(v.x)-.17)<.01 else mixc(CU,CU2,.2+.4*noise.noise(v*7)),0),(blob([(.335*math.sin(a),1.75+.055*math.cos(a),-.09+.32*math.cos(a),.05,.05,.05) for a in np.linspace(0,math.tau,29)[:-1]],.02),lin('#f3e4c6'),.05)]
for s in(-1,1):pc+=[(blob([(s*.32,1.62,-.1,.055,.13,.12),(s*.31,1.5,-.09,.04,.08,.08)],.026),CU,0),(blob([(s*.30,1.42,-.07,.025,.05,.03)],.014),CU2,0)]
ga=[]
for s in(-1,1):
    c=Vector((s*.125,1.905,.215));pc.append((tube([c+Vector((.092*math.cos(a),.074*math.sin(a),-.03*abs(math.cos(a))-.03*math.sin(a))) for a in np.linspace(0,math.tau,29)],[.022]*29,8),GO,0));ga.append((blob([(c.x,c.y,c.z-.018,.08,.064,.022)],.018),lambda v,n:mixc(lin('#7fd0e8'),lin('#1f6f9a'),(1.93-v.y)*8),0))
pc.append((tube([(.355*math.sin(a),1.875+.03*math.cos(a),-.09+.335*math.cos(a)) for a in np.linspace(.62,math.tau-.62,31)],[.024]*31,6),CU2,0))
part(A,'gorro',(0,1.45,-.1),pc,'cabeza');part(A,'ojos_gafas',(0,1.45,-.1),ga,'cabeza')
for s,nm in((-1,'i'),(1,'d')):part(A,'aleta'+nm,(s*.2,1.36,-.12),[(blob([(s*.25,1.33,-.1,.08,.1,.09),(s*.34,1.22,-.02,.055,.12,.085),(s*.38,1.12,.05,.045,.09,.065)],.026),lambda v,n:mixc(NG,NG2,.3-n.y*.4),0)],'piloto')
bufanda(A,(0,1.43,-.11),.2,.17,lin('#fff3e0'),lin('#e8c877'),(0,1.43,-.1),'piloto',.065,.9)
json.dump(OUT,open('/home/claude/bingo/amigos.json','w'));import os;print(os.path.getsize('/home/claude/bingo/amigos.json')/1e6,'MB')
