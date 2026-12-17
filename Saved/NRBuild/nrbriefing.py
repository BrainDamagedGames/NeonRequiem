
import unreal, math, nrcine as C
OFF=-90.0
L=unreal.AnimationLibrary
_cache={}
def corr(n):
    if n in _cache: return _cache[n]
    a=C.anim(n); ln=a.get_play_length(); xs=ys=0
    for k in range(5):
        t=ln*k/4
        q=L.get_bone_pose_for_time(a,'pelvis',t,False).rotation
        v=q.rotate_vector(unreal.Vector(0,1,0)); xs+=v.x; ys+=v.y
    ang=math.degrees(math.atan2(ys,xs)); c=90.0-ang
    c=(c+180)%360-180
    if abs(c)<20: c=0.0
    _cache[n]=c; return c
def xform(binding,pos_keys,rot_keys,end):
    tr=binding.add_track(unreal.MovieScene3DTransformTrack); s=tr.add_section(); s.set_range(0,int(end*C.FPS)+1)
    ch=s.get_all_channels()
    for t,(x,y,z) in pos_keys:
        for i,v in enumerate([x,y,z]): ch[i].add_key(C.fr(t),v,interpolation=unreal.MovieSceneKeyInterpolation.AUTO)
    for i in (3,4): ch[i].add_key(C.fr(0),0.0)
    for t,yaw in rot_keys: ch[5].add_key(C.fr(t),yaw,interpolation=unreal.MovieSceneKeyInterpolation.CONSTANT)
def build():
    F=C.FLOOR; END=25.0
    seq=C.new_seq('/Game/NeonRequiem/Cinematics','LS_Prologue_Briefing',END)
    plan={'Crane':((1560,3400),(1560,3015),-90,0.3),'Haas':((1050,3300),(1345,2900),0,1.2),'Sola':((1950,3300),(1655,2900),180,1.5),'Brandt':((1250,2450),(1505,2780),90,0.9)}
    SPEAK={'Sola':(11.5,15.0,'MH_anim_Conversation_05'),'Haas':(15.0,17.5,'MH_anim_Conversation_09'),'Brandt':(17.5,20.5,'MH_anim_Conversation_13')}
    SPD=195.0; ls=2.0; le=2.0
    for n,((sx,sy),(ex,ey),fyaw,t0) in plan.items():
        a=C.actor('CREWMH_'+n); a.set_actor_location(unreal.Vector(sx,sy,F),False,False)
        b=seq.add_possessable(a); bb=seq.add_possessable(a.get_component_by_class(unreal.SkeletalMeshComponent))
        d=math.hypot(ex-sx,ey-sy); t1=t0+d/SPD; wy=math.degrees(math.atan2(ey-sy,ex-sx))
        if n=='Crane':
            clips=[('MH_M_Relaxed_Stand_Idle_Loop',0,t0),('MH_M_Relaxed_Walk_Loop_F',t0,t1),('MH_M_Relaxed_Stand_Idle_Loop',t1,3.0),('MH_anim_Conversation_06',3.0,7.5),('MH_M_Relaxed_Stand_Idle_Loop',7.5,20.5),('MH_anim_Conversation_10',20.5,END)]
        else:
            ts,te,conv=SPEAK[n]
            clips=[('MH_M_Relaxed_Stand_Idle_Loop',0,t0),('MH_M_Relaxed_Walk_Loop_F',t0,t1),('MH_M_Relaxed_Stand_Idle_Loop',t1,t1+0.4),('MH_Leaning_Table_BothHands_Start',t1+0.4,t1+0.4+ls),('MH_Leaning_Table_BothHands_Loop',t1+0.4+ls,ts-le),('MH_Leaning_Table_BothHands_End',ts-le,ts),(conv,ts,te),('MH_Leaning_Table_BothHands_Start',te,te+ls),('MH_Leaning_Table_BothHands_Loop',te+ls,END)]
        C.add_anim_track(seq,bb,[(c,s,e,1) for c,s,e in clips])
        pos=[(0,(sx,sy,F)),(t0,(sx,sy,F)),(t1,(ex,ey,F)),(END,(ex,ey,F))]
        rot=[]
        for c,s,e in clips:
            base=wy if 'Walk' in c or s<t0 else fyaw
            rot.append((s,base+OFF+corr(c)))
        xform(b,pos,rot,END)
    eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for x in eas.get_all_level_actors():
        if x.get_actor_label().startswith('CAM_BRF_'): eas.destroy_actor(x)
    return seq
def cams(seq,shots):
    eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    cut=seq.add_track(unreal.MovieSceneCameraCutTrack)
    for n,t0,t1,p,l,fov in shots:
        loc=unreal.Vector(*p); tgt=unreal.Vector(*l)
        cam=eas.spawn_actor_from_class(unreal.CineCameraActor,loc,unreal.MathLibrary.find_look_at_rotation(loc,tgt)); cam.set_actor_label('CAM_BRF_'+n); cam.set_folder_path('Cinematics/Briefing')
        cc=cam.get_cine_camera_component(); cc.set_field_of_view(fov); cc.set_editor_property('current_aperture',2.8)
        fs=cc.get_editor_property('focus_settings'); fs.set_editor_property('focus_method',unreal.CameraFocusMethod.MANUAL); fs.set_editor_property('manual_focus_distance',(tgt-loc).length()); cc.set_editor_property('focus_settings',fs)
        b=seq.add_possessable(cam); s=cut.add_section(); s.set_range(int(t0*30),int(t1*30)); s.set_camera_binding_id(seq.get_binding_id(b))
    unreal.EditorAssetLibrary.save_loaded_asset(seq)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
