"""Detailed gunboat fittings in the lake's +X convention. Called by lake.py."""
def breadth(x):
    return 2.18*sqrt(max(.002,1-(x/8.5)**2))*(1-.09*x/8.5)
# A continuous stem at each end closes the cutwater between the hull halves.
for end in [-1,1]:
    x=8.49*end
    plank('493427',x,0,.76,.21,.268,2.15)
    plank('83593d',x,0,1.82,.237,.305,.072)
    for h in [.38,.85,1.33,1.67]:plank('342e28',x,0,h,.232,.286,.066)
for sign in [-1,1]:
    # Rubbing strips, caulking, carved rail and iron fastening heads.
    for z,f,d,c in [(.247,.963,.013,'241f1b'),(.51,.997,.019,'231d18'),(.72,1,.015,'211b17'),(.94,1.01,.022,'32221a'),(1.12,1.018,.036,'3e2e1f'),(1.32,1.015,.016,'28201b'),(1.555,1.009,.044,'795232')]:
        pts=[]
        for i in range(35):
            x=i*.5-8.5
            y=sign*breadth(x)*f
            h=z+.25*(x/8.5)**4
            pts.append((x,y,h))
            if i%2==1 and 1<z<1.5:
                pole('201d1a',(x,y,h-.085),(x,y+sign*.022,h-.085),.021,n=7)
        line(c,pts,d,7)
    for x in [-7,-5,-3,-1,1,3,5,7]:
        y=sign*(breadth(x)-.209)
        plank('483423',x,y,1.35,.147,.114,.422)
        for z in [1.242,1.451]:
            pole('33291f',(x,y,z),(x,y-.084*sign,z),.017)
    # Coiled hemp, shot racks and gun tackles.
    for j in range(290):
        a=j*.226;b=a+.226
        def coil(t):
            radius=.046+t*.004
            return (1.52+cos(t)*radius,sign*1.63+sin(t)*radius,1.151+.002*cos(t*7))
        pole('9e8054',coil(a),coil(b),.015,n=5,cap=False)
    plank('513724',2.51,1.63*sign,1.19,1.08,.205,.122)
    for j in range(6):
        oval('29292a',2.061+j*.173,1.63*sign,1.29,.082,.082,.081,12)
    for x in [3.73,4.53]:
        line('957448',[(x,.63*sign,1.13),(x+.082,1.06*sign,1.159),(x+.043,1.36*sign,1.243),(x,sign*(breadth(x)-.12),1.43)],.023,9)
    for j in range(6):
        z=1.15+j*.036
        pole('93734b',(-.75,0,z),(-.75,0,z+.031),.217,.22,24)
# Staggered long timber boards fitted between bulwarks. Raised nail plugs.
for j in range(-11,12):
    y=j*.17
    left=-8.36;right=8.36
    while breadth(left)<abs(y)+.205:left+=.044
    while breadth(right)<abs(y)+.205:right-=.044
    x=left
    while x<right-.03:
        q=min(right,x+(2.12+1.3*((j+12)%3) if x==left else r(4.5,6.6)))
        plank(random.choice(['8c6949','92704e','977454','a17c55','987752']),.5*(x+q),y,1.131,q-x-.006,.165,.014)
        for end in [x+.047,q-.047]:
            for side in [-1,1]:pole('463728',(end,y+.048*side,1.137),(end,y+.048*side,1.14),.008,n=6)
        x=q
mesh('DeckTrim')
# These parts travel with the carriage. The origin is the gun's training pivot.
pole('343332',(-1.19,0,.661),(-.97,0,.661),.071,.168,18)
oval('252422',-1.199,0,.661,.092,.099,.099,16)
for i in range(6):
    x=-1.15+i*.039
    pole('8b6c47',(x,0,.661),(x+.037,0,.661),.116+.033*i,n=24)
for side in [-1,1]:
    for x in [-1.12,-.61,.16,.96]:
        plank('302b27',x,side*.421,.274,.062,.021,.518)
        for h in [.081,.423]:
            pole('574c39',(x,.43*side,h),(x,.452*side,h),.026,n=7)
    plank('795338',-.859,side*.299,.55,.61,.207,.036)
    pole('3b3530',(-.082,0,.686),(-.082,.484*side,.686),.105,n=20)
    line('977449',[(-1.17,0,.665),(-1.36,.462*side,.48),(-1.244,.606*side,.237),(-.546,.656*side,.091),(.15,.631*side,.039),(.57,.666*side,.031)],.032,10)
for x in [-.84,-.787,-.47,-.095,.21,1.41,2.48]:
    radius=.303-(x+1)*.029
    pole('2d2b27',(x,0,.66+.037*(x+1)),(x+.028,0,.661+.037*(x+1)),radius,n=32)
mesh('CarriageTrim')
