import unreal,math
C='/Game/NeonRequiem/Characters/MetaHumans/Animations/Cine/'
F='/Game/NeonRequiem/Characters/MetaHumans/Animations/Cine/Facing/'
def facing(a,t):
    pz=unreal.AnimPoseExtensions.get_anim_pose_at_time(a,t,unreal.AnimPoseEvaluationOptions())
    g=lambda b: unreal.AnimPoseExtensions.get_bone_pose(pz,b,unreal.AnimPoseSpaces.WORLD).translation
    d=g('clavicle_l')-g('clavicle_r'); pe=g('pelvis')
    return math.degrees(math.atan2(d.y,d.x)), pe
def fix(name):
    src=unreal.load_asset(C+name)
    L=src.get_play_length()
    # average facing over the clip (circular mean), so the talk faces forward on average
    sx=sy=0; px=py=0; N=8
    for i in range(N):
        y,pe=facing(src,L*i/N); sx+=math.cos(math.radians(y)); sy+=math.sin(math.radians(y)); px+=pe.x; py+=pe.y
    delta=-math.degrees(math.atan2(sy,sx))
    path=F+name+'_F'
    if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
    a=unreal.EditorAssetLibrary.duplicate_asset(C+name,path)
    n=unreal.AnimationLibrary.get_num_frames(a)
    q=unreal.Quat(); q=unreal.Rotator(0,0,delta).quaternion() if False else unreal.MathLibrary.quat_make_from_euler(unreal.Vector(0,0,delta))
    pos=[];rot=[];scl=[]
    for f in range(n+1):
        t=min(L, f*L/max(n,1))
        pz=unreal.AnimPoseExtensions.get_anim_pose_at_time(src,t,unreal.AnimPoseEvaluationOptions())
        r=unreal.AnimPoseExtensions.get_bone_pose(pz,'root',unreal.AnimPoseSpaces.LOCAL)
        p=q.rotate_vector(r.translation)
        pos.append(p); rot.append(q*r.rotation); scl.append(r.scale3d)
    c=a.get_editor_property('controller')
    c.open_bracket(unreal.Text('Face forward'))
    c.set_bone_track_keys('root',pos,rot,scl)
    c.close_bracket()
    # recentre: pelvis average should sit over the root
    y0,_=facing(a,0)
    unreal.EditorAssetLibrary.save_asset(path)
    return [name, round(delta,1), round(y0,1)]
