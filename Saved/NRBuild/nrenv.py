import unreal
DEST='/Game/NeonRequiem/Env'
MAT=DEST+'/Materials'
PAL={
 'MI_EN_Concrete':((0.16,0.16,0.17),0.0,0.85,(0,0,0),0),'MI_EN_Metal':((0.32,0.33,0.36),0.9,0.38,(0,0,0),0),
 'MI_EN_DarkMetal':((0.05,0.055,0.065),0.85,0.42,(0,0,0),0),'MI_EN_Glass':((0.02,0.04,0.06),0.2,0.06,(0.02,0.08,0.12),0.6),
 'MI_EN_GlowCyan':((0.05,0.5,0.6),0.0,0.3,(0.1,0.9,1.0),7.0),'MI_EN_GlowPink':((0.5,0.05,0.3),0.0,0.3,(1.0,0.15,0.6),7.0),
 'MI_EN_GlowAmber':((0.6,0.3,0.02),0.0,0.3,(1.0,0.5,0.05),6.0),'MI_EN_Plastic':((0.55,0.56,0.58),0.0,0.45,(0,0,0),0),
 'MI_EN_Rubber':((0.02,0.02,0.022),0.0,0.85,(0,0,0),0),'MI_EN_Panel':((0.1,0.105,0.12),0.6,0.5,(0,0,0),0),
 'MI_EN_Plant':((0.05,0.2,0.07),0.0,0.7,(0,0,0),0),'MI_EN_Fabric':((0.09,0.07,0.1),0.0,0.9,(0,0,0),0),
 'MI_EN_Rust':((0.3,0.13,0.06),0.5,0.7,(0,0,0),0),'MI_EN_Hazard':((0.75,0.55,0.02),0.2,0.5,(0,0,0),0),
 'MI_EN_Wood':((0.22,0.13,0.07),0.0,0.7,(0,0,0),0),'MI_EN_Holo':((0.1,0.6,0.8),0.0,0.2,(0.2,0.85,1.0),4.0),
 'MI_EN_TowerGlass':((0.012,0.014,0.02),0.6,0.08,(0,0,0),0),'MI_EN_GlowViolet':((0.3,0.1,0.6),0.0,0.3,(0.55,0.2,1.0),7.0),'MI_EN_AdScreen':((0.4,0.05,0.4),0.0,0.25,(1.0,0.25,0.85),5.0),
 'MI_EN_ContPaint':((0.45,0.08,0.05),0.6,0.55,(0,0,0),0),'MI_EN_CraneYellow':((0.75,0.5,0.02),0.5,0.5,(0,0,0),0),
 'MI_EN_HullDark':((0.04,0.05,0.07),0.6,0.55,(0,0,0),0),'MI_EN_HullRed':((0.35,0.04,0.03),0.4,0.65,(0,0,0),0),
 'MI_EN_DeckGreen':((0.08,0.14,0.1),0.3,0.7,(0,0,0),0),'MI_EN_LampWarm':((0.9,0.8,0.6),0.0,0.3,(1.0,0.85,0.6),12.0),
 'MI_EN_ContBlue':((0.03,0.12,0.3),0.6,0.55,(0,0,0),0),'MI_EN_ContGreen':((0.05,0.22,0.1),0.6,0.55,(0,0,0),0),
 'MI_EN_ContOrange':((0.6,0.22,0.03),0.6,0.55,(0,0,0),0),'MI_EN_ContGrey':((0.25,0.26,0.27),0.6,0.55,(0,0,0),0),
 'MI_EN_ContWhite':((0.55,0.55,0.52),0.6,0.55,(0,0,0),0),'MI_EN_ContTeal':((0.03,0.25,0.25),0.6,0.55,(0,0,0),0),
 'MI_EN_WindowWarm':((0.3,0.18,0.06),0.0,0.4,(1.0,0.62,0.3),1.6),'MI_EN_WindowCool':((0.08,0.15,0.25),0.0,0.4,(0.45,0.75,1.0),1.4)}
def ensure_palette():
    mel=unreal.MaterialEditingLibrary; at=unreal.AssetToolsHelpers.get_asset_tools(); master=unreal.load_asset('/Game/NeonRequiem/Materials/M_NR_SimplePBR')
    for n,(bc,me,ro,em,es) in PAL.items():
        p=MAT+'/'+n
        if unreal.EditorAssetLibrary.does_asset_exist(p): continue
        mi=at.create_asset(n,MAT,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi,master)
        mel.set_material_instance_vector_parameter_value(mi,'BaseColor',unreal.LinearColor(*bc,1))
        mel.set_material_instance_scalar_parameter_value(mi,'Metallic',me)
        mel.set_material_instance_scalar_parameter_value(mi,'Roughness',ro)
        mel.set_material_instance_vector_parameter_value(mi,'Emissive',unreal.LinearColor(*em,1))
        mel.set_material_instance_scalar_parameter_value(mi,'EmissiveStrength',es)
        unreal.EditorAssetLibrary.save_asset(p)
def import_files(paths,sub):
    tasks=[]
    for f in paths:
        t=unreal.AssetImportTask(); t.filename=f; t.destination_path=DEST+'/'+sub; t.automated=True; t.replace_existing=True; t.save=True
        o=unreal.FbxImportUI(); o.import_materials=False; o.import_textures=False; o.import_mesh=True; o.import_as_skeletal=False
        o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
        o.static_mesh_import_data.combine_meshes=True; o.static_mesh_import_data.generate_lightmap_u_vs=True
        t.options=o; tasks.append(t)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    return [str(p) for t in tasks for p in t.imported_object_paths]
def assign(paths):
    out={}
    for p in paths:
        sm=unreal.load_asset(p.split('.')[0])
        lst=list(sm.get_editor_property('static_materials'))
        for sl in lst:
            mp=MAT+'/'+str(sl.get_editor_property('material_slot_name'))
            if unreal.EditorAssetLibrary.does_asset_exist(mp): sl.set_editor_property('material_interface',unreal.load_asset(mp))
        sm.modify(); sm.set_editor_property('static_materials',lst)
        # simple collision that follows the shape
        bs=sm.get_editor_property('body_setup')
        if bs: bs.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        unreal.EditorAssetLibrary.save_asset(p.split('.')[0])
        out[sm.get_name()]=[sm.get_num_triangles(0) if sm.get_num_lods() else 0, sum(1 for s in lst if s.get_editor_property('material_interface'))]
    return out
def swap(mapping,folder):
    """mapping: old mesh name -> new mesh name. Every placed actor and every component using the old mesh takes the new one."""
    done={}
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm=c.static_mesh
            if sm and sm.get_name() in mapping and 'tripo' in sm.get_path_name().lower():
                new=unreal.load_asset(DEST+'/'+folder+'/'+mapping[sm.get_name()])
                a.modify(); c.modify(); c.set_static_mesh(new); c.set_editor_property('override_materials',[])
                done[sm.get_name()]=done.get(sm.get_name(),0)+1
    return done

PAL.update({'MI_EN_WetConcrete': ((0.16, 0.16, 0.17), 0.0, 0.25, (0, 0, 0), 0.0), 'MI_EN_Grime': ((0.05, 0.06, 0.05), 0.0, 0.15, (0, 0, 0), 0.0), 'MI_EN_GlowRed': ((0.2, 0.0, 0.0), 0.0, 0.4, (1.0, 0.05, 0.05), 25.0)})
