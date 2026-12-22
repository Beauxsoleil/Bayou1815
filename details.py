"""Upgrade the original 0.2 boat and heron files. Supply their folder in BAYOU_BASE."""
import bpy,os,random,math
from math import pi,tau,sin,cos
from pathlib import Path
from mathutils import Vector as V
random.seed(1815)
base=Path(os.environ['BAYOU_BASE']).resolve()
out=Path(__file__).resolve().parent/'assets'
def openfile(name):
    bpy.ops.wm.open_mainfile(filepath=str(base/name),load_ui=False)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.object.select_all(action='DESELECT')
def pigment(name,rgb,rough=.71):
    m=bpy.data.materials.new(name);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=tuple((i/255)**2.2 for i in bytes.fromhex(rgb))+(1,)
    bs.inputs['Roughness'].default_value=rough
    return m
def piece(name,verts,faces,mat,group=None):
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();m.materials.append(mat)
    o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    for p in m.polygons:p.use_smooth=True
    if group:o.vertex_groups.new(name=group).add(list(range(len(verts))),1.,'REPLACE')
    o.select_set(True)
    return o
def cord(points,r,mat,n=6,group=None):
    vs=[];fs=[];up=V((0,0,1))
    for j,p in enumerate(points):
        v=(V(points[min(j+1,len(points)-1)])-V(points[max(j-1,0)])).normalized()
        if abs(v.dot(up))>.98:up=v.orthogonal().normalized()
        a=v.cross(up).normalized();up=a.cross(v).normalized()
        for i in range(n):
            rad=r if isinstance(r,float) else r[j]
            vs.append(V(p)+rad*(a*cos(tau*i/n)+up*sin(tau*i/n)))
            if j:
                k=j*n+i;l=j*n+(i+1)%n
                fs.append((k-n,k,l,l-n))
    piece('Detail',vs,fs,mat,group)
def join(o):
    o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.join()
    bpy.ops.object.select_all(action='DESELECT')
def export(name):
    bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),use_selection=True,export_yup=True,export_animations=True)
    bpy.ops.object.select_all(action='DESELECT')
openfile('Bayou1815.blend')
hemp=pigment('Hemp','92744b'); dark=pigment('Pitch','432d20'); rim=pigment('Oiled gunwale','68462c')
hull=bpy.data.objects['Pirogue'];paddle=bpy.data.objects['Paddle']
for a in [-1,1]:
    path=[]
    for j in range(85):
        x=-2.30+j*4.6/84
        v=max([v.co for v in hull.data.vertices if abs(v.co.x-x)<.092 and a*v.co.y>=0],key=lambda v:v.z+.1*a*v.y-abs(x-v.x)*.5)
        path.append((x,v.y,v.z+.001))
    cord(path,.012,rim,8)
    for x in [-1.12,1.26]:
        cord([(x,a*.293,.309),(x,a*.185,.154),(x,a*.11,.078)],.018,rim)
for j in range(2):
    x=-1.16+j*2.37
    cord([(x,-.31,.301),(x,.31,.301)],.024,rim,10)
    for a in [-1,1]:
        cord([(x+.026*cos(.33*k),a*(.208+.00046*k),.301+.026*sin(.33*k)) for k in range(132)],.0045,hemp)
cord([(-1.48+(.109+.00029*k)*cos(.12*k),(.086+.00028*k)*sin(.12*k),.161+.005*sin(k*.24)) for k in range(275)],.009,hemp,7)
cord([(-1.35,.06,.16),(-1.22,.17,.275),(-1.12,.202,.325),(-.97,.186,.127),(-.78,.116,.086)],.009,hemp)
join(hull)
for x0 in (.123,.622):
    cord([(x0+i*.00031,.019*cos(.39*i),.019*sin(.39*i)) for i in range(148)],.003,hemp)
    for d in [0,.046]:
        cord([(x0+d,.019*cos(.2*i),.019*sin(.2*i)) for i in range(33)],.003,dark)
# Join the new details in object coordinates.
for ob in bpy.context.selected_objects: ob.matrix_world=paddle.matrix_world.copy()
join(paddle)
for o in (hull,paddle):
    mod=o.modifiers.new('Burnished edges','BEVEL');mod.width=.003;mod.segments=2;mod.angle_limit=.78
    o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
    o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Bayou1815.blend'),compress=True)
hull.select_set(True);export('Pirogue')
paddle.matrix_world.identity()
paddle.location=(0,0,0);paddle.rotation_euler=(0,0,0);paddle.select_set(True);export('Paddle')
openfile('Heron.blend')
o=bpy.data.objects['Heron'];rig=bpy.data.objects['Great Blue Heron']
for f in o.data.polygons:f.use_smooth=True
m={x.name:x for x in o.data.materials}
for a in [-1,1]:
    for k in range(3):
        cord([(-.594,a*.036,-.061),(-.65,a*.037,-.064),(-.702,a*(.039+.011*(k-1)),-.067),(-.726,a*(.043+.014*(k-1)),-.069)], [.004,.0035,.0025,.0005],m['Leg'],6,'Body')
    for k in range(4):
        cord([(.287,a*.024,.204),(.25,a*.031,.22),(.164,a*(.025+.006*k),.225-.003*k),(.102-k*.011,a*.04,.194-.003*k)],[.004,.006,.0035,.0001],m['Midnight'],6,'Body')
    for k in range(9):
        y=a*(.015+.005*k)
        cord([(.21,y,-.061),(.145,y*1.1,-.10),(.023-k*.007,y*1.55,-.144+.003*k)],[.004,.006,.0002],m['Ivory' if k%3 else 'Warm grey'],5,'Body')
    # Layered coverts. Each curved vane tapers at the tip and follows the rig.
    for row in range(3):
        for j in range(21):
            y=.08+j*.034+row*.009
            x=.135-row*.083-.02*y
            z=.113-.069*y-.013*row
            length=(.124+.037*row)*random.uniform(.91,1.13)
            verts=[];faces=[]
            for l in range(7):
                t=l/6
                for side in [-1,0,1]:
                    width=(.007+.017*sin(pi*t))*(1-.9*t**6)
                    verts.append((x-length*t,a*(y+t*(.018+.08*y)+side*width),z-.025*t+.009*sin(pi*t)-abs(side)*.005))
                if l:
                    for u in [0,1]:
                        q=l*3+u;f=(q-3,q,q+1,q-2)
                        faces.append(f if a<0 else f[::-1])
            bone='Body' if y<.11 else ('Shoulder' if y<.315 else 'Elbow' if y<.511 else 'Wrist')+str(a)
            piece('Coverts',verts,faces,m[['Mist','Mantle','Slate'][row]],bone)
            cord([verts[i] for i in [1,7,13,19]],[.0009,.001,.0006,.0001],m['Silver' if row==0 else 'Mist'],3,bone)
join(o)
rig.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Heron.blend'),compress=True)
export('Heron')
