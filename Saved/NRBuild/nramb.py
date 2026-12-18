import unreal,math
import nrseq as q
WALK='/Game/NeonRequiem/Characters/MetaHumans/Animations/Cine/MH_M_Relaxed_Walk_Loop_F'
SPEED=195.0  # cm/s, the walk clip's own root speed
LIN=unreal.MovieSceneKeyInterpolation.LINEAR
def new_seq(name,frames):
    path='/Game/NeonRequiem/Cinematics/'+name
    if unreal.EditorAssetLibrary.does_asset_exist(path): unreal.EditorAssetLibrary.delete_asset(path)
    s=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,'/Game/NeonRequiem/Cinematics',unreal.LevelSequence,unreal.LevelSequenceFactoryNew())
    s.set_display_rate(unreal.FrameRate(30,1)); s.set_playback_start(0); s.set_playback_end(frames)
    return s
def bind(s,label):
    a=q.ed_actor(label); ab=s.add_possessable(a)
    body=[c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body'][0]
    cb=s.add_possessable(body); cb.set_parent(ab)
    return a,ab,cb
def path_track(b,keys,end):
    """keys: list of (frame,x,y,z,yaw); linear between keys."""
    q.clear_track(b,unreal.MovieScene3DTransformTrack)
    t=b.add_track(unreal.MovieScene3DTransformTrack); sec=t.add_section(); sec.set_range(0,end+1)
    ch=sec.get_all_channels()
    for f,x,y,z,yaw in keys:
        for c,v in ((ch[0],x),(ch[1],y),(ch[2],z),(ch[5],yaw)):
            c.add_key(unreal.FrameNumber(f),v,0.0,unreal.MovieSceneTimeUnit.DISPLAY_RATE,LIN)
    for c,v in ((ch[3],0.0),(ch[4],0.0),(ch[6],1.0),(ch[7],1.0),(ch[8],1.0)): c.set_default(v)
def walk_frames(a,b):
    return int(round(math.dist(a,b)/SPEED*30))
def face_yaw(dx,dy):
    # these MetaHuman blueprints face along actor +Y, so world heading = yaw + 90
    return math.degrees(math.atan2(dy,dx))-90.0
