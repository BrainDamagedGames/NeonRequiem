# Places the city add-ons (skybridges, landing pads, rooftop holo projectors, sign blades) on Sable Bay's towers.
# Everything placed is tagged 'CityAddon' and lives in the 'CityAddons' outliner folder: run clear() to remove it all.
import unreal, math, random
C='/Game/NeonRequiem/Env/City/'
MINT=unreal.Vector(1600,2600,0)
PA=['ThePit','MercyHeights','Halcyon','SableBayPD','Synapse','RustSaint','VoltCandy','Dreamchip']
es=lambda: unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world=lambda: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

def clear():
    n=0
    for a in es().get_all_level_actors():
        if a.actor_has_tag('CityAddon'): es().destroy_actor(a); n+=1
    return n

def towers():
    T=[]
    for a in es().get_all_level_actors():
        if isinstance(a,unreal.StaticMeshActor):
            m=a.static_mesh_component.static_mesh
            if m and m.get_name().startswith(('SM_NR_Tower','SM_NR_HeroTower')) and m.get_name()!='SM_NR_TowerFacade':
                o,e=a.get_actor_bounds(False); T.append((a,o,e))
    T.sort(key=lambda t:(unreal.Vector(t[1].x,t[1].y,0)-MINT).length())
    return T

def trace(a,b):
    h=unreal.SystemLibrary.line_trace_single(world(),a,b,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True)
    if h is None: return (False,None,None)
    t=h.to_tuple()
    return (t[0],t[4],t[9]) if t[0] else (False,None,None)   # blocking hit, impact point, hit actor

def place(mesh,loc,yaw,scale=(1,1,1),ads=None):
    a=es().spawn_actor_from_object(unreal.load_asset(C+mesh),loc,unreal.Rotator(0,0,yaw))
    a.set_actor_scale3d(unreal.Vector(*scale)); a.tags=[unreal.Name('CityAddon')]; a.set_folder_path('CityAddons')
    c=a.static_mesh_component
    if ads:
        mats=[s.get_editor_property('material_interface').get_name() for s in c.static_mesh.get_editor_property('static_materials')]
        c.set_material(mats.index('MI_EN_AdScreen'),unreal.load_asset('/Game/NeonRequiem/Env/Ads/MI_AD_'+ads))
    return a

def face_point(tw,o,e,d,z):
    """Where a ray from outside the tower, along -d at height z, meets the tower's own wall."""
    start=unreal.Vector(o.x+d.x*(e.x+3000),o.y+d.y*(e.y+3000),z)
    ok,p,hit=trace(start,unreal.Vector(o.x,o.y,z))
    return p if ok and hit==tw else None

def clear_ahead(p,d,dist):
    ok,_,_=trace(p+d*60,p+d*dist)
    return not ok

DIRS=[unreal.Vector(1,0,0),unreal.Vector(-1,0,0),unreal.Vector(0,1,0),unreal.Vector(0,-1,0)]

def bridges(T,r,limit=30):
    n=0; used={}
    for i,(a,o,e) in enumerate(T):
        for (b,p,f) in T[i+1:]:
            if n>=limit: return n
            if used.get(a.get_name(),0)>=2 or used.get(b.get_name(),0)>=2: continue
            for ax in ('x','y'):
                oth='y' if ax=='x' else 'x'
                lo=max(getattr(o,oth)-getattr(e,oth),getattr(p,oth)-getattr(f,oth))+300
                hi=min(getattr(o,oth)+getattr(e,oth),getattr(p,oth)+getattr(f,oth))-300
                gap=abs(getattr(p,ax)-getattr(o,ax))-getattr(e,ax)-getattr(f,ax)
                if hi-lo<600 or gap<200 or gap>5000: continue
                top=min(o.z+e.z,p.z+f.z)
                z=r.uniform(0.3,0.65)*top; c=r.uniform(lo,hi)
                A=unreal.Vector(o.x,o.y,z); B=unreal.Vector(p.x,p.y,z)
                setattr(A,oth,c); setattr(B,oth,c)
                ok1,pa,h1=trace(B,A); ok2,pb,h2=trace(A,B)
                if not(ok1 and ok2 and h1==a and h2==b): continue
                span=(pb-pa).length()
                if span<300 or span>6000: continue
                mid=(pa+pb)*0.5; d=pb-pa
                place('SM_NR_Skybridge',unreal.Vector(mid.x,mid.y,z),math.degrees(math.atan2(d.y,d.x)),((span+200)/100,1,1))
                used[a.get_name()]=used.get(a.get_name(),0)+1; used[b.get_name()]=used.get(b.get_name(),0)+1; n+=1
                break
    return n

def pads(T,r,limit=18):
    n=0
    for (a,o,e) in T:
        if n>=limit: break
        if r.random()>0.45: continue
        for d in r.sample(DIRS,4):
            z=r.uniform(0.5,0.8)*(o.z+e.z); p=face_point(a,o,e,d,z)
            if p and clear_ahead(p,d,2600) and clear_ahead(p+unreal.Vector(0,0,-700),d,2600):
                place('SM_NR_LandingPad',p-d*20,math.degrees(math.atan2(d.y,d.x))); n+=1; break
    return n

def projectors(T,r,limit=14):
    n=0
    for (a,o,e) in T:
        if n>=limit: break
        if r.random()>0.4: continue
        for off in ((0,0),(0.35,0.35),(-0.35,0.35),(0.35,-0.35),(-0.35,-0.35)):
            x=o.x+off[0]*e.x; y=o.y+off[1]*e.y
            ok,p,h=trace(unreal.Vector(x,y,o.z+e.z+500),unreal.Vector(x,y,o.z))
            if ok and h==a and p.z>0.75*(o.z+e.z):
                place('SM_NR_HoloProjector',p,r.uniform(0,360)); n+=1; break
    return n

def blades(T,r,limit=24):
    n=0
    for (a,o,e) in T:
        if n>=limit: break
        if r.random()>0.5: continue
        for d in r.sample(DIRS,4):
            z=r.uniform(0.15,0.5)*(o.z+e.z); p=face_point(a,o,e,d,z)
            if p and clear_ahead(p,d,2200) and clear_ahead(p+unreal.Vector(0,0,2900),d,2200):
                place('SM_NR_SignBlade',p-d*20,math.degrees(math.atan2(d.y,d.x)),ads=r.choice(PA)); n+=1; break
    return n

def build(seed=21):
    r=random.Random(seed); removed=clear(); T=towers()
    # Skyline towers carry no collision; give them query-only collision while we trace, then put it back.
    was=[t[0].static_mesh_component.get_collision_enabled() for t in T]
    for t in T: t[0].static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
    try:
        return dict(removed=removed,bridges=bridges(T,r),pads=pads(T,r),projectors=projectors(T,r),blades=blades(T,r))
    finally:
        for t,w in zip(T,was): t[0].static_mesh_component.set_collision_enabled(w)
