import os
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
inputs=Path(os.environ.get('BAYOU_FBX',root.parent.parent/'work'/'fbx'))
assert list(inputs.glob('*.fbx')), 'Set BAYOU_FBX to the exported models folder'
assets=u.AssetToolsHelpers.get_asset_tools()
lib=u.EditorAssetLibrary
dst='/Game/Bayou/Models'
lib.make_directory(dst)
def import_fbx(path):
    job=u.AssetImportTask()
    opts=u.FbxImportUI()
    opts.set_editor_property('automated_import_should_detect_type',False)
    opts.set_editor_property('mesh_type_to_import',u.FBXImportType.FBXIT_STATIC_MESH)
    opts.set_editor_property('import_as_skeletal',False)
    opts.set_editor_property('import_mesh',True)
    opts.set_editor_property('import_materials',False)
    opts.set_editor_property('import_textures',False)
    sm=opts.static_mesh_import_data
    sm.set_editor_property('combine_meshes',True)
    sm.set_editor_property('auto_generate_collision',False)
    sm.set_editor_property('generate_lightmap_u_vs',False)
    sm.set_editor_property('vertex_color_import_option',u.VertexColorImportOption.REPLACE)
    sm.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    for key,val in dict(filename=str(path),automated=True,destination_path=dst,destination_name=path.stem,replace_existing=True,save=True,options=opts,factory=u.FbxFactory()).items():
        job.set_editor_property(key,val)
    assets.import_asset_tasks([job])
    item=lib.load_asset(dst+'/'+path.stem)
    assert item, str(path)
    u.log('BAYOU_IMPORT '+path.stem+' '+str(item.get_bounds()))
for path in sorted(inputs.glob('*.fbx')):
    if os.getenv("BAYOU_REFRESH")=="all" or path.stem in os.getenv("BAYOU_REFRESH","").split(",") or not lib.does_asset_exist(dst+'/'+path.stem):import_fbx(path)
u.log('BAYOU_ASSETS_READY '+str(len(lib.list_assets(dst))))
