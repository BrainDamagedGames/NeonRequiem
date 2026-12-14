
import unreal, math
E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ROOTS=['/Game/CyberpunkIndustries','/Game/LowerSector_Mod','/Game/Office_Pack_Vol_1','/Game/Sci_Fi_Light','/Game/NeonRequiem/Meshes']
_cache={}
def mesh(name):
    if name in _cache: return _cache[name]
    for r in ROOTS:
        for a in unreal.EditorAssetLibrary.list_assets(r, True, False):
            if a.split('.')[-1]==name:
                _cache[name]=unreal.load_asset(a); return _cache[name]
    raise Exception('mesh not found '+name)
def dims(name, scale=1.0):
    b=mesh(name).get_bounding_box(); s=(b.max-b.min)*scale; return (s.x,s.y,s.z)
def put(name, x, y, z, yaw=0.0, scale=1.0, label=None, folder='SableBay/Dress', tags=None, sx=None, sy=None, sz=None, collide=True):
    """Place so the rotated bounds' bottom-center lands at (x,y,z)."""
    m=mesh(name); b=m.get_bounding_box()
    S=(sx or scale, sy or scale, sz or scale)
    cx=(b.min.x+b.max.x)/2*S[0]; cy=(b.min.y+b.max.y)/2*S[1]; bz=b.min.z*S[2]
    r=math.radians(yaw); ox=cx*math.cos(r)-cy*math.sin(r); oy=cx*math.sin(r)+cy*math.cos(r)
    a=E.spawn_actor_from_object(m, unreal.Vector(x-ox, y-oy, z-bz), unreal.Rotator(roll=0,pitch=0,yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(*S))
    if label: a.set_actor_label(label)
    a.set_folder_path(folder)
    if tags: a.tags=tags
    if not collide: a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return a
def clear(prefix):
    n=0
    for a in E.get_all_level_actors():
        if a.get_actor_label().startswith(prefix): E.destroy_actor(a); n+=1
    return n
