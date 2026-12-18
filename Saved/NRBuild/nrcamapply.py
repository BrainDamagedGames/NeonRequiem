import unreal,math,json
def apply(path, focus=None):
    d=json.load(open(path)); out=[]
    acts={a.get_actor_label():a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
    for n,v in d.items():
        a=acts[n]; a.modify()
        L=v['location']; R=v['rotation']
        a.set_actor_location_and_rotation(unreal.Vector(L['x'],L['y'],L['z']),unreal.Rotator(R.get('roll',0),R['pitch'],R['yaw']),False,True)
        cc=a.get_cine_camera_component(); cc.modify()
        fb=cc.get_editor_property('filmback').get_editor_property('sensor_width')
        cc.set_editor_property('current_focal_length', fb/(2*math.tan(math.radians(v['fOV'])/2)))
        if focus and n in focus:
            fs=cc.get_editor_property('focus_settings')
            fs.set_editor_property('focus_method',unreal.CameraFocusMethod.MANUAL)
            fs.set_editor_property('manual_focus_distance',focus[n])
            cc.set_editor_property('focus_settings',fs)
        out.append([n,round(cc.get_editor_property('field_of_view'),1)])
    return out
