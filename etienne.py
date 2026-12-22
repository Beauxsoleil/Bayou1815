"""Build Étienne. Run in Blender with MPFB_DATA set to MPFB's data folder.
Only the head/neck surface from the CC0 MakeHuman hm08 mesh is retained.
All garments and accessories are built in metres, +Y facing, Z up.
"""
import bpy, os, gzip, random
from pathlib import Path
from math import sin,cos,pi,tau,exp,sqrt
from mathutils import Vector
random.seed(1815)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
assets=Path(__file__).resolve().parent/'assets'
data=Path(os.environ['MPFB_DATA'])
base=[]; faces=[]
for line in open(data/'3dobjs/base.obj'):
    if line.startswith('v '): base.append(Vector(map(float,line.split()[1:])))
    if line.startswith('g '): group=line.split()[1]
    if line.startswith('f ') and group=='body': faces.append([int(s.split('/')[0])-1 for s in line.split()[1:]])
for line in gzip.open(data/'targets/macrodetails/caucasian-male-young.target.gz','rt'):
    if line[0].isdigit():
        i,*q=line.split();base[int(i)]+=Vector(map(float,q))

cloth='334b49'; seam='53645b'; shade='243637'; boot='38251b'; hair='36241e';skin='bd805b'
brass='b5894e'; linen='d0bd99'; belt='5a3623'; felt='503829';red='8e3e32';pants='746453'
material=bpy.data.materials.new('Dyed cloth, leather and skin')
material.use_nodes=True
nodes=material.node_tree.nodes
bs=nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.78
col=nodes.new('ShaderNodeVertexColor');col.layer_name='Tint'
material.node_tree.links.new(col.outputs[0],bs.inputs[0])

def tint(rgb,k=1):
    return tuple(min(1,(i/255)**2.2*k) for i in bytes.fromhex(rgb))+(1.,)
def start():
    global vs,fs,cs
    vs=[];fs=[];cs=[]
def finish(name,loc):
    m=bpy.data.meshes.new(name)
    m.from_pydata([Vector(p)-Vector(loc) for p in vs],[],fs);m.update()
    a=m.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
    for i,c in enumerate(cs):a.data[i].color=c
    for f in m.polygons:f.use_smooth=True
    ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob);ob.location=loc
    m.materials.append(material)
def tube(rgb,sections,n=20,fold=0,tilt=0):
    idx=len(vs)
    for j,(z,x,y,w,d) in enumerate(sections):
        for i in range(n):
            a=tau*i/n
            f=sin(a*7+.8*sin(17*z))+sin(a*11+z*6)*.55+sin(z*69+2*a)*.6
            r=1+f*fold
            vs.append((x+w*r*cos(a),y+d*r*sin(a),z+tilt*(.52*sin(2*a)+.22*cos(3*a))))
            cs.append(tint(rgb,(.75 if j==0 else .96)+fold*f*3+random.uniform(-.035,.035)))
            if j:
                k=idx+j*n+i;l=idx+j*n+(i+1)%n
                fs.append((k-n,l-n,l,k))
    fs.append(tuple(reversed(range(idx,idx+n))));fs.append(tuple(range(len(vs)-n,len(vs))))
def oval(rgb,x,y,z,w,d,h,n=12):
    tube(rgb,[(z-h*cos(i*pi/8),x,y,w*max(.002,sin(i*pi/8)),d*max(.002,sin(i*pi/8))) for i in range(9)],n)
def band(rgb,z0,z1,w,d,x=0,y=0,n=26):
    tube(rgb,[(z0,x,y,w,d),(z1,x,y,w,d)],n)
def lace(rgb,pts,r=.002,n=5):
    start=len(vs)
    for j,v in enumerate(pts):
        axis=(Vector(pts[min(j+1,len(pts)-1)])-Vector(pts[max(0,j-1)])).normalized()
        u=axis.cross(Vector((0,1,0))).normalized()
        if u.length<.01:u=axis.orthogonal().normalized()
        b=axis.cross(u)
        for i in range(n):
            vs.append(Vector(v)+r*(cos(tau*i/n)*u+sin(tau*i/n)*b));cs.append(tint(rgb))
            if j:
                k=start+j*n+i;l=start+j*n+(i+1)%n
                fs.append((k-n,l-n,l,k))
start()
remap={}
for face in faces:
    if min(base[i].y for i in face)<6.78: continue
    for i in face:
        if i in remap:continue
        remap[i]=len(vs)
        x,z,y=base[i]
        vs.append((x*.107,(y-.52)*.107,1.78+(z-9.3)*.107))
        # Stubble, sun-darkened brow, cheek and lip tones.
        c=skin
        if z<7.55 and y>1.05 or (abs(x)>.51 and z<8.17 and y>.64):c='714834'
        if abs(x)<.265 and 7.37<z<7.61 and y>1.5:c='914d3d'
        if y<.23 or z>8.9:c=hair
        cs.append(tint(c,(.76 if z>8.22 or z<7.12 else .96)+random.uniform(-.046,.045)))
    fs.append(tuple(remap[i] for i in reversed(face)))
for a in (-1,1):
    x=.03138*a
    oval('cdbda4',x,.084,1.664,.012,.012,.0118,20)
    oval('433729',x,.0954,1.664,.006,.0015,.006)
    oval('201714',x,.0964,1.664,.003,.001,.003)
    oval('fff4dc',x-.0018,.0975,1.666,.0008,.0006,.0008,8)
    lace(hair,[(a*.011,.101,1.68),(x,.0975,1.684),(a*.049,.089,1.683),(a*.058,.080,1.677)],.0036)
    oval(hair,.073*a,.026,1.675,.009,.034,.04)
for i in range(58):
    a=pi+pi*(i+.5)/58
    x=.078*cos(a);y=.093*sin(a)+.011;l=random.uniform(.076,.148)
    lace(random.choice([hair,'281d18','422d22']),[(x*.94,y,1.72),(x,y,1.65),(x*1.04,y-.016,1.62),(x*.91,y-.014,1.68-l),(x*.88,y,1.67-l)],.007)
# Curled brim, binding, crushed felt crown and silk tape
tube(felt,[(1.701,0,0,.09,.115),(1.696,0,0,.198,.201),(1.703,0,0,.201,.203),(1.711,0,0,.105,.121)],56,.003,.025)
tube(felt,[(1.70,0,0,.112,.128),(1.73,0,0,.106,.126),(1.79,0,0,.095,.112),(1.813,0,0,.089,.107),(1.817,0,0,.076,.095),(1.801,0,0,.055,.079)],44,.012,.006)
tube('251c17',[(1.707,0,0,.114,.131),(1.739,0,0,.107,.127)],44,0,.008)
oval(brass,.109,0,1.721,.005,.013,.01)
finish('Head',(0,0,1.512))
start()
tube(cloth,[(z,0,y,w,d) for z,y,w,d in [(.796,-.008,.214,.166),(.911,0,.189,.155),(1,0,.169,.128),(1.06,0,.157,.113),(1.14,0,.175,.128),(1.255,.008,.195,.143),(1.332,.008,.207,.139),(1.392,0,.223,.119),(1.423,0,.202,.103),(1.465,0,.107,.091),(1.49,0,.083,.079)]],40,.026)
tube(linen,[(1.436,0,0,.118,.106),(1.512,0,0,.081,.087),(1.526,0,0,.087,.09)],30,.03)
for i in range(5):band(red,1.438+i*.009,1.453+i*.009,.117-i*.005,.113-i*.004)
for a in (-1,1):
    lace(seam,[(a*.056,.151,1.25),(a*.126,.106,1.387),(a*.084,.069,1.465)],.011)
    lace(shade,[(a*.1,-.127,.866),(a*.096,-.105,1.074),(a*.129,-.106,1.291),(a*.18,-.084,1.405)],.004)
    for j in range(6):oval(brass,.042*a,.153-.004*abs(j-2),1.146+.041*j,.008,.006,.008)
    lace(belt,[(a*.152,.057,.975),(a*.144,.068,.926),(a*.14,.047,.87)],.014)
for i in range(8):band(red,.97+i*.011,.99+i*.011,.186+.003*sin(i*3),.148+.004*cos(i*4))
band(boot,1.002,1.042,.193,.154)
oval(brass,0,.155,1.021,.035,.007,.023)
# Cross-body leather strap and stitched satchel
for side in [-1,1]:
    path=[(.154,side*.075,1.43),(.106,side*.119,1.357),(.04,side*.158,1.262),(-.041,side*.141,1.163),(-.119,side*.11,1.044),(-.183,side*.08,.961)]
    for i in range(-3,4):lace(belt if abs(i)<3 else '94663c',[(x+.005*i,y,z-.003*i) for x,y,z in path],.0045)
tube(belt,[(z,-.186,-.079,w,d) for z,w,d in [(.784,.04,.083),(.799,.058,.106),(.934,.061,.121),(.983,.045,.104)]],24,.02)
oval('714628',-.217,-.078,.919,.047,.115,.068)
oval(brass,-.264,-.08,.9,.005,.011,.011)
finish('Coat',(0,0,.89))
for a,side in [(-1,'L'),(1,'R')]:
    x=a*.213
    start()
    tube(cloth,[(z,x,0,w,w*1.04) for z,w in [(1.071,.065),(1.089,.08),(1.13,.068),(1.159,.074),(1.204,.066),(1.276,.078),(1.362,.082),(1.406,.068),(1.429,.026)]],20,.042)
    finish('Sleeve'+side,(x,0,1.36))
    start()
    tube(cloth,[(z,x,0,w,w) for z,w in [(.803,.051),(.833,.052),(.872,.061),(.915,.056),(.986,.07),(1.051,.071),(1.099,.058)]],20,.04)
    band(seam,.819,.873,.062,.062,x)
    band(linen,.794,.821,.049,.049,x)
    oval(skin,x,.003,.757,.042,.034,.066)
    for i in range(4):
        xx=x+(i-1.5)*.018
        lace(skin,[(xx,.017,.751),(xx,.034,.715),(xx,.01,.69),(xx,-.016,.704)],.010)
    oval(skin,x-a*.032,.028,.745,.017,.022,.032)
    finish('Cuff'+side,(x,0,1.069))
    x=.096*a
    start()
    tube(pants,[(z,x,0,w,w*1.14) for z,w in [(.431,.069),(.469,.081),(.511,.071),(.564,.087),(.657,.091),(.793,.103),(.88,.105),(.944,.085)]],22,.033)
    finish('Breeches'+side,(x,0,.89))
    start()
    tube(boot,[(z,x,y,w,d) for z,y,w,d in [(.041,.049,.068,.148),(.08,.052,.069,.147),(.112,.024,.063,.104),(.14,0,.057,.078),(.167,0,.061,.069),(.189,0,.056,.069),(.321,0,.07,.083),(.391,0,.077,.087),(.414,0,.074,.085)]],24,.021)
    band('211b16',.012,.045,.072,.155,x,.052)
    band(belt,.352,.411,.079,.093,x)
    band(pants,.388,.494,.071,.075,x)
    finish('Boot'+side,(x,0,.46))
bpy.ops.wm.save_as_mainfile(filepath=str(assets/'Etienne.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(assets/'Etienne.glb'),export_yup=True)
