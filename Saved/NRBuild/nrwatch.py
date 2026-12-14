
import unreal, math, asyncio
def K(n):
    k=unreal.Key(); k.set_editor_property('key_name', n); return k
KS=[K(n) for n in ['Gamepad_LeftX','Gamepad_LeftY','Gamepad_RightX','Gamepad_RightY','Gamepad_LeftTrigger','Gamepad_RightTrigger']]
STATE={'t':None,'mismatch':0.0,'last_obj':'','events':[],'samples':0,'maxerr':0.0,'path':[]}
def adiff(a,b): return abs((a-b+180)%360-180)
async def watch(seconds):
    w=None
    for i in range(600):
        w=unreal.EditorLevelLibrary.get_game_world()
        if w: break
        await asyncio.sleep(0.5)
    if not w: return {'status':'no play session yet'}
    pc=unreal.GameplayStatics.get_player_controller(w,0); p=pc.get_controlled_pawn()
    cm=p.get_editor_property('character_movement'); body=p.get_editor_property('Body'); mesh=p.mesh
    h=p.get_editor_property('HUD Widget')
    ev=[]; t0=unreal.GameplayStatics.get_time_seconds(w); mism=0.0; maxerr=0.0; drift=0.0; path=[]; n=0; last=None
    while unreal.GameplayStatics.get_time_seconds(w)-t0 < seconds:
        await asyncio.sleep(0.1)
        if not unreal.EditorLevelLibrary.get_game_world(): ev.append('play stopped'); break
        t=unreal.GameplayStatics.get_time_seconds(w); n+=1
        l=p.get_actor_location(); v=p.get_velocity(); sp=math.hypot(v.x,v.y)
        yaw=p.get_actor_rotation().yaw; cr=pc.get_control_rotation()
        st=[pc.get_input_analog_key_state(k) for k in KS]
        aiming=p.get_editor_property('Is Aiming'); cover=p.get_editor_property('Is In Cover')
        if n%20==0: path.append((round(t,1),round(l.x),round(l.y),round(l.z)))
        try:
            obj=str(h.get_editor_property('ObjectiveLabel').get_text())
            if obj!=STATE['last_obj']: STATE['last_obj']=obj; ev.append((round(t,1),'objective',obj))
        except Exception: pass
        if sp>150 and not aiming and not cover and not cm.is_falling():
            mv=math.degrees(math.atan2(v.y,v.x))
            if adiff(mv,yaw)>45: mism+=0.1
            else: mism=0.0
            if mism>=0.6: ev.append((round(t,1),'FACING: body %d deg off from movement'%adiff(mv,yaw), round(l.z))); mism=-2.0
        else: mism=0.0
        if n%5==0:
            err=max((mesh.get_socket_location(b)-body.get_socket_location(b)).length() for b in ['foot_l','foot_r','hand_l','hand_r','head'])
            maxerr=max(maxerr,err)
            if err>35: ev.append((round(t,1),'BODY pose off by %dcm'%err))
        if last and abs(st[2])<0.05 and abs(st[3])<0.05 and not aiming:
            dy=adiff(cr.yaw,last[0])
            if dy>3: drift+=dy
        if drift>30: ev.append((round(t,1),'CAMERA turning with right stick idle')); drift=-1000
        if abs(st[0])>0.3 or abs(st[1])>0.3:
            a=cm.get_current_acceleration()
            if a.length()>100:
                f=unreal.MathLibrary.get_forward_vector(unreal.Rotator(0,0,cr.yaw)); r=unreal.MathLibrary.get_right_vector(unreal.Rotator(0,0,cr.yaw))
                ex=f*st[1]+r*st[0]; ea=math.degrees(math.atan2(ex.y,ex.x)); aa=math.degrees(math.atan2(a.y,a.x))
                if adiff(ea,aa)>35: ev.append((round(t,1),'STICK: moving %d deg off from stick'%adiff(ea,aa)))
        last=(cr.yaw,)
    return {'secs':seconds,'samples':n,'max_body_err_cm':round(maxerr,1),'events':ev[:40],'path':path,'z_now':round(p.get_actor_location().z)}
