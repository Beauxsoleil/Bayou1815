"""The December 14 scene has its own wind ripples, haze and distant marsh."""
from pathlib import Path
base=Path(__file__).with_name('create_level.py').read_text().split('wood=surface')[0]
# Bend the short wind waves with a second swell to break up repeating bands.
lake_base=base.replace('float2 uv=p*float2(.77,1.91);','''float2 drift=float2(sin(p.y*.53+p.x*.37+t*.62),cos(p.x*.79-p.y*.43+t*.71));
float2 uv=p*float2(.77,1.91)+drift*.37;''').replace('float2 slope=float2(0,0);','float2 slope=drift*.46;')
lake_base=lake_base.replace('slope+=float2(sin(angle+.9),cos(angle))*pow(.74,float(i));','''float bend=dot(uv,float2(-1.96,3.64))-.75*t;
    slope+=(.76*float2(sin(angle+.9),cos(angle))+.51*float2(cos(bend),sin(bend+.6)))*pow(.74,float(i));''')
exec(lake_base.replace('.011,.032,.026','.016,.045,.048').replace('float2(.006,.013)','float2(.017,.034)').replace('Seconds*.61','Seconds*.82').replace('scalar(.12,','scalar(.176,'))
def launch_wake():
    name='M_LaunchWake'
    mat=E.load_asset(root+name) if E.does_asset_exist(root+name) else tools.create_asset(name,root[:-1],u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    setprop(mat,two_sided=True,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    def node(cls,x,y):return M.create_material_expression(mat,cls,x,y)
    pos=node(u.MaterialExpressionWorldPosition,-900,-250)
    boat=node(u.MaterialExpressionVectorParameter,-900,120)
    setprop(boat,parameter_name='Boat',default_value=u.LinearColor(0,0,1,1))
    energy=node(u.MaterialExpressionScalarParameter,-900,350)
    setprop(energy,parameter_name='Energy',default_value=1.)
    tint=node(u.MaterialExpressionConstant3Vector,-310,-270)
    setprop(tint,constant=u.LinearColor(1.45,1.58,1.53,1))
    assert M.connect_material_property(tint,'',P.MP_EMISSIVE_COLOR)
    code="""float2 rel=WorldPos.xy*.01-Hull.xy;
float x=rel.x+4.3;
float y=abs(rel.y-rel.x*Hull.z);
float2 uv=WorldPos.xy*.056;
float f=0;
[unroll] for(int j=0;j<4;j++){
    float2 q=floor(uv);
    float2 t=frac(uv); t=t*t*(3.-2.*t);
    float4 k=frac(sin(dot(q,float2(27.31,8.632))+float4(0.,27.31,8.632,35.942))*5843.41);
    f+=(lerp(lerp(k.x,k.y,t.x),lerp(k.z,k.w,t.x),t.y)-.45)*pow(.61,float(j));
    uv=mul(float2x2(1.7,1.21,-1.21,1.7),uv);
}
float boundary=.11+.8*(1.-exp(-x))+.17*x+.28*f;
float side=exp(-abs(y-boundary)*4.4)*.64;
float trail=.38*smoothstep(7.,10.,x)*(1.-smoothstep(.3,1.8,y+f*.5));
float foam=(side+trail)*saturate(.44+1.42*f);
return Energy*foam*smoothstep(0.,.6,x)*(1.-smoothstep(6.,18.,x))*(1.-smoothstep(4.3,5.4,y));"""
    n=node(u.MaterialExpressionCustom,-340,80)
    pins=[]
    for key in ['WorldPos','Hull','Energy']:
        pin=u.CustomInput()
        setprop(pin,input_name=key)
        pins.append(pin)
    setprop(n,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1,inputs=pins)
    for key,item in [('WorldPos',pos),('Hull',boat),('Energy',energy)]:
        assert M.connect_material_expressions(item,'',n,key)
    assert M.connect_material_property(n,'',P.MP_OPACITY)
    E.save_loaded_asset(mat,False)
launch_wake()
water=surface('M_Lake',True)
# Cloth and skin keep their vertex colour in motion, free of the landscape's
# world-projected bark and soil pattern. A fine weave is visible only up close.
fabric=base[:base.index('        custom("""float3 p=WorldPos*.01;')]+'''        custom("""float3 c=pow(saturate(Tint.rgb),2.12);
float3 local=LocalPos*.01;
float2 uv=float2(local.x+.6*local.y,local.z-.17*local.y);
float d=length(fwidth(local));
float weave=sin(local.z*1660.)*sin((local.x+local.y)*1420.);
float fade=1.-smoothstep(.001,.004,d);
float2 p=uv*75.;
float f=0;
[unroll] for(int j=0;j<4;j++){
    float2 q=floor(p);
    float2 t=frac(p);t=t*t*(3.-2.*t);
    float4 k=frac(sin(dot(q,float2(27.31,8.632))+float4(0.,27.31,8.632,35.942))*5843.41);
    f+=(lerp(lerp(k.x,k.y,t.x),lerp(k.z,k.w,t.x),t.y)-.51)*pow(.73,float(j))*(1.-smoothstep(.2,1.2,length(fwidth(p))));
    p=mul(float2x2(1.7,1.21,-1.21,1.7),p);
}
float3 v=c*(.81+.15*fade*weave+.33*f);
return max(.002,v);""",[('LocalPos',node(u.MaterialExpressionLocalPosition,-1040,310)),('Tint',vertex)],P.MP_BASE_COLOR)
        scalar(.72,310,P.MP_ROUGHNESS)
'''+base[base.index('    # Compile on the next rendered load'):]
exec(fabric)
crew=surface('M_Crew')
setprop(crew,used_with_instanced_static_meshes=True)
E.save_loaded_asset(crew,False)
# Grain, damp planking and salt marks along the waterline.
ship=base.replace('float2(8.,1.05),float2(9.,8.)','float2(3.4,31.),float2(3.2,47.)')
ship=ship.replace('float2 uv=float2(p.x+.67*p.y,p.z+.14*p.y);','float2 uv=float2(p.x+.49*p.y,p.z+.017*p.y);')
ship=ship.replace('.63+.37*smoothstep(-.02,.33,p.z+.11*bark)', '.46+.54*smoothstep(-.03,.42,p.z+.11*bark)')
ship=ship.replace('float weight=lerp(.27,.72,neutral)+.39*up;', 'float weight=.81+.17*up;')
ship=ship.replace('colour*variation*wet','colour*variation*wet*.76')
exec(ship)
wood=surface('M_Timber')
setprop(wood,used_with_instanced_static_meshes=True)
E.save_loaded_asset(wood,False)
src=Path(__file__).with_name('create_battle.py').read_text()
ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
path=root+'LakeBorgne'
if E.does_asset_exist(path):
    assert ed.load_level(path)
    for obj in actors.get_all_level_actors():
        if obj.get_actor_label().startswith('B1815_'):actors.destroy_actor(obj)
else:assert ed.new_level(path)
exec(src[src.index('def spawn('):src.index('for n in [')].replace("'January/'","'Lake/'"))
for n in 'Ensign USDeck Swivel Launch Sweep DeckTrim CarriageTrim'.split():model(n)
for n in 'Oarsman0 Oarsman1 Thwarts0 Thwarts1 Deckhand Boarder Gunner Lookout Mate Portrait0 Portrait1 Portrait2 Portrait3 Shirt0 Shirt1 Forearm'.split():
    obj=E.load_asset(root+'Models/'+n)
    assert obj,n
    obj.set_material(0,crew)
    E.save_loaded_asset(obj,False)
wood=E.load_asset(root+'M_Bayou')
exec(src[src.index('w=spawn('):src.index('# Mirror the terrain')].replace('Mississippi','Lake Borgne'))
for i in range(36):
    a=i*10
    radius=r(314,550)
    x=68+cos(a*.0174533)*radius;y=sin(a*.0174533)*radius
    geo('Shoal',x,y,0,a+90,r(1.1,2.8))
    if i%5==0:
        for j in range(7):geo('Cypress',x+r(-12,12),y+r(-7,7),0,r(0,360),r(.56,.95))
lights=src[src.index('sun=spawn('):src.index('spawn(u.PlayerStart')]
exec(lights.replace('-12,202','-29,227').replace('15.5','19.8').replace('intensity=3.9','intensity=2.83').replace('intensity=1.87','intensity=1.57').replace('17500.','24800.').replace('density=.025','density=.016').replace('.18,.16,.13','.23,.28,.31'))
spawn(u.PlayerStart,'Landing',21,-4.3,2.4)
assert ed.save_current_level()
u.log('BAYOU_LAKE_READY '+str(len(actors.get_all_level_actors())))
