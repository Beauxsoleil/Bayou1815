"""Build New Orleans and Grande Terre, independent of the January battle clock."""
from pathlib import Path
import unreal as u
from math import sin,cos
import random
random.seed(1815)
r=random.uniform
E=u.EditorAssetLibrary
root='/Game/Bayou/'
wood=E.load_asset(root+'M_Bayou')
water=E.load_asset(root+'M_Ripples')
def setprop(obj,**values):
    for k,v in values.items():obj.set_editor_property(k,v)
src=Path(__file__).with_name('create_battle.py').read_text()
land=Path(__file__).with_name('ports.py').read_text()
exec(land[land.index('def coast'):land.index('for island in')])
ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
for island in [False,True]:
    name='GrandeTerre' if island else 'NewOrleans'
    path=root+name
    if E.does_asset_exist(path):
        assert ed.load_level(path)
        for obj in actors.get_all_level_actors():
            if obj.get_actor_label().startswith('B1815_'):actors.destroy_actor(obj)
    else:assert ed.new_level(path)
    exec(src[src.index('def spawn('):src.index('for n in [')].replace("'January/'","'Harbor/'"))
    geo('Dunes' if island else 'Crescent')
    exec(src[src.index('w=spawn('):src.index('# Mirror the terrain')])
    geo('Wharf',0,0,1.69 if island else 1.49)
    def resident(k,x,y,angle):
        geo('Resident'+str(k%4),x,y,coast(x,y,island),angle,r(.938,1.055))
    if not island:
        geo('Cathedral',0,-77,1.46)
        for x in [-30.5,30.5]:
            geo('CivicHall',x,-77,1.46)
        for side in [-1,1]:
            for j in range(5):
                geo('Shop'+str((j+side)%4),side*36,-18-11.4*j,1.46,90*side)
            for i in range(6):
                for j in range(8):
                    if j%4==3:continue
                    x=side*(54+11.27*i);y=-18-18*j
                    geo('Shop'+str(random.randrange(4)),x,y,1.46)
            for j in range(3):
                for i in range(4):
                    geo('Shop'+str(random.randrange(4)),side*(8+11.17*i),-114-j*19,1.46)
            for j in range(5):
                x=(7.6+j*5.9)*side
                geo('Market',x,-12.2,1.46)
                resident(j,x,-10.18,-90)
                if j%2==0:geo('Cargo',x-1,-7,1.46,r(0,90))
            for j in range(4):
                x=side*28;y=-25-j*12
                geo('LiveOak',x,y,1.37,r(0,360),r(.54,.77))
            for j in range(19):
                resident(j,r(5,29)*side,r(-71,-17),r(-148,178))
            for j in range(7):
                resident(j,side*r(8,48),-6.92,r(0,360))
            for x in [24,48,78,112]:
                geo('Wharf',x*side,0,1.41)
                geo('Cargo',x*side+.42,3.5,1.02,90)
        for j in range(115):
            x=r(-190,190);y=r(136,187) if j<67 else -181
            geo('LiveOak',x,y,1.42,r(0,360),r(.61,1.49))
        for i in range(164):
            x=r(-135,135);y=r(-213,-171)
            geo('Cypress',x,y,1.21,r(0,360),r(.6,1.45))
        for i in range(86):
            x=r(12,31)*random.choice([-1,1]);y=r(-66,-19)
            if abs(y+43)>3:geo('Sedges',x,y,1.435,r(0,360),r(.09,.24),7900)
        for i in range(6):geo('Gunboat',-81+i*32,18+(i%3)*9,0,r(-8,7),r(.78,1.12))
        for x in [-7,7]:
            for j in range(6):geo('Regular',x+j*.974*(1 if x>0 else -1),-72,1.46,90)
            for j in range(6):
                for k in [-1,1]:geo('AmericanLeg',x+j*.974*(1 if x>0 else -1)+k*.095,-72,2.35,90)
        geo('Colors',-16,-69,1.46,-146)
    else:
        for x,y in [(-19,-33),(17,-38),(-42,-40),(41,-38),(12,-61)]:
            geo('FishingCamp',x,y,.44,(-13 if x<0 else 9))
            geo('Tackle',x,y,.44,(-13 if x<0 else 9))
        for side in [-1,1]:
            for i in range(5):
                x=side*(12+i*4.6)
                geo('CanvasTent',x,-49,1.202,90)
                geo('Cargo',x,-18 if i<2 else -27,1.23,r(-41,41))
                resident(i,x,-24,r(0,355))
        for i in range(528):
            x=r(-67,67);y=r(-58,-3)
            if abs(x)<3.8 or any(abs(x-a)<5 and abs(y-b)<4 for a,b in [(-19,-33),(17,-38),(-42,-40),(41,-38),(12,-61)]):continue
            if -15<y<-8 and -13<x<2:continue
            geo('Sedges' if i%5 else 'Palmetto',x,y,coast(x,y,True)-.06,r(0,360),r(.27,.89),10800)
        for i in range(9):
            geo('Cargo',-6-i%3*1.85,-10-(i//3)*2,1.27,r(-8,8))
        for x,y,a in [(-2.3,-10,-6),(1.62,-11,155),(2.29,-9,-141)]:
            resident(0 if x<0 else 2,x,y,a)
        for x in [-11,21]:geo('Gunboat',x,17,0,8 if x<0 else -15,.82)
        for i in range(5):geo('Pirogue',-4.7-i*1.56,4.15,r(-.09,-.07),r(77,94))
        for i in range(745):
            x=r(-119,119);y=r(-80,6);z=coast(x,y,True)
            if z<-.25 or (abs(x)<47 and -60<y<-7) or abs(x)<3:continue
            geo('Palmetto' if i%9==0 else 'Sedges',x,y,z-.055,r(-180,180),r(.4,1.39),13900)
    for i in range(150):
        x=r(-104,104);y=r(-2.26,.74);z=coast(x,y,island)
        if abs(x)>3 and z>-.31:geo('Sedges',x,y,z-.07,r(0,360),r(.45,1.09),9800)
    lights=src[src.index('sun=spawn('):src.index('spawn(u.PlayerStart')]
    exec(lights.replace('30,-12,202','30,-15,219').replace('fog_density=.025','fog_density=.022').replace('intensity=15.5','intensity=11.9'))
    spawn(u.PlayerStart,'Wharf',0,3,2)
    assert ed.save_current_level()
    u.log('BAYOU_SAVED '+name+' '+str(len(actors.get_all_level_actors())))
