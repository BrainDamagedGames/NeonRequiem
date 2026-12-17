
import unreal, math
E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# What counts as a placed prop (not structure, not city backdrop, not story logic)
PROP_PRE=('ST_Trash','ST_Bench','ST_Power','F3_','AT_','CL_','RF_B_','RF_M_','ST_Prop','ST_Hauler','ST_Lamp','ST_Sign','BS_Pipes','BS_Prop','PROP_','DOCK_Pole')
NOT_PROP=('Light','Line','Edge','_Top','Glow','Holo','CeilStrip','Lum','Logo','Rail','Post','Base','Soil','Down','Wash','Hinge','Vault')
WALL_MOUNT=('Fix_','Deco','WallTV','WallScreen','Sign','SurgLamp','CeilPipe')
def W(): return unreal.EditorLevelLibrary.get_editor_world()
def trace(a,b,ignore=()):
    h=unreal.SystemLibrary.line_trace_single(W(),a,b,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,list(ignore),unreal.DrawDebugTrace.NONE,True)
    t=h.to_tuple() if h else None
    return t if (t and t[0]) else None
def props():
    out=[]
    for a in E.get_all_level_actors():
        l=a.get_actor_label()
        # held items (attached to a character or another actor) move with their holder: not floor props
        if isinstance(a,unreal.StaticMeshActor) and l.startswith(PROP_PRE) and not any(s in l for s in NOT_PROP) and not a.get_attach_parent_actor():
            out.append(a)
    return out
def check_floating(tol=3):
    bad=[]
    for a in props():
        l=a.get_actor_label()
        if any(s in l for s in WALL_MOUNT): continue
        o,e=a.get_actor_bounds(False); bot=o.z-e.z; best=None
        for fx,fy in ((0,0),(0.4,0.4),(-0.4,0.4),(0.4,-0.4),(-0.4,-0.4)):
            t=trace(unreal.Vector(o.x+fx*e.x,o.y+fy*e.y,bot+4),unreal.Vector(o.x+fx*e.x,o.y+fy*e.y,bot-800),[a])
            if t: best=t[4].z if best is None else max(best,t[4].z)
        if best is None or abs(bot-best)>tol: bad.append((l,'floating/sunk',None if best is None else round(bot-best)))
    return bad
def check_edges(margin=60):
    """Footprint corners+margin must have floor at the same height (not a drop)."""
    bad=[]
    for a in props():
        l=a.get_actor_label()
        if any(s in l for s in WALL_MOUNT): continue
        o,e=a.get_actor_bounds(False); bot=o.z-e.z
        for sx in (-1,1):
            for sy in (-1,1):
                p=unreal.Vector(o.x+sx*(e.x+margin),o.y+sy*(e.y+margin),bot+30)
                t=trace(p,p-unreal.Vector(0,0,600),[a])
                if t is None or t[4].z<bot-50:
                    bad.append((l,'near drop edge')); break
            else: continue
            break
    return bad
def check_over_holes():
    """Anything whose footprint centre has no floor within 3 m below it and is not a ceiling fixture."""
    bad=[]
    for a in E.get_all_level_actors():
        if not isinstance(a,(unreal.StaticMeshActor,unreal.PointLight,unreal.SpotLight)): continue
        l=a.get_actor_label()
        if not l.startswith(PROP_PRE+('MINT_L3_HoleMark','MINT_L','MINT_AT_Light','MINT_BS_Light','F3_Fill')): continue
        o,e=a.get_actor_bounds(False) if isinstance(a,unreal.StaticMeshActor) else (a.get_actor_location(),unreal.Vector(0,0,0))
        t=trace(unreal.Vector(o.x,o.y,o.z-e.z-2),unreal.Vector(o.x,o.y,o.z-e.z-450),[a])
        if t is None: bad.append((l,'over a hole / nothing below'))
    return bad
def check_lights():
    """Indoor-ish lights must have a ceiling within 150 above or a fixture within 60."""
    bad=[]
    meshes=[a for a in E.get_all_level_actors() if isinstance(a,unreal.StaticMeshActor)]
    for a in E.get_all_level_actors():
        if not isinstance(a,(unreal.PointLight,unreal.SpotLight,unreal.RectLight)): continue
        l=a.get_actor_label()
        if l.startswith(('ENV_','SIGN_Wash')): continue
        p=a.get_actor_location()
        up=trace(p,p+unreal.Vector(0,0,150),[a])
        near=False
        for m in meshes:
            mo,me=m.get_actor_bounds(False)
            if abs(p.x-mo.x)<me.x+60 and abs(p.y-mo.y)<me.y+60 and abs(p.z-mo.z)<me.z+60 and max(me.x,me.y,me.z)<400:
                near=True; break
        if not up and not near: bad.append((l,'light with no ceiling or fixture'))
    return bad
def check_overlaps(slack=8):
    items=[]
    for a in props():
        o,e=a.get_actor_bounds(False); items.append((a.get_actor_label(),o,e))
    bad=[]
    for i in range(len(items)):
        l1,o1,e1=items[i]
        for j in range(i+1,len(items)):
            l2,o2,e2=items[j]
            ox=min(o1.x+e1.x,o2.x+e2.x)-max(o1.x-e1.x,o2.x-e2.x)
            oy=min(o1.y+e1.y,o2.y+e2.y)-max(o1.y-e1.y,o2.y-e2.y)
            oz=min(o1.z+e1.z,o2.z+e2.z)-max(o1.z-e1.z,o2.z-e2.z)
            if ox>slack and oy>slack and oz>slack:
                pair=(l1,l2)
                desk_chair=any('Desk' in x for x in pair) and any('Chair' in x for x in pair)
                on_top=any(('Mon' in x or 'Tool' in x or 'TableItem' in x) for x in pair)
                pile=all(('TrashBag' in x or x.startswith('ST_Trash_')) for x in pair)
                if not (desk_chair or on_top or pile): bad.append((l1,l2,'overlap'))
    return bad
def run_all():
    r={'floating':check_floating(),'edges':check_edges(),'over_holes':check_over_holes(),'lights':check_lights(),'overlaps':check_overlaps()}
    return r

FLOORS=('MINT_Floor','ENV_Ground','ST_Sidewalk','ST_Curb','BRF_RoofCap','BRF_Tower','CLINIC_Floor','MINT_Roof','MINT_Dock','BRF_Catwalk')
def _boxes():
    bx=[]
    for m in E.get_all_level_actors():
        if isinstance(m,unreal.StaticMeshActor):
            o,e=m.get_actor_bounds(False); bx.append((m,m.get_actor_label(),o,e))
    return bx
def support(a):
    o,e=a.get_actor_bounds(False)
    t=trace(unreal.Vector(o.x,o.y,o.z-e.z+4),unreal.Vector(o.x,o.y,o.z-e.z-40),[a])
    return t[9].get_actor_label() if (t and t[9]) else None
def check_edges2(margin=60):
    bad=[]
    for a in props():
        l=a.get_actor_label()
        if any(s in l for s in WALL_MOUNT): continue
        s=support(a)
        if not s or not s.startswith(FLOORS): continue
        o,e=a.get_actor_bounds(False); bot=o.z-e.z
        for sx,sy in ((-1,-1),(-1,1),(1,-1),(1,1),(0,-1),(0,1),(-1,0),(1,0)):
            q=unreal.Vector(o.x+sx*(e.x+margin),o.y+sy*(e.y+margin),bot+30)
            t=trace(q,q-unreal.Vector(0,0,600),[a])
            if t is None or t[4].z<bot-50: bad.append((l,'near drop edge',s)); break
    return bad
def check_over_holes2():
    bad=[]; bx=_boxes()
    for a in E.get_all_level_actors():
        is_l=isinstance(a,(unreal.PointLight,unreal.SpotLight,unreal.RectLight))
        if not (isinstance(a,unreal.StaticMeshActor) or is_l): continue
        l=a.get_actor_label()
        if l.startswith(('ENV_','CITY','NB_','FAC_','BFAC_','SIGN_Wash','ST_','STORY_','MARK_','CAM_')): continue
        if is_l: o=a.get_actor_location(); bot=o.z
        else:
            o,e=a.get_actor_bounds(False); bot=o.z-e.z
            if max(e.x,e.y)>800: continue
        t=trace(unreal.Vector(o.x,o.y,bot+2),unreal.Vector(o.x,o.y,bot-700),[a])
        if t is None: bad.append((l,'nothing below (over a hole/void)'))
        elif bot-t[4].z>450 and not is_l: bad.append((l,'hanging %dcm over a lower floor'%(bot-t[4].z)))
    return bad
def check_lights2():
    bad=[]; bx=_boxes()
    for a in E.get_all_level_actors():
        if not isinstance(a,(unreal.PointLight,unreal.SpotLight,unreal.RectLight)): continue
        l=a.get_actor_label()
        if l.startswith(('ENV_','SIGN_Wash')): continue
        p=a.get_actor_location(); ok=False
        for m,ml,o,e in bx:
            if m.get_actor_label().startswith(('CITY','ENV_Ground','ENV_Bay')): continue
            inxy=abs(p.x-o.x)<=e.x+40 and abs(p.y-o.y)<=e.y+40
            if not inxy: continue
            bot=o.z-e.z; top=o.z+e.z
            if 0<=bot-p.z<=160: ok=True; break          # ceiling / fixture just above
            if bot-40<=p.z<=top+40 and max(e.x,e.y)<500: ok=True; break   # inside/next to a small fixture
        if not ok: bad.append((l,'light with no ceiling or fixture'))
    return bad
def run_all2():
    return {'floating':check_floating(),'edges':check_edges2(),'over_holes':check_over_holes2(),'lights':check_lights2(),'overlaps':check_overlaps()}

def check_edges3(margin=60):
    bad=[]
    for a in props():
        l=a.get_actor_label()
        if any(s in l for s in WALL_MOUNT) or 'Pole' in l or 'Lamp' in l: continue
        s=support(a)
        if not s or not s.startswith(FLOORS): continue
        o,e=a.get_actor_bounds(False); bot=o.z-e.z
        for sx,sy in ((-1,-1),(-1,1),(1,-1),(1,1),(0,-1),(0,1),(-1,0),(1,0)):
            q=unreal.Vector(o.x+sx*(e.x+margin),o.y+sy*(e.y+margin),bot+30)
            if trace(unreal.Vector(o.x,o.y,bot+30),q,[a]): continue   # wall in between
            t=trace(q,q-unreal.Vector(0,0,600),[a])
            if t is None or t[4].z<bot-50: bad.append((l,'near drop edge',s)); break
    return bad
def check_shafts():
    holes={'roof_hatch':(3300,3800,-1700,-1200,1850,2460),'F3_drop':(200,900,-4800,-4100,1250,1860),'F2_drop':(3100,3800,-4800,-4100,0,1260),'G_shaft':(300,900,-1900,-1300,-600,10)}
    bad=[]
    for hn,(x0,x1,y0,y1,z0,z1) in holes.items():
        for a in E.get_all_level_actors():
            l=a.get_actor_label()
            if l.startswith(('MINT_L3_HoleMark_','STORY_','MARK_','CAM_','MFAC_Hatch')): continue  # MFAC_Hatch is the open frame around the roof hatch
            if isinstance(a,(unreal.PointLight,unreal.SpotLight,unreal.RectLight)):
                p=a.get_actor_location()
                if x0<p.x<x1 and y0<p.y<y1 and z0<p.z<z1+500: bad.append((l,'light over shaft '+hn))
            elif isinstance(a,unreal.StaticMeshActor):
                o,e=a.get_actor_bounds(False)
                if min(e.x,e.y)>1500: continue
                if o.x+e.x>x0+5 and o.x-e.x<x1-5 and o.y+e.y>y0+5 and o.y-e.y<y1-5 and o.z+e.z>z0+5 and o.z-e.z<z1+400:
                    bad.append((l,'object over shaft '+hn))
    return bad
def run_all3():
    ov=[b for b in check_overlaps() if set(b[:2])!={'AT_Reception','AT_RecChair'}]
    return {'floating':check_floating(),'edges':check_edges3(),'shafts':check_shafts(),'lights':check_lights2(),'overlaps':ov}
