
# Neon Requiem environment kit for Blender. Units: centimetres in, metres out. +X forward, Z up.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
OUT='G:/NeonRequiem/Downloads/env'
PAL={ # slot: base, metal, rough, emit, strength
 'MI_EN_Concrete':((0.16,0.16,0.17),0.0,0.85,None,0),'MI_EN_Metal':((0.32,0.33,0.36),0.9,0.38,None,0),
 'MI_EN_DarkMetal':((0.05,0.055,0.065),0.85,0.42,None,0),'MI_EN_Glass':((0.02,0.04,0.06),0.2,0.06,(0.02,0.08,0.12),0.6),
 'MI_EN_GlowCyan':((0.05,0.5,0.6),0.0,0.3,(0.1,0.9,1.0),7.0),'MI_EN_GlowPink':((0.5,0.05,0.3),0.0,0.3,(1.0,0.15,0.6),7.0),
 'MI_EN_GlowAmber':((0.6,0.3,0.02),0.0,0.3,(1.0,0.5,0.05),6.0),'MI_EN_Plastic':((0.55,0.56,0.58),0.0,0.45,None,0),
 'MI_EN_Rubber':((0.02,0.02,0.022),0.0,0.85,None,0),'MI_EN_Panel':((0.1,0.105,0.12),0.6,0.5,None,0),
 'MI_EN_Plant':((0.05,0.2,0.07),0.0,0.7,None,0),'MI_EN_Fabric':((0.09,0.07,0.1),0.0,0.9,None,0),
 'MI_EN_Rust':((0.3,0.13,0.06),0.5,0.7,None,0),'MI_EN_Hazard':((0.75,0.55,0.02),0.2,0.5,None,0),
 'MI_EN_Wood':((0.22,0.13,0.07),0.0,0.7,None,0),'MI_EN_Holo':((0.1,0.6,0.8),0.0,0.2,(0.2,0.85,1.0),4.0)}
NAMES=list(PAL.keys())
def _mat(n):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; c,me,ro,em,es=PAL[n]
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=me; b.inputs['Roughness'].default_value=ro
    b.inputs['Emission Strength'].default_value=es
    if em: b.inputs['Emission Color'].default_value=(*em,1)
    return m
class K:
    def __init__(s,name): s.name=name; s.bm=bmesh.new(); s.used=[]
    def mi(s,n):
        if n not in s.used: s.used.append(n)
        return s.used.index(n)
    def _add(s,t,mat,smooth=False):
        i=s.mi(mat)
        for f in t.faces: f.material_index=i; f.smooth=smooth
        me=bpy.data.meshes.new('t'); t.to_mesh(me); t.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)
    def box(s,x0,x1,y0,y1,z0,z1,mat,bev=0.0,rot=0.0,cx=None,cy=None):
        t=bmesh.new(); bmesh.ops.create_cube(t,size=1.0)
        bmesh.ops.scale(t,vec=Vector(((x1-x0)/100,(y1-y0)/100,(z1-z0)/100)),verts=t.verts)
        if bev>0: bmesh.ops.bevel(t,geom=list(t.edges),offset=bev/100,segments=1,affect='EDGES')
        if rot: bmesh.ops.rotate(t,cent=(0,0,0),matrix=Matrix.Rotation(math.radians(rot),3,'Z'),verts=t.verts)
        bmesh.ops.translate(t,vec=Vector(((x0+x1)/200,(y0+y1)/200,(z0+z1)/200)),verts=t.verts); s._add(t,mat)
    def cyl(s,cx,cy,z0,z1,r,mat,seg=20,r2=None,axis='Z'):
        t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=True,segments=seg,radius1=r/100,radius2=(r2 if r2 is not None else r)/100,depth=(z1-z0)/100)
        if axis=='X': bmesh.ops.rotate(t,cent=(0,0,0),matrix=Matrix.Rotation(math.radians(90),3,'Y'),verts=t.verts)
        if axis=='Y': bmesh.ops.rotate(t,cent=(0,0,0),matrix=Matrix.Rotation(math.radians(90),3,'X'),verts=t.verts)
        c=Vector((cx/100,cy/100,(z0+z1)/200))
        if axis=='X': c=Vector(((z0+z1)/200,cx/100,cy/100))
        if axis=='Y': c=Vector((cx/100,(z0+z1)/200,cy/100))
        bmesh.ops.translate(t,vec=c,verts=t.verts); s._add(t,mat,True)
    def beam(s,a,b,w,mat):
        a=Vector(a)/100; b=Vector(b)/100; d=b-a; L=d.length
        t=bmesh.new(); bmesh.ops.create_cube(t,size=1.0); bmesh.ops.scale(t,vec=Vector((L,w/100,w/100)),verts=t.verts)
        q=Vector((1,0,0)).rotation_difference(d.normalized())
        bmesh.ops.rotate(t,cent=(0,0,0),matrix=q.to_matrix(),verts=t.verts); bmesh.ops.translate(t,vec=(a+b)/2,verts=t.verts); s._add(t,mat)
    def done(s):
        me=bpy.data.meshes.new(s.name); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free()
        for n in s.used: me.materials.append(_mat(n))
        old=bpy.data.objects.get(s.name)
        if old: bpy.data.objects.remove(old,do_unlink=True)
        ob=bpy.data.objects.new(s.name,me); bpy.context.scene.collection.objects.link(ob); return ob
def export(ob,sub):
    d=OUT+'/'+sub; os.makedirs(d,exist_ok=True)
    for o in bpy.context.scene.objects: o.select_set(o==ob)
    bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=d+'/'+ob.name+'.fbx',use_selection=True,axis_forward='-Z',axis_up='Y',apply_unit_scale=True,mesh_smooth_type='FACE')
    return d+'/'+ob.name+'.fbx'
def dims(ob):
    vs=[v.co for v in ob.data.vertices]
    return [round(min(v.x for v in vs)*100),round(max(v.x for v in vs)*100),round(min(v.y for v in vs)*100),round(max(v.y for v in vs)*100),round(min(v.z for v in vs)*100),round(max(v.z for v in vs)*100)]
