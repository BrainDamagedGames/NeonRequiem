# Swaps the Blender stand-in towers for Laya Designs Cyberpunk City buildings, keeping each placement.
# Each swapped actor is tagged 'PackSwap' plus 'Orig=<old mesh path>' so revert() puts the old tower back.
import unreal, random
PACK='/Game/Cyberpunk_City/Meshes/Background_buildings/'
CHOICES=['SM_building_04','SM_building_05','SM_building_06','SM_building_07','SM_building_09','SM_building_10','SM_building_11','SM_building_12']
WEIGHT=[3,3,3,2,2,2,2,1]
MINT=unreal.Vector(1600,2600,0)
es=lambda: unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

def is_tower(a):
    if not isinstance(a,unreal.StaticMeshActor): return False
    m=a.static_mesh_component.static_mesh
    return bool(m) and m.get_name().startswith(('SM_NR_Tower','SM_NR_HeroTower')) and m.get_name()!='SM_NR_TowerFacade'

def half(sm):
    b=sm.get_bounding_box(); return (b.max.x-b.min.x)/2,(b.max.y-b.min.y)/2,b

def swap(radius=30000,seed=5):
    r=random.Random(seed); n=0
    for a in es().get_all_level_actors():
        if not is_tower(a): continue
        loc=a.get_actor_location()
        if (unreal.Vector(loc.x,loc.y,0)-MINT).length()>radius: continue
        c=a.static_mesh_component; old=c.static_mesh; s=a.get_actor_scale3d()
        hx,hy,_=half(old); tx,ty=hx*s.x,hy*s.y          # footprint to fill, in the actor's own axes
        name=r.choices(CHOICES,WEIGHT)[0]; new=unreal.load_asset(PACK+name)
        px,py,b=half(new)
        k=min(tx/px,ty/py)                              # uniform scale: keep the pack building's proportions
        # centre the pack building's footprint on the old one (some pack meshes are off-centre)
        off=unreal.Vector(-(b.min.x+b.max.x)/2*k,-(b.min.y+b.max.y)/2*k,-b.min.z*k)
        a.tags=[t for t in a.tags if not str(t).startswith(('PackSwap','Orig='))]+[unreal.Name('PackSwap'),unreal.Name('Orig='+old.get_path_name().split('.')[0]),unreal.Name('OrigScale=%.4f,%.4f,%.4f'%(s.x,s.y,s.z)),unreal.Name('OrigLoc=%.1f,%.1f,%.1f'%(loc.x,loc.y,loc.z))]
        c.set_editor_property('override_materials',[])
        c.set_static_mesh(new)
        a.set_actor_scale3d(unreal.Vector(k,k,k))
        a.set_actor_location(loc+unreal.MathLibrary.greater_greater_vector_rotator(off,a.get_actor_rotation()),False,False)
        n+=1
    return n

def revert():
    n=0
    for a in es().get_all_level_actors():
        if not a.actor_has_tag('PackSwap'): continue
        t={str(x).split('=')[0]:str(x).split('=',1)[1] for x in a.tags if '=' in str(x)}
        a.static_mesh_component.set_static_mesh(unreal.load_asset(t['Orig']))
        a.set_actor_scale3d(unreal.Vector(*[float(v) for v in t['OrigScale'].split(',')]))
        a.set_actor_location(unreal.Vector(*[float(v) for v in t['OrigLoc'].split(',')]),False,False)
        a.tags=[x for x in a.tags if not (str(x)=='PackSwap' or '=' in str(x))]; n+=1
    return n
