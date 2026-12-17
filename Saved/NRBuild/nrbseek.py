import unreal
def seek(t):
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    pl=unreal.GameplayStatics.get_all_actors_with_tag(w,'Betrayal')[0].sequence_player
    pp=unreal.MovieSceneSequencePlaybackParams(); pp.set_editor_property('position_type',unreal.MovieScenePositionType.FRAME); pp.set_editor_property('update_method',unreal.UpdatePositionMethod.JUMP); pp.set_editor_property('frame',unreal.FrameTime(unreal.FrameNumber(int(t*30)))); pl.set_playback_position(pp)
