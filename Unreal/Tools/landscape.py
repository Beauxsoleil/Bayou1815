"""Banks, raised fishing camp, grasses, palmettos and lily beds for Barataria."""
from pathlib import Path
exec(Path(__file__).with_name('export.py').read_text().split("s=scene('Bayou1815')")[0])
bpy.ops.wm.read_factory_settings(use_empty=True)
from math import sqrt,exp
r=random.uniform
def rgb(h,shade=1):
    return tuple(min(1,(k/255)**2.2*shade) for k in bytes.fromhex(h))
vs=[];fs=[];cs=[]
def mesh(name):
    write(name,[(-x,y,z) for x,y,z in vs],[tuple(reversed(f)) for f in fs],cs)
    vs.clear();fs.clear();cs.clear()
def point(v,c,shade=1):
    vs.append(v);cs.append(rgb(c,shade));return len(vs)-1
def patch(c,*points):
    fs.append(tuple(point(p,c,r(.92,1.04)) for p in points))
def center(x):return 5*sin(.052*x)+3*sin(.113*x)
def width(x):return 8.6+1.51*cos(.143*x)
def height(x,y):
    d=abs(y-center(x))-width(x)
    return min(1.13,max(-1.32,d*.32))+.065*sin(x*.74+y*.91)+.047*sin(2*x-1.1*y)+.035*sin(.4*x+3*y)
for j in range(225):
    for i in range(294):
        x=i-78;y=j-112
        h=height(x,y)
        v=point((x,y,h),('5c5139' if h<.34 else random.choice(['615834','4c4e27','756742'])),r(.62,1.07))
        if i and j:fs.append((v-295,v-294,v,v-1))
mesh('Banks')
def plank(c,x,y,z,w,d,h,pitch=0):
    pts=[]
    for a,b,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
        pts.append((x+a*w/2,y+(b*d*cos(pitch)-k*h*sin(pitch))*.5,z+(b*d*sin(pitch)+k*h*cos(pitch))*.5))
    for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:patch(c,*[pts[i] for i in face])
def beam(c,a,b,w,n=7):
    a=V(a);b=V(b);v=(b-a).normalized();u=v.orthogonal().normalized();t=v.cross(u)
    for j in range(n):
        s=u*w*cos(tau*j/n)+t*w*sin(tau*j/n)
        e=u*w*cos(tau*(j+1)/n)+t*w*sin(tau*(j+1)/n)
        patch(c,a+s,a+e,b+e,b+s)
def timber():return random.choice(['69442a','875e41','715139','73533b','805b42'])
# Cabin opens toward the water, on the near bank, with a long dock.
for x in [-4,-2,0,2,4]:
    for y in [-3,0,3,4.6]:beam('493525',(x,y,-1.55),(x,y,1.62),.125)
    plank('86664b',x,4.48,2.94,.16,.16,2.78)
for i in range(42):plank(timber(),0,-3+i*.185,1.56,8.28,.181,.093)
for j in range(17):
    z=1.716+j*.184
    for side in [-1,1]:
        plank(timber(),4*side,0,z,.104,6,.181)
        plank(timber(),0,3*side,z,8.07,.1,.18)
for side in [-1,1]:
    for j in range(14):
        y=(.15+j*.27)*side
        plank(random.choice(['433932','534337','4c3b2b']),0,y,6.42-.49*abs(y),9,.329,.107,-side*.46)
        for i in range(23):
            plank('614e3c',-4.4+i*.4+.12*(j%2),y,6.478-.49*abs(y),.012,.301,.012,-side*.46)
    for i in range(10):plank(timber(),4*side,0,4.77+i*.166,.095,6.31-i*.645,.169)
for x in [-2.56,0,2.56]:
    h=1.43 if x else 2.34
    z=3.13 if x else 2.79
    plank('1e1b16',x,3.08,z,1.34,.16,h)
    for a in [-1,1]:
        plank('ac966c',x+.7*a,3.18,z,.09,.08,h+.18)
        plank('bcab81',x,3.18,z+(h*.5+.025)*a,1.48,.13,.096)
        if x:
            plank('354039',x+a*1.02,3.108,z,.47,.063,h)
            for i in range(10):plank('414a39',x+a*1.02,3.152,z-.64+.14*i,.44,.029,.047)
    if x:
        for i in [-1,0,1]:plank('aa9468',x,3.18,z+i*.358,1.36,.058,.041)
        plank('aa9468',x,3.18,z,.046,.066,h)
    else:
        for i in range(7):plank(timber(),x-.543+i*.181,3.17,z,.173,.07,h-.1)
for i in range(7):plank('493728',0,3.25+.257*i,4.578-i*.085,8.8,.31,.086,-.34)
for i in range(23):plank(random.choice(['754632','885240','754b39']),2.72,-.9,4.38+i*.123,.71,.76,.12)
for i in range(68):
    y=4.83+i*.145
    plank(timber(),0,y,1.54-min(.72,i*.022),1.92,.141,.096,-.135 if i<33 else 0)
    if i%10==6:
        for side in [-1,1]:beam('463428',(side*.88,y,-1.8),(side*.88,y,1.28+max(0,.72-i*.022)),.088)
for j in range(8):
    x=r(-3.8,-1.36);y=r(3.55,4.4)
    beam(timber(),(x,y,1.6),(x,y,1.94),.26,14)
    for h in [1.64,1.89]:beam('312a24',(x,y,h),(x,y,h+.032),.267,14)
# Bracing, pegged gallery joints, exposed rafter tails and chimney mortar.
for side in [-1,1]:
    for y in [-3,0,3]:
        beam('62412b',(4*side,y,1.59),(2.81*side,y,-.11),.085,6)
        beam('4a3729',(4*side,y,-.34),(4*side,y+1.46,1.53),.092,6)
    for x in [-4,-2,0,2,4]:
        if abs(x+.61*side)<4.34:beam('765038',(x,4.48,3.87),(x+.61*side,4.48,4.57),.071,4)
        beam('38261d',(x,4.58,4.418),(x,4.59,4.464),.017,6)
for j in range(17):
    x=-4.02+j*.5
    beam('5e4530',(x,3.2,4.74),(x,4.8,4.156),.061,5)
for j in range(21):
    plank('9b8265',2.72,-.9,4.46+j*.123,.715,.766,.009)
    plank('9b8265',2.59+.27*(j%2),-.51,4.4+j*.123,.014,.012,.12)
for j in range(65):
    for side in [-1,1]:
        y=4.83+j*.145
        beam('4c3727',(.773*side,y,1.58-min(.72,j*.022)),(.773*side,y,1.596-min(.72,j*.022)),.012,6)
mesh('FishingCamp')
# Ground cover clumps, made of curved two-sided blades.
for i in range(164):
    a=r(0,tau);rr=r(0,.57);x=rr*cos(a);y=rr*sin(a);h=r(.21,.97);w=r(.007,.023)
    dx=r(-.31,.31);dy=r(-.31,.31);c=random.choice(['8b843a','5c692d','8e7842','706934','a39356'])
    prev=None
    for j in range(4):
        f=j/3;p=x+dx*f*f;q=y+dy*f*f;d=w*(1-.97*f)
        a1=point((p-d*cos(a),q-d*sin(a),h*f-.049),c,.34+.73*f)
        b1=point((p+d*cos(a),q+d*sin(a),h*f-.049),c,.39+.88*f)
        if prev:fs.append((*prev,b1,a1))
        prev=(a1,b1)
# Several seasons of reeds mixed into the living clump.
for i in range(5):
    x=.34*sin(2.38*i);y=.34*cos(2.38*i);z=.72+.24*cos(i*9.)
    p=V((x,y,0));q=V((x+.081*sin(i),y+.111,z));w=(q-p).normalized()
    beam('737038',p,q,.009,5)
    beam('5e4026',q,q+w*.149,.023,6)
    beam('af9054',q+w*.149,q+w*.206,.004,4)
mesh('Sedges')
for i in range(18):
    a=i*2.399;dist=r(.44,.91);u=V((cos(a),sin(a),0));v=V((-sin(a),cos(a),0))
    p=u*dist+V((0,0,r(.38,1.27)))
    beam('52602b',(0,0,0),p,.012,5)
    for j in range(25):
        f=(j-12)/12
        vec=(u*.54+v*f*.77+V((0,0,.55-abs(f)*.48))).normalized()*r(.47,.83)
        mid=p+vec*.68;end=p+vec-V((0,0,r(.09,.27)))
        patch('47632a',p,mid-v*.028,mid+V((0,0,.02)))
        patch('628044',p,mid+V((0,0,.02)),mid+v*.024)
        patch('51692e',mid-v*.028,mid+v*.024,end)
mesh('Palmetto')
for i in range(41):
    x=r(-1.2,1.2);y=r(-1,1);a=r(0,tau);radius=r(.06,.178);h=r(.012,.038)
    c=random.choice(['4e612a','546732','79742f','556325'])
    for j in range(13):
        def edge(k):return(x+radius*cos(a+.45*k),y+radius*sin(a+.45*k),h+.004*sin(k*3))
        patch(c,(x,y,h-.009),edge(j),edge(j+1))
    for j in range(5):
        v=V(edge(1+2*j))
        beam('707d35',(x,y,h-.005),v,.0016,3)
mesh('LilyBed')
# Weathered fishing tackle on the gallery. Coordinates relative to the cabin.
def rope(path,rad=.013,colour='a2865c'):
    for a,b in zip(path,path[1:]):beam(colour,a,b,rad,5)
def net(i,j):
    a=i/22;b=j/17
    return (2.045+1.91*a,4.56+.092*sin(i*.38+j*.23)+.14*b,3.77-1.92*b-.48*sin(pi*a)+.06*cos(i*.45))
for i in range(23):
    rope([net(i,j) for j in range(18)],.005)
    if i%3==0:
        x,y,z=net(i,0)
        beam('bd9461',(x-.05,y,z),(x+.05,y,z),.042)
for j in range(18):rope([net(i,j) for i in range(23)],.014 if j in (0,17) else .005)
for side in [-1,1]:
    x=side*1.54;y=3.42
    beam('30221d',(x,y,3.25),(x,y,4.47),.01)
    for z in [2.84,3.17,3.225]:
        beam('412e21',(x,y,z),(x,y,z+.045),.142 if z<3.2 else .077,12)
    for i in range(4):
        dx=.088*(-1)**(i//2);dy=.088*(-1)**i
        beam('30261d',(x+dx,y+dy,2.84),(x+dx,y+dy,3.19),.009)
    beam('efbb61',(x,y,2.87),(x,y,3.16),.049)
for i in range(5):
    beam('735237',(1.2+.11*i,4.39,1.61),(.72+.29*i,4.47,3.7+r(-.37,.4)),.014)
for side in [-1,1]:
    for j in (6,16,36,56,66):
        x=side*.88;y=4.83+j*.145
        z=1.17+max(0,.72-j*.022)
        rope([(x+.10*cos(.36*k),y+.10*sin(.36*k),z+.00135*k) for k in range(67)],.012,'897250')
    rope([(side*2.45+(.109+.00075*k)*cos(.21*k),3.96+(.109+.00075*k)*sin(.21*k),1.639+.01*sin(.44*k)) for k in range(220)],.014)
for j in range(10):
    z=1.89+.244*j
    for x in [-.54,.54]:beam('43352c',(x,3.26,z),(x,3.29,z),.014)
for z in [2.01,3.62]:plank('3b322b',-.37,3.272,z,.59,.035,.051)
beam('b48a46',(.48,3.26,2.68),(.48,3.36,2.68),.042)
mesh('Tackle')
# Mixed swamp floor. Several crooked branches, fine fronds and leaf litter.
for k in range(13):
    a=r(0,tau);x=r(-.33,.33);y=r(-.33,.33)
    length=r(.39,.85);c=random.choice(['586129','5f7631','807332','576a2d'])
    u=V((cos(a),sin(a),0));side=V((-sin(a),cos(a),0))
    def frond(t):return V((x,y,-.08))+length*(u*t+V((0,0,1.75*t-t*t)))
    for j in range(13):
        t=j/13;p=frond(t);q=frond(t+.077)
        beam(c,p,q,.005,3)
        if j<2:continue
        for sign in [-1,1]:
            v=p+(u*.082+side*.112*sign)*sin(t*2.88)+V((0,0,.027))
            patch(c,p,v-side*.01,q,v+side*.01)
for j in range(70):
    x=r(-.86,.86);y=r(-.86,.86);z=r(.008,.049)
    a=r(0,tau);u=V((cos(a),sin(a),0));v=V((-sin(a),cos(a),0))
    p=V((x,y,z));q=p+u*r(.11,.26)
    c=random.choice(['65502c','775a2e','894d27','907537','68482c'])
    patch(c,p,(p+q)*.5+v*.031,q,(p+q)*.5-v*.031+V((0,0,.016)))
mesh('Understory')
# Floorboards, seat and a rolled blanket. The parent hull points along local -X.
for i in range(-3,4):
    plank(timber(),0,i*.071,.109,3.34-.258*abs(i),.069,.035)
for y in [-.208,.208]:plank('573522',.22,y,.19,.217,.037,.148)
plank('91603a',.22,0,.26,.257,.635,.047)
for y in [-.246,.246]:
    for x in [.15,.29]:beam('352a20',(x,y,.28),(x,y,.286),.008)
for x in [.79,.92]:
    beam('605642',(x,-.218,.19),(x,.218,.19),.078,16)
    for y in [-.145,.145]:beam('352517',(x,y-.012,.19),(x,y+.012,.19),.082,16)
    rope([(x+(.008+.00096*k)*sin(.24*k),-.221,.19+(.008+.00096*k)*cos(.24*k)) for k in range(69)],.004,'867759')
for j in range(89):
    def loop(t):
        rad=.054+t*.0009
        return (1.306+cos(t*.39)*rad,sin(t*.39)*rad,.136)
    beam('a78a57',loop(j),loop(j+1),.008,6)
for x in [-1.14,-.68,.637,1.122]:
    for s in [-1,1]:
        beam('57391f',(x,.04*s,.125),(x,.246*s,.17),.023,6)
        beam('57391f',(x,.246*s,.17),(x,.292*s,.322),.022,6)
mesh('Thwart')
