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
    plank(timber(),0,(j-5)*.164,.008,7.4-1.96*(abs(j-5)/5)**2,.161,.055)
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
# Close the stern and hide flat floor edges at the stem.
for j in range(11):
    a=j/11;b=(j+1)/11
    patch(timber(),frame(1,a,-1),frame(1,a,1),frame(1,b,1),frame(1,b,-1))
mesh('Launch')
pole('94653c',(0,-.674,0),(0,1.88,0),.029,.042)
pole('523824',(0,-.13,0),(0,.13,0),.048)
for a,b,w,v in [(1.75,1.98,.032,.107),(1.98,2.63,.107,.116),(2.63,2.68,.116,.076)]:
    for side in [-1,1]:
        patch('b48652',(-w,a,.013*side),(w,a,.013*side),(v,b,.013*side),(-v,b,.013*side))
for y in [-.355,-.567]:
    oval('ad7450',-.012,y,.016,.048,.046,.034,8)
    for j in range(4):
        t=y+.019*(j-1.5)
        line('ba8057',[(-.012,t,.041),(.026,t,.027),(.032,t,-.009),(.013,t,-.026)],.011,5)
    pole('aa704b',(-.044,y,-.004),(.003,y+.033,-.026),.015,.011,6)
mesh('Sweep')
# Cut the fabric to the angle of the existing stern staff.
source=Path(__file__).with_name('chalmette.py').read_text()
ivory='e9dcc1'
def cloth(u,v,d=0):
    return (-2.32*u+.175*v,.46*u+.15*sin(10*u-1.4*v)*u+.065*sin(22*u+2*v)*u+d,
            -1.23*v+.1*sin(10*u+v)*u-.18*u)
exec(source[source.index('for j in range(15):',source.index('def cloth')):source.index("mesh('Colors')")])
mesh('Ensign')
exec(Path(__file__).with_name('crew.py').read_text())
# Low marsh silhouettes beyond the navigable water, with separate reed clumps.
for i in range(45):
    x=r(-41,41);y=r(-9,9)
    oval('5e5a2d',x,y,-.86,r(5,14),r(3,7),r(1,2.4))
    for j in range(27):
        a=x+r(-6,6);b=y+r(-3,3)
        patch(random.choice(['807137','62592c','776737']),(a-.31,b,0),(a+.27,b,0),(a+.53,b+.09,r(1,2.61)))
mesh('Shoal')
exec(Path(__file__).with_name('fittings.py').read_text())
bpy.context.preferences.filepaths.save_version=0
show_asset('Launch')
bpy.ops.wm.save_as_mainfile(filepath=str(folder.parent/'LakeBorgne.blend'))
