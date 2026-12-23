"""The December 14 scene has its own wind ripples, haze and distant marsh."""
from pathlib import Path
base=Path(__file__).with_name('create_level.py').read_text().split('wood=surface')[0]
exec(base.replace('.011,.032,.026','.016,.045,.048').replace('float2(.006,.013)','float2(.017,.034)').replace('Seconds*.61','Seconds*.82').replace('scalar(.12,','scalar(.176,'))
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
wood=E.load_asset(root+'M_Bayou')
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
for n in 'Ensign USDeck Swivel Launch Sweep Oarsman0 Oarsman1 Thwarts0 Thwarts1 Deckhand Boarder'.split():model(n)
exec(src[src.index('w=spawn('):src.index('# Mirror the terrain')].replace('Mississippi','Lake Borgne'))
for i in range(36):
    a=i*10
    radius=r(314,550)
    x=68+cos(a*.0174533)*radius;y=sin(a*.0174533)*radius
    geo('Shoal',x,y,0,a+90,r(1.1,2.8))
    if i%5==0:
        for j in range(7):geo('Cypress',x+r(-12,12),y+r(-7,7),0,r(0,360),r(.56,.95))
lights=src[src.index('sun=spawn('):src.index('spawn(u.PlayerStart')]
exec(lights.replace('-12,202','-29,227').replace('15.5','21.4').replace('17500.','24800.').replace('density=.025','density=.016').replace('.18,.16,.13','.23,.28,.31'))
spawn(u.PlayerStart,'Landing',21,-4.3,2.4)
assert ed.save_current_level()
u.log('BAYOU_LAKE_READY '+str(len(actors.get_all_level_actors())))
