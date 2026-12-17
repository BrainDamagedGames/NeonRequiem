
import unreal, math
A='/Game/NeonRequiem/Characters/MetaHumans/Animations/Cine/'
FPS=30
FLOOR=2802.0
def fr(t): return unreal.FrameNumber(int(round(t*FPS)))
def anim(n): return unreal.load_asset(A+n)
def actor(label):
    eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label()==label: return a
def new_seq(path,name,length):
    if unreal.EditorAssetLibrary.does_asset_exist(path+'/'+name): unreal.EditorAssetLibrary.delete_asset(path+'/'+name)
    seq=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,path,unreal.LevelSequence,unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(FPS,1))
    seq.set_tick_resolution(unreal.FrameRate(FPS,1))
    seq.set_playback_start(0); seq.set_playback_end(int(length*FPS))
    return seq
def add_anim_track(seq,body_binding,clips):
    tr=body_binding.add_track(unreal.MovieSceneSkeletalAnimationTrack)
    for a,t0,t1,loop in clips:
        s=tr.add_section(); s.set_range(int(round(t0*FPS)),int(round(t1*FPS)))
        p=s.get_editor_property('params'); p.set_editor_property('animation',anim(a))
        p.set_editor_property('force_custom_mode',False)
        try: p.set_editor_property('swap_root_bone',unreal.SwapRootBone.SWAP_ROOT_BONE_NONE)
        except Exception: pass
        s.set_editor_property('params',p)
        try: s.set_editor_property('force_root_lock',True) if hasattr(s,'force_root_lock') else None
        except Exception: pass
    return tr
def set_root_lock(tr):
    for s in tr.get_sections():
        p=s.get_editor_property('params')
        for k in ['force_root_lock']:
            try: p.set_editor_property(k,True)
            except Exception: pass
        s.set_editor_property('params',p)
def add_xform(binding,keys):
    tr=binding.add_track(unreal.MovieScene3DTransformTrack); s=tr.add_section(); s.set_range(0,int(round(keys[-1][0]*FPS))+1)
    s.set_range_seconds if False else None
    ch=s.get_all_channels()
    for t,(x,y,z),yaw in keys:
        for i,v in enumerate([x,y,z,0.0,0.0,yaw]):
            ch[i].add_key(fr(t),v,interpolation=unreal.MovieSceneKeyInterpolation.AUTO)
    s.set_range(fr(0),fr(10000)) if False else None
    return s
