import unreal,sys
E=unreal.EditorAssetLibrary
B='/Game/NeonRequiem/Characters/MetaHumans/Built/MH_Vesper/'
V='/Game/NeonRequiem/Characters/MetaHumans/Outfits/Vesper/MI_VV_'
sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); Lb=unreal.SubobjectDataBlueprintFunctionLibrary
def comps(bp):
    d={}
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o=Lb.get_object(Lb.get_data(h))
        if o: d[o.get_name().replace('_GEN_VARIABLE','')]=o
    return d
def classify(m):
    b=m.get_bounds(); lo=b.origin.z-b.box_extent.z; hi=b.origin.z+b.box_extent.z; w=b.box_extent.x*2
    mats=[x.material_interface.get_name() if x.material_interface else '' for x in m.materials]
    if any('Glove' in x for x in mats) or (w>90 and hi<115): return 'Glove'
    if any('Shirt' in x for x in mats) or w<40: return 'Shirt'
    if lo<10: return 'Boot'
    if hi<112: return 'Pants'
    if w>70: return 'Jacket'
    return 'Shoulder'
def rewire():
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
    src=comps(unreal.load_asset(B+'BP_MH_Vesper'))
    outs=[(k,o.get_skeletal_mesh_asset()) for k,o in src.items() if k.startswith('SkeletalMesh') and o.get_skeletal_mesh_asset()]
    res=[]
    for k,m in outs:
        n=classify(m); new=[]
        for x in m.get_editor_property('materials'):
            x.set_editor_property('material_interface',unreal.load_asset(V+n)); new.append(x)
        m.set_editor_property('materials',new); E.save_loaded_asset(m); res.append((m.get_name(),n))
    bp=unreal.load_asset('/Game/NeonRequiem/Blueprints/BP_Vesper'); dst=comps(bp)
    dst['CharacterMesh0'].set_skeletal_mesh_asset(unreal.load_asset(B+'Body/SKM_MH_Vesper_BodyMesh'))
    dst['MH_Face'].set_skeletal_mesh_asset(unreal.load_asset(B+'Face/SKM_MH_Vesper_FaceMesh'))
    slots=sorted([k for k in dst if k.startswith('MH_MH_Vesper_Outfits')])
    for k,(sk,m) in zip(slots,outs): dst[k].set_skeletal_mesh_asset(m)
    for g in ['Hair','Eyebrows','Eyelashes']:
        d=dst['MH_'+g]; s=src[g]
        d.set_editor_property('groom_asset',s.groom_asset); d.set_editor_property('binding_asset',s.binding_asset); d.set_editor_property('override_materials',list(s.get_editor_property('override_materials')))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp); E.save_loaded_asset(bp)
    sys.path.append('G:/NeonRequiem/NeonRequiem/Saved/NRBuild'); import nrmh
    nrmh.CFG['Vesper']=('Vivian','WI_Hair_M_BobStraight',1.0,0.0,True); nrmh.stage3('Vesper')
    face_tone()
    return res

def face_tone(c=(0.75,0.72,0.66)):
    # MetaHuman synthesises the face lighter than the body; this multiplier matches the face to the body tone. Re-run after every Vesper rebuild.
    ME=unreal.MaterialEditingLibrary
    F=B+'Face/Materials/'
    for n in ['MI_Face_Skin_Baked_LOD1_VT','MI_Face_Skin_Baked_LOD3_VT','MI_Face_Skin_Baked_LOD5to7_VT']:
        mi=unreal.load_asset(F+n); ME.set_material_instance_vector_parameter_value(mi,'Basecolor Global Multiply Post-Bake',unreal.LinearColor(*c,1)); ME.update_material_instance(mi); E.save_loaded_asset(mi)
