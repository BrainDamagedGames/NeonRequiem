import unreal
import nrcinetest as T
def crew():
    out={}
    for a in unreal.GameplayStatics.get_all_actors_of_class(T.w(),unreal.Actor):
        cn=a.get_class().get_name()
        if cn.startswith('BP_MH_') and 'Vesper' not in cn:
            b=[c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body'][0]
            l=a.get_actor_location(); pe=b.get_socket_location('pelvis'); bl=b.get_socket_location('ball_l'); br=b.get_socket_location('ball_r')
            out[cn[6:-2]]=dict(at=[round(l.x),round(l.y),round(l.z)],yaw=round(a.get_actor_rotation().yaw),pel_off=round(((pe.x-l.x)**2+(pe.y-l.y)**2)**0.5),pel_h=round(pe.z-l.z),feet=[round(bl.z-l.z),round(br.z-l.z)],hidden=a.get_editor_property('hidden'))
    return out
