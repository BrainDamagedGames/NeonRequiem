# Pit fighter blueprints: children of BP_NR_Thug wearing a built MetaHuman, with fight stats.
import unreal
EAL=unreal.EditorAssetLibrary
MH='/Game/NeonRequiem/Characters/MetaHumans/Built/MH_'
PROPMESH={'Blade':'SM_NR_PitBladeWeapon','Chest':'SM_NR_CyborgChestPlate','ShoulderL':'SM_NR_CyborgShoulder','ShoulderR':'SM_NR_CyborgShoulder','ForearmL':'SM_NR_CyborgForearm','ForearmR':'SM_NR_CyborgForearm'}
# kind: (metahuman, hp, punch damage, xp, props)
SPEC={'Rookie':('PitRookie',5.0,0.6,60,[]),'Dirty':('PitDirty',7.0,0.8,80,[]),'Brawler':('PitBrawler',10.0,1.2,120,[]),
      'Blade':('PitBlade',8.0,0.9,150,[]),'Cyborg':('PitCyborg',12.0,1.1,200,['Chest','ShoulderL','ShoulderR','ForearmL','ForearmR']),'Champion':('PitChampion',15.0,1.3,400,[])}
def assets(mh):
    ar=unreal.AssetRegistryHelpers.get_asset_registry(); a={}; c={}
    for x in ar.get_assets_by_path(MH+mh,True):
        n=str(x.asset_name); k=str(x.asset_class_path.asset_name)
        if k in ('GroomAsset','GroomBindingAsset','SkeletalMesh'): a[n]=str(x.package_name)+'.'+n; c[n]=k
    return a,c
def set_look(bp,mh):
    sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L=unreal.SubobjectDataBlueprintFunctionLibrary
    a,cls=assets(mh); meshh=None
    if 'SKM_MH_%s_BodyMesh'%mh not in a: return None
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        # get_object() returns the PARENT's template for inherited components; writing to it re-skins every thug.
        # get_object_for_blueprint() returns this blueprint's own override copy.
        o=L.get_object_for_blueprint(L.get_data(h),bp)
        if not o: continue
        n=o.get_name()
        if n.startswith('CharacterMesh0'): o.set_skeletal_mesh_asset(unreal.load_asset(a['SKM_MH_%s_BodyMesh'%mh])); meshh=h
        elif n.startswith('MH_Face'): o.set_skeletal_mesh_asset(unreal.load_asset(a['SKM_MH_%s_FaceMesh'%mh]))
        elif n.startswith('MH_Outfit'): o.set_skeletal_mesh_asset(unreal.load_asset(a['MH_%s_Outfits'%mh]))
        elif isinstance(o,unreal.GroomComponent):
            slot=n.split('_')[1]; pre=(slot+'_',) if slot!='Beard' else ('Beard_','Goatee_')
            g=[k for k in a if cls[k]=='GroomAsset' and k.startswith(pre)]
            if g and g[0]+'_Binding' in a:
                o.set_editor_property('groom_asset',unreal.load_asset(a[g[0]])); o.set_editor_property('binding_asset',unreal.load_asset(a[g[0]+'_Binding']))
            else:
                o.set_editor_property('groom_asset',None); o.set_editor_property('binding_asset',None)
    return meshh
def make(kind,look_override=None):
    mh,hp,dmg,xp,props=SPEC[kind]
    path='/Game/NeonRequiem/Blueprints/Pit/BP_NR_Pit'+kind
    bp=unreal.load_asset(path)
    if not bp:
        f=unreal.BlueprintFactory(); f.set_editor_property('parent_class',unreal.load_asset('/Game/NeonRequiem/Blueprints/BP_NR_Thug').generated_class())
        bp=unreal.AssetToolsHelpers.get_asset_tools().create_asset('BP_NR_Pit'+kind,'/Game/NeonRequiem/Blueprints/Pit',unreal.Blueprint,f)
    meshh=set_look(bp,look_override or mh)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo=unreal.get_default_object(bp.generated_class())
    for k,v in (('mint_uniform',False),('max_hp',hp),('current_hp',hp),('melee_damage',dmg),('xp_reward',xp),('weapon_drop_chance',0.0)): cdo.set_editor_property(k,v)
    EAL.save_loaded_asset(bp)
    return meshh is not None
