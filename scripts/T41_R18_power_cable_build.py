# T41 R18 Phase 2: add photo-referenced lower power cable loop.
# Derived from R16; no other station or robot geometry is changed.
import bpy,os,json,hashlib,math
from mathutils import Vector
ROOT=r'D:\software\blender\projects'
SRC=os.path.join(ROOT,'models','T41_white_terminal_detail_r16.blend')
DST=os.path.join(ROOT,'models','T41_white_terminal_detail_r18.blend')
REPORT=os.path.join(ROOT,'reports','T41_R18_power_cable_build.json')
EXPECTED='ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def signature(scene,excluded):
 return {o.name:(tuple(round(v,8) for row in o.matrix_world for v in row),
                 o.hide_render,o.hide_viewport,o.data.name if o.data else None,
                 tuple(sorted(c.name for c in o.users_collection)))
         for o in scene.objects if o.name not in excluded}
assert sha(SRC)==EXPECTED and not os.path.exists(DST)
bpy.ops.wm.open_mainfile(filepath=SRC)
scene=bpy.context.scene
robot=bpy.data.collections['T41_WHITE_TERMINAL']
base=bpy.data.objects['T41_WHITE_01_black_base']
bb=[base.matrix_world@Vector(v) for v in base.bound_box]
base_min=[min(p[i] for p in bb) for i in range(3)]
base_max=[max(p[i] for p in bb) for i in range(3)]
assert abs(base_min[2]-0.33)<1e-4
before=signature(scene,set())
# One flexible U-loop, photo-estimated from the visible cable below the cabinet on photos 12/13.
mat=bpy.data.materials.new('T41_R18_Power_Cable_Rubber')
mat.diffuse_color=(0.012,0.014,0.016,1)
mat.use_nodes=True
bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value=(0.012,0.014,0.016,1)
bsdf.inputs['Roughness'].default_value=0.88
bsdf.inputs['Metallic'].default_value=0.0
curve=bpy.data.curves.new('T41_R18_power_cable_loop_CURVE','CURVE')
curve.dimensions='3D'
curve.resolution_u=24
curve.bevel_depth=0.0075
curve.bevel_resolution=4
curve.resolution_u=24
sp=curve.splines.new('BEZIER')
points=[
 (-5.06,-7.585,0.405),
 (-5.06,-7.705,0.350),
 (-5.15,-7.835,0.333),
 (-5.36,-7.895,0.333),
 (-5.55,-7.825,0.333),
 (-5.60,-7.675,0.345),
 (-5.49,-7.585,0.405)
]
sp.bezier_points.add(len(points)-1)
for bp,co in zip(sp.bezier_points,points):
 bp.co=co
 bp.handle_left_type='AUTO'
 bp.handle_right_type='AUTO'
sp.resolution_u=24
cable=bpy.data.objects.new('T41_R18_power_cable_loop',curve)
robot.objects.link(cable)
curve.materials.append(mat)
cable['source_reference']='12_white_terminal_side_door.webp; 13_white_terminal_side_marking.jpg'
cable['detail']='Photo-estimated lower power cable loop; not a measured cable routing drawing'
cable['physical_1to1_verified']=False
# Two compact rubber exit grommets at the base-side cable entry/return points.
grommets=[]
for idx,(x,y,z) in enumerate([(-5.06,-7.598,0.405),(-5.49,-7.598,0.405)],1):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.019,depth=0.018,
     location=(x,y,z),rotation=(math.pi/2,0,0))
 o=bpy.context.object
 o.name=f'T41_R18_power_cable_grommet_{idx:02d}'
 for col in list(o.users_collection):col.objects.unlink(o)
 robot.objects.link(o)
 o.data.materials.append(mat)
 bevel=o.modifiers.new('R18_grommet_edge_softening','BEVEL')
 bevel.width=0.002
 bevel.segments=3
 o['source_reference']='12_white_terminal_side_door.webp; 13_white_terminal_side_marking.jpg'
 o['detail']='Photo-estimated cable exit grommet'
 grommets.append(o)
new_names={cable.name,*[o.name for o in grommets]}
assert signature(scene,new_names)==before
assert sha(SRC)==EXPECTED
bpy.ops.wm.save_as_mainfile(filepath=DST)
out={
 'batch':'T41_R18_POWER_CABLE_LOOP',
 'source':SRC,'source_sha256':EXPECTED,'source_unchanged':sha(SRC)==EXPECTED,
 'output':DST,'output_sha256':sha(DST),'output_bytes':os.path.getsize(DST),
 'new_objects':sorted(new_names),'robot_objects_before':146,'robot_objects_after':len(robot.objects),
 'base_bounds_world':{'min':base_min,'max':base_max},
 'cable_bevel_diameter_m':0.015,'grommet_diameter_m':0.038,
 'reference_photos':['12_white_terminal_side_door.webp','13_white_terminal_side_marking.jpg'],
 'other_scene_objects_unchanged':True,
 'physical_1to1_accepted':False
}
with open(REPORT,'w',encoding='utf-8') as f:json.dump(out,f,ensure_ascii=False,indent=2)
print('R18_POWER_CABLE_BUILD_COMPLETE',json.dumps(out,ensure_ascii=False))
