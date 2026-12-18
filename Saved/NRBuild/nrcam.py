import unreal,math
def look(frm,to):
    d=to-frm
    return unreal.Rotator(0, math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))), math.degrees(math.atan2(d.y,d.x)))
def ots(over,subj,side=1.0,back=45.0,shoulder=30.0,up=4.0,frame_off=0.0):
    """Camera behind 'over' (a head), offset to one shoulder, looking at 'subj' (a head).
    frame_off shifts the aim sideways so the subject sits off-centre (rule of thirds)."""
    f=subj-over; f.z=0; f=f.normal()
    r=unreal.Vector(-f.y,f.x,0)  # left of the look direction
    cam=over - f*back + r*(shoulder*side) + unreal.Vector(0,0,up)
    aim=subj + unreal.Vector(0,0,4) + r*(frame_off*side)
    return cam, look(cam,aim)
def wide(cam,aim):
    return cam, look(cam,aim)
