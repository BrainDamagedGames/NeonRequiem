import unreal
EAL=unreal.EditorAssetLibrary; L=unreal.AnimationLibrary
C='/Game/NeonRequiem/Characters/MetaHumans/Animations/Cine'
B='/Game/NeonRequiem/Characters/MetaHumans/Built'
RIG={'SK_Mannequin':('/Game/NeonRequiem/Characters/Retarget/Packs/RTG_UE5_to_MetaHuman','/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple'),
     'UE4_Mannequin_Skeleton':('/Game/NeonRequiem/Characters/Retarget/Packs/RTG_UE4_to_MetaHuman',None),
     'SK_UEFN_Mannequin':('/Game/MetaHumans/Common/Common/Rigs/RTG_UEFN_to_Metahuman_nrw','/Game/Characters/UEFN_Mannequin/Meshes/SKM_UEFN_Mannequin')}
def sources():
    ar=unreal.AssetRegistryHelpers.get_asset_registry()
    cine=[str(a.asset_name) for a in ar.get_assets_by_path(C,False) if str(a.asset_class_path.asset_name)=='AnimSequence']
    src={}
    for a in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath('/Script/Engine','AnimSequence')],package_paths=['/Game'],recursive_paths=True)):
        p=str(a.package_name)
        if '/NeonRequiem/' not in p: src.setdefault(str(a.asset_name),p)
    out={}
    for n in cine:
        base=n[4:] if n.startswith('MHC_') else n[3:]
        if base in src: out[n]=src[base]
    return out
def src_mesh(sk_name,rtg):
    if RIG[sk_name][1]: return unreal.load_asset(RIG[sk_name][1])
    c=unreal.IKRetargeterController.get_controller(unreal.load_asset(rtg))
    return unreal.IKRigController.get_controller(c.get_ik_rig(unreal.RetargetSourceOrTarget.SOURCE)).get_skeletal_mesh()
def do(name):
    tm=unreal.load_asset(f'{B}/MH_{name}/Body/SKM_MH_{name}_BodyMesh')
    D=f'{C}/{name}'
    groups={}
    for n,p in sources().items():
        sk=unreal.load_asset(p).get_editor_property('skeleton').get_name(); groups.setdefault(sk,[]).append((n,p))
    made=[]
    for sk,items in groups.items():
        rtg=RIG[sk][0]
        res=unreal.IKRetargetBatchOperation.duplicate_and_retarget(assets_to_retarget=[EAL.find_asset_data(p) for n,p in items],source_mesh=src_mesh(sk,rtg),target_mesh=tm,ik_retarget_asset=unreal.load_asset(rtg),search='',replace='',prefix='TMPRT_',suffix='',include_referenced_assets=False)
        lookup={p.split('/')[-1]:n for n,p in items}
        for r in res:
            n=lookup[str(r.asset_name)[6:]]; dst=f'{D}/{n}'
            if EAL.does_asset_exist(dst): EAL.delete_asset(dst)
            EAL.rename_asset(str(r.package_name),dst)
            a=unreal.load_asset(dst); old=unreal.load_asset(f'{C}/{n}')
            for prop in ('enable_root_motion','force_root_lock'):
                try: a.set_editor_property(prop,old.get_editor_property(prop))
                except Exception: pass
            made.append((n,round(L.get_bone_pose_for_time(a,'pelvis',0,False).translation.z)))
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
    return made
