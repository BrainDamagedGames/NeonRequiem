import unreal,math
F='/Game/NeonRequiem/Characters/MetaHumans/Animations/Cine/Facing/'
KNEE=25.0   # wrist rotation (from the bind pose) kept as authored up to here
KEEP=0.25   # share of anything past the knee that is kept
def bend(a,t,s):
    pz=unreal.AnimPoseExtensions.get_anim_pose_at_time(a,t,unreal.AnimPoseEvaluationOptions())
    g=lambda b: unreal.AnimPoseExtensions.get_bone_pose(pz,b,unreal.AnimPoseSpaces.WORLD).translation
    f=(g('hand_'+s)-g('lowerarm_'+s)).normal(); h=(g('middle_metacarpal_'+s)-g('hand_'+s)).normal()
    return math.degrees(math.acos(max(-1,min(1,f.dot(h)))))
def max_bend(a):
    L=a.get_play_length(); return [round(max(bend(a,L*i/24,s) for i in range(24))) for s in 'lr']
def soften(path):
    a=unreal.load_asset(path)
    before=max_bend(a)
    ref=unreal.AnimPoseExtensions.get_reference_pose(a.get_editor_property('skeleton'))
    n=unreal.AnimationLibrary.get_num_frames(a); L=a.get_play_length()
    poses=[unreal.AnimPoseExtensions.get_anim_pose_at_time(a,min(L,f*L/max(n,1)),unreal.AnimPoseEvaluationOptions()) for f in range(n+1)]
    c=a.get_editor_property('controller'); c.open_bracket(unreal.Text('Soften wrists'))
    for s in 'lr':
        bone='hand_'+s
        rq=unreal.AnimPoseExtensions.get_bone_pose(ref,bone,unreal.AnimPoseSpaces.LOCAL).rotation
        pos=[];rot=[];scl=[]
        for pz in poses:
            t=unreal.AnimPoseExtensions.get_bone_pose(pz,bone,unreal.AnimPoseSpaces.LOCAL)
            d=rq.inversed().multiply(t.rotation); d.normalize()
            ang=math.degrees(d.get_angle())
            if ang>180: ang=360-ang
            if ang>KNEE:
                want=KNEE+(ang-KNEE)*KEEP
                d=unreal.Quat.IDENTITY.slerp_quat(d,want/ang) if hasattr(unreal.Quat.IDENTITY,'slerp_quat') else d
            q=rq.multiply(d); q.normalize()
            pos.append(t.translation); rot.append(q); scl.append(t.scale3d)
        c.set_bone_track_keys(bone,pos,rot,scl)
    c.close_bracket()
    unreal.EditorAssetLibrary.save_asset(path)
    return [a.get_name(),before,max_bend(a)]
