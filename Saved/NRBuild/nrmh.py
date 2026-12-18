import unreal, json
P='/Game/NeonRequiem/Characters/MetaHumans'
D='G:/NeonRequiem/NeonRequiem/ArtSource/MetaHuman/'
CFG={
 'Vesper':('Vivian','WI_Hair_M_SideSweptFringe',0.95,0.0,True),
 'Crane':('Victor','WI_Hair_S_SlickBack',0.9,0.05,True),
 'Brandt':('Walter','WI_Hair_S_SweptUp',0.25,0.0,True),
 'Haas':('Bruce',None,0.6,0.1,True),
 'Quell':('Jelena','WI_Hair_S_PulledBack',0.85,0.05,True),
 'Doc':('Etta','WI_Hair_S_LowPonytail',0.12,0.0,False),
 'Teo':('Jorge','WI_Hair_S_Messy',0.9,0.05,False),
 'MintGuard':('Mateo','WI_Hair_S_BuzzCut',0.8,0.1,False),
 'Lark':('Celeste','WI_Hair_S_PulledBack',0.15,0.3,False),
 'PitBrawler':('Omari',None,0.9,0.0,False),
 'PitBlade':('Trey','WI_Hair_S_Messy',0.85,0.05,False),
 'PitCyborg':('Kelvin','WI_Hair_S_BuzzCut',0.7,0.1,False),
 'PitRookie':('Bo','WI_Hair_S_Messy',0.3,0.2,False),
 'PitDirty':('Lorenzo','WI_Hair_S_SlickBack',0.85,0.05,False),
 'PitChampion':('Orlando',None,0.8,0.05,False),
 'Crowd1':('Zuri','WI_Hair_S_PulledBack',0.95,0.0,False),
 'Crowd2':('Isaiah','WI_Hair_S_Messy',0.9,0.05,False),
 'Crowd3':('Lani','WI_Hair_M_SideSweptFringe',0.5,0.6,False),
 'Crowd4':('Dominic','WI_Hair_S_SlickBack',0.7,0.1,False),
 'Crowd5':('Mikel',None,0.6,0.1,False),
 'Crowd6':('Asha','WI_Hair_S_LowPonytail',0.95,0.0,False),
}
SYM=True
NOLM={'Vesper'}
def stage1(name):
    pre,hair,mel,red,conform=CFG[name]
    at=unreal.AssetToolsHelpers.get_asset_tools(); sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    c=unreal.load_asset(P+'/MH_'+name) or at.duplicate_asset('MH_'+name,P,unreal.load_asset('/MetaHumanCharacter/Optional/Presets/'+pre))
    col=c.internal_collection
    if hair:
        wi=unreal.load_asset('/MetaHumanCharacter/Optional/Grooms/Bindings/Hair/%s.%s'%(hair,hair))
        k=col.try_add_item_from_wardrobe_item('Hair',wi); col.default_instance.set_single_slot_selection('Hair',k)
    else:
        try: col.default_instance.set_single_slot_selection('Hair',unreal.MetaHumanPaletteItemKey())
        except Exception: pass
    ok=None
    if conform:
        H=json.load(open(D+'heads.json'))[name][0]
        ui=unreal.FbxImportUI(); ui.set_editor_property('import_mesh',True); ui.set_editor_property('import_as_skeletal',False); ui.set_editor_property('import_materials',False); ui.set_editor_property('import_textures',False)
        ui.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
        t=unreal.AssetImportTask(); t.filename=D+'%s/SM_%sFaceTarget.fbx'%(name,name); t.destination_path=P+'/Source'; t.automated=True; t.replace_existing=True; t.save=False; t.options=ui
        at.import_asset_tasks([t])
        sm=unreal.load_asset(P+'/Source/SM_%sFaceTarget'%name)
        size,pix=unreal.PromotedFrameUtils.get_promoted_frame_as_pixel_array_from_disk(D+'%s/%s_portrait.png'%(name,name))
        res=sub.track_face_landmarks_from_image(pix,size.x,size.y)
        if isinstance(res,tuple) and len(res)==1: res=res[0]
        v,i,*_=sub.get_mesh_data_for_conforming(sm)
        if sub.is_object_added_for_editing(c): sub.remove_object_to_edit(c)
        sub.try_add_object_to_edit(c)
        try:
            p=unreal.ConformTargetParams(); p.conform_target_mesh.target_parts_type=unreal.TargetPartsType.HEAD_ONLY
            p.conform_target_mesh.head_vertices=v; p.conform_target_mesh.head_vertex_indices=i; p.auto_solve=True
            p.body_conform_solve_settings.pipeline_name='head_only'
            p.body_conform_solve_settings.symmetrical_solve=SYM
            if res and name not in NOLM:
                vi=unreal.MinimalViewInfo(); vi.location=unreal.Vector(H[0]*100,-(H[1]-0.75)*100,(H[2]+0.03)*100); vi.rotation=unreal.Rotator(roll=0,pitch=0,yaw=-90); vi.fov=18.0; vi.aspect_ratio=1.0; vi.projection_mode=unreal.CameraProjectionMode.PERSPECTIVE
                p.curve_tracking_points=res; p.camera_view_info=vi; p.image_size=size
            k=unreal.MetaHumanCharacterTargetMeshKey(); k.head_mesh=sm
            ok=sub.conform_to_target_meshes(c,k,p)
            if ok: sub.commit_face_state(c)
        finally:
            sub.remove_object_to_edit(c)
        return (name,ok,len(res) if res else 0)
    return (name,'preset')
def stage2(name):
    sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    c=unreal.load_asset(P+'/MH_'+name)
    if sub.is_object_added_for_editing(c): sub.remove_object_to_edit(c)
    sub.try_add_object_to_edit(c)
    try:
        rq=unreal.MetaHumanCharacterAutoRiggingRequestParams(); rq.blocking=True; rq.report_progress=False; rq.rig_type=unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
        sub.request_auto_rigging(c,rq)
        tq=unreal.MetaHumanCharacterTextureRequestParams(); tq.blocking=True; tq.report_progress=False
        sub.request_texture_sources(c,tq)
        bp=unreal.MetaHumanCharacterEditorBuildParameters(); bp.pipeline_type=unreal.MetaHumanDefaultPipelineType.OPTIMIZED; bp.pipeline_quality=unreal.MetaHumanQualityLevel.HIGH
        bp.absolute_build_path=P+'/Built'; bp.common_folder_path=P+'/Common'; bp.enable_wardrobe_item_validation=False
        sub.build_meta_human(character=c,params=bp)
    finally:
        sub.remove_object_to_edit(c)
def stage3(name):
    pre,hair,mel,red,conform=CFG[name]
    mel_=unreal.MaterialEditingLibrary
    ar=unreal.AssetRegistryHelpers.get_asset_registry()
    names=[str(a.package_name) for a in ar.get_assets_by_path(P+'/Built/MH_'+name,True)]
    for n in [x for x in names if '/Grooms/MI_' in x and ('Hair' in x)]:
        mi=unreal.load_asset(n); sc=[str(s) for s in mel_.get_scalar_parameter_names(mi)]
        for pn,val in (('hairMelanin',mel),('hairRedness',red)):
            if pn in sc: mel_.set_material_instance_scalar_parameter_value(mi,pn,val)
        mel_.update_material_instance(mi)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    return [x.split('/')[-1] for x in names if 'BP_' in x]
