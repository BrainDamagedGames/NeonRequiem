import unreal
def w(): return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def d():
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(w(),unreal.Actor) if a.get_class().get_name()=='BP_NR_PrologueDirector_C'][0]
def hud():
    p=unreal.GameplayStatics.get_player_pawn(w(),0); h=p.get_editor_property('HUD Widget')
    return {k:str(h.get_editor_property(k).get_text()) for k in ['SubtitleLabel','PromptLabel','TitleCard','ObjectiveLabel']}
def state():
    x=d(); p=unreal.GameplayStatics.get_player_pawn(w(),0); pc=unreal.GameplayStatics.get_player_controller(w(),0)
    vt=pc.get_view_target()
    return dict(active=x.get_editor_property('Cine Active'),idx=x.get_editor_property('Cine Index'),kind=x.get_editor_property('Cine Kind'),t=round(unreal.GameplayStatics.get_time_seconds(w())-x.get_editor_property('Cine Start'),1),pawn_hidden=p.get_editor_property('hidden'),view=vt.get_name() if vt else None,pawnloc=[round(v) for v in (p.get_actor_location().x,p.get_actor_location().y,p.get_actor_location().z)],hud=hud())
