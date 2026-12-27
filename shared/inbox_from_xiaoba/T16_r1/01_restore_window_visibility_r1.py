"""T16 r1: restore booth window render visibility and correct object accounting."""
from pathlib import Path
import bpy
import json

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")

MODELS, RENDERS, LOGS = ROOT / "models", ROOT / "renders", ROOT / "logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)

INPUT = MODELS / "T15_booth_operator_console_review.blend"
OUTPUT = MODELS / "T16_booth_operator_console_visibility_fixed.blend"
RENDER = RENDERS / "T16_booth_operator_console_preview.png"
REPORT = LOGS / "T16_booth_operator_console_report.json"

if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T15_booth_operator_console_review.blend")

scene = bpy.context.scene
overview_camera = scene.camera
review_camera = bpy.data.objects.get("T15_Interior_Review")
if overview_camera is None or review_camera is None or review_camera.type != "CAMERA":
    raise RuntimeError("Required overview or T15 interior camera missing")

blocker_names = [
    "Booth_Service_Glass",
    "T06_Service_Frame_Horizontal_Mullion",
    "T06_Service_Frame_Vertical_Mullion",
    "T08_Window_Latch_Box",
    "T08_Window_Latch_Tab",
]
missing = [name for name in blocker_names if bpy.data.objects.get(name) is None]
if missing:
    raise RuntimeError("T15 visibility objects missing: " + ", ".join(missing))

objects = [bpy.data.objects[name] for name in blocker_names]
base_count = len(scene.objects)
if base_count != 310:
    raise RuntimeError("Unexpected T15 object count: expected 310, got %d" % base_count)

# Persist the complete booth: all five objects must render normally.
for obj in objects:
    obj.hide_render = False
scene.camera = overview_camera
bpy.context.view_layer.update()

saved_flags = {obj.name: bool(obj.hide_render) for obj in objects}
if not all(flag is False for flag in saved_flags.values()):
    raise RuntimeError("Failed to restore render visibility")

scene.render.filepath = str(RENDER)
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x = 900
scene.render.resolution_y = 675
scene.render.resolution_percentage = 100

# Save once before the temporary clean interior preview.
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T16 MODEL SAVED WITH ALL WINDOW OBJECTS VISIBLE", flush=True)

render_hidden = []
try:
    # Hide blockers only for this interior inspection image, never in the saved model.
    for obj in objects:
        obj.hide_render = True
        render_hidden.append(obj.name)
    scene.camera = review_camera
    print("T16 INTERIOR RENDER START", flush=True)
    bpy.ops.render.render(write_still=True)
finally:
    for obj in objects:
        obj.hide_render = False
    scene.camera = overview_camera
    bpy.context.view_layer.update()
    # Persist the restored state even if the preview render fails.
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))

report = {
    "stage": "T16_r1",
    "input_model": "models/T15_booth_operator_console_review.blend",
    "output_model": "models/T16_booth_operator_console_visibility_fixed.blend",
    "render": "renders/T16_booth_operator_console_preview.png",
    "base_objects": base_count,
    "total_objects": len(scene.objects),
    "added_objects": [],
    "geometry_modified": False,
    "temporarily_hidden_for_interior_render": render_hidden,
    "saved_hide_render_flags": saved_flags,
    "all_window_objects_visible_in_saved_model": all(
        not bpy.data.objects[name].hide_render for name in blocker_names
    ),
    "active_saved_camera": overview_camera.name,
    "preview_camera": review_camera.name,
    "geometry_validation_passed": len(scene.objects) == 310,
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("T16 REPORT", json.dumps(report, ensure_ascii=False), flush=True)
print("T16 COMPLETED", flush=True)
