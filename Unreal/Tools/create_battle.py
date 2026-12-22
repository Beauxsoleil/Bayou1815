"""Build a separate, compressed interpretation of the January 8 battlefield."""
import unreal as u
from pathlib import Path
from math import sin,cos
import random
random.seed(1815)
r=random.uniform
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
P=u.MaterialProperty
root='/Game/Bayou/'
tools=u.AssetToolsHelpers.get_asset_tools()
wood=E.load_asset(root+'M_Bayou')
wood.set_editor_property('used_with_instanced_static_meshes',True)
E.save_loaded_asset(wood,False)
water=E.load_asset(root+'M_Ripples')
def setprop(obj,**values):
    for key,val in values.items():obj.set_editor_property(key,val)
def smoke():
    name='M_Powder'
    mat=E.load_asset(root+name) if E.does_asset_exist(root+name) else tools.create_asset(name,root[:-1],u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    setprop(mat,two_sided=True,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    def node(cls,x,y):return M.create_material_expression(mat,cls,x,y)
    uv=node(u.MaterialExpressionTextureCoordinate,-900,-250)
    phase=node(u.MaterialExpressionScalarParameter,-900,100)
    setprop(phase,parameter_name='Age',default_value=.2)
    seed=node(u.MaterialExpressionScalarParameter,-900,350)
    setprop(seed,parameter_name='Seed',default_value=.5)
    for y,code,out,prop in [(240,"""float2 p=(UV-.5)*2;
float2 v=p*2.6+float2(Seed,-Age*2.);
float f=0;
[unroll] for(int j=0;j<5;j++){
    float2 q=floor(v);
    float2 t=frac(v); t=t*t*(3.-2.*t);
    float4 k=frac(sin(dot(q,float2(27.31,8.632))+float4(0.,27.31,8.632,35.942))*5843.41);
    f+=(lerp(lerp(k.x,k.y,t.x),lerp(k.z,k.w,t.x),t.y)-.45)*pow(.61,float(j));
    v=mul(float2x2(1.7,1.21,-1.21,1.7),v)+Age;
}
float d=length(p);
return saturate((.74-d+f*.66)*1.84)*(1.-smoothstep(.72,.99,d))*pow(saturate(1.-Age),1.6);""",u.CustomMaterialOutputType.CMOT_FLOAT1,P.MP_OPACITY),
    (-140,"""float flash=exp(-Age*83.)*exp(-dot(UV-.5,UV-.5)*22.);
return float3(.56,.485,.388)*(.84+.24*UV.y+.065*sin(Seed))+flash*float3(32.,9.,1.4);""",u.CustomMaterialOutputType.CMOT_FLOAT3,P.MP_EMISSIVE_COLOR)]:
        n=node(u.MaterialExpressionCustom,-340,y)
        pins=[]
        for key in ['UV','Age','Seed']:
            pin=u.CustomInput();setprop(pin,input_name=key);pins.append(pin)
        setprop(n,code=code,output_type=out,inputs=pins)
        for name,v in [('UV',uv),('Age',phase),('Seed',seed)]:assert M.connect_material_expressions(v,'',n,name)
        assert M.connect_material_property(n,'',prop)
    E.save_loaded_asset(mat,False)
smoke()
ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
path=root+'Chalmette'
if E.does_asset_exist(path):
    assert ed.load_level(path)
    for obj in actors.get_all_level_actors():
        if obj.get_actor_label().startswith('B1815_'):actors.destroy_actor(obj)
else:assert ed.new_level(path)
def spawn(cls,name,x,y,z,pitch=0,yaw=0):
    obj=actors.spawn_actor_from_class(cls,u.Vector(x*100,y*100,z*100),u.Rotator(0,pitch,yaw))
    obj.set_actor_label('B1815_'+name)
    return obj
models={}
def model(n):
    if n not in models:
        m=E.load_asset(root+'Models/'+n)
        assert m,n
        if m.get_material(0)!=wood:
            m.set_material(0,wood)
            E.save_loaded_asset(m,False)
        models[n]=m
    return models[n]
def geo(n,x=0,y=0,z=0,yaw=0,s=1,limit=0):
    obj=spawn(u.StaticMeshActor,n,x,y,z,0,yaw)
    c=obj.static_mesh_component
    c.set_static_mesh(model(n))
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    if limit:setprop(c,ld_max_draw_distance=limit)
    obj.set_actor_scale3d(u.Vector(s,s,s))
    obj.set_folder_path('January/'+n)
    return obj
for n in ['Regular','Infantry','Militia','Fusilier','AmericanLeg','BritishLeg']:model(n)
geo('ChalmetteFields')
w=spawn(u.StaticMeshActor,'Mississippi',60,0,0)
w.static_mesh_component.set_static_mesh(E.load_asset('/Engine/BasicShapes/Plane'))
w.static_mesh_component.set_material(0,water)
w.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
w.set_actor_scale3d(u.Vector(7450,7450,1))
# Mirror the terrain profile for prop placement.
src=Path(__file__).with_name('chalmette.py').read_text()
exec(src[src.index('def profile('):src.index('xs=sorted')])
for x in range(14,248,9):
    for y in range(-185,-6,9):
        if random.random()<.11:continue
        geo('Stubble',x+r(-.5,.5),y,1.303,r(-2,2),r(.88,1.19),14700)
for x in range(-112,325,5):
    for depth in (0,9,19,32):
        y=-196-depth+r(-4,4)
        geo('Cypress',x+r(-3,3),y,1.27,r(-180,180),r(.64,1.38))
        if depth!=9 and x%3!=0:geo('Cypress',x+r(-4,4),197+depth+r(-5,5),1.27,r(-180,180),r(.67,1.24))
for x in [-114,293]:
    for i in range(88):
        y=r(-197,-4) if i<58 else r(100,205)
        geo('Cypress',x+r(-12,12),y,1.29,r(-180,180),r(.55,1.2))
for i in range(280):
    x=r(-69,226);y=random.choice([r(-4,-.77),r(95,98),r(-197,-184)])
    if abs(x)<10:continue
    geo('Sedges',x,y,profile(x,y)-.06,r(-180,180),r(.52,1.52),8700)
for i in range(24):
    x=-31-(i//8)*8;y=-24-i%8*6
    geo('CanvasTent',x,y,1.31,r(-7,7))
for x,y in [(-69,-23),(-59,-49),(-71,-44),(245,-13),(230,-48),(191,122),(-58,126),(-61,153)]:
    geo('FishingCamp',x,y,.05,0 if y<0 else 180,r(.97,1.21))
for y in [-9,-24,-39,-47,-76,-106,-136,-164]:
    geo('Battery',.02,y,profile(0,y))
    for side in [-1,1]:
        for j in range(3):
            x=.71-j*.76
            geo('Gabion',x,y+side*1.63,profile(x,y)-.05,r(-22,22))
for y in [105,126,152,173]:geo('Battery',-14,y,profile(-14,y))
for y in [-17,-130]:geo('Colors',-2.2,y,profile(-2.2,y),-41)
for i in range(84):
    x=r(-172,-64) if i<56 else r(247,361)
    y=r(-185,-6) if i%3 else r(103,194)
    geo('LiveOak',x,y,1.27,r(-180,180),r(.55,1.44))
for x,y in [(-51,-12),(-59,-27),(-51,-48),(-69,-34),(-85,-4),(-24,-59),(-51,-125),(-47,134),(-64,111),(211,-15)]:
    geo('LiveOak',x,y,1.26,r(0,360),r(.82,1.41))
for i in range(124):
    x=r(-39,225);y=random.choice([r(-11,-3),r(-194,-174),r(99,111)])
    if 2<x<10:continue
    geo('Understory',x,y,profile(x,y)-.03,r(0,360),r(.44,1.1),8500)
for i in range(117):
    y=-6-i*1.59
    geo('Earthwork',1,y,profile(1,y)-.04,0,r(.87,1.07))
for j in range(14):geo('Gabion',-14.1,109+j*.78,2.36,r(0,360))
sun=spawn(u.DirectionalLight,'Daybreak',0,0,30,-12,202)
sun.light_component.set_mobility(u.ComponentMobility.MOVABLE)
setprop(sun.light_component,intensity=15.5,atmosphere_sun_light=True,light_source_angle=1.7,volumetric_scattering_intensity=1.28,light_color=u.Color(r=255,g=242,b=225,a=255),dynamic_shadow_distance_movable_light=17500.)
fill=spawn(u.DirectionalLight,'RiverFill',0,0,25,-42,22)
fill.light_component.set_mobility(u.ComponentMobility.MOVABLE)
setprop(fill.light_component,intensity=3.9,cast_shadows=False,atmosphere_sun_light=False,volumetric_scattering_intensity=0.,light_color=u.Color(r=180,g=209,b=255,a=255),specular_scale=0.)
spawn(u.SkyAtmosphere,'Atmosphere',0,0,0)
sky=spawn(u.SkyLight,'Skylight',0,0,20)
sc=sky.get_component_by_class(u.SkyLightComponent)
sc.set_mobility(u.ComponentMobility.MOVABLE)
setprop(sc,real_time_capture=True,intensity=1.87,lower_hemisphere_is_black=False)
fog=spawn(u.ExponentialHeightFog,'GroundMist',0,0,.35)
fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
setprop(fc,fog_density=.025,fog_height_falloff=.12,enable_volumetric_fog=True,volumetric_fog_scattering_distribution=.42,volumetric_fog_distance=24800.,start_distance=1980.,fog_inscattering_luminance=u.LinearColor(.18,.16,.13,1))
spawn(u.PlayerStart,'Landing',-6,-43,2.4)
assert ed.save_current_level()
u.log('BAYOU_SAVED '+str(len(actors.get_all_level_actors())))
