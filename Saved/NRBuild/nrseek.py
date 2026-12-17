
import unreal
def seek(t):
    pw=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    acts=unreal.GameplayStatics.get_all_actors_of_class(pw,unreal.LevelSequenceActor)
    if acts: pl=acts[-1].sequence_player
    else:
        pl,_=unreal.LevelSequencePlayer.create_level_sequence_player(pw,unreal.load_asset('/Game/NeonRequiem/Cinematics/LS_Prologue_Briefing'),unreal.MovieSceneSequencePlaybackSettings()); pl.play(); pl.pause()
    pp=unreal.MovieSceneSequencePlaybackParams(); pp.set_editor_property('position_type',unreal.MovieScenePositionType.FRAME); pp.set_editor_property('update_method',unreal.UpdatePositionMethod.JUMP); pp.set_editor_property('frame',unreal.FrameTime(unreal.FrameNumber(int(t*30)))); pl.set_playback_position(pp)
