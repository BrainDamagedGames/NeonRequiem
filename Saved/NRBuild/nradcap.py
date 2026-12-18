import unreal,math,json
import nrcinetest as T
M=unreal.MathLibrary
def spawn_light(w,cls,loc,rot):
    a=unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w,cls,unreal.Transform(loc,rot,unreal.Vector(1,1,1)))
    return unreal.GameplayStatics.finish_spawning_actor(a,unreal.Transform(loc,rot,unreal.Vector(1,1,1)))
def portrait(name, dist=75, up=-4, side=0, pinkL=True):
    w=T.w()
    for a in unreal.GameplayStatics.get_all_actors_with_tag(w,'AdRig'): a.destroy_actor()
    act=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor) if a.get_class().get_name()=='BP_MH_%s_C'%name][0]
    body=[c for c in act.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body'][0]
    face=[c for c in act.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Face'][0]
    h=face.get_socket_location('FACIAL_C_FacialRoot') if face.does_socket_exist('FACIAL_C_FacialRoot') else body.get_socket_location('head')+unreal.Vector(0,0,8)
    fwd=act.get_actor_right_vector()   # these blueprints face along actor +Y
    rt=unreal.Vector(-fwd.y,fwd.x,0)
    cam=h+fwd*dist+rt*side+unreal.Vector(0,0,up)
    d=h-cam
    rot=unreal.Rotator(0,math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),math.degrees(math.atan2(d.y,d.x)))
    lights=[]
    for s,col in ((1,(255,40,170)),(-1,(40,220,255))):
        if not pinkL: s=-s
        p=h+fwd*35+rt*(55*s)+unreal.Vector(0,0,20)
        dd=h-p; lr=unreal.Rotator(0,math.degrees(math.atan2(dd.z,math.hypot(dd.x,dd.y))),math.degrees(math.atan2(dd.y,dd.x)))
        l=spawn_light(w,unreal.SpotLight,p,lr); l.tags=['AdRig']
        c=l.get_component_by_class(unreal.SpotLightComponent); c.set_editor_property('intensity',9000.0); c.set_light_color(unreal.LinearColor(col[0]/255,col[1]/255,col[2]/255,1)); c.set_editor_property('attenuation_radius',400.0); c.set_editor_property('outer_cone_angle',35.0)
    k=spawn_light(w,unreal.PointLight,h+fwd*60+unreal.Vector(0,0,30),unreal.Rotator()); k.tags=['AdRig']
    kc=k.get_component_by_class(unreal.PointLightComponent); kc.set_editor_property('intensity',600.0); kc.set_light_color(unreal.LinearColor(0.9,0.85,1.0,1)); kc.set_editor_property('attenuation_radius',200.0)
    return json.dumps(dict(location=dict(x=cam.x,y=cam.y,z=cam.z),rotation=dict(pitch=rot.pitch,yaw=rot.yaw,roll=0)))
