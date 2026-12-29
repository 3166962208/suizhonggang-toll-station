# Non-destructive diagnostic: hide the overlapping service-door frame and render the black door beneath it.
import bpy
import sys
from pathlib import Path

frame = bpy.data.objects.get("T41_R5_service_door_frame")
door = bpy.data.objects.get("T41_R5_service_dark_door")
if frame is None or door is None:
    raise RuntimeError("Service door frame or dark door object is missing.")

frame.hide_render = True
door.hide_render = False

render_script = Path("D:/software/blender/projects/scripts/T41_P04_robot_only_multiview_render.py")
source = render_script.read_text(encoding="utf-8")
source = source.replace(
    'RENDER_DIR = Path("D:/software/blender/projects/renders/T41_robot_only")',
    'RENDER_DIR = Path("D:/software/blender/projects/renders/T41_robot_only/diagnostics")'
)
sys.argv = ["blender", "--", "service", "8", "512"]
exec(compile(source, str(render_script), "exec"), globals(), globals())
