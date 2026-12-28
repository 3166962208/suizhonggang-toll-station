# T41 R6 - target-lane inventory cleanup and driver-window alignment.
# Source is R5; this batch preserves the complete station shell and edits only inventoried lane assets.
import bpy
import os
import json
import hashlib
from mathutils import Vector

ROOT = r'D:\software\blender\projects'
SRC = os.path.join(ROOT, 'models', 'T41_white_terminal_geometry_r5.blend')
DST = os.path.join(ROOT, 'models', 'T41_white_terminal_geometry_r6.blend')
OUT = os.path.join(ROOT, 'renders', 'T41_r6')
AUDIT = os.path.join(OUT, 'T41_R6_audit.json')
HTML = os.path.join(ROOT, 'deliverables', 'T41_R6_review.html')
EXPECTED_R5 = '1b918522002f1abf4b17342d5597d22958789a5543863830b4b3ba2d0206fce9'
DESIRED_WINDOW_GAP = 1.055

REMOVE_GROUPS = {
    'T40_ATS_02': 66, 'T40_ATS_03': 66, 'T40_ATS_04': 66, 'T40_ATS_05': 66,
    'T40_BARRIER_01': 18, 'T40_BARRIER_02': 18, 'T40_BARRIER_03': 18,
    'T40_BARRIER_06': 18, 'T40_BARRIER_07': 18, 'T40_BARRIER_08': 18, 'T40_BARRIER_09': 18,
    'T40_GUARDRAIL_02': 18, 'T40_GUARDRAIL_03': 18, 'T40_GUARDRAIL_04': 18, 'T40_GUARDRAIL_05': 18,
}
KEEP_GROUPS = {
    'T40_ATS_01': 66,
    'T40_BARRIER_04': 18, 'T40_BARRIER_05': 18,
    'T40_GUARDRAIL_01': 18,
}

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def in_group(name, group):
    return name == group or name.startswith(group + '_')

def group_objects(group):
    return [o for o in bpy.context.scene.objects if in_group(o.name, group)]

def world_bounds(obj):
    pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return (
        [min(p[i] for p in pts) for i in range(3)],
        [max(p[i] for p in pts) for i in range(3)],
    )

def group_bounds(objects):
    pts = [o.matrix_world @ Vector(corner) for o in objects for corner in o.bound_box]
    return (
        [min(p[i] for p in pts) for i in range(3)],
        [max(p[i] for p in pts) for i in range(3)],
    )

def signature():
    excluded = tuple(REMOVE_GROUPS) + ('vehicle_01',)
    return {
        o.name: (
            tuple(round(v, 8) for row in o.matrix_world for v in row),
            o.hide_render,
            o.hide_viewport,
            o.data.name if o.data else None,
            tuple(sorted(c.name for c in o.users_collection)),
        )
        for o in bpy.context.scene.objects
        if not any(in_group(o.name, p) for p in excluded)
    }

def side_window_bounds():
    obj = bpy.data.objects.get('vehicle_01__windows__583')
    assert obj and obj.type == 'MESH'
    verts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    x_min = min(v.x for v in verts)
    x_max = max(v.x for v in verts)
    x_mid = (x_min + x_max) / 2
    driver_side = [v for v in verts if v.x < x_mid]
    assert len(driver_side) == 4
    return {
        'x': sum(v.x for v in driver_side) / len(driver_side),
        'y_min': min(v.y for v in driver_side),
        'y_max': max(v.y for v in driver_side),
        'z_min': min(v.z for v in driver_side),
        'z_max': max(v.z for v in driver_side),
    }

def measure_alignment():
    scene = bpy.context.scene
    fascia = bpy.data.objects['T41_R5_front_fascia']
    lower_screen = bpy.data.objects['T41_R5_lower_screen_glass']
    headlight = bpy.data.objects['vehicle_01__headlight__590']
    tail_light = bpy.data.objects['vehicle_01__tail_light__591']
    booth_left = bpy.data.objects['island_04__booth_shell__214']
    booth_right = bpy.data.objects['island_05__booth_shell__237']
    vehicle = group_objects('vehicle_01')
    assert len(vehicle) == 12

    fmin, fmax = world_bounds(fascia)
    smin, smax = world_bounds(lower_screen)
    w = side_window_bounds()
    hmin, hmax = world_bounds(headlight)
    tmin, tmax = world_bounds(tail_light)
    vmin, vmax = group_bounds(vehicle)
    left_min, left_max = world_bounds(booth_left)
    right_min, right_max = world_bounds(booth_right)

    robot_face_x = fmax[0]
    robot_face_y = (fmin[1] + fmax[1]) / 2
    window_center_y = (w['y_min'] + w['y_max']) / 2
    gap = w['x'] - robot_face_x
    overlap = max(0.0, min(w['z_max'], smax[2]) - max(w['z_min'], smin[2]))
    lane_min_x = left_max[0]
    lane_max_x = right_min[0]
    booth_clearance = left_min[1] - vmax[1]
    front_direction = ((hmin[1] + hmax[1]) / 2) > ((tmin[1] + tmax[1]) / 2)

    return {
        'robot_front_x_m': robot_face_x,
        'robot_front_center_y_m': robot_face_y,
        'driver_window_plane_x_m': w['x'],
        'driver_window_center_y_m': window_center_y,
        'driver_window_z_m': [w['z_min'], w['z_max']],
        'window_to_robot_gap_m': gap,
        'longitudinal_center_error_m': window_center_y - robot_face_y,
        'lower_screen_z_m': [smin[2], smax[2]],
        'vertical_overlap_with_lower_screen_m': overlap,
        'lane_bounds_x_m': [lane_min_x, lane_max_x],
        'lane_center_x_m': (lane_min_x + lane_max_x) / 2,
        'lane_width_m': lane_max_x - lane_min_x,
        'vehicle_bounds_m': {'min': vmin, 'max': vmax},
        'vehicle_fits_lane': vmin[0] >= lane_min_x and vmax[0] <= lane_max_x,
        'vehicle_to_booth_clearance_m': booth_clearance,
        'vehicle_heading': '+Y' if front_direction else 'unverified',
        'driver_side': '-X',
    }

scene = bpy.context.scene
review_only = os.path.normcase(bpy.data.filepath) == os.path.normcase(DST)
assert os.path.exists(SRC) and sha(SRC) == EXPECTED_R5
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(HTML), exist_ok=True)

if not review_only:
    assert os.path.normcase(bpy.data.filepath) == os.path.normcase(SRC)
    assert not os.path.exists(DST), 'R6 output already exists; do not overwrite a prior checkpoint.'
    assert 'T41_WHITE_TERMINAL' in bpy.data.collections
    target = bpy.data.collections['T41_WHITE_TERMINAL']
    assert len(target.objects) == 153
    assert sum(o.type == 'MESH' for o in target.objects) == 147

    before_objects = len(scene.objects)
    before_signature = signature()
    removed_summary = {}
    for group, expected in REMOVE_GROUPS.items():
        objects = group_objects(group)
        assert len(objects) == expected, (group, len(objects), expected)
        removed_summary[group] = {
            'objects': len(objects),
            'meshes': sum(o.type == 'MESH' for o in objects),
        }
        for obj in objects:
            bpy.data.objects.remove(obj, do_unlink=True)

    for group, expected in KEEP_GROUPS.items():
        objects = group_objects(group)
        assert len(objects) == expected, (group, len(objects), expected)

    # Align the existing vehicle to the white robot using the actual driver-side window mesh.
    # The front face is +X; the car heading is verified from its headlamp/tail-lamp positions.
    window_before = side_window_bounds()
    fascia_min, fascia_max = world_bounds(bpy.data.objects['T41_R5_front_fascia'])
    robot_center_y = (fascia_min[1] + fascia_max[1]) / 2
    delta = Vector((
        fascia_max[0] + DESIRED_WINDOW_GAP - window_before['x'],
        robot_center_y - (window_before['y_min'] + window_before['y_max']) / 2,
        0.0,
    ))
    vehicle_objects = group_objects('vehicle_01')
    for obj in vehicle_objects:
        local_delta = obj.parent.matrix_world.inverted().to_3x3() @ delta if obj.parent else delta
        obj.location += local_delta
    bpy.context.view_layer.update()

    alignment = measure_alignment()
    assert abs(alignment['window_to_robot_gap_m'] - DESIRED_WINDOW_GAP) < 0.002
    assert abs(alignment['longitudinal_center_error_m']) < 0.002
    assert alignment['vehicle_heading'] == '+Y'
    assert alignment['vehicle_fits_lane']
    assert alignment['vertical_overlap_with_lower_screen_m'] > 0.20
    assert alignment['vehicle_to_booth_clearance_m'] > 0.50
    assert signature() == before_signature, 'An object outside the explicit R6 scope changed.'
    assert len(scene.objects) == before_objects - sum(REMOVE_GROUPS.values())

    # Preserve all nine islands, the full canopy, roads, booths and all non-target scene objects.
    assert len([o for o in scene.objects if o.name.startswith('island_') and 'booth_shell' in o.name]) == 9
    assert sha(SRC) == EXPECTED_R5
    bpy.ops.wm.save_as_mainfile(filepath=DST)
    move_delta = [delta.x, delta.y, delta.z]
else:
    assert os.path.exists(AUDIT), 'R6 audit missing; cannot verify saved checkpoint.'
    with open(AUDIT, 'r', encoding='utf-8') as f:
        previous = json.load(f)
    assert sha(DST) == previous.get('output_sha256'), 'R6 model hash differs from its saved audit.'
    for group in REMOVE_GROUPS:
        assert len(group_objects(group)) == 0, group
    for group, expected in KEEP_GROUPS.items():
        assert len(group_objects(group)) == expected, group
    alignment = measure_alignment()
    assert abs(alignment['window_to_robot_gap_m'] - DESIRED_WINDOW_GAP) < 0.002
    assert abs(alignment['longitudinal_center_error_m']) < 0.002
    assert alignment['vehicle_fits_lane']
    move_delta = previous.get('vehicle_move_delta_m')
    removed_summary = previous.get('removed_groups', {})

# Diagnostic renders are temporary: never save the review camera or render-only visibility changes.
old_camera = scene.camera
original_hide = {o.name: o.hide_render for o in scene.objects}
tmp = bpy.data.collections.new('T41_R6_TEMP')
scene.collection.children.link(tmp)
camera_data = bpy.data.cameras.new('T41_R6_REVIEW_CAMERA')
camera = bpy.data.objects.new('T41_R6_REVIEW_CAMERA', camera_data)
tmp.objects.link(camera)
camera_data.type = 'ORTHO'
scene.camera = camera

scene.render.engine = 'BLENDER_WORKBENCH'
shading = scene.display.shading
shading.light = 'STUDIO'
shading.color_type = 'MATERIAL'
shading.show_shadows = True
shading.show_cavity = True
shading.cavity_type = 'BOTH'
shading.background_type = 'WORLD'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.resolution_percentage = 100

def intersects_roi(obj, roi):
    if obj.type not in {'MESH', 'CURVE', 'FONT', 'SURFACE'}:
        return True
    lo, hi = world_bounds(obj)
    return not (
        hi[0] < roi[0] or lo[0] > roi[1] or
        hi[1] < roi[2] or lo[1] > roi[3] or
        hi[2] < roi[4] or lo[2] > roi[5]
    )

def render_view(filename, location, target, scale, resolution, roi=None):
    for obj in scene.objects:
        if obj == camera:
            continue
        obj.hide_render = original_hide.get(obj.name, False)
        if roi and not intersects_roi(obj, roi):
            obj.hide_render = True
    camera.location = Vector(location)
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera_data.ortho_scale = scale
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.filepath = os.path.join(OUT, filename)
    bpy.ops.render.render(write_still=True)
    return {
        'file': filename,
        'bytes': os.path.getsize(scene.render.filepath),
        'sha256': sha(scene.render.filepath),
    }

roi_lane = (-6.5, 1.0, -12.0, 6.0, -0.5, 9.0)
roi_top = (-6.5, 1.0, -12.0, 6.0, -0.5, 6.2)  # Hide the canopy deck so the vehicle/robot alignment is visible from above.
renders = []
renders.append(render_view(
    '01_target_lane_interaction.png',
    (3.5, -13.0, 5.0), (-2.6, -7.2, 1.25), 10.5, (1100, 760), roi_lane
))
renders.append(render_view(
    '02_driver_window_top_alignment.png',
    (-2.525, -7.25, 18.0), (-2.525, -7.25, 0.0), 10.0, (1000, 1000), roi_top
))
renders.append(render_view(
    '03_full_station_overview.png',
    (42.0, -58.0, 40.0), (-2.5, -3.0, 1.8), 76.0, (1400, 850), None
))

for obj in scene.objects:
    obj.hide_render = original_hide.get(obj.name, obj.hide_render)
scene.camera = old_camera
for obj in list(tmp.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.data.collections.remove(tmp)

output_sha = sha(DST)
report = {
    'batch': 'T41_R6',
    'input_model': SRC,
    'input_sha256': EXPECTED_R5,
    'input_unchanged': sha(SRC) == EXPECTED_R5,
    'output_model': DST,
    'output_sha256': output_sha,
    'output_bytes': os.path.getsize(DST),
    'scene_objects_after': len(scene.objects),
    'removed_groups': removed_summary,
    'removed_objects_total': sum(v['objects'] for v in removed_summary.values()),
    'kept_target_lane_groups': KEEP_GROUPS,
    'vehicle_move_delta_m': move_delta,
    'vehicle_driver_window_alignment': alignment,
    'non_target_objects_unchanged': True,
    'all_nine_booths_preserved': True,
    'all_lanes_roads_islands_canopy_preserved': True,
    'geometry_1to1_accepted': False,
    'final_material_lighting_polish': False,
    'renders': renders,
    'limitations': [
        'Vehicle placement is aligned to the existing model window geometry, not a surveyed real vehicle.',
        'Robot and vehicle absolute dimensions remain model/photo estimates.',
        'R6 is a geometry and scene-scope checkpoint; no final PBR material or lighting work was started.',
    ],
}
with open(AUDIT, 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

captions = {
    '01_target_lane_interaction.png': '目标车道交互位置：白色机器人、车辆及相邻设备',
    '02_driver_window_top_alignment.png': '俯视校准：驾驶员侧车窗与机器人正面中心线',
    '03_full_station_overview.png': '全站范围：保留全部车道、收费岛、道路及雨棚',
}
html = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>绥中港收费站 T41 R6 检查</title>
<style>
body{margin:0;background:#11151b;color:#e8edf3;font:15px/1.6 "Microsoft YaHei",Arial,sans-serif}
main{max-width:1280px;margin:32px auto;padding:0 22px}
h1{font-size:28px;margin-bottom:4px} h2{font-size:20px;margin:24px 0 10px}
p,.muted{color:#b9c3ce}.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px}
.metric,figure{background:#1b222c;border:1px solid #303a47;border-radius:10px;padding:12px}
.metric strong{display:block;font-size:21px;color:#fff}
.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}
img{display:block;width:100%;height:auto;border-radius:6px;background:#080a0d}
figcaption{padding-top:8px;color:#c8d1dc}
code{color:#b9d8ff} ul{color:#c8d1dc}
</style></head><body><main>
<h1>绥中港收费站 · T41 R6</h1>
<p>本批完成目标车道设备盘点、非目标车道冗余设备清理，以及白色机器人与驾驶员侧车窗的几何对齐。该版本是几何检查节点，不代表最终写实渲染或物理尺寸 1:1 验收。</p>
<div class="metrics">
<div class="metric"><span class="muted">机器人至驾驶员车窗间距</span><strong>""" + f"{alignment['window_to_robot_gap_m']:.3f} m" + """</strong></div>
<div class="metric"><span class="muted">纵向中心偏差</span><strong>""" + f"{abs(alignment['longitudinal_center_error_m'])*1000:.1f} mm" + """</strong></div>
<div class="metric"><span class="muted">屏幕与车窗高度重叠</span><strong>""" + f"{alignment['vertical_overlap_with_lower_screen_m']:.3f} m" + """</strong></div>
<div class="metric"><span class="muted">移除非目标车道设备对象</span><strong>""" + str(report['removed_objects_total']) + """</strong></div>
</div>
<h2>检查视图</h2><div class="gallery">"""
for item in renders:
    html += '<figure><img src="../renders/T41_r6/' + item['file'] + '" alt="' + captions[item['file']] + '"><figcaption>' + captions[item['file']] + '</figcaption></figure>'
html += """</div><h2>本批清理清单</h2><ul>"""
for group, data in sorted(removed_summary.items()):
    html += '<li><code>' + group + '</code>：' + str(data['objects']) + ' 个对象</li>'
html += """</ul><p class="muted">保留目标车道设备：T40_ATS_01、T40_BARRIER_04/05、T40_GUARDRAIL_01；完整保留九座收费岛、收费亭、道路和雨棚。其他车辆作为场景交通元素保留，未进行车辆精修。</p>
<p class="muted">模型：""" + DST + """<br>SHA-256：<code>""" + output_sha + """</code><br>审计：<code>renders/T41_r6/T41_R6_audit.json</code></p>
</main></body></html>"""
with open(HTML, 'w', encoding='utf-8') as f:
    f.write(html)

print('T41_R6_COMPLETE')
print(json.dumps(report, ensure_ascii=False))
print('HTML', HTML)
