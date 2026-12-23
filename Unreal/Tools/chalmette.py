"""Blender authoring file. X points downriver. Units are game metres."""
from pathlib import Path
src=Path(__file__).with_name("landscape.py").read_text()
exec(src.split('def center(')[0])
exec(src[src.index('def plank('):src.index('# Cabin opens')])
from math import hypot
# Write a second, editable collection containing the new meshes at neutral origins.
save_fbx=write
def write(name,vs,fs,cs):
    save_fbx(name,vs,fs,cs)
    m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
    attr=m.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT')
    for i,c in enumerate(cs):attr.data[i].color=(*c[:3],1.)
    ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob)
    for f in m.polygons:f.use_smooth=True
    ob.hide_set(name!='Battery')
    ob.select_set(False)

def lathe(c,rows,n=14,fold=0):
    base=len(vs)
    for j,(x,y,z,w,d) in enumerate(rows):
        for i in range(n):
            a=tau*i/n;k=1+fold*(sin(7*a+z*10)+.58*sin(3*a+17*z))
            v=point((x+cos(a)*w*k,y+sin(a)*d*k,z),c,(.83 if not j else 1)+fold*4*sin(7*a+z*10))
            if j:
                t=v+1 if i<n-1 else v+1-n
                fs.append((v-n,t-n,t,v))
    fs.append(tuple(range(base+n-1,base-1,-1)));fs.append(tuple(range(len(vs)-n,len(vs))))
def oval(c,x,y,z,w,d,h,n=8):
    lathe(c,[(x,y,z-h*cos(i*pi/6),w*max(.02,sin(i*pi/6)),d*max(.02,sin(i*pi/6))) for i in range(7)],n)
def pole(c,p,q,a,b=None,n=10,cap=True):
    start=len(vs);p=V(p);q=V(q)
    v=(q-p).normalized();u=v.orthogonal().normalized();t=v.cross(u)
    for k in range(n):
        f=tau*k/n;d=u*cos(f)+t*sin(f)
        i=point(p+d*a,c,.94);point(q+d*(a if b is None else b),c)
        j=i+2 if k+1<n else start
        fs.append((i,j,j+1,i+1))
    if cap:
        fs.append(tuple(reversed(range(start,len(vs),2))));fs.append(tuple(range(start+1,len(vs),2)))
def line(c,p,w,n=6):
    for a,b in zip(p,p[1:]):pole(c,a,b,w,n=n,cap=False)

def show_asset(hero):
    # Each mesh keeps its origin for Unreal. Isolate one in the Outliner at a time.
    mat=bpy.data.materials.new('Hand-painted vertex colours')
    mat.use_nodes=True
    tree=mat.node_tree
    tint=tree.nodes.new('ShaderNodeVertexColor');tint.layer_name='Color'
    tree.links.new(tint.outputs[0],tree.nodes.get('Principled BSDF').inputs[0])
    for obj in bpy.context.scene.objects:
        obj.hide_set(obj.name!=hero);obj.hide_render=obj.name!=hero
        obj.data.materials.append(mat)
    ob=bpy.data.objects[hero]
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    target=sum((V(x) for x in ob.bound_box),V((0,0,0)))/8
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.color_type='VERTEX'
                space.overlay.show_overlays=False
                reg=space.region_3d
                reg.view_rotation=V((-.47,-1,-.34)).to_track_quat('-Z','Y')
                reg.view_location=target
                reg.view_distance=max(ob.dimensions)*1.84

# Scale the canal and earthworks to match the map used by the native replay.
def profile(x,y):
    land=min(1.35,max(-2,max(-y,y-94)*.47))
    if land<1.35:return land
    h=.044*sin(x*.7+y*.25)+.03*cos(y*1.51-x*.38)
    if -196<y<-3:
        h+=1.79*max(0,min(1,(x+5)/4,(4-x)/3))
        h-=1.89*max(0,min(1,(x-3.5)/1.8,(9.5-x)/1.8))
    if 98<y<182:h+=1.07*max(0,min(1,(x+18)/3,(-10-x)/3))
    return land+h
xs=sorted(set([-3500,-950,-610,-420,-320,-250,450,650,950,3500]+list(range(-186,371,2))+list(range(-23,15))+[3.5,5.3,7.7,9.5]))
ys=sorted(set([-3500,-650,-390,360,680,3500]+list(range(-282,-194,2))+list(range(-196,5))+list(range(6,93,5))+list(range(93,190))+list(range(190,271,3))))
n=len(xs)
for j,y in enumerate(ys):
    for i,x in enumerate(xs):
        h=profile(x,y)
        c='524134' if h<.72 else ('62432b' if (h>1.57 or 3<x<10) else ('836337' if -192<y<-4 and 10<x<271 else '59532c'))
        k=.94+.1*cos(y*3.1)+.086*sin(x*.34+y*.87)+r(-.13,.09)
        bend=(max(0.,-x-130)*.44+max(0.,x-305)*.36)
        if x<-130 or x>305 or y<-213 or y>201:c='3e4823'
        if -195<y<-4 and -5<x<5:
            k*=r(.65,1.19)
            h+=r(-.078,.072)
        v=point((x,y+bend,h),c,k)
        if i and j:fs.append((v-1-n,v-n,v,v-1))
mesh('ChalmetteFields')
# Reusable stubble patch, broken stalks and dry leaves in harvested rows.
for i in range(168):
    x=r(-4.3,4.3);y=(i%7-3)*1.24+r(-.22,.22);z=-.05
    c=random.choice(['ae9154','b49766','856734','7c7437','9d813e'])
    for j in range(4):
        a=r(0,tau);h=r(.11,.34);d=r(.03,.205)
        v=V((x,y,z));u=V((cos(a),sin(a),0));w=V((-sin(a),cos(a),0))*.016
        q=v+u*d*.24+V((0,0,h*.74));t=v+u*d+V((0,0,h))
        patch(c,v-w,v+w,q+w,q-w);patch(c,q-w,q+w,t)
    if i%3==0:
        patch('756333',(x,y,.04),(x+.065,y+.04,.03),(x-.38,y+.29,.03))
for i in range(286):
    x=r(-4.5,4.5);y=r(-4.5,4.5);z=r(.03,.088)
    c=random.choice(['83642e','77623a','b69b66','64532e'])
    patch(c,(x,y,z),(x+.043,y+.048,z-.017),(x+r(-.31,.28),y+.31,z-.009))
mesh('Stubble')

# Timber carriage, spoke wheels, iron tires, trunnions, stepped barrel, bore.
iron='393735';black='211f1c';wood='635839';brass='af8544';ivory='e1d6b6'
for s in [-1,1]:
    y=.835*s
    for j in range(44):
        def rim(k,w):return (.04+w*cos(k*tau/44),y,.725+w*sin(k*tau/44))
        pole(wood,rim(j,.646),rim(j+1,.646),.069,n=8)
        pole(iron,rim(j,.708),rim(j+1,.708),.023,n=6)
        if not j%4:
            pole('756242',(.04,y,.725),rim(j,.636),.046,.033,7)
            oval(black,*rim(j,.652),.025,.082,.025,5)
    pole(wood,(.04,y-.14,.725),(.04,y+.14,.725),.156,.134,14)
    pole(iron,(.04,y-.087,.725),(.04,y-.055,.725),.156)
    pole(iron,(.04,y+.055,.725),(.04,y+.09,.725),.156)
    pole(wood,(-2.34,s*.17,.135),(.48,s*.298,.93),.173,.21,4)
    pole(iron,(-.05,s*.185,1.046),(-.05,s*.51,1.046),.082)
    for x in [-1.91,-1.51,-.87,-.58]:
        pole(iron,(x,s*.31,.135+(x+2.34)*.28),(x,s*.35,.135+(x+2.34)*.28),.03)
pole(iron,(.04,-1.059,.725),(.04,1.059,.725),.078)
def axis(x):return(x,0,1.074+.036*x)
rings=[(-1.14,.065),(-1.08,.116),(-.97,.108),(-.88,.222),(-.79,.226),(-.77,.204),(-.19,.181),(-.16,.194),(-.12,.194),(-.1,.18),(.31,.16),(.34,.17),(.38,.17),(.42,.154),(1.46,.123),(1.58,.15),(1.67,.153),(1.71,.14)]
for (x,a),(t,b) in zip(rings,rings[1:]):pole(iron,axis(x),axis(t),a,b,32,False)
pole(iron,axis(1.71),axis(1.714),.141,n=32)
pole('090808',axis(1.714),axis(1.717),.093,n=32)
for j in range(3):
    for k in range(3-j):
        for m in range(3-j):oval('282522',-1.62+k*.198+j*.098,-1.34+m*.198+j*.098,.102+j*.154,.098,.098,.098,10)
for side in [-1,1]:
    for j in range(11):
        a=j*tau/11
        pole('4e4635',(.04+.643*cos(a),side*.892,.725+.643*sin(a)),(.04+.643*cos(a),side*.919,.725+.643*sin(a)),.021,n=6)
    for i in range(3):
        pole('4e493e',(.04,side*(1.0+i*.021),.725),(.04,side*(1.021+i*.021),.725),.08-i*.011,n=14)
    for i in range(30):
        def strand(j):
            t=j/30
            return(-1.92+t*1.45,side*(.354+.039*cos(t*31)),.35+.439*t-.22*sin(pi*t)+.039*sin(t*31))
        pole('998253',strand(i),strand(i+1),.017,n=5)
mesh('Battery')
# Woven earth-filled baskets and revetment timbers.
for j in range(15):
    a=tau*j/15;x=.344*cos(a);y=.344*sin(a)
    pole(timber(),(x,y,-.07),(1.12*x,1.12*y,r(.88,1.016)),.023,.015,5)
for j in range(22):
    def wicker(t):
        a=tau*t/30;d=.345+.00172*j+.023*cos(15*a+pi*j)
        return (d*cos(a),d*sin(a),.024+j*.041+.007*sin(a*3+j))
    line(random.choice(['866844','715133','95704b']),[wicker(t) for t in range(31)],.024,4)
lathe('513b23',[(0,0,0,.32,.32),(0,0,.861,.371,.371),(0,0,.944,.16,.14)],12,.06)
for i in range(19):
    a=i*2.412;d=.267*(.5+.37*sin(4*i))
    oval('574026',cos(a)*d,sin(a)*d,.932+.012*cos(i),.052,.048,.038,5)
mesh('Gabion')
# Canvas A-frame behind the works.
for a in [-1,1]:
    c='c1ae8b' if a<0 else 'c6b591'
    for j in range(10):
        def cv(i,t):return(-1.62+.324*i,a*(1.32*t-.1*sin(t*pi)),2.37*(1-t)+.034*sin(i*5+t))
        for k in range(5):patch(c,cv(j,k/5),cv(j+1,k/5),cv(j+1,(k+1)/5),cv(j,(k+1)/5))
        if j%3==0:line('8d7452',[cv(j,.73),(-1.62+.324*j,a*1.82,.03)],.013)
    pole('735332',(a*1.56,0,0),(a*1.56,0,2.47),.047)
    patch('a89471',(-1.62,0,2.37),(-1.62,a*1.32,0),(-1.62,0,0))
    patch('ab9773',(1.62,0,2.37),(1.62,a*1.32,0),(1.62,a*.49,.19))
for x in [-1.62,1.62]:
    for y in [-1.35,1.35]:
        pole('63462e',(x,y,-.11),(x+.065,y,.202),.035,n=5)
        line('9d7956',[(x,y,.121),(x,.88*y,.516),(x,.78*y,.739)],.012)
mesh('CanvasTent')
# Spreading evergreen crowns by the plantation yards.
pole('45362a',(0,0,-.36),(.23,.03,2.96),.91,.57,13)
for i in range(12):
    a=i*2.399
    d=V((cos(a),sin(a),0))
    pole('46372c',d*.3+V((0,0,1.25)),d*1.94,.322,.075)
    base=V((0,0,r(1.92,3.38)))
    mid=base+d*r(1.96,3.93)+V((0,0,r(.5,2.3)))
    end=mid+d*r(1.49,3.72)+V((0,0,r(-.1,2.24)))
    pole('4a3a2b',base,mid,.37,.227,9);pole('534432',mid,end,.242,.105,8)
    for j in range(5):
        v=end+V((r(-2.5,2.5),r(-2.5,2.5),r(.57,3.9)))
        pole('4a3929',mid.lerp(end,r(.23,.94)),v,.115,.037,5)
        c=random.choice(['3b471f','354321','545128','404326','394627'])
        # Preserve a dark core behind layers of individually angled sprays.
        lathe('28311b',[(v.x,v.y,v.z+t,w*1.4,w*1.16) for t,w in [(-1.07,.49),(-.61,1.15),(.02,1.43),(.59,1.32),(1.29,.56)]],12,.098)
        for k in range(166):
            a=k*2.399
            h=r(-1,1);rho=sqrt(1.-h*h)
            out=V((rho*cos(a),rho*sin(a),h))
            q=v+V((out.x*1.98,out.y*1.72,h*1.39))*r(.93,1.21)
            sprig=V((r(-.17,.17),r(-.17,.17),r(-.26,.15)))
            side=V((sin(a),-cos(a),r(-.34,.41)))*r(.109,.243)
            c=random.choice(['46502c','4b5730','424724','3d4824','4a4d23','595628'])
            shade=max(.29,.68+h*.31)
            f=point(q-out*.41,c,.53*shade)
            m=point(q+side,c,.88*shade)
            l=point(q+out*.164+sprig,c,shade*1.15)
            u=point(q-side,c,shade)
            fs.append((f,m,l,u))
            if k%3==0:
                t=point(q+out*.28-side*.79+sprig,c,shade)
                fs.append((f,u,t))
        if j%2==0:
            q=mid.lerp(end,r(.26,.98))
            for k in range(6):
                p=q+V((r(-.15,.15),r(-.14,.14),.09))
                patch('665f46',p,p+V((.07,.034,0)),p+V((.08,.013,-r(.61,2.37))))
    # Irregular drapes anchored to the primary limbs.
    for k in range(9):
        a0=mid.lerp(end,.412+k*.034)
        for j in range(4):
            v=V((.033*sin(4*k+j),.115*cos(3*k+j),0))
            p=a0+v;q=p+V((.073,.124,-.58-.34*cos(j)))
            tip=q+V((.158,.033,-.875-.746*sin(k+.22*j)))
            patch('6a7152',p,q+V((.036,.019,0)),tip,q-V((.026,.017,0)))
mesh('LiveOak')
for i in range(67):
    x=r(.04,1.94);y=r(-.92,.92);h=-x*.601
    a=r(.05,.19);c=random.choice(['725035','7d6042','684932','54402b'])
    lathe(c,[(x,y,h-a*.74,a*.77,a),(x,y,h,a*1.04,a*1.26),(x,y,h+a*.69,a*.62,a*.55)],6,.17)
for i in range(18):
    x=r(.08,1.67);y=r(-.87,.87)
    pole('806446',(x,y,-x*.59),(x+.27,y+r(-.51,.51),-x*.59-.11),.02,n=4)
mesh('Earthwork')

# The fifteen-stripe national flag serves as an orientation aid.
pole('604028',(0,0,-.1),(0,0,6.87),.061,.033);oval(brass,0,0,6.91,.059,.059,.079)
def cloth(u,v,d=0):
    return (.32*sin(u*8-v*1.68)*u+.14*sin(17*u+v*3)*u+d, -u*3.53,6.79-1.87*v+.14*sin(u*9+v*1.9)*u-.21*u)
for j in range(15):
    for i in range(40):
        c='243555' if i<17 and j<8 else (ivory if j%2 else 'a32923')
        patch(c,cloth(i/40,j/15),cloth(i/40,(j+1)/15),cloth((i+1)/40,(j+1)/15),cloth((i+1)/40,j/15))
for a in range(5):
    for b in range(3):
        u=.054+a*.079;v=.095+b*.16
        def star(j):
            f=pi*j/5;d=.084 if j%2==0 else .035
            return cloth(u+sin(f)*d/3.53,v-cos(f)*d/1.87,sign*.011)
        for sign in [1,-1]:
            for j in range(10):patch(ivory,cloth(u,v,sign*.011),star(j),star(j+1))
mesh('Colors')

# Retain a decimated copy of the original guide's face beneath four new headdresses.
with bpy.data.libraries.load(str(assets/'Etienne.blend')) as (lib,data):data.objects=['Head']
head=data.objects[0];bpy.context.collection.objects.link(head)
dec=head.modifiers.new('Crowd geometry','DECIMATE');dec.ratio=.085
h=head.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
facepts=[(v.co.y,-v.co.x,v.co.z+1.47) for v in h.vertices]
facecol=[a.color[:3] for a in h.color_attributes.active_color.data]
facepolys=[list(f.vertices) for f in h.polygons if all(facepts[i][2]<1.645 for i in f.vertices)]
bpy.data.objects.remove(head,do_unlink=True)
for name,coat,skin,tone in [('Regular','223653','b97e56',1.),('Militia','735036','87543a',.51),('Infantry','aa3124','c38b66',1.),('Fusilier','982a21','ac7450',.8)]:
    british=name in ('Infantry','Fusilier'); militia=name=='Militia'
    dark='27211c';trim='d9c194' if not british else 'd6bd67'
    for i,p in enumerate(facepts):
        x,y,z=p
        vs.append((x*(.97 if british else 1.04),y,z));cs.append(tuple(k*tone for k in facecol[i]))
    fs.extend(facepolys)
    oval('39271f',-.041,0,1.607,.073,.088,.103,12)
    oval(skin,.029,0,1.589,.066,.074,.105,12)
    oval(skin,.098,0,1.596,.019,.015,.023,7)
    for s in [-1,1]:
        oval(skin,-.008,.087*s,1.586,.019,.014,.027)
        oval('3a291c',.095,s*.031,1.623,.004,.009,.0037,6)
        line('472e20',[(.099,s*.015,1.636),(.098,s*.034,1.642),(.09,s*.053,1.635)],.004,4)
    lathe(coat,[(0,0,z,d,w) for z,w,d in [(.755,.19,.145),(.87,.189,.143),(1.03,.154,.121),(1.17,.176,.14),(1.31,.212,.144),(1.377,.212,.121),(1.434,.095,.084)]],16,.025)
    lathe('343343',[(0,0,1.384,.102,.112),(0,0,1.482,.09,.094)])
    lathe(dark,[(0,0,.949,.143,.192),(0,0,1.004,.139,.188)])
    for j in range(8):
        z=1.035+j*.046
        oval(brass,.141,0,z,.008,.009,.009,6)
        if british:pole(ivory,(.135,-.072,z),(.135,.072,z),.005,n=4)
    plank('51392a',-.183,0,1.171,.15,.321,.34)
    plank('34281d',-.265,0,1.271,.018,.321,.141)
    pole('88806f',(-.185,-.18,1.381),(-.185,.18,1.381),.066,n=10)
    for s in [-1,1]:
        line(ivory,[(.146,-s*.123,.985),(.154,s*.04,1.209),(.114,s*.145,1.375),(0,s*.153,1.416),(-.18,s*.116,1.45),(-.28,s*.113,1.326),(-.279,s*.113,1.04)],.023,5)
        oval(brass,-.28,s*.113,1.21,.007,.021,.019,6)
        hand=(.22,.154,1.292) if s>0 else ((.33,.115,1.19) if british else (.525,.106,1.311))
        if british and s>0:hand=(.166,.16,.982)
        elbow=(.066,.309,1.118) if s>0 else (.209,-.136,1.101)
        shoulder=(.006,s*.183,1.345)
        pole(coat,shoulder,elbow,.083,.062)
        oval(coat,*shoulder,.083,.079,.081);oval(coat,*elbow,.062,.062,.062)
        pole(coat,elbow,hand,.063,.047)
        pole('252f44',V(hand).lerp(V(elbow),.31),hand,.058,.049)
        oval(skin,*hand,.063,.041,.048)
        pole(trim,(.058,s*.19,1.408),(-.055,s*.19,1.408),.019)
    plank(brass,.144,0,.977,.014,.083,.046)
    lathe(dark,[(.025,0,1.643,.157,.114),(.025,0,1.658,.157,.115)],18)
    if militia:
        lathe('4c3a2b',[(0,0,1.643,.201,.195),(0,0,1.658,.199,.189),(0,0,1.67,.108,.103),(0,0,1.783,.096,.093)],20,.02)
    else:
        lathe('272425',[(0,0,1.654,.117,.103),(0,0,1.81,.134,.126),(0,0,1.872,.142,.134),(0,0,1.886,.137,.131)],18)
        lathe(trim,[(0,0,1.841,.14,.132),(0,0,1.853,.141,.134)],18)
        oval(brass,.131,0,1.75,.009,.033,.043)
        oval('ad3626',.081,-.084,1.891,.031,.033,.064)
        oval(ivory,.083,-.082,1.943,.028,.027,.049)
        line(trim,[(.075,-.097,1.82),(.131,-.071,1.714),(.134,.015,1.686),(.099,.096,1.744),(.062,.121,1.828)],.005)
    a,b=(V((.047,.182,.664)),V((.581,.096,2.002))) if british else (V((-.012,.156,1.351)),V((1.432,.103,1.355)))
    pole('663d22',a,a.lerp(b,.91),.043,.018)
    pole('575653',a.lerp(b,.21)+V((0,0,.026)),b,.02,.016)
    for t in [.38,.59,.82]:pole(brass,a.lerp(b,t),a.lerp(b,t+.015),.027)
    pole('aca697',b,a+(b-a)*1.225,.014,.001,4)
    # Buckled pouch, rolled blanket ends, sling and cuffs.
    for sign in [-1,1]:
        line('62452c',[(-.247,.136*sign,1.424),(-.276,.136*sign,1.33),(-.279,.136*sign,1.114)],.013,5)
        pole('664c36',(-.182,.116*sign,1.382),(-.182,.135*sign,1.382),.073,n=8)
        pole(brass,(-.287,.114*sign,1.159),(-.282,.114*sign,1.159),.019,n=6)
    line('664631',[a.lerp(b,.16),a.lerp(b,.46)+V((-.048,.055,-.103)),a.lerp(b,.776)],.011,5)
    oval('554333',*a.lerp(b,.232),.055,.027,.042,7)
    mesh(name)
for name,trouser in [('BritishLeg','b4a894'),('AmericanLeg','8e8168')]:
    lathe(trouser,[(0,0,z,w,d) for z,w,d in [(0,.105,.094),(-.14,.098,.089),(-.32,.081,.071),(-.42,.086,.075),(-.495,.067,.06)]],10,.035)
    oval('413224',0,0,-.478,.076,.07,.069)
    lathe('3a2d22',[(0,0,z,w,d) for z,w,d in [(-.455,.078,.071),(-.55,.08,.068),(-.76,.06,.055),(-.845,.068,.062)]],10,.024)
    oval('32281f',.051,0,-.834,.132,.066,.055)
    oval('221e1a',.051,0,-.875,.136,.069,.018)
    for t in [-.502,-.529,-.739]:
        pole('443226',(0,0,t),(0,0,t-.015),.083 if t>-.56 else .065,n=12)
    for j in range(5):pole('8a734c',(.078,.012,-.55-j*.035),(.084,.012,-.55-j*.035),.008,n=5)
    mesh(name)
bpy.context.preferences.filepaths.save_version=0
show_asset('Battery')
bpy.ops.wm.save_as_mainfile(filepath=str(folder.parent/'Chalmette.blend'))
