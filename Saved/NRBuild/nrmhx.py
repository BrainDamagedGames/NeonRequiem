import unreal,json
from nrmh import *
def stage1x(name,asset=None,auto=True):
    pre,hair,mel,red,conform=CFG[name]
    at=unreal.AssetToolsHelpers.get_asset_tools(); sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    c=unreal.load_asset(P+'/'+(asset or 'MH_'+name)) or at.duplicate_asset('MH_'+name,P,unreal.load_asset('/MetaHumanCharacter/Optional/Presets/'+pre))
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
            p.conform_target_mesh.head_vertices=v; p.conform_target_mesh.head_vertex_indices=i; p.auto_solve=auto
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
