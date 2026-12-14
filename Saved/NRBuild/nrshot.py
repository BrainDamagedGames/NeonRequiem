
import unreal, asyncio, shutil, os
async def shot(call_tool, loc, yaw, pitch=-8, wait=1.2, name=None):
    w=unreal.EditorLevelLibrary.get_game_world()
    pc=unreal.GameplayStatics.get_player_controller(w,0); p=pc.get_controlled_pawn()
    p.set_actor_location(unreal.Vector(*loc), False, True); pc.set_control_rotation(unreal.Rotator(roll=0,pitch=pitch,yaw=yaw))
    await call_tool('InputToolset.InputToolset.ApplyInput', request={'entries':[{'key':{'keyName':'Nine'},'value':{'x':1,'y':0,'z':0}}],'durationSeconds':wait})
    return 'ok'
def quiet(w):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        l=a.get_actor_label()
        if l.startswith('STORY_Trigger'): a.set_actor_enable_collision(False)
        if l.startswith('GUARD_'): a.set_actor_hidden_in_game(True); a.set_actor_enable_collision(False); a.set_actor_tick_enabled(False)
