# P05 review wrapper: render the corrected standalone r02 model without saving the Blend.
import sys
from pathlib import Path

render_script = Path("D:/software/blender/projects/scripts/T41_P04_robot_only_multiview_render_r02.py")
source = render_script.read_text(encoding="utf-8")
source = source.replace(
    'MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r01.blend")',
    'MODEL = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r03.blend")'
)
source = source.replace(
    'RENDER_DIR = Path("D:/software/blender/projects/renders/T41_robot_only")',
    'RENDER_DIR = Path("D:/software/blender/projects/renders/T41_robot_only_r03")'
)
source = source.replace('if len(robot_parts) != 149:', 'if len(robot_parts) != 147:')
source = source.replace('Expected 149 robot parts; got ', 'Expected 147 robot parts; got ')
source = source.replace('view_name + "_r02.png"', 'view_name + "_r01.png"')
source = source.replace('("T41_P04_" + view_name + "_render_r02.json")', '("T41_P06_" + view_name + "_render_r01.json")')
exec(compile(source, str(render_script), "exec"), globals(), globals())
