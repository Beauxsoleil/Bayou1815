"""Run last in the editor after map generation. Assign dry, wet and woven surfaces."""
from pathlib import Path
import unreal as u
exec(Path(__file__).with_name('catalog.py').read_text())
root='/Game/Bayou/'
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
P=u.MaterialProperty
F=u.AssetToolsHelpers.get_asset_tools()
project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
scans=project/'Art'/'Scans'
dest=root+'Surfaces'
E.make_directory(dest)
def prop(o,**items):
    for k,v in items.items():o.set_editor_property(k,v)
def texture(name,kind):
    stem=name+'_'+kind+'_1k'
    path=dest+'/'+stem
    if not E.does_asset_exist(path):
        src=scans/(stem+'.jpg')
        assert src.is_file(),src
        job=u.AssetImportTask()
        prop(job,filename=str(src),automated=True,destination_path=dest,destination_name=stem,save=True)
        F.import_asset_tasks([job])
    t=E.load_asset(path)
    assert t,path
    mode={'nor_dx':u.TextureCompressionSettings.TC_NORMALMAP,'diff':u.TextureCompressionSettings.TC_DEFAULT,'rough':u.TextureCompressionSettings.TC_MASKS}[kind]
    prop(t,compression_settings=mode,srgb=kind=='diff')
    E.save_loaded_asset(t,False)
    return t
maps={}
for name in sorted(set(row[2] for row in profiles)):
    maps[name]={k:texture(name,k) for k in ['nor_dx','rough']+([] if name=='brown_leather' else ['diff'])}
u.log('BAYOU_TEXTURES '+str(sum(map(len,maps.values()))))
def finish(label,tile,source,strength,mean,mix,names):
    key='M_'+label
    mat=E.load_asset(dest+'/'+key) if E.does_asset_exist(dest+'/'+key) else F.create_asset(key,dest,u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    prop(mat,two_sided=True,used_with_instanced_static_meshes=True)
    def node(cls,x,y):return M.create_material_expression(mat,cls,x,y)
    tint=node(u.MaterialExpressionVertexColor,-1240,-380)
    uv=node(u.MaterialExpressionTextureCoordinate,-1680,-200)
    position=node(u.MaterialExpressionLocalPosition,-1220,510)
    world=node(u.MaterialExpressionWorldPosition,-1220,790)
    def sample(kind,y,coord=uv):
        s=node(u.MaterialExpressionTextureSample,-868,y)
        prop(s,texture=maps[source][kind],sampler_type={'nor_dx':u.MaterialSamplerType.SAMPLERTYPE_NORMAL,'diff':u.MaterialSamplerType.SAMPLERTYPE_COLOR,'rough':u.MaterialSamplerType.SAMPLERTYPE_MASKS}[kind])
        assert M.connect_material_expressions(coord,'',s,'Coordinates')
        return s
    def custom(code,bindings,y,output=None,scalar=False):
        expr=node(u.MaterialExpressionCustom,-405,y)
        pins=[]
        for name in bindings:
            pin=u.CustomInput();prop(pin,input_name=name);pins.append(pin)
        prop(expr,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT1 if scalar else u.CustomMaterialOutputType.CMOT_FLOAT3,inputs=pins)
        for k,n in bindings.items():assert M.connect_material_expressions(n,'',expr,k)
        if output is not None:assert M.connect_material_property(expr,'',output)
        return expr
    inputs=dict(Tint=tint,TexUV=uv,Pos=position,WorldCoord=world)
    normal=sample('nor_dx',380)
    rough=sample('rough',70)
    inputs['Albedo']=sample('diff',-225) if mix else tint
    ground=label in ['Riverbank','SaltMarsh','Square','StubbleField']
    if ground:
        large=node(u.MaterialExpressionTextureCoordinate,-1540,-827)
        prop(large,u_tiling=.317,v_tiling=.317)
        inputs['Wide']=sample('diff',-592,large)
    code='''float3 c=pow(saturate(Tint.rgb),2.04);
float2 uv=TexUV.xy;
float3 p=Pos*.01;
float ht=WorldCoord.z*.01;
float value=dot(Albedo.rgb,float3(.26,.6,.14));
float3 scan=Albedo.rgb;
float mask=1.;
float coarse=sin(uv.x*3.51+sin(uv.y*5.2))*.42+sin(uv.y*7.21+1.2*cos(uv.x*3.8))*.34;
float f=1.-smoothstep(.002,.016,length(fwidth(uv)));
float grain=frac(52.982*frac(dot(floor(uv*630.),float2(.0671,.00584))))-.5;
'''
    code+='float avg='+str(mean)+';\n'
    if ground:
        code+='''float wide=dot(Wide.rgb,float3(.26,.6,.14));
value=lerp(value,wide,.23+.11*coarse);
scan=lerp(scan,Wide.rgb,.21);
c*=.93+.135*coarse+.16*clamp(wide/avg-.9,-.55,1.3);
c*=.56+.44*smoothstep(-.08,.43,ht+.072*coarse);
'''
        if label=='Square':code+='mask=lerp(.48,1.,smoothstep(.38,.79,c.g/max(.025,c.r)));\n'
        if label=='SaltMarsh':code+='c*=lerp(float3(1.16,1.08,1.02),float3(.89,.96,.88),smoothstep(.5,1.17,ht));\n'
    if label=='Bark':
        code+='''mask=1.-smoothstep(.0,.085,c.g-c.r)*.8;
c*=.52+.48*smoothstep(-.12,1.46,p.z+.12*coarse);
c=lerp(c,c*float3(.61,.84,.53),saturate(.62+coarse)*saturate(1.-p.z*.46));'''
    if label in ['Carpentry','Shipwright','CypressWood']:
        code+='''c*=.53+.47*smoothstep(-.04,.327,ht+.024*coarse);
c*=.92+.095*coarse;
mask=lerp(.48,1.,smoothstep(.025,.2,c.r-c.b));'''
    if label=='Limewash':
        code+='''float stain=(.31+.13*coarse)*(1.-smoothstep(0.,1.65,p.z+.26*coarse));
c*=1.-stain;
c*=.89+.04*coarse;
mask=1.05;'''
    if label=='Plumage':
        code+='''float vane=sin(uv.x*415.+17.*cos(uv.y*3.)+5.*sin(uv.x*8.));
c=lerp(c,dot(c,float3(.22,.63,.15))*float3(.82,.97,1.12),.39);
c*=.87+.085*vane*f+.19*f*grain;'''
    if label in ['Uniform','Harbor','Workwear','Canvas','Broadcloth']:
        code+='''float cloth=sin(uv.x*1420.)*sin(uv.y*1407.);
float weave=1.-smoothstep(.0005,.002,length(fwidth(uv)));
c*=.874+.19*weave*cloth+.18*grain*f+.04*coarse;'''
    if label=='Leather':code+='c*=.83+.164*coarse+.16*grain*f;'
    if label=='Skin':code+='c*=.94+.079*f*grain;'
    if label=='Leaf':code+='c*=.98+.135*coarse+.12*f*grain;'
    if label=='Forged':code+='mask=.42+.58*(1.-saturate(abs(c.r-c.b)*6.));'
    code+='''float bright=clamp(value/avg,.19,2.42);
float3 hue=clamp(scan/(value+.003),.37,1.6);
float3 finish=c*lerp(float3(1.,1.,1.),bright*lerp(float3(1.,1.,1.),hue,CHROMA),saturate(MIX*mask));
return clamp(finish,.002,.88);'''.replace('MIX',str(float(mix))).replace('CHROMA','.32' if ground else '.128')
    custom(code,inputs,-276,P.MP_BASE_COLOR)
    custom('return normalize(float3(NMap.xy*'+str(strength)+',max(.24,NMap.z)));',dict(NMap=normal),410,P.MP_NORMAL)
    floor=.2 if label in ['Leather','Forged'] else .28 if label in ['Skin','Leaf'] else .38
    form='float r='+str(floor)+'+.49*RoughnessMap.r;'
    if label in ['Bark','Shipwright','CypressWood','Riverbank','SaltMarsh','Carpentry']:
        form+='r*=.39+.61*smoothstep(-3.,35.,WorldCoord.z);'
    custom(form+'return saturate(r);',dict(RoughnessMap=rough,WorldCoord=world),160,P.MP_ROUGHNESS,True)
    if label=='Forged':
        custom('return .71*(1.-smoothstep(.014,.12,abs(Tint.r-Tint.b)));',dict(Tint=tint),682,P.MP_METALLIC,True)
    E.save_loaded_asset(mat,False)
    return mat
library={row[0]:finish(*row) for row in profiles}
sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
for name,row in sorted(by_mesh.items()):
    mesh=E.load_asset(root+'Models/'+name)
    assert mesh,name
    if sub:assert sub.get_num_uv_channels(mesh,0)>0, name+' missing uv'
    mesh.set_material(0,library[row[0]])
    assert mesh.get_material(0)==library[row[0]],name
    E.save_loaded_asset(mesh,False)
    u.log('BAYOU_SURFACE '+name+' '+row[0])
# Original levels can have component overrides which hide changes on the asset.
ed=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
for scene in ['Barataria','NewOrleans','GrandeTerre','Chalmette','LakeBorgne']:
    assert ed.load_level(root+scene)
    count=0
    for a in actors.get_all_level_actors():
        if not isinstance(a,u.StaticMeshActor) or not a.get_actor_label().startswith('B1815_'):continue
        c=a.static_mesh_component
        m=c.static_mesh
        if not m or m.get_name() not in by_mesh:continue
        if c.get_material(0)!=m.get_material(0):c.set_material(0,m.get_material(0))
        assert c.get_material(0)==library[by_mesh[m.get_name()][0]]
        count+=1
    assert ed.save_current_level()
    u.log('BAYOU_LEVEL '+scene+' '+str(count))
u.log('BAYOU_COMPLETE '+str(len(by_mesh)))
