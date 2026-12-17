import unreal
C=unreal.LinearColor
def post():
    mel=unreal.MaterialEditingLibrary
    B='/Game/NeonRequiem/Characters/MetaHumans/Built/MH_Vesper/'
    M='/Game/Fab/MetaHuman/CP_TacticalTechwear/Materials/'
    D='/Game/NeonRequiem/Characters/MetaHumans/Outfits/Vesper/MI_VV_'
    ar=unreal.AssetRegistryHelpers.get_asset_registry()
    byname={'M_Shirt_Inst':'Shirt','M_Hair':'Hair','M_Glove_Inst':'Glove'}
    fallback={83:'Pants',127:'Jacket',33:'Boot',132:'Shoulder'}
    for a in ar.get_assets_by_path(B+'Clothing',True):
        if str(a.asset_class_path.asset_name)!='SkeletalMesh': continue
        m=a.get_asset(); s=list(m.get_editor_property('materials')); cur=s[0].get_editor_property('material_interface').get_name()
        if cur in byname: k=byname[cur]
        elif cur.startswith('MI_VV_'): continue
        else:
            b=m.get_bounds(); z=round(b.origin.z); e=b.box_extent.z
            k='Pants' if 60<z<100 else 'Boot' if z<60 else ('Jacket' if e>15 else 'Shoulder')
        s[0].set_editor_property('material_interface',unreal.load_asset(D+k)); m.set_editor_property('materials',s)
    for a in ar.get_assets_by_path(B+'Grooms',True):
        n=str(a.package_name)
        if '/MI_WI_Hair' not in n: continue
        mi=unreal.load_asset(n)
        for k,v in (('hairMelanin',1.0),('hairRedness',0.0),('Ombre',1.0),('OmbreShift',0.55),('OmbreContrast',0.8),('OmbreIntensity',0.85),('OmbreMelanin',0.0),('OmbreRedness',0.0)): mel.set_material_instance_scalar_parameter_value(mi,k,v)
        mel.set_material_instance_vector_parameter_value(mi,'OmbrehairDye',C(0.2,0.0,0.65,1))
        mel.update_material_instance(mi)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)

