
import bpy,json,numpy as np,sys,math,time
from mathutils import Matrix,Vector
RES=int(sys.argv[1]);SPP=int(sys.argv[2]);OUT=sys.argv[3];VS=int(sys.argv[4])
d=json.load(open('/tmp/room.json'));FXX,FL,TX,TZ=d['FXX'],d['FLOOR'],d['TX'],d['TZ']
bpy.ops.wm.open_mainfile(filepath='/tmp/salon.blend');sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.max_bounces=5;c.diffuse_bounces=5;c.use_adaptive_sampling=False;c.sample_clamp_indirect=4
room,dense=bpy.data.objects['room'],bpy.data.objects['dense'];me=room.data
lm=me.uv_layers.new(name='lm');me.uv_layers.active=lm;bpy.ops.object.select_all(action='DESELECT');room.select_set(True);bpy.context.view_layer.objects.active=room
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0,correct_aspect=False,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
me=room.data;lm=me.uv_layers['lm'];n=len(me.loops);L=np.empty(n*2,'f');lm.data.foreach_get('uv',L);L=L.reshape(-1,2)
for po in me.polygons:
    ce=po.center;s=1.0
    if po.area>60:s=(.3 if ce.y>14 else 1.3 if ce.y<FL+.2 else .85)
    elif ce.y>13:s=.35
    elif ce.y>0:s=.7
    for li in po.loop_indices:L[li]*=s
lm.data.foreach_set('uv',L.ravel());bpy.ops.object.mode_set(mode='EDIT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(margin_method='FRACTION',margin=2.0/RES,rotate=True,shape_method='CONVEX');bpy.ops.object.mode_set(mode='OBJECT')
# abeto
z=np.load('/tmp/fir.npz');tw=z['tw'];M=z['M'];P=np.einsum('nij,vj->nvi',M,np.c_[tw,np.ones(len(tw))])[:,:,:3].reshape(-1,3);tm=bpy.data.meshes.new('fir');tm.from_pydata(P.tolist(),[],np.arange(len(P)).reshape(-1,3).tolist());tq=bpy.data.materials.new('t');tq.use_nodes=True;q_=tq.node_tree.nodes['Principled BSDF'];q_.inputs['Base Color'].default_value=(.045,.13,.06,1);tm.materials.append(tq);tree=bpy.data.objects.new('fir',tm);sc.collection.objects.link(tree)
# sondeo de luz para cada ramita: tetraedro diminuto
px=(M[:,:3,3]+M[:,:3,2]*.62);e=.03;off=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])*e;V=(px[:,None]+off).reshape(-1,3);F=(np.array([[0,1,2],[0,3,1],[0,2,3],[1,3,2]])[None]+np.arange(len(px))[:,None,None]*4).reshape(-1,3)
pm=bpy.data.meshes.new('probe');pm.from_pydata(V.tolist(),[],F.tolist());pm.materials.append(tq);probe=bpy.data.objects.new('probe',pm);sc.collection.objects.link(probe)
for r,dp,y in ((2.15,.12,-1.66),(.3,9.8,-6.8),(1.4,.35,-11.7),(.9,1.6,-.1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=dp,location=(0,y,0),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(tq)
# luces
def pt(g,x,y,z,e,col,r):
    l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=col;l.shadow_soft_size=r;o=bpy.data.objects.new('l',l);o.location=(x,y,z);sc.collection.objects.link(o);g.append(o)
A,Fi=[],[]
for x,z in d['LP']:pt(A,x,FL+8.4,z,2900,(1,.60,.28),1.0)
for x,y,z in d['CD']:pt(A,x,y,z+.2,70,(1,.6,.25),.12)
for i in range(44):
    u=.06+.9*((i+.5)/44)**.72;an=i*2.4;r=5.2*u+.55;pt(A,TX+math.sin(an)*r,FL+15.6*(1-u)*.96+.5,TZ+math.cos(an)*r,34,[(1,.7,.35),(1,.45,.25),(1,.85,.6)][i%3],.15)
for (a0,b0) in [((-21,-15),(21,-15)),((-21,-15),(-21,26)),((21,-15),(21,26)),((-21,26),(21,26))]:
    for i in range(9):u=(i+.5)/9;pt(A,a0[0]+(b0[0]-a0[0])*u,9.4,a0[1]+(b0[1]-a0[1])*u,55,(1,.68,.35),.3)
for x,z,ang,_ in d['WIN']:
    l=bpy.data.lights.new('w','AREA');l.shape='RECTANGLE';l.size=9;l.size_y=6.6;l.energy=900;l.color=(.42,.6,1);o=bpy.data.objects.new('w',l);nx,nz=math.sin(ang),math.cos(ang);o.location=(x+nx*.35,3.2,z+nz*.35);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((nx,0,nz)).to_track_quat('-Z','Y');sc.collection.objects.link(o);A.append(o)
for dx,y in ((-1.2,1.7),(0,2.6),(1.2,1.7)):pt(Fi,FXX+dx,FL+y,-13.5,3600,(1,.34,.08),.55)

w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True
def go(name,on,off,amb):
    for o in on:o.hide_render=False
    for o in off:o.hide_render=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(*amb,1);kw=dict(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'})
    def act(o):bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    t=time.time()
    for o,dom in((dense,'CORNER'),(probe,'POINT')):
        m=o.data;at=m.color_attributes.get('c') or m.color_attributes.new('c','FLOAT_COLOR',dom);m.color_attributes.active_color=at;act(o);probe.hide_render=o is not probe;c.samples=VS;bpy.ops.object.bake(target='VERTEX_COLORS',**kw);at=m.color_attributes['c'];v=np.empty(len(at.data)*4,'f');at.data.foreach_get('color',v);np.save(f'{OUT}_{name}_{o.name}.npy',v.reshape(-1,4)[:,:3])
    probe.hide_render=True;print(name,'vertices s',round(time.time()-t),flush=True);t=time.time()
    img=bpy.data.images.new(name,RES,RES,float_buffer=True,alpha=True);img.colorspace_settings.name='Non-Color'
    for s in room.material_slots:nt=s.material.node_tree;tn=nt.nodes.get('bk') or nt.nodes.new('ShaderNodeTexImage');tn.name='bk';tn.image=img;nt.nodes.active=tn
    act(room);room.data.uv_layers.active=room.data.uv_layers['lm'];c.samples=SPP;bpy.ops.object.bake(margin=6,use_clear=True,uv_layer='lm',**kw);px=np.empty(RES*RES*4,'f');img.pixels.foreach_get(px);np.save(f'{OUT}_{name}.npy',px.reshape(RES,RES,4)[:,:,:3]);print(name,'mapa s',round(time.time()-t),flush=True)
geo={}
for o in(room,dense):
    m=o.data;m.calc_loop_triangles();T=len(m.loop_triangles);li=np.empty(T*3,'i');m.loop_triangles.foreach_get('loops',li);vi=np.empty(T*3,'i');m.loop_triangles.foreach_get('vertices',vi);mi=np.empty(T,'i');m.loop_triangles.foreach_get('material_index',mi);co=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',co);nr=np.empty(len(m.loops)*3,'f');m.corner_normals.foreach_get('vector',nr);k=o.name
    uv=np.empty(len(m.loops)*2,'f');m.uv_layers['uv'].data.foreach_get('uv',uv);l2=np.zeros(len(m.loops)*2,'f')
    if k=='room':m.uv_layers['lm'].data.foreach_get('uv',l2)
    geo.update({k+'_p':co.reshape(-1,3)[vi],k+'_n':nr.reshape(-1,3)[li],k+'_u':uv.reshape(-1,2)[li],k+'_l':l2.reshape(-1,2)[li],k+'_li':li,k+'_m':np.array([s.material.name for s in o.material_slots])[mi]})
np.savez(OUT+'_geo.npz',**geo);print('tris',len(geo['room_m']),len(geo['dense_m']),flush=True)
go('A',A,Fi,(.03,.018,.012));go('F',Fi,A,(0,0,0));print('listo',flush=True)
