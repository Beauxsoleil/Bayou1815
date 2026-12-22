"""Rebuild one original bald cypress with buttresses, knees and draping epiphytes."""
import bpy as b,random,math,os
from math import tau,cos,sin
from mathutils import Vector as V
random.seed(1815);r=random.uniform
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
verts=[];faces=[];cols=[]
def color(rgb,v):
 return tuple(min(1,p*v) for p in rgb)+(1.,)
bark=(.132,.087,.059);wood=(.19,.126,.087);moss=(.244,.224,.134)
def tube(path,n,tint,fluted=False):
 i0=len(verts);dir=V((1,0,0))
 shade=[r(.59,1.14) for i in range(n)]
 for j,(v,radius) in enumerate(path):
  tangent=(path[min(j+1,len(path)-1)][0]-path[max(j-1,0)][0]).normalized()
  if abs(dir.dot(tangent))>.998:dir=tangent.orthogonal()
  side=tangent.cross(dir).normalized();dir=side.cross(tangent)
  for i in range(n):
   a=tau*i/n
   width=radius*(1+(.21*cos(10*a)+.06*cos(a*17)) *max(0,1-v.z*.18) if fluted else 1)
   verts.append(v+width*(cos(a)*dir+sin(a)*side))
   if j:
    k=i0+n*(j-1)+i;l=i0+n*(j-1)+(i+1)%n
    faces.append((k,l,l+n,k+n));cols.append(color(tint,shade[i]*r(.89,1.09)))
 faces.append(tuple(range(len(verts)-n,len(verts))));cols.append(color(tint,1))
def trunk(z):return V((.15*sin(z*.76),.08*sin(z*1.76),z))
tube([(trunk(z),rad) for z,rad in [(-.64,1.47),(0,1.32),(.55,1.17),(1.46,.91),(2.65,.69),(3.88,.56),(5.5,.5),(6.8,.445),(8.2,.39),(10,.34),(12,.25),(14,.158),(15,.076),(16,.017)]],72,bark,True)
for i in range(13):
 a=tau*i/13;v=V((cos(a),sin(a),0));k=r(.8,1.35)
 tube([(trunk(h)+f*k*v,w) for h,f,w in [(-.22,2.13,.33),(.15,1.39,.39),(.65,1.08,.3),(1.18,.85,.25),(2.24,.55,.2),(3.1,.48,.024)]],7,bark)
 for j in range(2):
  c=v*r(1.44,2.84)+V((r(-.52,.52),r(-.52,.52),0))
  h=r(.25,1.02)
  tube([(c+V((.05*sin(h*z*6),.07*z,h*z)),w) for z,w in [(-.8,.17),(.32,.139),(.77,.104),(1,.023)]],6,wood)
def limb(p,angle,length,radius,depth):
 v=V((cos(angle),sin(angle),r(.24,.85)))
 path=[(p,radius)]
 for j in range(1,5):
  q=path[-1][0]+length*.24*(v+V((r(-.29,.29),r(-.28,.28),r(-.3,.22)+j*j*.047)))
  path.append((q,radius*(1-.212*j)))
 tube(path,5 if depth else 3,bark)
 if depth:
  for j,sign in [(2,-1),(3,1),(4,-1)]:
   limb(path[j][0],angle+sign*r(.28,1.24),length*r(.29,.55),radius*.39,depth-1)
 if depth==2:
  for j in range(1,4):
   if r(0,1)<.26:continue
   h=r(.65,2.34)
   for _ in range(11):
    u=path[j][0].lerp(path[j+1][0],r(0,.87))
    l=h*r(.41,1.13)
    tube([(u+V((sin(8*z)*.038+.084*z*z,.058*sin(z*9),-l*z)),w) for z,w in [(0,.033),(.28,.026),(.72,.014),(1,.003)]],3,moss)
for i in range(24):
 z=3.8+i*.46;limb(trunk(z),i*2.381,r(2.42,3.72)*min(1,(17-z)*.265),r(.145,.218)*min(1,(17-z)*.29),2)
mesh=b.data.meshes.new('Taxodium distichum')
mesh.from_pydata(verts,[],faces);mesh.update()
for p in mesh.polygons:p.use_smooth=True
ob=b.data.objects.new('Bald cypress | January',mesh);s.collection.objects.link(ob)
attr=mesh.color_attributes.new(name='Bark',type='BYTE_COLOR',domain='CORNER')
for f,col in zip(mesh.polygons,cols):
 for i in f.loop_indices:attr.data[i].color=col
m=b.data.materials.new('Weathered wood');m.use_nodes=True
node=m.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='Bark';node.location=(-410,160)
bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.98;m.node_tree.links.new(node.outputs[0],bs.inputs[0]);mesh.materials.append(m)
b.context.view_layer.objects.active=ob;ob.select_set(True)
d=os.path.abspath('assets')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=d+'/Cypress.blend',compress=True)
b.ops.export_scene.gltf(filepath=d+'/Cypress.glb')
