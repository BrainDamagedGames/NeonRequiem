
import unreal, math
def qm(a,b):
    ax,ay,az,aw=a; bx,by,bz,bw=b
    return (aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz)
def qi(a): return (-a[0],-a[1],-a[2],a[3])
def qv(q,v):
    r=qm(qm(q,(v[0],v[1],v[2],0.0)),qi(q)); return (r[0],r[1],r[2])
def norm(v):
    l=math.sqrt(sum(x*x for x in v)) or 1.0; return tuple(x/l for x in v)
def between(a,b):
    a=norm(a); b=norm(b); d=sum(x*y for x,y in zip(a,b))
    c=(a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
    q=(c[0],c[1],c[2],1.0+d); l=math.sqrt(sum(x*x for x in q)) or 1.0
    return tuple(x/l for x in q)
PARENT={'pelvis':None}
CHILD={}
spine=['pelvis','spine_01','spine_02','spine_03','spine_04','spine_05']
for i in range(1,len(spine)): PARENT[spine[i]]=spine[i-1]; CHILD[spine[i]]=spine[i+1] if i+1<len(spine) else 'neck_01'
PARENT['neck_01']='spine_05'; CHILD['neck_01']='neck_02'; PARENT['neck_02']='neck_01'; CHILD['neck_02']='head'
for s in ['l','r']:
    for a,b,c in [('spine_05','clavicle_'+s,'upperarm_'+s),('clavicle_'+s,'upperarm_'+s,'lowerarm_'+s),('upperarm_'+s,'lowerarm_'+s,'hand_'+s),('lowerarm_'+s,'hand_'+s,'middle_01_'+s),
                  ('pelvis','thigh_'+s,'calf_'+s),('thigh_'+s,'calf_'+s,'foot_'+s),('calf_'+s,'foot_'+s,'ball_'+s)]:
        PARENT[b]=a; CHILD[b]=c
ORDER=['pelvis']+spine[1:]+['neck_01','neck_02']+[x for s in ['l','r'] for x in ['clavicle_'+s,'upperarm_'+s,'lowerarm_'+s,'hand_'+s,'thigh_'+s,'calf_'+s,'foot_'+s]]
def refpose(skel):
    p=unreal.AnimPoseExtensions.get_reference_pose(skel)
    names=set(str(n) for n in unreal.AnimPoseExtensions.get_bone_names(p))
    out={}
    for b in set(list(PARENT)+list(CHILD.values())):
        if b in names:
            t=unreal.AnimPoseExtensions.get_bone_pose(p,b,unreal.AnimPoseSpaces.WORLD)
            out[b]=((t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w),(t.translation.x,t.translation.y,t.translation.z))
    return out
def fix(rtg_path, src_skel, tgt_skel):
    S=refpose(src_skel); T=refpose(tgt_skel)
    Y=(0.0,0.0,math.sin(math.radians(45)),math.cos(math.radians(45)))
    newR={}; offs={}
    for b in ORDER:
        if b not in T: continue
        Rb=T[b][0]; par=PARENT[b]
        if par is None: Rcur=qm(Y,Rb)
        else: Rcur=qm(qm(newR[par],qi(T[par][0])),Rb)
        O=(0.0,0.0,0.0,1.0)
        if par is None:
            O=qm(qm(qi(Rb),Y),Rb)
            newR[b]=Rcur
        else:
            c=CHILD.get(b)
            if c in T and c in S and b in S:
                tdir=qv(qm(Rcur,qi(Rb)), tuple(T[c][1][i]-T[b][1][i] for i in range(3)))
                sdir=tuple(S[c][1][i]-S[b][1][i] for i in range(3))
                Q=between(tdir,sdir)
                O=qm(qm(qi(Rcur),Q),Rcur)
                newR[b]=qm(Q,Rcur)
            else: newR[b]=Rcur
        offs[b]=O
    rtg=unreal.load_asset(rtg_path); c=unreal.IKRetargeterController.get_controller(rtg)
    TG=unreal.RetargetSourceOrTarget.TARGET
    rtg.modify()
    c.reset_retarget_pose(c.get_current_retarget_pose_name(TG), [], TG)
    for b,O in offs.items(): c.set_rotation_offset_for_retarget_pose_bone(b, unreal.Quat(*O), TG)
    unreal.EditorAssetLibrary.save_loaded_asset(rtg, False)
    return {b:tuple(round(x,3) for x in o) for b,o in offs.items() if b in ('pelvis','upperarm_l','thigh_l')}
