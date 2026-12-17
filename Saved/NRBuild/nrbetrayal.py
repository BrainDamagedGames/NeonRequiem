import unreal, math
import nrcine as C
from nrbriefing import corr, xform

OFF = -90.0
F = -600.0                      # loading dock floor
END = 17.0
VEE = (2000.0, -6250.0)         # MARK dock (Vee)
PIS = '/Game/NeonRequiem/Meshes/Tripo/VesperPistol/SM_VesperPistol'

# name: (start xy, mark xy, walk start t, draw t, fire t)
CREW = {
    'Crane':  ((2000, -4550), (2000, -5350), 0.2, 6.0, 13.00),
    'Haas':   ((1500, -4700), (1620, -5450), 0.6, 6.25, 13.12),
    'Sola':   ((2500, -4700), (2380, -5450), 0.4, 6.35, 13.20),
    'Brandt': ((1700, -4450), (1780, -5250), 0.9, 6.15, 13.28),
}
SPD = 195.0


GUN_CLIPS = ('MHC_MM_Pistol_Equip', 'MHC_MF_Pistol_Idle_ADS', 'MHC_MM_Pistol_Fire')


def aimcorr():
    """Pistol stance turns the hips; aim the eye->gun-hand line at the target instead (one value for draw/aim/fire)."""
    E = unreal.AnimPoseExtensions; a = C.anim('MHC_MF_Pistol_Idle_ADS'); xs = ys = 0.0
    for k in range(5):
        p = E.get_anim_pose_at_time(a, a.get_play_length() * k / 5, unreal.AnimPoseEvaluationOptions())
        h = E.get_bone_pose(p, 'hand_r', unreal.AnimPoseSpaces.WORLD).translation
        e = E.get_bone_pose(p, 'head', unreal.AnimPoseSpaces.WORLD).translation
        d = math.atan2(h.y - e.y, h.x - e.x); xs += math.cos(d); ys += math.sin(d)
    return 90.0 - math.degrees(math.atan2(ys, xs))


def face(xy):
    return math.degrees(math.atan2(VEE[1] - xy[1], VEE[0] - xy[0]))


def pistols():
    """One pistol per crew member, attached to the right hand, hidden until the draw."""
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for x in eas.get_all_level_actors():
        if x.get_actor_label().startswith('PROP_CrewPistol_'):
            eas.destroy_actor(x)
    cdo = unreal.get_default_object(unreal.load_asset('/Game/NeonRequiem/Blueprints/BP_Vesper').generated_class())
    loc = cdo.get_editor_property('Palm Local'); rot = cdo.get_editor_property('Gun Hand Rot')
    out = {}
    for n in CREW:
        a = C.actor('CREWMH_' + n)
        body = [c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body'][0]
        p = eas.spawn_actor_from_object(unreal.load_asset(PIS), unreal.Vector(0, 0, 0), unreal.Rotator())
        p.set_actor_label('PROP_CrewPistol_' + n); p.set_folder_path('Cinematics/Betrayal')
        p.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        p.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        p.tags = ['CrewPistol']
        p.attach_to_component(body, 'hand_r', unreal.AttachmentRule.SNAP_TO_TARGET,
                              unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
        p.set_actor_relative_location(loc, False, False); p.set_actor_relative_rotation(rot, False, False)
        p.set_actor_hidden_in_game(True)
        out[n] = p
    return out


def vis(seq, actor, keys):
    """keys: [(t, visible)]; visibility track drives bHiddenInGame."""
    b = seq.add_possessable(actor)
    tr = b.add_track(unreal.MovieSceneVisibilityTrack)
    tr.set_property_name_and_path('bHiddenInGame', 'bHiddenInGame')
    s = tr.add_section(); s.set_range(0, int(END * C.FPS))
    ch = s.get_all_channels()[0]
    for t, v in keys:
        ch.add_key(C.fr(t), v)   # visibility track: True = visible
    return b


def build():
    seq = C.new_seq('/Game/NeonRequiem/Cinematics', 'LS_Prologue_Betrayal', END)
    guns = pistols()
    for n, ((sx, sy), (ex, ey), t0, td, tf) in CREW.items():
        a = C.actor('CREWMH_' + n)
        b = seq.add_possessable(a)
        body = [c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body'][0]
        bb = seq.add_possessable(body)
        t1 = t0 + math.hypot(ex - sx, ey - sy) / SPD
        clips = [('MH_M_Relaxed_Stand_Idle_Loop', 0, t0),
                 ('MH_M_Relaxed_Walk_Loop_F', t0, t1),
                 ('MH_M_Relaxed_Stand_Idle_Loop', t1, td),
                 ('MHC_MM_Pistol_Equip', td, td + 1.0),
                 ('MHC_MF_Pistol_Idle_ADS', td + 1.0, tf),
                 ('MHC_MM_Pistol_Fire', tf, tf + 0.67),
                 ('MHC_MF_Pistol_Idle_ADS', tf + 0.67, END)]
        C.add_anim_track(seq, bb, [(c, s, e, 1) for c, s, e in clips])
        walk_yaw = math.degrees(math.atan2(ey - sy, ex - sx))
        fy = face((ex, ey))
        pos = [(0, (sx, sy, F)), (t0, (sx, sy, F)), (t1, (ex, ey, F)), (END, (ex, ey, F))]
        ac = aimcorr()
        rot = [(s, (walk_yaw if ('Walk' in c or s < t0) else fy) + OFF + (ac if c in GUN_CLIPS else corr(c))) for c, s, e in clips]
        xform(b, pos, rot, END)
        vis(seq, a, [(0, True)])
        vis(seq, guns[n], [(0, False), (td + 0.45, True)])
    unreal.EditorAssetLibrary.save_loaded_asset(seq)
    return seq


SHOTS = [
    # name, t0, t1, camera, look-at, fov
    ('Wide', 0.0, 4.6, (2160, -6720, -480), (2000, -5150, -515), 48),
    ('Vee', 4.6, 6.1, (2070, -6060, -440), (2000, -6250, -445), 32),
    ('Crane', 6.1, 10.4, (2075, -6170, -450), (2000, -5350, -455), 30),
    ('Line', 10.4, 13.0, (2150, -6470, -470), (2000, -5380, -480), 56),
    ('Shot', 13.0, END, (2950, -7750, -600), (2000, -6900, -680), 55),
]


def cams(seq):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for x in eas.get_all_level_actors():
        if x.get_actor_label().startswith('CAM_BTR_'):
            eas.destroy_actor(x)
    cut = seq.add_track(unreal.MovieSceneCameraCutTrack)
    for n, t0, t1, p, l, fov in SHOTS:
        loc = unreal.Vector(*p); tgt = unreal.Vector(*l)
        cam = eas.spawn_actor_from_class(unreal.CineCameraActor, loc, unreal.MathLibrary.find_look_at_rotation(loc, tgt))
        cam.set_actor_label('CAM_BTR_' + n); cam.set_folder_path('Cinematics/Betrayal')
        cc = cam.get_cine_camera_component(); cc.set_field_of_view(fov); cc.set_editor_property('current_aperture', 2.8)
        fs = cc.get_editor_property('focus_settings'); fs.set_editor_property('focus_method', unreal.CameraFocusMethod.MANUAL)
        fs.set_editor_property('manual_focus_distance', (tgt - loc).length()); cc.set_editor_property('focus_settings', fs)
        b = seq.add_possessable(cam); s = cut.add_section(); s.set_range(int(t0 * 30), int(t1 * 30))
        s.set_camera_binding_id(seq.get_binding_id(b))
    unreal.EditorAssetLibrary.save_loaded_asset(seq)


def player_actor(seq):
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for x in eas.get_all_level_actors():
        if x.get_actor_label() == 'SEQ_Betrayal':
            eas.destroy_actor(x)
    a = eas.spawn_actor_from_class(unreal.LevelSequenceActor, unreal.Vector(2000, -5800, -400), unreal.Rotator())
    a.set_actor_label('SEQ_Betrayal'); a.set_folder_path('Cinematics/Betrayal')
    a.set_sequence(seq); a.tags = ['Betrayal']
    ps = a.get_editor_property('playback_settings'); ps.set_editor_property('auto_play', False)
    a.set_editor_property('playback_settings', ps)
    return a


def run():
    seq = build(); cams(seq); player_actor(seq)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    return seq
