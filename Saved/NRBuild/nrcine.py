import unreal
def world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def seq_actor(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.LevelSequenceActor):
        if label in a.get_name() or label in str(a.get_actor_label() if hasattr(a,'get_actor_label') else ''):
            return a
def pose(label, frame, cam):
    a=seq_actor(label); p=a.get_editor_property("sequence_player")
    p.play(); p.pause()
    p.set_playback_position(unreal.MovieSceneSequencePlaybackParams(frame=unreal.FrameTime(unreal.FrameNumber(frame)),position_type=unreal.MovieScenePositionType.FRAME,update_method=unreal.UpdatePositionMethod.SCRUB))
    for c in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.CineCameraActor):
        if c.get_actor_label()==cam if hasattr(c,'get_actor_label') else False: pass
    cs=[c for c in unreal.GameplayStatics.get_all_actors_of_class(world(), unreal.CineCameraActor) if cam in c.get_name() or (hasattr(c,'get_actor_label') and c.get_actor_label()==cam)]
    c=cs[0]; cc=c.get_cine_camera_component()
    l=cc.get_world_location(); r=cc.get_world_rotation()
    return dict(location=dict(x=l.x,y=l.y,z=l.z),rotation=dict(pitch=r.pitch,yaw=r.yaw,roll=r.roll),fOV=cc.get_editor_property('field_of_view'))
