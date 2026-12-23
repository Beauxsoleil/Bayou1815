"""Convert the companion Blender models into metre-scale coloured meshes for UE."""
import bpy,os,math,random
from pathlib import Path
from mathutils import Vector as V, Matrix as M
from math import pi,cos,sin,tau
root=Path(__file__).resolve().parents[1]
assets=Path(os.environ.get('BAYOU_ASSETS',root/'Art' if (root/'Art').is_dir() else root.parent/'Bayou1815'/'assets'))
folder=Path(os.environ['BAYOU_FBX']).resolve()
folder.mkdir(exist_ok=True,parents=True)
random.seed(1815)
def scene(file):
    bpy.ops.wm.open_mainfile(filepath=str(assets/(file+'.blend')),load_ui=False)
    return bpy.context.scene
exec(Path(__file__).with_name('unwrap.py').read_text())
def write(name,vs,fs,cs):
    bpy.ops.object.select_all(action='DESELECT')
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vs,[],fs);mesh.update()
    attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT')
    for i,c in enumerate(cs):attr.data[i].color=(*c[:3],1.)
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    for p in mesh.polygons:p.use_smooth=True
    unwrap(name,mesh)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(folder/(name+'.fbx')),use_selection=True,object_types={'MESH'},apply_unit_scale=True,axis_forward='-Y',axis_up='Z',use_space_transform=False,bake_anim=False,add_leaf_bones=False,colors_type='SRGB',mesh_smooth_type='FACE',use_mesh_modifiers=False)
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(mesh)
def model(name,objects,transforms=None):
    vs=[];fs=[];cs=[]
    for o in objects:
        ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m=ob.data; off=len(vs)
        colors=m.color_attributes.active_color
        if colors and colors.domain=='POINT': cc=[c.color[:3] for c in colors.data]
        else:
            palette=[]
            for mat in m.materials:
                if mat.name=='Cypress':palette.append((.32,.155,.061))
                else:palette.append(mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value[:3])
            cc=[(.25,.21,.13)]*len(m.vertices)
            for p in m.polygons:
                for vi,li in zip(p.vertices,p.loop_indices):
                    cc[vi]=colors.data[li].color[:3] if colors else palette[p.material_index]
        mat=transforms[o.name] if transforms else ob.matrix_world
        for v,c in zip(m.vertices,cc):
            q=mat@v.co
            vs.append(tuple(q))
            a=random.uniform(.91,1.05)
            if name=='Cypress': a*=.51+.48*min(1,max(0,q.z))
            cs.append(tuple(k*a for k in c))
        fs.extend([tuple(i+off for i in p.vertices) for p in m.polygons])
    write(name,vs,fs,cs)
s=scene('Bayou1815')
for n in ['Pirogue','Paddle']: model(n,[s.objects[n]],{n:M.Identity(4)})
s=scene('Cypress');model('Cypress',list(s.objects))
s=scene('Gunboat');model('Gunboat',list(s.objects))
s=scene('Heron')
for i in range(24):
    s.frame_set(1+i)
    model('Heron%02d'%i,[s.objects['Heron']])
s=scene('Etienne')
# Ten articulated parts keep their authored local origin for runtime poses.
for o in list(s.objects):
    model(o.name,[o],{o.name:M.Rotation(-pi/2,4,'Z')})
