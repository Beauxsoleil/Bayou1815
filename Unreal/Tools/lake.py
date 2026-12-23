"""Lake Borgne. Build the British launches around metre-scale rowlock pivots."""
from pathlib import Path
exec(Path(__file__).with_name('export.py').read_text().split("s=scene('Bayou1815')")[0])
s=scene('Gunboat')
model('USDeck',[o for o in s.objects if o.name!='PivotGun'])
model('Swivel',[s.objects['PivotGun']],{'PivotGun':M.Identity(4)})
exec(Path(__file__).with_name('chalmette.py').read_text().split('# Scale the canal')[0])
iron='292825'
linen='d7c7a5'
tar='322a23'
oak='997044'
navy='2d3947'
# Bow is -X. Sweep the strakes along curved frames. Thicker gunwales and heel.
def frame(u,h,side,offset=0):
    return (u*(4.18+.35*h),side*((1.19-.54*(1-h)**2)*max(.02,1-abs(u)**3.1)**(.85 if u<0 else .41)+offset),
            -.44+1.13*h+.245*u**4)
for side in [-1,1]:
    for j,c in enumerate([tar,tar,'53351e','573824','814c34','885435','975c38','a37047',navy,'be974c','39322b']):
        a=j/11;b=a+.092
        for i in range(32):
            x=i/16-1;y=x+.0625
            patch(c,frame(x,a,side),frame(y,a,side),frame(y,b,side,.013),frame(x,b,side,.013))
            if j==10:
                pole(oak,frame(x,1,side),frame(y,1,side),.049,n=7)
            if i%2==0 and j>5:
                p=V(frame(x,b-.036,side,.015))
                pole(iron,p,p+V((0,side*.01,0)),.014,n=5)
    for i in range(-9,10):
        line('60432c',[frame(i/10,j/5,side,-.04) for j in range(6)],.043)
    for j in range(5):
        x=j*.99-1.66
        for d in [-1,1]:
            pole('b78f55',(x+d*.06,side*1.15,.64),(x+d*.06,side*1.15,.86),.023)
    for end in [-1,1]:
        line(oak,[frame(end,j/5,side) for j in range(6)],.073)
for j in range(11):
    plank(timber(),0,(j-5)*.164,.008,7.45-.06*j,.161,.055)
for j in range(5):
    plank('967048',j*.99-2,.0,.409,.29,2.19,.068)
for x in [-3.14,3.21]:
    plank('825230',x,0,.435,1.07,1.79,.148)
    for y in [-.4,.4]:plank(tar,x,y,.583,.77,.093,.146)
# Small bow gun, iron bands and muzzle.
pole(iron,(-2.71,0,.887),(-4.72,0,1.035),.18,.098,n=20)
for d in [0,.14,.57,1.87,1.99]:
    pole('43413b',(-2.71-d,0,.887+d*.074),(-2.77-d,0,.891+d*.074),.197-.037*d,n=18)
pole('161310',(-4.76,0,1.036),(-4.79,0,1.037),.071)
for y in [-.217,.217]:plank('813e2b',-3.23,y,.686,1.227,.122,.33)
for i in range(5):
    line('b69961',[(3.12+.32*cos(k*tau/18),.1+.27*sin(k*tau/18),.529+i*.032) for k in range(19)],.018)
mesh('Launch')
pole('94653c',(0,-.674,0),(0,1.88,0),.029,.042)
pole('523824',(0,-.13,0),(0,.13,0),.048)
for a,b,w,v in [(1.75,1.98,.032,.107),(1.98,2.63,.107,.116),(2.63,2.68,.116,.076)]:
    for side in [-1,1]:
        patch('b48652',(-w,a,.013*side),(w,a,.013*side),(v,b,.013*side),(-v,b,.013*side))
mesh('Sweep')
# Cut the fabric to the angle of the existing stern staff.
source=Path(__file__).with_name('chalmette.py').read_text()
ivory='e9dcc1'
def cloth(u,v,d=0):
    return (-2.32*u+.175*v,.46*u+.15*sin(10*u-1.4*v)*u+.065*sin(22*u+2*v)*u+d,
            -1.23*v+.1*sin(10*u+v)*u-.18*u)
exec(source[source.index('for j in range(15):',source.index('def cloth')):source.index("mesh('Colors')")])
mesh('Ensign')
exec(source[source.index('with bpy.data.libraries.load'):source.index('for name,coat,skin,tone')])
# Seated and standing sailors. The seated upper body rotates about the hips.
for k in range(4):
    coat=[linen,navy,'9f4830',navy][k]
    skin=['ae7652','ad704e','bc825c','965638'][k]
    legs='cab996' if k else '615442'
    for side in [-1,1]:
        y=side*.109
        if k<2:
            pole(legs,(-.048,y,.502),(.39,y,.46),.109,.092)
            pole(legs,(.39,y,.46),(.432,y,.09),.093,.059)
            oval(tar,.49,y,.081,.132,.073,.054)
        else:
            pole(legs,(0,y,0),(.096,y,-.44),.108,.087)
            pole(legs,(.096,y,-.44),(-.03,y,-.84),.086,.059)
            oval(tar,.02,y,-.847,.141,.072,.066)
    if k<2:mesh('Thwarts'+str(k))
    lathe(coat,[(0,0,-.066,.137,.169),(0,0,.102,.144,.183),(.018,0,.34,.133,.202),(.032,0,.491,.109,.211),(.025,0,.55,.081,.085)],12,.019)
    lathe(tar,[(0,0,.005,.152,.185),(0,0,.066,.153,.189)])
    pole(skin,(.038,0,.509),(.061,0,.641),.071)
    first=len(vs)
    for i,(x,y,z) in enumerate(facepts):
        vs.append((x+.051,y,z-.894))
        cs.append(tuple(c*[.84,.61,1.,.74][k] for c in facecol[i]))
    fs.extend(tuple(first+i for i in f) for f in facepolys)
    oval('423122',.01,0,.717,.081,.091,.109,12)
    oval(skin,.08,0,.694,.066,.074,.105,12)
    oval(skin,.149,0,.702,.019,.015,.023,7)
    for i in range(6):
        oval('bf9551',.16,0,.122+.061*i,.008,.01,.01,6)
    for side in [-1,1]:
        oval('362616',.146,side*.031,.729,.004,.009,.004,6)
        oval(skin,.043,side*.087,.692,.019,.014,.027,6)
        line('4b3221',[(.15,side*.015,.742),(.149,side*.034,.748),(.141,side*.053,.741)],.004,4)
        elbow=(.125,.221*side,.243)
        hand=(.343,side*.111,.312 if k<2 else .39+.138*side)
        pole(coat,(.024,.157*side,.45),elbow,.093,.064)
        pole(linen,elbow,hand,.067,.043)
        oval(skin,*hand,.059,.042,.04,6)
    lathe('8c3123' if not k else '303441',[(.029,0,.503,.107,.133),(.037,0,.562,.094,.111)])
    lathe('b29460' if k==0 else '272723',[(.062,0,.756,.176,.162),(.062,0,.771,.179,.164),(.062,0,.781,.106,.102),(.062,0,.868,.106,.096)],16)
    if k>=2:
        # Stock, iron barrel, leather sling and stock bands.
        def along(t):return (.35,-.49+.89*t,-.24+1.26*t)
        pole('654329',along(0),along(.76),.042,.024)
        pole('51331d',along(.01),along(.23),.064,.036)
        pole('272629',(.376,-.19,.184),(.376,.4,1.02),.019,.014)
        for t in [.36,.52,.72]:pole('af915e',along(t),along(t+.02),.037)
        line('79472a',[along(.13),(.34,-.43,.21),along(.66)],.013)
        for side in [-1,1]:
            line('bea881',[(.156,-side*.126,.074),(.168,.04*side,.307),(.12,.15*side,.48),(0,.15*side,.515),(-.123,.14*side,.41),(-.16,-.117*side,.075)],.019)
        plank('4f3826',-.153,-.068,.139,.088,.17,.164)
        plank('bb974c',.156,0,.036,.015,.076,.049)

    lathe('79512b',[(.062,0,.79,.108,.105),(.062,0,.812,.108,.105)],16)
    mesh(['Oarsman0','Oarsman1','Boarder','Deckhand'][k])
# Low marsh silhouettes beyond the navigable water, with separate reed clumps.
for i in range(45):
    x=r(-41,41);y=r(-9,9)
    oval('5e5a2d',x,y,-.86,r(5,14),r(3,7),r(1,2.4))
    for j in range(27):
        a=x+r(-6,6);b=y+r(-3,3)
        patch(random.choice(['807137','62592c','776737']),(a-.31,b,0),(a+.27,b,0),(a+.53,b+.09,r(1,2.61)))
mesh('Shoal')
bpy.context.preferences.filepaths.save_version=0
show_asset('Launch')
bpy.ops.wm.save_as_mainfile(filepath=str(folder.parent/'LakeBorgne.blend'))
