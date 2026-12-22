"""Original interpretive Lake Borgne gunboat. Bow faces +X, Z up, metres."""
import bpy
from pathlib import Path
from math import pi, sin, cos, sqrt
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
assets = Path(__file__).resolve().parent / 'assets'
materials = {}
for name, rgb in dict(tar='231e1a', oak='825330', wale='bf8d4f', deck='ad8150',
                      brass='bc8742', iron='302f2c', cream='d5be90', rope='58402a',
                      copper='643b27', paint='722d22', canvas='bcab89').items():
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = tuple((v/255)**2.2 for v in bytes.fromhex(rgb)) + (1,)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Roughness"].default_value = .77
    materials[name] = mat

def mesh(name, verts, faces, colors):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    names = list(dict.fromkeys(colors))
    for k in names:
        data.materials.append(materials[k])
    for f, col in zip(data.polygons, colors):
        f.material_index = names.index(col)
    return obj

def spar(a, b, radius, col='oak', end=None, n=8):
    axis = Vector(b)-Vector(a)
    u = axis.orthogonal().normalized()
    v = axis.normalized().cross(u)
    ring = [u*cos(i*2*pi/n)+v*sin(i*2*pi/n) for i in range(n)]
    verts = [Vector(p)+d*r for p,r in [(a,radius),(b,end or radius)] for d in ring]
    faces = [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    faces += [tuple(reversed(range(n))),tuple(range(n,2*n))]
    mesh(col, verts, faces, [col]*len(faces))

def plank(x,y,z,w,d,h,col):
    verts = [(x+a*w/2,y+b*d/2,z+c*h/2) for c in [-1,1] for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    faces = [(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    mesh(col,verts,faces,[col]*6)

def breadth(x):
    return 2.18*sqrt(max(.002,1-(x/8.5)**2))*(1-.09*x/8.5)

# Sheer, waterline strakes, inboard rail and transverse deck seams.
for j in range(52):
    x = -8.5+j*17/52
    plank(x+.164,0,1.08,.323,breadth(x+.164)*1.88,.095,'deck' if j%3 else 'wale')
for sign in (-1,1):
    verts, faces, colors = [], [], []
    profile = [(.02,-.78),(.7,-.38),(.93,.06),(.975,.39),(.99,.51),(1,.91),
               (1.015,1.02),(1.016,1.13),(1,1.46),(1.02,1.55),(.933,1.55),(.93,1.04)]
    for j in range(35):
        x = -8.5+j*.5
        for i,(factor,height) in enumerate(profile):
            verts.append((x,sign*breadth(x)*factor,height+.25*(x/8.5)**4))
            if j and i:
                a=len(verts)-1
                k=len(profile)
                face=(a-k-1,a-1,a,a-k)
                faces.append(face if sign<0 else face[::-1])
                colors.append(['copper','copper','tar','oak','tar','wale','tar','wale','tar','oak','paint'][i-1])
    mesh('Planked hull',verts,faces,colors)
    for j in range(-7,8):
        plank(j,sign*breadth(j)*.91,1.34,.12,.12,.47,'oak')
    for x in [-4,-2,0,2,4]:
        spar((x,sign*(breadth(x)-.03),1.45),(-.75,0,9.55),.021,'rope',n=5)
    for x in (-6,6):
        spar((x,sign*1.05,1.08),(x,sign*1.05,1.77),.1,'tar')
        plank(x,sign*1.05,1.66,.5,.13,.11,'oak')

spar((-.75,0,1.1),(-.75,0,11.8),.185,'oak',.085)
spar((-.75,0,11.5),(8.43,0,1.78),.025,'rope')
spar((-.75,0,11.5),(-8.39,0,1.75),.028,'rope')
spar((-.75,0,3.48),(-7.45,0,3.82),.1)
spar((-.75,0,9.8),(-7.45,0,3.82),.018,'rope')
for i in range(13):
    x=-1.1-.472*i
    z=3.7+.05*i
    spar((x+.24,0,z),(x-.24,0,z+.05),.21+.032*sin(i*5),'canvas',.23,10)
    spar((x,0,z),(x-.03,0,z),.25,'rope')
for z in (2.4,3,3.5,9.4,9.8,10,11.4):
    spar((-.75,0,z),(-.75,0,z+.075),.21 if z<4 else .14,'tar')
plank(-3.2,0,1.18,2.32,1.44,.16,'tar')
for j in range(10):plank(-4.22+j*.22,0,1.28,.15,1.34,.08,'oak')
spar((-7.7,0,1.14),(-8.27,0,5.17),.054)
# Deadeyes, ratlines, hatch coaming, water casks and the mooring cable.
for sign in [-1,1]:
    for i in range(1,16):
        t=i/19
        def stay(x):
            return (x*(1-t)-.75*t,sign*(breadth(x)-.03)*(1-t),1.45+8.1*t)
        spar(stay(-2),stay(0),.014,'rope',n=5)
    for x in [-4,-2,0,2,4]:
        y=sign*(breadth(x)-.03)
        spar((x,y,1.53),(x,y+.09*sign,1.53),.105,'tar',n=10)
    plank(-3.2,sign*.739,1.26,2.5,.087,.19,'oak')
    for i in range(2):
        x=-5.55+i*.68
        y=sign*.61
        spar((x,y,1.13),(x,y,1.49),.226,'oak',.273,14)
        spar((x,y,1.49),(x,y,1.85),.273,'oak',.226,14)
        for z in (1.19,1.42,1.61,1.79):
            spar((x,y,z),(x,y,z+.04),.28-.12*abs(z-1.49),'iron',n=14)
spar((-8.31,0,1.68),(-11,0,-.21),.046,'rope')
hull_parts = set(scene.objects)
for sign in (-1,1):
    plank(4.3,.32*sign,1.42,2.48,.19,.53,'paint')
    for x in (3.45,5.1):
        spar((x,.39*sign,1.36),(x,.56*sign,1.36),.245,'tar')
        spar((x,.55*sign,1.36),(x,.6*sign,1.36),.09,'brass')
spar((3.3,0,1.81),(7.1,0,1.95),.29,'iron',.18,16)
for x,r in [(3.4,.31),(4,.3),(5,.268),(6.95,.21)]:
    spar((x,0,1.81+(x-3.3)*.037),(x+.11,0,1.815+(x-3.3)*.037),r,'iron',n=16)
spar((7.1,0,1.95),(7.115,0,1.95),.124,'tar',n=16)
def combine(parts,name,pivot):
    bpy.ops.object.select_all(action='DESELECT')
    objects = [o for o in scene.objects if o in parts]
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj=bpy.context.object
    obj.name=name
    scene.cursor.location=pivot
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.object.shade_flat()
    bevel=obj.modifiers.new('Eased corners','BEVEL')
    bevel.width=.009
    bevel.segments=2
    bevel.angle_limit=1.03
    bpy.ops.object.modifier_apply(modifier=bevel.name)

combine(set(scene.objects)-hull_parts,'PivotGun',(4.3,0,1.15))
combine(hull_parts,'Lake Borgne | US gunboat',(0,0,0))
scene.render.fps=24
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(assets/'Gunboat.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(assets/'Gunboat.glb'),export_yup=True)
