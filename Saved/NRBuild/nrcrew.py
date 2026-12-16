import unreal
def setup(w):
    p=unreal.GameplayStatics.get_player_pawn(w,0)
    p.set_actor_location(unreal.Vector(2000,-3800,-510),False,True)
    anim=unreal.load_asset('/Game/Characters/Mannequins/Anims/Pistol/MF_Pistol_Idle_ADS')
    crew=list(unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,'/Game/NeonRequiem/Blueprints/BP_NR_StoryNPC.BP_NR_StoryNPC_C')))
    for i,c in enumerate(crew):
        c.set_actor_hidden_in_game(False)
        c.get_component_by_class(unreal.CharacterMovementComponent).set_movement_mode(unreal.MovementMode.MOVE_NONE)
        c.set_actor_location_and_rotation(unreal.Vector(1700+i*200,-2900,-510),unreal.Rotator(roll=0,pitch=0,yaw=-90),False,True)
        c.call_method('Aim At',(p,))
        c.call_method('Show Pistol',(True,))
        c.call_method('Play Pose',(anim,True))
    return [c.get_actor_label() for c in crew]
