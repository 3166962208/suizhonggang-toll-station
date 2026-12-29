# T41 R15 - read-only structural and installation relationship audit.
# This script does not save or modify the R14 Blender file.
import bpy, os, json, hashlib, struct, re, math
from mathutils import Vector

ROOT=r'D:\software\blender\projects'
MODEL=os.path.join(ROOT,'models','T41_white_terminal_final_r14.blend')
BASE=os.path.join(ROOT,'_T40_source','T40','T40_imported_base.blend')
R10=os.path.join(ROOT,'models','T41_white_terminal_pbr_r10.blend')
R12=os.path.join(ROOT,'models','T41_white_terminal_cycles_r12.blend')
R13=os.path.join(ROOT,'models','T41_white_terminal_final_r13.blend')
R14=MODEL
FULL_GLB=os.path.join(ROOT,'exports','T41_suizhonggang_full_station_r13.glb')
ROBOT_GLB=os.path.join(ROOT,'exports','T41_white_terminal_robot_r13.glb')
OUT=os.path.join(ROOT,'reports','T41_R15_structure_audit.json')
MD=os.path.join(ROOT,'reports','T41_R15_structure_audit.md')

def sha(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def bounds(obj):
    pts=[obj.matrix_world @ Vector(v) for v in obj.bound_box]
    return {
      'min':[min(p[i] for p in pts) for i in range(3)],
      'max':[max(p[i] for p in pts) for i in range(3)],
      'center':[sum(p[i] for p in pts)/8 for i in range(3)]
    }

def glb_info(path):
    with open(path,'rb') as f:
        h=f.read(12)
        assert h[:4]==b'glTF'
        version,total=struct.unpack('<II',h[4:12])
        assert version==2 and total==os.path.getsize(path)
        length,kind=struct.unpack('<II',f.read(8))
        assert kind==0x4E4F534A
        d=json.loads(f.read(length).decode('utf-8'))
    return {
      'bytes':total,'nodes':len(d.get('nodes',[])),'meshes':len(d.get('meshes',[])),
      'materials':len(d.get('materials',[])),'textures':len(d.get('textures',[])),
      'images':len(d.get('images',[])),
      'cameras':sum(1 for n in d.get('nodes',[]) if 'camera' in n),
      'lights':sum(1 for n in d.get('nodes',[]) if 'extensions' in n and 'KHR_lights_punctual' in n['extensions']),
      'sha256':sha(path)
    }

bpy.ops.wm.open_mainfile(filepath=MODEL)
scene=bpy.context.scene
target=bpy.data.collections['T41_WHITE_TERMINAL']
assert len(target.objects)==144 and sum(o.type=='MESH' for o in target.objects)==138

# Confirm all historical model checkpoints remain byte-for-byte unchanged.
expected={
 'T40_imported_base.blend':'21d84bda80f86497a2caa4925a0c22b9db33b7c28377ece5762d8bce16a3aabd',
 'T41_white_terminal_pbr_r10.blend':'aed927c9c5062a0ccddf0a82f0d2fa7ee57d7755107f9214585067ff6b98d04c',
 'T41_white_terminal_cycles_r12.blend':'185284c625de64942df0b62bc2b780d59f02905c62663046e80ee8e339816ac0',
 'T41_white_terminal_final_r13.blend':'da9e0a0067db9762d2e326622d9b0af4859952c6b8903cce7ec0d517df3b39cd',
 'T41_white_terminal_final_r14.blend':'bdfa9e53fa3251d9f5e13d20ff35ad885a7df66ce23545463f33166b79038e34'
}
paths={'T40_imported_base.blend':BASE,'T41_white_terminal_pbr_r10.blend':R10,
       'T41_white_terminal_cycles_r12.blend':R12,'T41_white_terminal_final_r13.blend':R13,
       'T41_white_terminal_final_r14.blend':R14}
hashes={}
for name,path in paths.items():
    actual=sha(path)
    hashes[name]={'path':path,'sha256':actual,'expected_sha256':expected[name],'matches':actual==expected[name]}
    assert actual==expected[name],name+' baseline/checkpoint hash mismatch'

names=[o.name for o in scene.objects]
lane_ids=sorted(set(re.findall(r'^lane_(\d+)__',n)[0] for n in names if re.match(r'^lane_(\d+)__',n)))
island_ids=sorted(set(re.findall(r'^island_(\d+)__island_deck__',n)[0] for n in names if re.match(r'^island_(\d+)__island_deck__',n)))
booth_ids=sorted(set(re.findall(r'^island_(\d+)__booth_shell__',n)[0] for n in names if re.match(r'^island_(\d+)__booth_shell__',n)))
canopy_names=[n for n in names if n.startswith('canopy__')]
road_names=[n for n in names if n.startswith('road__')]

# The target lane is the gap between island_04 and island_05.
island04=bpy.data.objects['island_04__island_deck__208']
island05=bpy.data.objects['island_05__island_deck__231']
lane_arrow=bpy.data.objects['lane_05__arrow__83']
island04_b=bounds(island04); island05_b=bounds(island05); lane_b=bounds(lane_arrow)
lane_left=island04_b['max'][0]
lane_right=island05_b['min'][0]
lane_width=lane_right-lane_left
lane_center=lane_b['center'][0]

# Robot aggregate world bounds and front normal.
robot_pts=[]
for o in target.objects:
    if o.type=='MESH':
        robot_pts.extend([o.matrix_world @ Vector(v) for v in o.bound_box])
robot_min=[min(p[i] for p in robot_pts) for i in range(3)]
robot_max=[max(p[i] for p in robot_pts) for i in range(3)]
robot_dims=[robot_max[i]-robot_min[i] for i in range(3)]
robot_center=[(robot_min[i]+robot_max[i])/2 for i in range(3)]
shell=bpy.data.objects['T41_WHITE_01_cabinet_shell']
front_normal=(shell.matrix_world.to_3x3() @ Vector((0,-1,0))).normalized()
robot_front_x=robot_max[0]
robot_front_y=[robot_min[1],robot_max[1]]

# Vehicle_01 front direction is independently inferred from headlamp and tail-lamp locations.
vehicle_body=bpy.data.objects['vehicle_01__body__582']
windows=bpy.data.objects['vehicle_01__windows__583']
head=bounds(bpy.data.objects['vehicle_01__headlight__590'])['center']
tail=bounds(bpy.data.objects['vehicle_01__tail_light__591'])['center']
vehicle_front=Vector(head)-Vector(tail)
vehicle_front.normalize()
vehicle_b=bounds(vehicle_body)
window_b=bounds(windows)
driver_side_x=window_b['min'][0]
window_y=[window_b['min'][1],window_b['max'][1]]
window_y_center=sum(window_y)/2
window_z=[window_b['min'][2],window_b['max'][2]]
window_z_center=sum(window_z)/2
clearance_x=driver_side_x-robot_front_x
overlap_y=max(0.0,min(robot_front_y[1],window_y[1])-max(robot_front_y[0],window_y[0]))
overlap_fraction=overlap_y/(robot_front_y[1]-robot_front_y[0])
center_offset_y=window_y_center-robot_center[1]
to_window=Vector((driver_side_x-robot_front_x,window_y_center-robot_center[1],window_z_center-robot_center[2])).normalized()
facing_dot=front_normal.dot(to_window)
facing_angle=math.degrees(math.acos(max(-1.0,min(1.0,facing_dot))))

# Check vehicle remains within the target lane and robot remains on island_04.
vehicle_within_lane=(vehicle_b['min'][0]>=lane_left and vehicle_b['max'][0]<=lane_right)
vehicle_left_margin=vehicle_b['min'][0]-lane_left
vehicle_right_margin=lane_right-vehicle_b['max'][0]
robot_on_island04=(robot_min[0]>=island04_b['min'][0] and robot_max[0]<=island04_b['max'][0])
robot_inner_margin=island04_b['max'][0]-robot_max[0]
robot_outer_margin=robot_min[0]-island04_b['min'][0]

full=glb_info(FULL_GLB)
robot=glb_info(ROBOT_GLB)
assert lane_ids==[f'{i:02d}' for i in range(1,11)] and island_ids==[f'{i:02d}' for i in range(1,10)] and booth_ids==[f'{i:02d}' for i in range(1,10)]
assert lane_width>3.0 and vehicle_within_lane and robot_on_island04
assert front_normal.x>0.98 and vehicle_front.y>0.98
assert clearance_x>0 and overlap_y>0
assert full['nodes']==1574 and full['meshes']==930
assert robot['nodes']==144 and robot['meshes']==144
assert full['cameras']==0 and full['lights']==0 and robot['cameras']==0 and robot['lights']==0

result={
 'batch':'T41_R15_READ_ONLY_STRUCTURAL_AND_INSTALLATION_AUDIT',
 'date':'2026-12-29',
 'model':MODEL,'model_sha256':sha(MODEL),
 'source_hashes':hashes,
 'scene':{
   'objects':len(scene.objects),'mesh_objects':sum(o.type=='MESH' for o in scene.objects),
   'materials':len(bpy.data.materials),'robot_objects':len(target.objects),
   'robot_meshes':sum(o.type=='MESH' for o in target.objects),
   'lanes':lane_ids,'lane_count':len(lane_ids),
   'island_decks':island_ids,'island_count':len(island_ids),
   'booths':booth_ids,'booth_count':len(booth_ids),
   'canopy_object_count':len(canopy_names),'road_object_count':len(road_names)
 },
 'target_lane':{
   'lane_id':'lane_05','center_x':lane_center,'left_boundary_x':lane_left,
   'right_boundary_x':lane_right,'width_m':lane_width,
   'vehicle_01_bounds':vehicle_b,'vehicle_within_lane':vehicle_within_lane,
   'vehicle_left_margin_m':vehicle_left_margin,'vehicle_right_margin_m':vehicle_right_margin,
   'robot_island':'island_04','robot_bounds_min':robot_min,'robot_bounds_max':robot_max,
   'robot_on_island_04':robot_on_island04,'robot_inner_margin_m':robot_inner_margin,
   'robot_outer_margin_m':robot_outer_margin
 },
 'interaction_alignment':{
   'robot_front_normal_world':[round(front_normal.x,6),round(front_normal.y,6),round(front_normal.z,6)],
   'vehicle_front_direction_world':[round(vehicle_front.x,6),round(vehicle_front.y,6),round(vehicle_front.z,6)],
   'driver_side':'negative X side of vehicle_01',
   'driver_side_glass_object':windows.name,
   'robot_dimensions_m':[round(v,6) for v in robot_dims],
   'robot_front_x':robot_front_x,
   'driver_side_glass_x':driver_side_x,
   'front_to_glass_clearance_m':clearance_x,
   'robot_front_y_range':robot_front_y,
   'side_glass_y_range':window_y,
   'side_glass_center_y':window_y_center,
   'robot_center_y':robot_center[1],
   'longitudinal_center_offset_m':center_offset_y,
   'front_face_to_glass_direction_angle_deg':facing_angle,
   'longitudinal_overlap_m':overlap_y,
   'robot_front_width_overlap_ratio':overlap_fraction,
   'interpretation':'Front normal faces the driver side; robot front face overlaps the combined side-glass envelope. The vehicle windows are a single combined mesh, not separated into individual front-door panes; exact driver eye/window center is therefore approximate.'
 },
 'glb_validation':{'full_station':full,'robot':robot},
 'checks':{
   'all_ten_lanes_present':len(lane_ids)==10,
   'all_nine_islands_present':len(island_ids)==9,
   'all_nine_booths_present':len(booth_ids)==9,
   'canopy_present':len(canopy_names)>0,
   'roads_present':len(road_names)>0,
   'vehicle_within_target_lane':vehicle_within_lane,
   'robot_on_island_04':robot_on_island04,
   'robot_front_faces_driver_side':front_normal.x>0.98,
   'vehicle_front_is_positive_y':vehicle_front.y>0.98,
   'robot_front_overlaps_side_glass':overlap_y>0,
   'all_source_checkpoint_hashes_unchanged':all(v['matches'] for v in hashes.values()),
   'full_glb_excludes_cameras_and_lights':full['cameras']==0 and full['lights']==0,
   'robot_glb_excludes_cameras_and_lights':robot['cameras']==0 and robot['lights']==0
 },
 'physical_1to1_accepted':False,
 'geometry_modified':False,
 'limitations':[
  'This is a read-only audit; no model geometry or transforms were changed.',
  'The vehicle side-glass is one combined mesh, so the exact front-door pane/driver eye point cannot be isolated from this source vehicle mesh.',
  'Robot dimensions remain model dimensions estimated from photographs, not manufacturer-certified or site-measured dimensions.'
 ]
}
os.makedirs(os.path.dirname(OUT),exist_ok=True)
with open(OUT,'w',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
md=f"""# T41 R15 结构与安装关系审计

日期：2026-12-29
审计方式：Blender 5.3.1 后台只读；未保存或修改 R14 模型。

## 场景完整性

- 场景对象：{len(scene.objects)}；网格对象：{sum(o.type=='MESH' for o in scene.objects)}；材质：{len(bpy.data.materials)}。
- 车道：{len(lane_ids)} 条（{', '.join(lane_ids)}）。
- 收费岛：{len(island_ids)} 个；收费亭：{len(booth_ids)} 个。
- 雨棚组件：{len(canopy_names)} 个；道路组件：{len(road_names)} 个。
- 白色机器人集合：{len(target.objects)} objects / {sum(o.type=='MESH' for o in target.objects)} Mesh。
- T40原始基线、R10、R12、R13、R14五个文件 SHA-256 均与已记录值一致。

## 目标车道安装关系

- 目标车道：lane_05；中心 X={lane_center:.3f}m；岛间净宽约 {lane_width:.3f}m。
- 车辆 vehicle_01 的横向包围盒位于目标车道边界内，左右模型余量分别 {vehicle_left_margin:.3f}m / {vehicle_right_margin:.3f}m。
- 机器人位于 island_04 岛面范围内，内/外侧模型余量分别 {robot_inner_margin:.3f}m / {robot_outer_margin:.3f}m。
- 机器人模型尺寸：{robot_dims[0]:.3f} × {robot_dims[1]:.3f} × {robot_dims[2]:.3f}m（模型包围盒，不等同实测尺寸）。
- 机器人正面法线约为 +X；车辆前进方向约为 +Y，正面朝向驾驶员侧。
- 机器人前面至驾驶侧玻璃外包围面的横向距离约 {clearance_x:.3f}m；机器人正面与侧玻璃包围区域的纵向重叠约 {overlap_y:.3f}m，占机器人正面宽度 {overlap_fraction*100:.1f}%。
- 机器人中心与整块侧玻璃包围中心纵向偏差约 {center_offset_y:.3f}m。当前车辆玻璃是一个合并网格，没有拆分独立前门玻璃/驾驶员眼点，因此只能确认朝向和区域重叠，不能把该值当作驾驶员视点的精确对中验收。

## GLB 结构

- 完整站点：{full['nodes']} nodes / {full['meshes']} meshes / {full['materials']} materials / {full['textures']} textures / {full['images']} images；camera/light 均为 0。
- 白色机器人：{robot['nodes']} nodes / {robot['meshes']} meshes / {robot['materials']} materials / {robot['textures']} textures / {robot['images']} images；camera/light 均为 0。
- 两份 GLB 文件头、长度、JSON chunk 及节点结构均通过检查。

## 结论

结构完整性、9车道/9收费岛/9收费亭、雨棚/道路资产、车辆车道范围、机器人所在岛面及正面朝向检查通过。驾驶侧玻璃与机器人正面存在有效重叠，但由于车辆玻璃为合并网格，精确驾驶员窗口中心仍是近似值。物理 1:1 未验收，仍需厂家尺寸图或现场实测。

审计 JSON：reports/T41_R15_structure_audit.json
"""
with open(MD,'w',encoding='utf-8') as f:f.write(md)
print('T41_R15_AUDIT_COMPLETE')
print(json.dumps(result,ensure_ascii=False))
print('REPORT',MD)
