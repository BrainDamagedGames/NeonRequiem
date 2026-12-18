import unreal
MASTER='/Game/NeonRequiem/Materials/M_NR_SimplePBR'
def import_mesh(fbx,dest,spec):
    """Import a Blender FBX and give every slot an MI on the shared master. spec: slot -> (base,metal,rough,emit,strength)."""
    t=unreal.AssetImportTask(); t.filename=fbx; t.destination_path=dest; t.automated=True; t.replace_existing=True; t.save=True
    o=unreal.FbxImportUI(); o.import_materials=False; o.import_textures=False; o.import_mesh=True
    o.static_mesh_import_data.combine_meshes=True; o.static_mesh_import_data.generate_lightmap_u_vs=True
    t.options=o
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    name=fbx.split('/')[-1][:-4]
    sm=unreal.load_asset(dest+'/'+name)
    mel=unreal.MaterialEditingLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); master=unreal.load_asset(MASTER)
    for i,s in enumerate(sm.get_editor_property('static_materials')):
        n=str(s.get_editor_property('material_slot_name'))
        if n not in spec: continue
        bc,me,ro,em,es=spec[n]
        p=dest+'/Materials/'+n
        mi=unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else at.create_asset(n,dest+'/Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi,master)
        mel.set_material_instance_vector_parameter_value(mi,'BaseColor',unreal.LinearColor(*bc,1))
        mel.set_material_instance_scalar_parameter_value(mi,'Metallic',me)
        mel.set_material_instance_scalar_parameter_value(mi,'Roughness',ro)
        mel.set_material_instance_vector_parameter_value(mi,'Emissive',unreal.LinearColor(*em,1))
        mel.set_material_instance_scalar_parameter_value(mi,'EmissiveStrength',es)
        unreal.EditorAssetLibrary.save_asset(p)
        sm.set_material(i,mi)
    assign(sm,dest)
    return sm

def assign(sm,dest):
    lst=list(sm.get_editor_property('static_materials'))
    for sl in lst:
        p=dest+'/Materials/'+str(sl.get_editor_property('material_slot_name'))
        if unreal.EditorAssetLibrary.does_asset_exist(p): sl.set_editor_property('material_interface',unreal.load_asset(p))
    sm.modify(); sm.set_editor_property('static_materials',lst)
    unreal.EditorAssetLibrary.save_asset(sm.get_path_name().split('.')[0])
