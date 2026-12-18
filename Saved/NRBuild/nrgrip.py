import unreal,json
import nrcinetest as T
M=unreal.MathLibrary
def grip_report():
    p=unreal.GameplayStatics.get_player_pawn(T.w(),0); m=p.get_editor_property('mesh'); g=p.get_editor_property('Pistol')
    gt=g.get_world_transform(); out={'mesh':g.static_mesh.get_name(),'mat0':g.get_material(0).get_name()}
    for s in 'lr':
        pc=(m.get_socket_location('middle_metacarpal_'+s)+m.get_socket_location('middle_01_'+s))*0.5
        lp=M.inverse_transform_location(gt,pc); out[s]=[round(lp.x,1),round(lp.y,1),round(lp.z,1)]
    f=g.get_forward_vector(); out['barrel_dir']=[round(f.x,2),round(f.y,2),round(f.z,2)]
    return out

import math
def cam(side=-1,fwd=70,up=55,dist=70,ahead=12):
    p=unreal.GameplayStatics.get_player_pawn(T.w(),0); g=p.get_editor_property('Pistol')
    c=g.get_world_location()+g.get_forward_vector()*ahead
    f=p.get_actor_forward_vector(); r=p.get_actor_right_vector()
    cm=c+r*(dist*side)+f*fwd+unreal.Vector(0,0,up); d=c-cm
    return json.dumps({'location':dict(x=cm.x,y=cm.y,z=cm.z),'rotation':dict(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0)})
