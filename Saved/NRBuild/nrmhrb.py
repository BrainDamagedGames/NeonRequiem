import unreal, nrmh
P='/Game/NeonRequiem/Characters/MetaHumans'
EAL=unreal.EditorAssetLibrary
sub=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
def prep(name,face=False):
    pre=nrmh.CFG[name][0]
    oldp=f'{P}/Old/MH_{name}_TripoFit'
    if EAL.does_asset_exist(oldp):
        if EAL.does_asset_exist(f'{P}/MH_{name}'): EAL.delete_asset(f'{P}/MH_{name}')
    else:
        EAL.rename_asset(f'{P}/MH_{name}',oldp)
    old=unreal.load_asset(oldp); ocol=old.internal_collection; oinst=ocol.get_default_instance()
    keymap=[]
    for it in ocol.get_items():
        wi=it.get_editor_property('wardrobe_item')
        if wi:
            for k in (ocol.get_item_keys_for_wardrobe_item(wi) or []): keymap.append((k,wi))
    wanted=[]
    for s in oinst.get_slot_selections():
        slot=str(s.get_editor_property('slot_name'))
        if slot=='Character': continue
        k=s.get_editor_property('selected_item')
        wi=next((w for kk,w in keymap if kk==k),None)
        wanted.append((slot,wi))
    sub.try_add_object_to_edit(old)
    co=sub.get_face_model_coefficients(old)
    sk=old.get_editor_property('skin_settings'); ey=old.get_editor_property('eyes_settings'); mk=old.get_editor_property('makeup_settings'); hm=old.get_editor_property('head_model_settings')
    sub.remove_object_to_edit(old)
    c=unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset('MH_'+name,P,unreal.load_asset('/MetaHumanCharacter/Optional/Presets/'+pre))
    col=c.internal_collection; inst=col.get_default_instance(); done=[]
    nout=len([1 for s,w in wanted if s=='Outfits'])
    for slot,wi in wanted:
        if not wi: continue
        ks=col.get_item_keys_for_wardrobe_item(wi) or []
        if not ks:
            col.try_add_item_from_wardrobe_item(slot,wi); ks=col.get_item_keys_for_wardrobe_item(wi)
        if slot=='Outfits' and nout>1: inst.try_add_slot_selection(unreal.MetaHumanPipelineSlotSelection(slot_name=slot,selected_item=ks[0]))
        else: inst.set_single_slot_selection(slot,ks[0])
        done.append((slot,wi.get_name()))
    sub.try_add_object_to_edit(c)
    try:
        if face: sub.set_face_model_coefficients(c,co); sub.commit_face_state(c)
        sub.commit_skin_settings(c,sk); sub.commit_eyes_settings(c,ey); sub.commit_makeup_settings(c,mk); sub.commit_head_model_settings(c,hm)
        ok=max(abs(a-b) for a,b in zip(co,sub.get_face_model_coefficients(c)))>0.001
    finally:
        sub.remove_object_to_edit(c)
    EAL.save_loaded_asset(c)
    return (name,len(co),ok,done)
