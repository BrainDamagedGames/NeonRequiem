import unreal,os,time
def check(n):
    L=open('G:/NeonRequiem/NeonRequiem/Saved/Logs/NeonRequiem.log',encoding='utf-8',errors='ignore').read().splitlines()
    last=[l[-90:] for l in L if 'MetaHumanCharacterEditor: ' in l][-1:]
    m=unreal.load_asset(f'/Game/NeonRequiem/Characters/MetaHumans/Built/MH_{n}/Body/SKM_MH_{n}_BodyMesh')
    a=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkeletalMeshActor,unreal.Vector(0,0,10000))
    k=a.skeletal_mesh_component; k.set_skeletal_mesh_asset(m)
    z=lambda bn: round(k.get_socket_location(bn).z-10000,1)
    r=(z('ball_l'),z('pelvis'),z('head')); a.destroy_actor()
    saved=None
    if r[0]<5:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
        saved=time.ctime(os.path.getmtime(f'G:/NeonRequiem/NeonRequiem/Content/NeonRequiem/Characters/MetaHumans/Built/MH_{n}/Body/SKM_MH_{n}_BodyMesh.uasset'))
    return [r,saved,last]
