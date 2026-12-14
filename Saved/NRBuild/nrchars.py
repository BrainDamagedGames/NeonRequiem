
import unreal
ROOT='G:/NeonRequiem/NeonRequiem/ArtSource/Tripo/Batch2'
R='/Game/NeonRequiem/Characters/Retarget'
at=unreal.AssetToolsHelpers.get_asset_tools(); eal=unreal.EditorAssetLibrary; MEL=unreal.MaterialEditingLibrary
def imp_tex(path, dest, name, kind):
    t=unreal.AssetImportTask(); t.filename=path; t.destination_path=dest; t.destination_name=name; t.automated=True; t.save=False; t.replace_existing=True
    at.import_asset_tasks([t]); tex=unreal.load_asset(dest+'/'+name)
    if kind=='normal': tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP); tex.set_editor_property('flip_green_channel', True)
    eal.save_loaded_asset(tex, False); return tex
def import_char(short, glow=0.6):
    d='/Game/NeonRequiem/Characters/'+short
    for n in ['SKM_'+short,'SKM_'+short+'_Skeleton','SKM_'+short+'_PhysicsAsset']:
        if eal.does_asset_exist(d+'/'+n): eal.delete_asset(d+'/'+n)
    t=unreal.AssetImportTask(); t.filename=f'{ROOT}/SKM_{short}_clean.fbx'; t.destination_path=d; t.destination_name='SKM_'+short; t.automated=True; t.save=True; t.replace_existing=True
    o=unreal.FbxImportUI(); o.import_mesh=True; o.import_as_skeletal=True; o.import_animations=False; o.import_materials=False; o.import_textures=False
    o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH; o.create_physics_asset=True
    t.options=o; at.import_asset_tasks([t])
    sk=unreal.load_asset(d+'/SKM_'+short)
    flat=unreal.load_asset('/Game/NeonRequiem/Meshes/Tripo/T_Flat_ORM')
    p=d+'/MI_'+short
    mi=unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset('MI_'+short, d, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', unreal.load_asset('/Game/NeonRequiem/Materials/M_TripoPBR'))
    MEL.set_material_instance_texture_parameter_value(mi,'BaseColor',imp_tex(f'{ROOT}/Textures/T_{short}_Color.png',d,f'T_{short}_Color','color'))
    MEL.set_material_instance_texture_parameter_value(mi,'ORM',flat)
    MEL.set_material_instance_texture_parameter_value(mi,'Normal',imp_tex(f'{ROOT}/Textures/T_{short}_NormalGL.png',d,f'T_{short}_Normal','normal'))
    MEL.set_material_instance_scalar_parameter_value(mi,'GlowStrength',glow); MEL.set_material_instance_scalar_parameter_value(mi,'GlowPower',6.0)
    MEL.update_material_instance(mi); eal.save_loaded_asset(mi, False)
    mats=sk.get_editor_property('materials')
    for i in range(len(mats)):
        m0=mats[i]; m0.set_editor_property('material_interface', mi); mats[i]=m0
    sk.set_editor_property('materials', mats); eal.save_loaded_asset(sk, False)
    return sk
def make_retarget(short):
    for n in [f'IKR_{short}',f'RTG_Mannequin_To_{short}',f'ABP_NR_Retarget{short}']:
        if eal.does_asset_exist(R+'/'+n): eal.delete_asset(R+'/'+n)
    tgt=at.create_asset(f'IKR_{short}', R, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    rtg=at.create_asset(f'RTG_Mannequin_To_{short}', R, unreal.IKRetargeter, unreal.IKRetargetFactory())
    src=at.create_asset(f'IKR_MannequinFor{short}', R, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory()) if not eal.does_asset_exist(R+f'/IKR_MannequinFor{short}') else None
    return tgt, rtg, src
