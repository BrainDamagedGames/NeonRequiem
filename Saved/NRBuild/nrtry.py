import unreal
P='/Game/NeonRequiem/Characters/MetaHumans/'
E=unreal.EditorAssetLibrary
sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
def wardrobe(src):
    ocol=src.internal_collection; oinst=ocol.get_default_instance(); km=[]
    for it in ocol.get_items():
        wi=it.get_editor_property('wardrobe_item')
        if wi:
            for k in (ocol.get_item_keys_for_wardrobe_item(wi) or []): km.append((k,wi))
    out=[]
    for s in oinst.get_slot_selections():
        slot=str(s.get_editor_property('slot_name'))
        if slot=='Character': continue
        wi=next((w for kk,w in km if kk==s.get_editor_property('selected_item')),None)
        if wi and 'DefaultGarment' not in wi.get_name(): out.append((slot,wi))
    return out
def make(name,preset,src_path):
    src=unreal.load_asset(src_path); want=wardrobe(src)
    if E.does_asset_exist(P+'Scratch/'+name): E.delete_asset(P+'Scratch/'+name)
    c=unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset(name,P+'Scratch',unreal.load_asset('/MetaHumanCharacter/Optional/Presets/'+preset))
    col=c.internal_collection; inst=col.get_default_instance()
    outs=[w for s,w in want if s=='Outfits']; first=True
    for slot,wi in want:
        ks=col.get_item_keys_for_wardrobe_item(wi) or []
        if not ks: col.try_add_item_from_wardrobe_item(slot,wi); ks=col.get_item_keys_for_wardrobe_item(wi)
        if slot=='Outfits' and not first: inst.try_add_slot_selection(unreal.MetaHumanPipelineSlotSelection(slot_name=slot,selected_item=ks[0]))
        else: inst.set_single_slot_selection(slot,ks[0])
        if slot=='Outfits': first=False
    E.save_loaded_asset(c)
    return [w.get_name() for s,w in want]
def build(name,path=P+'BuiltScratch'):
    c=unreal.load_asset(P+'Scratch/'+name); sub.try_add_object_to_edit(c)
    try:
        rq=unreal.MetaHumanCharacterAutoRiggingRequestParams(); rq.blocking=True; rq.report_progress=False; rq.rig_type=unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES
        sub.request_auto_rigging(c,rq)
        tq=unreal.MetaHumanCharacterTextureRequestParams(); tq.blocking=True; tq.report_progress=False
        sub.request_texture_sources(c,tq)
        bp=unreal.MetaHumanCharacterEditorBuildParameters(); bp.pipeline_type=unreal.MetaHumanDefaultPipelineType.OPTIMIZED; bp.pipeline_quality=unreal.MetaHumanQualityLevel.HIGH
        bp.absolute_build_path=path; bp.common_folder_path=P+'Common'; bp.enable_wardrobe_item_validation=False
        sub.build_meta_human(character=c,params=bp)
    finally:
        sub.remove_object_to_edit(c)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
