"""The Place d'Armes, its street fronts and the Grande Terre landing."""
from pathlib import Path
base=Path(__file__).with_name('chalmette.py').read_text()
exec(base[:base.index('# Scale the canal')])
ivory='e2cfac';limestone='c3b390';cream='eaddc0';slate='484447';glass='2e3736';iron='322c27'
def coast(x,y,island):
    if island:
        a=x*.0125
        d=1-(x/119)**2-((y+37-3*sin(x*.092))/39)**2
        return max(-2,min(1.26,d*8.7))+.09*sin(x*.3+y*.5)+.061*sin(x*.88-y*.66)
    return min(1.46,max(-3,max(-y,y-126)*.36))
for island in [False,True]:
    xs=list(range(-191,192,2)) if island else [-2400,-650,-400]+list(range(-260,261,2))+[400,650,2400]
    ys=list(range(-106,35)) if island else [-2200,-500]+list(range(-230,8))+[22,76,121,125,126,127,128,130,135,165,195,300,600,2300]
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            z=coast(x,y,island)
            if island:c='a68f63' if z<.82 else random.choice(['857c42','967d46','90804b'])
            else:
                c='92724f' if -173<y<-3 and abs(x)<153 else '5e5d35'
                if abs(x)<31 and -72<y<-17:c='ad946e' if abs(x)<3 or abs(y+43)<2 else '948452'
                if abs(x)<142 and -18<y<-6:c='85694d'
            k=point((x,y,z),c,r(.82,1.05))
            if i and j:fs.append((k-len(xs)-1,k-len(xs),k,k-1))
    mesh('Dunes' if island else 'Crescent')
def band(c,x,y,z,w,h,d=.24):plank(c,x,y,z,w,d,h)
def arch(c,x,y,z,w,th=.26,d=.21):
    for i in range(18):
        def span(j,rad,dy):
            a=pi*j/18
            return (x+rad*cos(a),y+dy,z+rad*sin(a))
        a,b,e,f=span(i,w,0),span(i+1,w,0),span(i,w+th,0),span(i+1,w+th,0)
        patch(c,a,b,f,e);patch(c,a,b,span(i+1,w,-d),span(i,w,-d))
def opening(x,y,z,w,h,door=False):
    c='4d3527' if door else glass
    band(c,x,y,z+h/2,w,h,.089)
    for a in [-1,1]:band(limestone,x+a*(w*.5+.062),y+.063,z+h*.5,.126,h+.18,.14)
    for a in [0,1]:band(cream,x,y+.062,z+h*a,w+.34,.126,.19)
    if door:
        for sign in (-1,1):
            oval('aa864d',x+sign*.103,y+.14,z+h*.43,.032,.042,.034)
            for height in [.17,.83]:
                band('342a24',x+sign*w*.42,y+.126,z+h*height,w*.155,.068,.038)
        for i in [-1,1]:
            for j in [0,1,2]:
                band('39281e',x+i*w*.242,y+.057,z+h*(j+.5)/3,w*.371,h*.263,.04)
                band('684530',x+i*w*.242,y+.079,z+h*(j+.5)/3,w*.297,h*.208,.04)
    else:
        for i in range(1,5):band('ab9874',x,y+.047,z+h*i/5,w,.042,.05)
        band('b9a383',x,y+.049,z+h/2,.053,h,.06)
def rail(x,y,z,w):
    for i in [0,.24,.91]:band(iron,x,y,z+i,w,.046,.05)
    n=int(w/.185)
    for i in range(n+1):pole(iron,(x-w/2+w*i/n,y,z),(x-w/2+w*i/n,y,z+.91),.014,n=4)
def cap(x,y,z,w):
    for k,d,c in [(0,.1,limestone),(.17,.32,cream),(.41,.14,limestone),(.57,.42,ivory)]:
        band(c,x,y,z+k,w+d*2,.19,d+.19)
def column(x,y,z,h,w):
    for dz,d in [(0,.18),(.23,.09),(h-.18,.1),(h,.19)]:plank(ivory,x,y,z+dz,w+d,w+d,.196)
    pole(limestone,(x,y,z),(x,y,z+h),w*.51,w*.397,12)
def pediment(x,y,z,w,h):
    patch(ivory,(x-w,y,z),(x+w,y,z),(x,y,z+h))
    for s in [-1,1]:
        pole(cream,(x+s*w,y+.046,z),(x,y+.046,z+h),.16,n=4)
    band(cream,x,y,z,2*w,.25)
# The 1794 church preceded the taller nineteenth-century centre spire.
plank('caba96',0,-11.5,6.18,21,23,12.36)
for i in range(4):band(cream,0,.04,i*3.51+.37,21.17,.155)
for x in [-5.1,0,5.1]:
    opening(x,.155,.11,2.74,4.44,True)
    for k in range(22):
        def arc(j):return(x+1.38*cos(pi*j/22),.277,4.63+1.38*sin(pi*j/22))
        patch('33271d',(x,.277,4.6),arc(k),arc(k+1))
    arch(ivory,x,.37,4.62,1.41,.31)
    opening(x,.17,7.39,1.78,2.53)
    pediment(x,.31,10.19,1.36,.72)
for x in [-7.21,-2.47,2.47,7.21]:
    column(x,.34,.21,6.01,.68);column(x,.29,6.85,4.98,.57)
for z in [6.13,11.76]:cap(0,.41,z,21.23)
pediment(0,.52,12.36,6.84,2.74)
pole('876e4e',(0,.62,13.33),(0,.79,13.33),.587,n=32)
plank(iron,0,.42,15.65,.11,.11,1.58);plank(iron,0,.42,15.95,.96,.11,.12)
for i in range(40):band(ivory,-10+.51*i,.05,12.73,.17,.81)
band(cream,0,.02,13.17,21,.158)
for s in [-1,1]:
    x=9.33*s
    plank('d0bb94',x,-1.53,6.6,4.48,5,13.2)
    opening(x,1.01,.32,1.73,3.2,True);opening(x,1.01,6.93,1.5,3.09)
    for h in [5.77,12.33]:cap(x,1.1,h,4.58)
    for z,d,w,c in [(12.94,.4,2.53,ivory),(13.34,4.19,2.21,'ceb991'),(17.45,.43,2.48,cream)]:
        pole(c,(x,-1.47,z),(x,-1.47,z+d),w,n=6)
    for i in range(6):
        a=i*pi/3
        xx=x+1.961*sin(a);yy=-1.47+1.961*cos(a)
        def side(u,v):return(xx+u*cos(a),yy-u*sin(a),v)
        patch('34312a',side(-.56,13.69),side(.56,13.69),side(.56,16.35),side(-.56,16.35))
        for k in range(10):
            patch(iron,side(0,16.33),side(.56*cos(k*pi/10),16.33+.56*sin(k*pi/10)),side(.56*cos((k+1)*pi/10),16.33+.56*sin((k+1)*pi/10)))
        for k in [-.81,.81]:pole(cream,side(k,13.45),side(k,17.34),.109,n=6)
    lathe(slate,[(x,-1.47,z,w,w) for z,w in [(17.82,2.67),(18.15,2.17),(18.6,1.85),(19.27,1.72),(19.95,1.38),(20.44,.72),(20.69,.43),(21.5,.11)]],12)
    pole(iron,(x,-1.47,21.29),(x,-1.47,22.51),.062)
    pole(iron,(x-.38,-1.47,22.08),(x+.38,-1.47,22.08),.052)
    for k in range(6):
        plank(limestone,10.55*s,-5-k*3.15,5.3,.41,.78,10.6)
# Fluted fanlights, corbel shadows, entrance steps and louvered tower openings.
for cx in [-5.1,0,5.1]:
    for k in range(9):
        a=k*pi/8
        pole('b4976d',(cx,.322,4.63),(cx+cos(a)*1.34,.322,4.63+1.34*sin(a)),.025,n=6)
    for j in range(3):plank('a39379',cx,.53+j*.25,.055-j*.022,3.65,.31,.16-j*.03)
    for h in [7.51,9.78]:
        for k in [-1,1]:band('5e5140',cx+k*.77,.319,h,.08,.18,.068)
for x in [-9.33,9.33]:
    for j in range(12):
        plank('6a5844',x,.536,13.78+j*.202,1.03,.15,.087,-.41)
    for j in range(6):
        a=j*tau/6
        line('655f56',[(x+cos(a)*w,-1.47+sin(a)*w,z) for w,z in [(2.7,17.84),(2.2,18.18),(1.88,18.63),(1.75,19.29),(1.41,19.97),(.74,20.48),(.46,20.71)]],.034)
    for z in [1.8,3.63,8.14,10.4]:
        for sign in [-1,1]:band('b19d7b',x+sign*1.99,1.01,z,.44,.374,.11)
for j in range(52):band('c4af8c',-10.2+j*.4,.383,11.72,.172,.28,.34)
mesh('Cathedral')
plank('ba9a6e',0,-6.73,4.36,27.6,12,8.72)
for i in range(9):
    x=(i-4)*3.04
    for z in [0,4.47]:
        opening(x,-.64,z+.11,1.69,2.72,True)
        band('423629',x,.024,z+1.63,2.53,3.25,.06)
        arch(cream,x,.29,z+2.38,1.22,.26)
        if z:rail(x,.36,z+.17,2.85)
for i in range(10):
    x=(i-4.5)*3.04
    for z in [0,4.47]:column(x,.26,z+.11,3.75,.591)
for z in [3.98,8.23]:cap(0,.34,z,27.8)
pediment(0,.48,8.88,4.64,2.2)
oval('997341',0,.61,9.61,.67,.22,.52)
for j in range(9):
    x=-12.25+j*3.06
    for k in range(4):
        z=.214+k*.13
        band('ae9774',x,.37,z,2.95,.124,.31)
for j in range(70):band('a48d70',-13.49+j*.391,.202,8.09,.174,.24,.296)
mesh('CivicHall')
for k,(wall,shutter,roof) in enumerate([('bb8458','3e4938','695041'),('c2b29b','38484a','774937'),('aa6853','533a27','49403a'),('d1ad71','3a5139','8d5940')]):
    h=7.23 if k!=2 else 3.84
    plank(wall,0,-4.5,h*.5,10.8,9,h)
    for s in [-1,1]:
        for j in range(16):
            f=(j+.5)/16
            plank(roof,0,-4.5+s*5.23*f,h+2.32-2.32*f,11.34,.384,.104,-s*.419)
        patch(wall,(s*5.4,-9,h),(s*5.4,0,h),(s*5.4,-4.5,h+2.31))
    for x in [-3.56,0,3.56]:
        for j in range(1 if k==2 else 2):
            z=.31+3.42*j
            opening(x,.032,z,1.44,2.61,x==0)
            for s in [-1,1]:
                band(shutter,x+s*1.16,.065,z+1.31,.704,2.64,.141)
                for t in range(12):band(shutter,x+s*1.16,.153,z+.14+t*.209,.612,.114,.067)
    for x in [-5.21,-1.78,1.78,5.21]:
        pole('61482c',(x,1.48,0),(x,1.48,3.45),.111,n=8)
    plank('4a3828',0,.83,3.41,11.23,1.81,.15)
    if k!=2:rail(0,1.69,3.51,10.88)
    for z in [.13,h-.16]:band(limestone,0,.09,z,10.89,.194)
    plank('824c38',3.17,-5.27,h+1.64,.79,.91,3.1)
    plank('a46e50',3.17,-5.27,h+3.21,.91,1.01,.27)
    # End grain on projecting joists and curved braces below the gallery.
    for j in range(16):
        x=-5.26+j*.694
        plank('57402e',x,1.07,3.252,.116,1.66,.179)
    for x in [-5.21,-1.78,1.78,5.21]:
        for sign in [-1,1]:
            if abs(x+sign*.62)<5.4:
                pole('785234',(x,1.48,2.52),(x+sign*.62,1.48,3.34),.061,n=5)
        for z in [.222,3.13]:plank('422c20',x,1.48,z,.31,.31,.176)
    for i in range(3):band(limestone,0,.41+i*.19,.148-i*.053,1.87,.196-i*.04,.4)
    mesh('Shop'+str(k))
# Covered market, open barrels, cargo stacks, wooden pier and small beached boats.
for x in [-1.89,1.89]:
    for y in [-1,1]:pole(timber(),(x,y,0),(x,y,2.55),.068,n=7)
    pole(timber(),(x,-1,2.55),(x,1,2.55),.064)
for i in range(14):
    for s in [-1,1]:
        x=-2.11+i*.301
        c='ae6643' if i%3==0 else 'cfb88e'
        plank(c,x,.617*s,2.71,.305,1.36,.042,-s*.36)
        plank(c,x,1.23*s,2.36,.305,.05,.243)
plank('634431',0,.38,.44,3.62,.87,.88)
for i in range(5):
    x=-1.43+i*.717
    plank(timber(),x,.38,.92,.63,.798,.14)
    for j in range(20):
        oval(['b17d2d','9a522b','7c8031','9a6227','884927'][i],x+r(-.24,.24),.38+r(-.32,.32),r(1.,1.14),.073,.079,.078,6)
for i in range(5):
    x=-1.43+i*.717
    for y in [-.025,.782]:
        for z in [.946,1.029]:plank('84502f',x,y,z,.648,.027,.066)
        for u in [-.272,.272]:pole(iron,(x+u,y-.026,1.015),(x+u,y+.026,1.015),.008,n=5)
for side in [-1,1]:
    for j in range(8):
        x=side*(1.1+j*.092)
        pole('a7895a',(x,.89,2.56),(x,.89,2.11+.046*sin(j)),.008)
        for k in range(4):
            oval('a38445',x+.018*cos(k*3),.894,2.13+.046*sin(j)+k*.046,.033,.037,.05,6)
mesh('Market')
for i in range(4):
    x=i%2*.81;y=i//2*.83
    lathe(timber(),[(x,y,z,t,t) for z,t in [(0,.31),(.2,.354),(.49,.379),(.85,.344),(.98,.301)]],16)
    for z,t in [(.105,.349),(.34,.381),(.68,.378),(.881,.353)]:
        pole('413a32',(x,y,z),(x,y,z+.052),t,n=16,cap=False)
    for j in range(16):
        a=tau*j/16
        line('473522',[(x+t*cos(a),y+t*sin(a),z) for z,t in [(0,.31),(.49,.381),(.98,.302)]],.005,4)
plank('895a3b',.41,.37,1.276,.854,.705,.608)
for y in [.013,.734]:
    for z in [1.06,1.49]:plank('a67b52',.41,y,z,.887,.046,.088)
    pole('b48959',(.04,y,1.051),(.778,y,1.51),.057,n=4)
mesh('Cargo')
for i in range(82):
    y=-5.61+i*.201
    plank(timber(),0,y,-max(0,min(.41,(y+5.6)*.055)),2.71,.199,.117)
    if i%9==0:
        for s in [-1,1]:
            pole('503a29',(1.23*s,y,-4),(1.23*s,y,.25),.121,n=9)
            for j in range(3):pole('a48a5c',(1.23*s,y,.065+j*.045),(1.23*s,y,.102+j*.045),.134,n=9)
for j in range(82):
    y=-5.61+j*.201
    h=.056-max(0,min(.41,(y+5.6)*.055))
    for x in [-1.076,1.076]:pole('3d3228',(x,y,h),(x,y,h+.008),.015,n=6)
for side in [-1,1]:
    for j in range(8):
        y=-5.61+j*1.809
        pole('67422b',(side*1.22,y,-1.23),(side*1.22,y+1.81,-.45),.08,n=6)
mesh('Wharf')
# Reuse the guide's licensed head topology with locally sculpted proportions.
with bpy.data.libraries.load(str(assets/'Etienne.blend')) as (lib,data):data.objects=['Head']
source_head=data.objects[0];bpy.context.collection.objects.link(source_head)
hm=source_head.data
assert len(hm.vertices)==7585
headverts=[tuple(v.co) for v in hm.vertices[:5451]]
headcol=[tuple(a.color[:3]) for a in hm.color_attributes.active_color.data[:5451]]
headpolys=[tuple(p.vertices) for p in hm.polygons if max(p.vertices)<len(headverts)]
bpy.data.objects.remove(source_head,do_unlink=True)
for k in range(4):
    coat=['514733','854b31','314549','75503f'][k];skin=['965b3b','bd805b','79482d','ad7652'][k]
    if k%2:
        lathe(coat,[(0,0,.043,.31,.36),(0,0,.22,.32,.354),(0,0,.78,.196,.219),(0,0,1.05,.144,.159)],18,.063)
    else:
        for s in [-1,1]:
            pole('846d51',(0,.098*s,.87),(.021,.107*s,.39),.1,.064)
            pole('413322',(.021,.107*s,.45),(0,.114*s,.05),.075,.05)
            oval(iron,.049,.114*s,.059,.13,.071,.057)
    lathe(coat,[(0,0,z,d,w) for z,d,w in [(.8,.137,.194),(1.018,.115,.157),(1.29,.149,.202),(1.36,.116,.192),(1.433,.081,.081)]],14,.027)
    lathe('8a3322',[(0,0,.948,.143,.197),(0,0,1.025,.137,.184)])
    # Jaw, neck, swept hair, bonnet or felt brim and tied scarf.
    pole(skin,(0,0,1.392),(.019,0,1.527),.072,.063,13)
    offset=len(vs)
    for i,((a,b,h),col) in enumerate(zip(headverts,headcol)):
        z=1.426+h*.973
        if h>.196:z=1.616+(h-.196)*.55
        vs.append((b+.017,-a*[1.09,.943,.965,1.02][k],z))
        if i<4259:
            if k%2 and .048<h<.112 and b>.06 and col[0]<.23:col=rgb(skin,.85)
            col=tuple(v*[.72,1.02,.43,.86][k] for v in col)
        cs.append(col)
    fs.extend(tuple(offset+i for i in face) for face in headpolys)
    oval('39281f',-.038,0,1.578,.081,.083,.099,16)
    if k%2:
        oval('42312b',-.108,0,1.531,.062,.083,.053,12)
        for j in range(14):
            a=tau*j/14
            line('ad865c',[(.114*cos(a),.147*sin(a),1.083),(.166*cos(a),.198*sin(a),.787),(.288*cos(a),.352*sin(a),.19)],.003)
        for j in range(16):
            a=(j-8)*.102
            def apron(t,z,d):return (cos(t)*d+.025,sin(t)*d*1.17,z+.009*cos(15*t))
            for z,d,zz,e in [(1.01,.145,.73,.202),(.73,.202,.376,.282),(.376,.282,.23,.312)]:
                patch('c7bda3',apron(a,z,d),apron(a+.102,z,d),apron(a+.102,zz,e),apron(a,zz,e))
    else:
        for j in range(7):oval('b69a61',.154,0,1.066+.047*j,.012,.009,.011,6)
        line('413426',[(.116,-.114,1.371),(.168,.04,1.187),(.093,.151,1.012),(.026,.194,.93)],.023)
        plank('68442e',.01,.214,.89,.197,.082,.194)
    lathe(cream if k%2 else '743f31',[(.019,0,1.384,.111,.134),(.017,0,1.428,.096,.109),(.017,0,1.459,.088,.097)],24,.018)
    for s in [-1,1]:
        elbow=(.071,.242*s,1.091);hand=(.242,.114*s,1.04+.04*s+.078*(k==1))
        pole(coat,(0,s*.172,1.339),elbow,.086,.065)
        oval(coat,0,s*.171,1.337,.081,.079,.076)
        oval(cream,*elbow,.066,.065,.059)
        pole(cream,elbow,hand,.065,.043)
        oval(skin,*hand,.053,.038,.038)
        for d in range(4):
            a=V(hand)+V((.024,(d-1.5)*.016,.016))
            pole(skin,a,a+V((.052,-.008*s,-.038)),.011,.008,n=6)
    felt='b49058' if k%2 else '473828'
    lathe(felt,[(0,0,1.638,.24,.229),(0,0,1.655,.238,.223),(0,0,1.671,.113,.102),(0,0,1.763,.095,.094)],18,.015)
    lathe('603724',[(0,0,1.67,.119,.105),(0,0,1.7,.114,.103)],26)
    if k%2:
        for s in [-1,1]:
            line('b7a179',[(0,s*.115,1.644),(.037,s*.098,1.538),(.09,0,1.45),(.149,s*.03,1.331)],.008)
    mesh('Resident'+str(k))
bpy.context.preferences.filepaths.save_version=0
show_asset('Cathedral')
bpy.ops.wm.save_as_mainfile(filepath=str(folder.parent/'Ports.blend'))
