import unreal, nrmh
P='/Game/NeonRequiem/Characters/MetaHumans'
EAL=unreal.EditorAssetLibrary
def fresh(name):
    pre=nrmh.CFG[name][0]
    old=unreal.load_asset(f'{P}/MH_{name}'); ocol=old.internal_collection; oinst=ocol.get_default_instance()
    wanted=[]
    for s in oinst.get_slot_selections():
        slot=str(s.get_editor_property('slot_name'))
        if slot=='Character': continue
        k=s.get_editor_property('selected_item')
        wi=None
        for it in ocol.get_items():
            if ocol.get_item_keys_for_wardrobe_item(it.get_editor_property('wardrobe_item')) and k in ocol.get_item_keys_for_wardrobe_item(it.get_editor_property('wardrobe_item')):
                wi=it.get_editor_property('wardrobe_item'); break
        wanted.append((slot,wi))
    if not EAL.does_asset_exist(f'{P}/Old/MH_{name}_TripoFit'):
        EAL.rename_asset(f'{P}/MH_{name}',f'{P}/Old/MH_{name}_TripoFit')
    c=unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset('MH_'+name,P,unreal.load_asset('/MetaHumanCharacter/Optional/Presets/'+pre))
    col=c.internal_collection; inst=col.get_default_instance(); done=[]
    outfits=[w for s,w in wanted if s=='Outfits']
    for slot,wi in wanted:
        if not wi: continue
        ks=col.get_item_keys_for_wardrobe_item(wi) or []
        if not ks:
            col.try_add_item_from_wardrobe_item(slot,wi); ks=col.get_item_keys_for_wardrobe_item(wi)
        if slot=='Outfits' and len(outfits)>1: inst.try_add_slot_selection(unreal.MetaHumanPipelineSlotSelection(slot_name=slot,selected_item=ks[0]))
        else: inst.set_single_slot_selection(slot,ks[0])
        done.append((slot,wi.get_name()))
    EAL.save_loaded_asset(c)
    return done
