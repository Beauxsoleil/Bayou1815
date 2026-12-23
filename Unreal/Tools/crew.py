"""Executed from lake.py. Distances in metres. Local +X faces forward."""
from math import exp
from mathutils import Matrix
# Extract the original CC0 hm08 face, eyes and brows from the guide. Keep the
# head separate from clothing so a lookout can turn without pivoting his boots.
with bpy.data.libraries.load(str(assets/'Etienne.blend')) as (lib,data):data.objects=['Head']
head=data.objects[0]
bpy.context.collection.objects.link(head)
m=head.data
assert len(m.vertices)==7585,'Use the original Etienne.blend'
base=[tuple(v.co) for v in m.vertices[:5451]]
colors=[tuple(v.color[:3]) for v in m.color_attributes.active_color.data[:5451]]
faces=[tuple(f.vertices) for f in m.polygons if max(f.vertices)<len(base)]
bpy.data.objects.remove(head,do_unlink=True)
hair=['34221a','61412c','292220','594338']
skin=['b17a57','c58a66','865139','ad7050']
pigment=[.93,1.1,.51,.8]
brass='b39052'
def tuft(c,p,q,d):
    pole(c,p,q,d,.001,5)
def reduce_mesh(ratio):
    # Preserve vertex tint while reducing the background rowers.
    temp=bpy.data.meshes.new('LOD');temp.from_pydata(vs,[],fs);temp.update()
    attr=temp.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT')
    for i,c in enumerate(cs):attr.data[i].color=(*c,1.)
    ob=bpy.data.objects.new('LOD',temp);bpy.context.collection.objects.link(ob)
    dec=ob.modifiers.new('Reduction','DECIMATE');dec.ratio=ratio
    d=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    vs[:]=[tuple(v.co) for v in d.vertices];fs[:]=[tuple(f.vertices) for f in d.polygons]
    cs[:]=[tuple(x.color[:3]) for x in d.color_attributes['Color'].data]
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(temp)
def portrait(k):
    width=[1.,.96,1.085,1.025][k]
    for i,((a,zf,h),col) in enumerate(zip(base,colors)):
        # Convert the guide's +Y to +X. Sculpt the cheek, jaw and nose.
        x,y,z=zf,-a*width,h
        y*=1+[-.04,.12,.08,-.11][k]*exp(-((h-.09)/.037)**2)
        x+=([.003,-.004,-.007,.008][k]*exp(-((h-.12)/.024)**2-(a/.023)**2) if x>.068 else 0)
        if i<4259:
            ao=1-.29*exp(-((h-.157)/.017)**2)-.23*exp(-((h-.045)/.03)**2)
            tone=ao*pigment[k]*(1+.045*sin(242*a+43*h))
            if h<.113 and x>.042 and k in (0,3):tone*=.64
            col=tuple(c*tone for c in col)
        if i<4259:
            if h>.195:z=.195+.79*(h-.195)
            if x<-.009 and h>.063:col=rgb(hair[k],.78+.22*cos(a*127))
        vs.append((x,y,z));cs.append(col)
    fs.extend(faces)
    # Tapered locks follow the rear of the skull. Sideburns and weathered beard.
    c=hair[k]
    oval(c,-.044,0,.144,.072,.078,.087,16)
    for i in range(39):
        a=pi*.45+pi*1.1*i/38
        x=.088*cos(a);y=.079*sin(a)*width
        v=(x-.007,y,.157)
        pole(c,(x*.85-.009,y*.88,.207),v,.013,.012,6)
        tuft(random.choice([c,c,'413027']),v,(x*1.06-.012,y*.96,.068+r(-.025,.024)+.029*(k==2)),.013)
    for side in (-1,1):
        for j in range(7):
            tuft(c,(.017+j*.004,side*.072*width,.165),(.032+j*.003,side*.068*width,.098+r(-.021,.016)),.005)
        if k in (0,3):
            for j in range(14):
                u=j/13
                tuft(c,(.108-.013*u,side*u*.028,.109-.007*u),(.109-.013*u,side*(u*.033+.003),.098-.009*u),.0034)
    # Vary brim camber, straw bands, wool caps and neck cloth.
    if k==2:
        lathe('7f372d',[(0,0,.18,.12,.105),(-.006,0,.199,.116,.105),(-.012,0,.236,.112,.097),(-.023,0,.263,.088,.076),(-.028,0,.276,.055,.054),(-.03,0,.281,.008,.01)],32,.012)
        for j in range(3):lathe('904131',[(0,0,.18+.009*j,.119,.106),(0,0,.19+.009*j,.121,.107)],30,.012)
        for s in [-1,1]:pole('7e3025',(-.098,0,.197),(-.145,.047*s,.059),.024,.014)
    else:
        felt=['282723','ae854b','733227','443e36'][k]
        w=[.182,.212,.17,.156][k]
        start=len(vs)
        lathe(felt,[(0,0,.187,.106,.098),(0,0,.183,w,w*.93),(0,0,.192,w+.004,w*.93+.003),(0,0,.20,.115,.103)],48,.003)
        for i in range(start,len(vs)):
            x,y,z=vs[i];vs[i]=(x,y,z+.029*(y/w)**2-.014*(x/w)**2+.032*y)
        lathe(felt,[(0,0,.19,.12,.106),(0,0,.227,.112,.099),(-.005,0,.301-.009*k,.103,.093),(-.005,0,.311-.009*k,.091,.081),(-.006,0,.307-.009*k,.064,.066)],32,.009)
        lathe('433026' if k==1 else '171c1e',[(0,0,.199,.121,.108),(0,0,.225,.116,.103)],36)
        if k==0:oval(brass,.051,-.094,.213,.015,.006,.011)
    mesh('Portrait'+str(k))
for k in range(4):portrait(k)

# Gathered sleeves and a continuous narrow folded cuff.
def sleeve(c,a,b,rad,end,n=11):
    a=V(a);b=V(b);v=(b-a).normalized();t=v.orthogonal().normalized();u=v.cross(t)
    start=len(vs)
    for j,f in enumerate([-.06,.04,.31,.61,.8,.88,.92,1.03]):
        for i in range(n):
            theta=tau*i/n
            crease=.048*cos(7*theta+3*f)+.035*sin(4*theta-6*f)+.05*cos(22*f+theta)
            radius=(rad+(end-rad)*f)*(1+crease)
            k=point(a.lerp(b,f)+radius*(t*cos(theta)+u*sin(theta)),c,.92+crease*2)
            if j:
                l=k+1 if i+1<n else k+1-n
                fs.append((k-n,l-n,l,k))
    fs.append(tuple(reversed(range(start,start+n))));fs.append(tuple(range(len(vs)-n,len(vs))))
def coat_body(k):
    col=['253344','c9b590','474f53','243244','a0402b'][k]
    lathe(col,[(x,0,z,d,w) for z,x,d,w in [(-.097,0,.146,.193),(-.056,0,.152,.199),(.016,0,.131,.171),(.106,.004,.125,.17),(.176,0,.131,.175),(.244,.011,.147,.192),(.342,.013,.152,.213),(.414,.011,.137,.21),(.461,.006,.117,.204),(.494,.003,.099,.157),(.536,.01,.081,.091)]],26,.021)
    lathe('433322',[(0,0,.006,.15,.194),(0,0,.069,.152,.191)],26)
    plank(brass,.15,0,.037,.012,.066,.047)
    for side in [-1,1]:
        line('302924',[(-.114,side*.114,.072),(-.129,side*.124,.28),(-.087,side*.152,.46)],.003)
        if k in (0,4):
            line('c2ae86',[(.123,side*.093,.064),(.169,0,.27),(.111,-side*.123,.452),(0,-side*.132,.496),(-.109,-side*.107,.432),(-.146,0,.261),(-.124,side*.115,.07)],.018)
        for j in range(7):
            oval(brass,.151+.018*sin(j*.53),side*.042,.104+j*.049,.008,.008,.009,6)
    lathe('ddcbae',[(.017,0,.49,.093,.115),(.026,0,.562,.088,.091)],24,.014)
    scarf=['843325','324051','88452b','61312a','313644'][k]
    for j in range(3):lathe(scarf,[(.02,0,.483+.013*j,.11,.125),(.019,0,.505+.013*j,.106,.117)],24,.014)
    for s in [-1,1]:
        pole(scarf,(.13,0,.515),(.17,.043*s,.379+.026*s),.021,.016,7)
    return col
def standing(k):
    col=coat_body(k)
    sk=skin[k%4]
    for j in range(4):
        lathe('4b362b',[(.001,0,.018+j*.009,.151,.194),(.001,0,.026+j*.009,.153,.197)],26,.004)
    trousers=['c3b699','64584b','8d7963','b0a487','cab798'][k]
    for s in [-1,1]:
        h=(0,.095*s,-.013);knee=(.061+.067*s,.143*s,-.425);heel=(-.046+.134*s,.178*s,-.806)
        sleeve(trousers,h,knee,.108,.085,14)
        sleeve(trousers,knee,heel,.085,.073,14)
        line('706148',[(0,.201*s,0),(.057+.067*s,.225*s,-.423),(-.046+.134*s,.252*s,-.81)],.003)
        oval('30261e',heel[0]+.038,heel[1],-.849,.139,.064,.053,12)
        oval('1d1b18',heel[0]+.041,heel[1],-.888,.143,.067,.014,12)
        pole('41352b',heel,(heel[0],heel[1],-.862),.071)
    # Musketeer, rammer, lookout, watch officer and boarding party.
    for s in [-1,1]:
        ix=int(s>0)
        a=(.008,.183*s,.419)
        e=[[(.084,-.272,.17),(.144,.276,.179)],[(.065,-.275,.124),(.192,.252,.274)],
           [(.234,-.31,.51),(.009,.266,.167)],[(.041,-.256,.165),(.303,.168,.429)],
           [(.12,-.252,.129),(.181,.29,.279)]][k][ix]
        b=[[(.314,-.127,.274),(.314,.043,.514)],[(.34,-.11,.174),(.34,.148,.461)],
           [(.144,-.064,.695),(.108,.193,-.031)],[(.202,-.064,.057),(.61,.123,.472)],
           [(.314,-.127,.274),(.314,.043,.514)]][k][ix]
        sleeve(col,a,e,.089,.062);oval(col,*a,.087,.084,.085);oval(col,*e,.065,.063,.065)
        sleeve(col,e,b,.071,.043)
        pole(linen,V(e).lerp(V(b),.77),b,.055,.046)
        oval(sk,*b,.051,.043,.039,10)
        if k in (0,1,4):
            direction=V((0,.66,.75)) if k==1 else V((0,.577,.816))
            for j in range(4):
                v=V(b)+direction*((j-1.5)*.019)
                line(sk,[v+V((.001,-.023*s,.018*s)),v+V((.041,-.029*s,.016*s)),v+V((.056,.005*s,-.004*s)),v+V((.034,.03*s,-.019*s))],.011,6)
            pole(sk,V(b)+V((-.02,.022*s,0)),V(b)+V((.024,.027*s,.038)),.017,.012)
            continue
        for j in range(4):
            t=V(b)+V((.013,.019*(j-1.5),.011))
            pole(sk,t,t+V((.086 if k==3 and ix and j==0 else .034,.003,-.01 if k in (2,3) else -.034)),.011,.008,6)
    if k in (0,4):
        def along(t):return (.319,-.49+.89*t,-.24+1.26*t)
        pole('654329',along(0),along(.76),.039,.019)
        pole('51331d',along(.01),along(.23),.057,.036)
        pole('272629',(.344,-.19,.184),(.344,.4,1.02),.019,.014)
        for t in [.36,.52,.72]:pole(brass,along(t),along(t+.02),.035)
        line('774622',[along(.13),(.34,-.43,.21),along(.66)],.011)
        plank('503627',-.143,-.069,.107,.11,.211,.164)
        plank('34241c',-.204,-.069,.13,.021,.212,.12)
        oval(brass,-.219,-.069,.098,.006,.014,.014)
    if k==1:
        pole('875c34',(.34,-.68,-.46),(.34,.794,1.181),.023)
        pole('42382a',(.34,.704,1.081),(.34,.794,1.181),.063)
    pole(sk,(.018,0,.517),(.04,0,.642),.064,.069,14)
    if k==4:
        oval(sk,.063,0,.672,.107,.088,.139,12)
        oval('3a291e',.015,0,.71,.091,.093,.123)
        lathe('2c2924',[(.06,0,.75,.166,.153),(.06,0,.761,.168,.151),(.06,0,.771,.111,.096),(.06,0,.858,.104,.091)],18)
        reduce_mesh(.37)
    mesh(['Deckhand','Gunner','Lookout','Mate','Boarder'][k])
for k in range(5):standing(k)
# Animated sleeves point down at rest. Hands are bound to the oar shaft.
for k in range(2):
    garment=[linen,'3d4855'][k]
    for s in [-1,1]:
        y=s*.109
        sleeve(['594a3c','a5977b'][k],(-.052,y,.527),(.39,y,.482),.105,.082)
        sleeve(['594a3c','a5977b'][k],(.39,y,.482),(.438,y,.11),.083,.057)
        oval(tar,.491,y,.092,.126,.069,.057)
    mesh('Thwarts'+str(k))
    sleeve(garment,(0,0,0),(0,0,-.31),.087,.058,9)
    oval(garment,0,0,-.012,.082,.082,.076,6)
    for z in [-.235,-.257,-.284]:pole('b1a289',(0,0,z),(0,0,z-.026),.071,.069,9)
    mesh('Shirt'+str(k))
    lathe(garment,[(0,0,-.072,.14,.166),(0,0,.062,.144,.177),(.013,0,.315,.145,.202),(.021,0,.438,.112,.202),(.022,0,.513,.084,.096)],15,.023)
    lathe('4c3423',[(0,0,0,.151,.184),(0,0,.044,.147,.189)])
    pole('a16844',(.029,0,.48),(.049,0,.643),.073,.062)
    lathe(['813e32','a78e68'][k],[(.019,0,.475,.124,.116),(.02,0,.56,.099,.115)])
    for s in [-1,1]:pole('77402b',(.149,0,.51),(.167,s*.04,.38+s*.023),.022,.014,6)
    # Keep the shape of the face at a much lower triangle count in the launches.
    first=len(vs)
    for (a,b,h),col in zip(base,colors):
        vs.append((b+.048,-a,.542+h));cs.append(tuple(x*.75 for x in col))
    fs.extend(tuple(first+i for i in f) for f in faces)
    reduce_mesh(.059)
    oval('413126',-.005,0,.706,.074,.083,.11,8)
    if k:
        lathe('34302c',[(.055,0,.725,.165,.162),(.055,0,.737,.16,.16),(.055,0,.74,.112,.104),(.055,0,.838,.104,.097)],15,.006)
        lathe('5a4230',[(.055,0,.754,.114,.107),(.055,0,.771,.114,.106)],15)
    else:
        lathe('904334',[(.055,0,.719,.127,.109),(.051,0,.762,.121,.106),(.041,0,.804,.111,.091),(.033,0,.829,.079,.077)],16,.021)
        pole('863529',(-.087,0,.738),(-.132,.056,.575),.023,.011,5)
    mesh('Oarsman'+str(k))
lathe('aa704d',[(0,0,z,w,w) for z,w in [(0,.061),(-.071,.062),(-.163,.05),(-.253,.036),(-.31,.032)]],10)
mesh('Forearm')
