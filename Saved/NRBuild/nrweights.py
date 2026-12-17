
import unreal,re
AU=unreal.GeometryScript_AssetUtils; BW=unreal.GeometryScript_BoneWeights
CORE=re.compile(r'^(root|pelvis|spine_0[1-5]|neck_0[12]|head|clavicle_[lr]|upperarm_[lr]|lowerarm_[lr]|hand_[lr]|(thumb|index|middle|ring|pinky)_0[1-3]_[lr]|(index|middle|ring|pinky)_metacarpal_[lr]|thigh_[lr]|calf_[lr]|foot_[lr]|ball_[lr])$')
def infos(dm):
    r=BW.get_all_bones_info(dm); return r[1] if isinstance(r,tuple) else r
def core_map(dm):
    inf=infos(dm); names=[str(i.name) for i in inf]; par=[i.parent_index for i in inf]
    m=[]
    for i,n in enumerate(names):
        j=i
        while j>=0 and not CORE.match(names[j]): j=par[j]
        m.append(max(j,0))
    return m,names
def remap(dm):
    m,names=core_map(dm)
    n=unreal.GeometryScript_MeshQueries.get_vertex_count(dm)
    for v in range(n):
        _,ws,ok=BW.get_vertex_bone_weights(dm,v)
        if not ok: continue
        acc={}
        for bw in ws: acc[m[bw.bone_index]]=acc.get(m[bw.bone_index],0)+bw.weight
        tot=sum(acc.values()) or 1
        out=[]
        for k,w in acc.items():
            b=unreal.GeometryScriptBoneWeight(); b.bone_index=k; b.weight=w/tot; out.append(b)
        BW.set_vertex_bone_weights(dm,v,out)
    return names
def fix(body_path,outfit_path,transfer=True):
    body=unreal.load_asset(body_path); outf=unreal.load_asset(outfit_path)
    src=unreal.DynamicMesh(); tgt=unreal.DynamicMesh()
    AU.copy_mesh_from_skeletal_mesh(outf,tgt,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD())
    if transfer:
        AU.copy_mesh_from_skeletal_mesh(body,src,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD())
        remap(src)
        BW.copy_bones_from_mesh(src,tgt)
        BW.transfer_bone_weights_from_mesh(src,tgt,unreal.GeometryScriptTransferBoneWeightsOptions())
    else:
        remap(tgt)
    AU.copy_mesh_to_skeletal_mesh(tgt,outf,unreal.GeometryScriptCopyMeshToAssetOptions(),unreal.GeometryScriptMeshWriteLOD())
    unreal.EditorAssetLibrary.save_loaded_asset(outf)
    names=[str(i.name) for i in infos(tgt)]
    cnt={}
    n=unreal.GeometryScript_MeshQueries.get_vertex_count(tgt)
    for v in range(0,n,max(1,n//400)):
        _,ws,ok=BW.get_vertex_bone_weights(tgt,v)
        for bw in ws:
            if bw.weight>0.3: cnt[names[bw.bone_index]]=cnt.get(names[bw.bone_index],0)+1
    return sorted(cnt.items(),key=lambda x:-x[1])[:12]
