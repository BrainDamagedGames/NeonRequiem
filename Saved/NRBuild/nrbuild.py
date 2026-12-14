
import unreal
EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE=unreal.load_asset('/Engine/BasicShapes/Cube')
CYL=unreal.load_asset('/Engine/BasicShapes/Cylinder')
PLANE=unreal.load_asset('/Engine/BasicShapes/Plane')
M={'wet':unreal.load_asset('/Game/NeonRequiem/Materials/MI_WetConcrete'),'metal':unreal.load_asset('/Game/NeonRequiem/Materials/M_DarkMetal'),
   'cyan':unreal.load_asset('/Game/NeonRequiem/Materials/MI_Neon_Cyan'),'magenta':unreal.load_asset('/Game/NeonRequiem/Materials/MI_Neon_Magenta'),
   'yellow':unreal.load_asset('/Game/NeonRequiem/Materials/MI_Neon_Yellow'),'red':unreal.load_asset('/Game/NeonRequiem/Materials/MI_Neon_Red'),
   'purple':unreal.load_asset('/Game/NeonRequiem/Materials/MI_Neon_Purple'),'green':unreal.load_asset('/Game/NeonRequiem/Materials/MI_Neon_Green')}
def clear(prefix):
    n=0
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith(prefix): EAS.destroy_actor(a); n+=1
    return n
def box(label, mn, mx, mat='wet', folder=None, collide=True):
    # axis-aligned box from min corner to max corner (cm)
    c=unreal.Vector((mn[0]+mx[0])/2,(mn[1]+mx[1])/2,(mn[2]+mx[2])/2)
    s=unreal.Vector(abs(mx[0]-mn[0])/100.0, abs(mx[1]-mn[1])/100.0, abs(mx[2]-mn[2])/100.0)
    a=EAS.spawn_actor_from_object(CUBE, c)
    a.set_actor_scale3d(s); a.set_actor_label(label)
    comp=a.static_mesh_component; comp.set_material(0, M.get(mat, mat) if isinstance(mat,str) else mat)
    if not collide: comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    if folder: a.set_folder_path(folder)
    return a
def light(label, loc, color, intensity=60.0, radius=1200.0, folder=None):
    a=EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*loc))
    a.set_actor_label(label); c=a.point_light_component
    c.set_intensity(intensity); c.set_light_color(unreal.LinearColor(*color)); c.set_attenuation_radius(radius); c.set_cast_shadows(False)
    if folder: a.set_folder_path(folder)
    return a
def wall_with_door(label, axis, fixed, a0, a1, z0, z1, thick, door=None, mat='metal', folder=None):
    # wall along X (axis='x') at y=fixed or along Y at x=fixed; door=(start,end,height) along the axis
    out=[]
    segs=[(a0,a1)] if not door else [(a0,door[0]),(door[1],a1)]
    for i,(s,e) in enumerate(segs):
        if e-s<1: continue
        if axis=='x': out.append(box(f'{label}_{i}',(s,fixed-thick/2,z0),(e,fixed+thick/2,z1),mat,folder))
        else: out.append(box(f'{label}_{i}',(fixed-thick/2,s,z0),(fixed+thick/2,e,z1),mat,folder))
    if door and z1-(z0+door[2])>1:
        s,e=door[0],door[1]
        if axis=='x': out.append(box(f'{label}_top',(s,fixed-thick/2,z0+door[2]),(e,fixed+thick/2,z1),mat,folder))
        else: out.append(box(f'{label}_top',(fixed-thick/2,s,z0+door[2]),(fixed+thick/2,e,z1),mat,folder))
    return out
