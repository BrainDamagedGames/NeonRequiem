import unreal,math
F='/Game/NeonRequiem/Characters/MetaHumans/Animations/Cine/Facing/'
IDLE=F+'MH_M_Relaxed_Stand_Idle_Loop_F'
def conv(n): return F+'MH_anim_Conversation_%s_F'%n
EASE=8  # frames of blend between clips
def ed_actor(label):
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label()==label: return a
def clear_track(b, cls):
    for t in list(b.get_tracks()):
        if isinstance(t,cls): b.remove_track(t)
def anim_track(b, clips, offset=0.0):
    """clips: list of (start,end,asset). Neighbouring clips overlap by EASE frames and cross-fade."""
    clear_track(b, unreal.MovieSceneSkeletalAnimationTrack)
    t=b.add_track(unreal.MovieSceneSkeletalAnimationTrack)
    tick=24000//30
    for i,(s,e,asset) in enumerate(clips):
        sec=t.add_section()
        s2=s-(EASE//2 if i>0 else 0); e2=e+(EASE//2 if i<len(clips)-1 else 0)
        sec.set_range(s2,e2)
        p=sec.get_editor_property('params')
        p.set_editor_property('animation', unreal.load_asset(asset))
        if 'Idle' in asset and offset:
            p.set_editor_property('first_loop_start_frame_offset', unreal.FrameNumber(int(offset*24000)))
        sec.set_editor_property('params',p)
        if i>0: sec.set_ease_in_duration(EASE)
        if i<len(clips)-1: sec.set_ease_out_duration(EASE)
        sec.set_row_index(i%2)
    return t
def hold_transform(b, loc, yaw, end):
    clear_track(b, unreal.MovieScene3DTransformTrack)
    t=b.add_track(unreal.MovieScene3DTransformTrack); sec=t.add_section(); sec.set_range(0,end+1)
    ch=sec.get_all_channels()
    vals=[loc.x,loc.y,loc.z,0.0,0.0,yaw,1.0,1.0,1.0]
    for c,v in zip(ch,vals): c.set_default(v)
