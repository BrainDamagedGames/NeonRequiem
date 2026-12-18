
import unreal
APE=unreal.AnimPoseExtensions; LOC=unreal.AnimPoseSpaces.LOCAL
OPT=unreal.AnimPoseEvaluationOptions()
FB=['%s_%s'%(f,k) for f in ('thumb','index','middle','ring','pinky') for k in ('01','02','03')]
A='/Game/NeonRequiem/Characters/MetaHumans/Animations/'
def src_rots(name,side):
    p=APE.get_anim_pose_at_frame(unreal.load_asset(A+'Fingers/'+name),0,OPT)
    return {b+'_'+side:APE.get_bone_pose(p,unreal.Name(b+'_'+side),LOC).rotation for b in FB}
def apply(anim_path,rots):
    an=unreal.load_asset(anim_path)
    if not an: return 'missing '+anim_path
    pose=APE.get_anim_pose_at_frame(an,0,OPT)
    nk=unreal.AnimationLibrary.get_num_keys(an)
    c=an.get_editor_property('controller')
    c.open_bracket(unreal.Text('FingerPose'),False)
    for b,rot in rots.items():
        bn=unreal.Name(b)
        own=APE.get_bone_pose(pose,bn,LOC)
        try: c.add_bone_track(bn,False)
        except Exception: pass
        c.set_bone_track_keys(bn,[own.translation]*nk,[rot]*nk,[own.scale3d]*nk,False)
    c.close_bracket(False)
    return unreal.EditorAssetLibrary.save_loaded_asset(an,False)
