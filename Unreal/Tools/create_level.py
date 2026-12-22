"""Generate the editor map from imported models. Replaces the generated map only."""
import unreal as u
from math import sin,cos
import random
random.seed(1815)
r=random.uniform
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
P=u.MaterialProperty
root='/Game/Bayou/'
tools=u.AssetToolsHelpers.get_asset_tools()
def setprop(obj,**kwargs):
    for k,v in kwargs.items():
        try: obj.set_editor_property(k,v)
        except Exception as e:u.log_warning('BAYOU_PROPERTY '+str(e))
def surface(name,water=False):
    path=root+name
    mat=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,root[:-1],u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    setprop(mat,two_sided=True)
    def node(typ,x,y):return M.create_material_expression(mat,typ,x,y)
    def scalar(val,y,p):
        n=node(u.MaterialExpressionConstant,-260,y)
        n.set_editor_property('r',val);assert M.connect_material_property(n,'',p)
    wp=node(u.MaterialExpressionWorldPosition,-1000,100)
    def custom(code,inputs,prop):
        n=node(u.MaterialExpressionCustom,-480,0)
        n.set_editor_property('code',code)
        n.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
        pins=[]
        for k,v in inputs:
            item=u.CustomInput();item.set_editor_property('input_name',k);pins.append(item)
        n.set_editor_property('inputs',pins)
        for k,v in inputs: assert M.connect_material_expressions(v,'',n,k),k
        assert M.connect_material_property(n,'',prop)
    if water:
        base=node(u.MaterialExpressionConstant3Vector,-260,-280)
        setprop(base,constant=u.LinearColor(.011,.032,.026,1))
        M.connect_material_property(base,'',P.MP_BASE_COLOR)
        scalar(.12,410,P.MP_ROUGHNESS)
        scalar(.29,515,P.MP_METALLIC)
        scalar(.79,620,P.MP_SPECULAR)
        t=node(u.MaterialExpressionTime,-1000,320)
        boat=node(u.MaterialExpressionVectorParameter,-1000,515)
        setprop(boat,parameter_name='Pirogue',default_value=u.LinearColor(0,0,1,0))
        motion=node(u.MaterialExpressionScalarParameter,-1000,710)
        setprop(motion,parameter_name='Speed',default_value=0.)
        custom("""float2 p=WorldPos.xy*.01;
float t=Seconds*.61;
float2 uv=p*float2(.77,1.91);
uv+=.57*float2(sin(p.y*.91+sin(p.x*.68)+.1*t),cos(.4*p.x+cos(.71*p.y)));
float2 slope=float2(0,0);
float2x2 R=float2x2(.82,.572,-.572,.82);
float phase=sin(.55*p.x+sin(.71*p.y))+sin(dot(p,float2(.78,.31)));
[unroll] for(int i=0;i<6;i++){
    float angle=dot(uv,float2(2.71,4.23))+phase+t;
    slope+=float2(sin(angle+.9),cos(angle))*pow(.74,float(i));
    phase=1.37*sin(angle)+.67*cos(uv.x-uv.y);
    uv=mul(R,uv)*1.93;
    t*=1.39;
}
float2 forward=float2(cos(Hull.z),sin(Hull.z));
float2 right=float2(-forward.y,forward.x);
float2 delta=p-Hull.xy;
float along=dot(delta,forward),across=dot(delta,right);
float wake=abs(across)-.27-.255*(1.91-along);
float amplitude=smoothstep(-8.,.3,along)*(1.-smoothstep(1.5,2.3,along));
float roll=amplitude*exp(-abs(wake)*1.31)*cos(wake*18.-Seconds*3.5);
float d=length(delta-float2(.13*forward.x,.13*forward.y)-.84*right);
float ring=.045*sin(24.*d-7.*Seconds)*exp(-1.65*d);
float2 outSlope=slope*float2(.006,.013)+right*(sign(across)*roll*(.008+.118*Motion)+ring);
return normalize(float3(outSlope,1));""",[('WorldPos',wp),('Seconds',t),('Hull',boat),('Motion',motion)],P.MP_NORMAL)
    else:
        vertex=node(u.MaterialExpressionVertexColor,-1000,-200)
        custom("""float3 p=WorldPos*.01;
// Fractal value noise projected along the bark with separate soil-scale mottling.
float2 uv=float2(p.x+.67*p.y,p.z+.14*p.y);
float3 normal=normalize(cross(ddx(p),ddy(p)));
float up=smoothstep(.84,.96,abs(normal.z));
uv=lerp(uv,p.xy,up);
float2 q=uv*lerp(float2(8.,1.05),float2(9.,8.),up)+.49*sin(uv.yx*3.53);
float bark=0, grain=0;
[unroll] for(int i=0;i<5;i++){
    float2 h=floor(q);
    float2 f=frac(q);f=f*f*(3.-2.*f);
    float4 m=dot(h,float2(1.,157.))+float4(0.,1.,157.,158.);
    float4 r=frac(sin(m)*43758.5453);
    float k=lerp(lerp(r.x,r.y,f.x),lerp(r.z,r.w,f.x),f.y)-.5;
    float fade=1.-smoothstep(.21,1.42,length(fwidth(q)));
    bark+=k*fade*pow(.79,float(i));
    grain+=abs(k)*fade;
    q=q*2.17+float2(k*1.6,.3);
}
float soil=sin(3.21*p.x+cos(p.y*7.1)+sin(p.x*6.5))*cos(4.43*p.y+sin(p.x*7.));
float stipple=frac(52.982*frac(dot(floor(uv*175.),float2(.0671,.00584))))-.5;
float fine=1.-smoothstep(.006,.03,length(fwidth(uv)));
float wet=.63+.37*smoothstep(-.02,.33,p.z+.11*bark);
float3 colour=pow(saturate(Tint.rgb),1.95);
float neutral=saturate(1.-abs(colour.r-colour.g)*3.-abs(colour.b-colour.g)*4.);
float weight=lerp(.27,.72,neutral)+.39*up;
float variation=1.+weight*(.81*bark+.15*grain+.27*soil+.41*stipple*fine);
float slate=saturate((colour.b-colour.r)*6.);
colour=lerp(colour, dot(colour,float3(.26,.57,.17))*float3(.79,.91,1.17),slate*.77);
return max(colour*variation*wet,float3(.002,.002,.002));""",[('WorldPos',wp),('Tint',vertex)],P.MP_BASE_COLOR)
        scalar(.85,310,P.MP_ROUGHNESS)
    # Compile on the next rendered load.
    E.save_loaded_asset(mat,False)
    return mat
wood=surface('M_Bayou')
water=surface('M_Ripples',True)
u.log('BAYOU_MATERIALS_OK')
def load(n):
    return E.load_asset(root+'Models/'+n)
for item in E.list_assets(root+'Models'):
    mesh=E.load_asset(item)
    if isinstance(mesh,u.StaticMesh):
        mesh.set_material(0,wood)
        E.save_loaded_asset(mesh,False)
ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
path=root+'Barataria'
if E.does_asset_exist(path):
    assert ed.load_level(path)
    for obj in actors.get_all_level_actors():
        if obj.get_actor_label().startswith('B1815_'):actors.destroy_actor(obj)
else:
    assert ed.new_level(path)
def spawn(cls,name,x,y,z,pitch=0,yaw=0):
    obj=actors.spawn_actor_from_class(cls,u.Vector(x*100,y*100,z*100),u.Rotator(0,pitch,yaw))
    assert obj,name
    obj.set_actor_label('B1815_'+name)
    return obj
def geo(n,x=0,y=0,z=0,yaw=0,scale=1):
    obj=spawn(u.StaticMeshActor,n,x,y,z,0,yaw)
    c=obj.static_mesh_component
    c.set_static_mesh(load(n))
    c.set_material(0,wood)
    obj.set_actor_scale3d(u.Vector(scale,scale,scale))
    return obj
geo('Banks')
geo('FishingCamp',31,-14,.03)
geo('Tackle',31,-14,.03)
w=spawn(u.StaticMeshActor,'BayouWater',56,0,0)
w.static_mesh_component.set_static_mesh(E.load_asset('/Engine/BasicShapes/Plane'))
w.static_mesh_component.set_material(0,water)
w.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
w.set_actor_scale3d(u.Vector(900,900,1))
def center(x):return 5*sin(.052*x)+3*sin(.113*x)
def width(x):return 8.6+1.51*cos(.143*x)
def height(x,y):
    d=abs(y-center(x))-width(x)
    return min(1.13,max(-1.32,d*.32))+.065*sin(x*.74+y*.91)+.047*sin(2*x-1.1*y)+.035*sin(.4*x+3*y)
def cluster(name,rows):
    model=load(name)
    for i,(x,y,z,size) in enumerate(rows):
        o=spawn(u.StaticMeshActor,name+str(i),x,y,z,0,r(-180,180))
        c=o.static_mesh_component
        c.set_static_mesh(model)
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        o.set_actor_scale3d(u.Vector(size,size,size*r(.79,1.27)))
        o.set_folder_path('Wetlands/'+name)
        if name in ('Sedges','LilyBed','Understory'):setprop(c,ld_max_draw_distance=6200)
for name,count,dmin,dmax,low,high in [('Cypress',275,-1.3,52,.6,1.39),('Sedges',535,-.54,5,.53,1.68),('Palmetto',115,1.36,23,.51,1.1),('LilyBed',62,-3.56,-.87,.32,.97)]:
    rows=[]
    for i in range(count):
        x=r(-32,134) if name=='Cypress' else r(-13,93)
        y=center(x)+random.choice([-1,1])*(width(x)+r(dmin,dmax))
        if abs(x-31)<6 and -21<y<1:continue
        if name=='Cypress' and any((x-a)**2+(y-b)**2<13 for a,b,z,k in rows):continue
        rows.append((x,y,0 if name=='LilyBed' else height(x,y)-.05,r(low,high)))
    cluster(name,rows)
for name,n in [('Cypress',290),('Sedges',410),('Palmetto',145)]:
    rows=[]
    for i in range(n):
        x=r(-45,162)
        d=r(5,39) if name!='Cypress' else r(5,58)
        if name=='Cypress' and -29<x<130 and d<46:continue
        y=center(x)+random.choice([-1,1])*(width(x)+d)
        if abs(x-31)<6 and -21<y<1:continue
        rows.append((x,y,height(x,y)-.07,r(.37,.89) if name=='Cypress' else r(.45,1.39)))
    cluster(name,rows)
rows=[]
for i in range(440):
    x=r(-13,105) if i>94 else r(22.,41.)
    y=center(x)+random.choice([-1,1])*(width(x)+r(.14,9)) if i>94 else r(-11,-2.1)
    if abs(x-31)<1.24 and -12<y<1:continue
    if abs(x-31)<4.5 and -18<y<-9.8:continue
    rows.append((x,y,height(x,y)-.018,r(.31,.97)))
cluster('Understory',rows)
u.log('BAYOU_FOREST_OK')
sun=spawn(u.DirectionalLight,'FirstLight',0,0,30,-8,201)
sun.light_component.set_mobility(u.ComponentMobility.MOVABLE)
setprop(sun.light_component,intensity=23.,atmosphere_sun_light=True,light_source_angle=2.1,volumetric_scattering_intensity=2.0,light_color=u.Color(r=255,g=231,b=198,a=255),dynamic_shadow_distance_movable_light=15000.)
fill=spawn(u.DirectionalLight,'SkylightBounce',0,0,25,-46,22)
fill.light_component.set_mobility(u.ComponentMobility.MOVABLE)
setprop(fill.light_component,intensity=3.65,cast_shadows=False,atmosphere_sun_light=False,volumetric_scattering_intensity=0.,light_color=u.Color(r=180,g=209,b=255,a=255),specular_scale=0.)
spawn(u.SkyAtmosphere,'Atmosphere',0,0,0)
sky=spawn(u.SkyLight,'Skylight',0,0,20)
sc=sky.get_component_by_class(u.SkyLightComponent)
sc.set_mobility(u.ComponentMobility.MOVABLE)
setprop(sc,real_time_capture=True,intensity=2.1,lower_hemisphere_is_black=False)
fog=spawn(u.ExponentialHeightFog,'GroundMist',0,0,.34)
fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
setprop(fc,fog_density=.032,fog_height_falloff=.33,enable_volumetric_fog=True,volumetric_fog_scattering_distribution=.34,volumetric_fog_distance=12500.,start_distance=510.,fog_inscattering_luminance=u.LinearColor(.14,.117,.092,1))
spawn(u.PlayerStart,'Launch',0,0,.5)
cam=spawn(u.CameraActor,'PirogueView',-5.6,-.4,2.04,-9,6)
cam.get_component_by_class(u.CameraComponent).set_field_of_view(75.)
for x,y in [(29.46,-10.42),(32.54,-10.42)]:
    l=spawn(u.PointLight,'PorchLamp',x,y,3.02)
    l.light_component.set_mobility(u.ComponentMobility.MOVABLE)
    setprop(l.light_component,intensity=2.8,attenuation_radius=525.,light_color=u.Color(r=255,g=135,b=56,a=255))
assert ed.save_current_level()
u.log('BAYOU_SAVED '+str(len(actors.get_all_level_actors())))
