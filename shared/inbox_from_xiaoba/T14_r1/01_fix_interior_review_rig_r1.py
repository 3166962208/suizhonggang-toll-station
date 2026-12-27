"""T14 r1: replace the failed T13 view with geometry-tested framing and restrained fill."""
from pathlib import Path
import bpy
import json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")
MODELS, RENDERS, LOGS = ROOT / "models", ROOT / "renders", ROOT / "logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)

INPUT = MODELS / "T13_booth_operator_console_review.blend"
OUTPUT = MODELS / "T14_booth_operator_console_review.blend"
RENDER = RENDERS / "T14_booth_operator_console_preview.png"
REPORT = LOGS / "T14_booth_operator_console_report.json"
if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T13_booth_operator_console_review.blend")

scene = bpy.context.scene
overview_camera = scene.camera
base_count = len(scene.objects)
required = [
    "T13_Interior_Review", "T13_Console_Fill",
    "T11_Monitor_Display", "T11_Monitor_Bezel",
    "T11_Keyboard_Base", "T12_Keyboard_Keycaps",
    "T12_Keyboard_Spacebar", "T11_Mouse_Body",
]
missing = [n for n in required if bpy.data.objects.get(n) is None]
if missing:
    raise RuntimeError("Missing required objects: " + ", ".join(missing))

camera = bpy.data.objects["T13_Interior_Review"]
light = bpy.data.objects["T13_Console_Fill"]
display = bpy.data.objects["T11_Monitor_Display"]
keyboard = bpy.data.objects["T11_Keyboard_Base"]
mouse = bpy.data.objects["T11_Mouse_Body"]
if camera.type != "CAMERA" or light.type != "LIGHT":
    raise RuntimeError("T13 review camera/light type mismatch")

def center(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return sum(pts, Vector()) / 8

bpy.context.view_layer.update()
display_center, keyboard_center, mouse_center = center(display), center(keyboard), center(mouse)
target = display_center * 0.58 + keyboard_center * 0.34 + mouse_center * 0.08
focus = [display, keyboard, mouse]
allowed = {
    "T11_Monitor_Display", "T11_Monitor_Bezel",
    "T11_Keyboard_Base", "T12_Keyboard_Keycaps",
    "T12_Keyboard_Spacebar", "T11_Mouse_Body",
    "Booth_Service_Glass",
}
# T13 failed from the negative-Y side. Test several positions on the +X/front
# side and select the one with the clearest direct rays to all three devices.
offsets = [
    Vector((0.78, 0.38, 0.42)),
    Vector((0.78, 0.12, 0.42)),
    Vector((0.82, 0.62, 0.38)),
    Vector((0.72, -0.12, 0.45)),
]
depsgraph = bpy.context.evaluated_depsgraph_get()
candidate_results = []
best_score, best_location = -1, None
for offset in offsets:
    location = target + offset
    camera.location = location
    camera.rotation_euler = (target - location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 24
    bpy.context.view_layer.update()
    origin = camera.matrix_world.translation
    visible, blockers = 0, []
    for obj in focus:
        point = center(obj)
        direction = point - origin
        hit, hit_loc, normal, face, hit_obj, matrix = scene.ray_cast(
            depsgraph, origin, direction.normalized(), distance=direction.length
        )
        if not hit or (hit_obj and hit_obj.name in allowed):
            visible += 1
        else:
            blockers.append({"target": obj.name, "blocker": hit_obj.name if hit_obj else "unknown"})
    candidate_results.append({
        "location": list(location), "visible_targets": visible, "blockers": blockers
    })
    if visible > best_score:
        best_score, best_location = visible, location.copy()

if best_location is None or best_score < 2:
    raise RuntimeError("No usable camera position; all candidates are obstructed: " +
                       json.dumps(candidate_results, ensure_ascii=False))

camera.location = best_location
camera.rotation_euler = (target - best_location).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 24
camera.data.clip_start, camera.data.clip_end = 0.02, 12
camera.data.dof.use_dof = False
camera["T14_target"] = list(target)
camera["T14_visible_target_count"] = best_score

# Reduce the failed 115W fill to a restrained neutral 22W soft source.
light.location = target + Vector((0.28, 0.12, 0.72))
light.rotation_euler = (target - light.location).to_track_quat("-Z", "Y").to_euler()
light.data.energy = 22
light.data.shape = "DISK"
light.data.size = 0.90
light.data.color = (1.0, 1.0, 1.0)

scene.render.filepath = str(RENDER)
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x, scene.render.resolution_y = 900, 675
scene.render.resolution_percentage = 100
bpy.context.view_layer.update()

projected = {}
for obj in focus:
    coords = [world_to_camera_view(scene, camera, obj.matrix_world @ Vector(c))
              for c in obj.bound_box]
    projected[obj.name] = {
        "min_x": min(p.x for p in coords), "max_x": max(p.x for p in coords),
        "min_y": min(p.y for p in coords), "max_y": max(p.y for p in coords),
        "in_front": all(p.z > 0 for p in coords),
    }

report = {
    "stage": "T14_r1",
    "input_model": "models/T13_booth_operator_console_review.blend",
    "output_model": "models/T14_booth_operator_console_review.blend",
    "render": "renders/T14_booth_operator_console_preview.png",
    "base_objects": base_count, "total_objects": len(scene.objects),
    "modified_objects": [camera.name, light.name],
    "geometry_modified": False,
    "display_center": list(display_center),
    "keyboard_center": list(keyboard_center),
    "mouse_center": list(mouse_center),
    "camera_target": list(target),
    "selected_camera_location": list(best_location),
    "camera_lens_mm": camera.data.lens,
    "candidate_results": candidate_results,
    "projected_bounds": projected,
    "fill_light_energy_w": light.data.energy,
    "fill_light_size_m": light.data.size,
    "geometry_validation_passed": len(scene.objects) == base_count,
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Save the native model with its original overview camera and exposure.
original_exposure = scene.view_settings.exposure
scene.camera = overview_camera
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T14 MODEL SAVED", json.dumps(report, ensure_ascii=False), flush=True)

# Render only the review image with reduced exposure; restore scene settings after.
scene.camera = camera
scene.view_settings.exposure = -0.5
print("T14 INTERIOR RENDER START", flush=True)
bpy.ops.render.render(write_still=True)
scene.camera = overview_camera
scene.view_settings.exposure = original_exposure
print("T14 RENDER SAVED", str(RENDER), flush=True)
print("T14 COMPLETED", flush=True)
