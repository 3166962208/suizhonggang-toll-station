"""T13 r1: create an unobstructed, better-lit operator-console review view."""
from pathlib import Path
import bpy
import json
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")
MODELS, RENDERS, LOGS = ROOT / "models", ROOT / "renders", ROOT / "logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)

INPUT = MODELS / "T12_booth_operator_console_refined.blend"
OUTPUT = MODELS / "T13_booth_operator_console_review.blend"
RENDER = RENDERS / "T13_booth_operator_console_preview.png"
REPORT = LOGS / "T13_booth_operator_console_report.json"
if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T12_booth_operator_console_refined.blend")

scene = bpy.context.scene
overview_camera = scene.camera
base_count = len(scene.objects)
required = [
    "T11_Monitor_Display", "T11_Monitor_Bezel",
    "T11_Keyboard_Base", "T12_Keyboard_Keycaps",
    "T12_Keyboard_Spacebar", "T11_Mouse_Body",
]
missing = [n for n in required if bpy.data.objects.get(n) is None]
if missing:
    raise RuntimeError("Missing console objects: " + ", ".join(missing))
if bpy.data.collections.get("20_T13_Interior_Review_Rig"):
    raise RuntimeError("T13 collection already exists; refusing duplicate run")

def world_center(obj):
    points = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return Vector((
        sum(p.x for p in points) / 8,
        sum(p.y for p in points) / 8,
        sum(p.z for p in points) / 8,
    ))

display = bpy.data.objects["T11_Monitor_Display"]
keyboard = bpy.data.objects["T11_Keyboard_Base"]
mouse = bpy.data.objects["T11_Mouse_Body"]
display_center = world_center(display)
keyboard_center = world_center(keyboard)
mouse_center = world_center(mouse)

# Aim between the monitor and input devices, from the opposite side of the
# foreground window mullion seen in T12. Keep the camera in front of the screen (+X).
target = display_center * 0.58 + keyboard_center * 0.34 + mouse_center * 0.08
camera_location = Vector((-1.78, -3.96, 1.86))
if camera_location.x <= display_center.x:
    raise RuntimeError("Review camera must remain in front of monitor (+X)")
if (camera_location - target).length < 0.35:
    raise RuntimeError("Review camera is too close to the console")

collection = bpy.data.collections.new("20_T13_Interior_Review_Rig")
scene.collection.children.link(collection)

camera_data = bpy.data.cameras.new("T13_Interior_Review_Data")
camera = bpy.data.objects.new("T13_Interior_Review", camera_data)
collection.objects.link(camera)
camera.location = camera_location
camera.rotation_euler = (target - camera_location).to_track_quat("-Z", "Y").to_euler()
camera_data.lens = 32
camera_data.clip_start = 0.02
camera_data.clip_end = 12
camera["review_only"] = True
camera["T13_target"] = list(target)

# A soft neutral fill light lifts the dark console without changing geometry.
light_data = bpy.data.lights.new("T13_Console_Fill_Data", type="AREA")
light_data.energy = 115
light_data.shape = "DISK"
light_data.size = 0.75
light = bpy.data.objects.new("T13_Console_Fill", light_data)
collection.objects.link(light)
light.location = (-1.92, -3.86, 2.02)
light.rotation_euler = (target - light.location).to_track_quat("-Z", "Y").to_euler()
light["review_only"] = True

scene.render.filepath = str(RENDER)
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x = 900
scene.render.resolution_y = 675
scene.render.resolution_percentage = 100

bpy.context.view_layer.update()
if len(scene.objects) != base_count + 2:
    raise RuntimeError("Unexpected object count after review rig creation")
report = {
    "stage": "T13_r1",
    "input_model": "models/T12_booth_operator_console_refined.blend",
    "output_model": "models/T13_booth_operator_console_review.blend",
    "render": "renders/T13_booth_operator_console_preview.png",
    "base_objects": base_count,
    "added_objects": [camera.name, light.name],
    "added_mesh_objects": 0,
    "added_camera_objects": 1,
    "added_light_objects": 1,
    "total_objects": len(scene.objects),
    "display_center": list(display_center),
    "keyboard_center": list(keyboard_center),
    "mouse_center": list(mouse_center),
    "camera_location": list(camera_location),
    "camera_target": list(target),
    "camera_lens_mm": camera_data.lens,
    "fill_light_energy_w": light_data.energy,
    "geometry_modified": False,
    "geometry_validation_passed": True,
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Preserve the original overview camera as the active camera in the saved model.
scene.camera = overview_camera
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T13 MODEL SAVED", json.dumps(report, ensure_ascii=False), flush=True)

scene.camera = camera
print("T13 INTERIOR RENDER START", flush=True)
bpy.ops.render.render(write_still=True)
scene.camera = overview_camera
print("T13 RENDER SAVED", str(RENDER), flush=True)
print("T13 COMPLETED", flush=True)
