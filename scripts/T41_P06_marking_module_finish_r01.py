# T41 P06: align the marking-side grille surround with the charcoal side panel.
# Input r02 is preserved; output is a new standalone r03 Blend.
import bpy
import json
import hashlib
from pathlib import Path

SOURCE = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r02.blend")
OUTPUT = Path("D:/software/blender/projects/models/T41_white_terminal_standalone_r03.blend")
REPORT = Path("D:/software/blender/projects/reports/T41_P06_marking_module_finish_r01.json")
EXPECTED_SOURCE_SHA256 = "d9dbd7edd0019c5e340e70367f425ef99becda6085d122a8200f2da1e1635fbd"

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

if not SOURCE.is_file():
    raise FileNotFoundError(str(SOURCE))
if OUTPUT.exists() or REPORT.exists():
    raise FileExistsError("Refusing to overwrite P06 output/report.")
source_hash_before = sha256_file(SOURCE)
if source_hash_before.lower() != EXPECTED_SOURCE_SHA256:
    raise RuntimeError("Input standalone r02 SHA-256 mismatch.")
if Path(bpy.data.filepath).resolve().as_posix().lower() != SOURCE.resolve().as_posix().lower():
    raise RuntimeError("Unexpected input Blend: " + bpy.data.filepath)

asset = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
root = bpy.data.objects.get("T41_WHITE_01_ROOT")
if asset is None or root is None:
    raise RuntimeError("Standalone robot collection/root is missing.")

surround = bpy.data.objects.get("T41_R5_marking_module_surround")
panel = bpy.data.objects.get("T41_R5_marking_panel")
if surround is None or panel is None:
    raise RuntimeError("Marking-side surround or panel is missing.")

# Photo 13 shows a dark graphite surround continuous with the side panel.
# The previous metallic silver-gray material created a false light-gray plate
# below the grille. Reuse the already photo-calibrated graphite finish.
graphite = bpy.data.materials["T41_PBR_Graphite_SidePanel"]
surround.data.materials.clear()
surround.data.materials.append(graphite)

bpy.context.view_layer.update()
if surround.data.materials[0] != panel.data.materials[0]:
    raise RuntimeError("Marking surround did not inherit the side-panel finish.")

parts = [o for o in asset.all_objects if o != root]
if len(parts) != 147 or len(bpy.data.objects) != 148:
    raise RuntimeError("Unexpected standalone robot object count.")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
REPORT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT), check_existing=False)

output_hash = sha256_file(OUTPUT)
source_hash_after = sha256_file(SOURCE)
if source_hash_before != source_hash_after:
    raise RuntimeError("P06 unexpectedly modified source r02.")

result = {
    "status": "P06_SAVED_AWAITING_REOPEN_VALIDATION",
    "source": str(SOURCE),
    "source_sha256_before": source_hash_before,
    "source_sha256_after": source_hash_after,
    "source_unchanged": source_hash_before == source_hash_after,
    "output": str(OUTPUT),
    "output_bytes": OUTPUT.stat().st_size,
    "output_sha256": output_hash,
    "changed_object": surround.name,
    "previous_material": "T41_PBR_Dark_Anodized_Aluminum",
    "new_material": graphite.name,
    "robot_parts": len(parts),
    "total_objects": len(bpy.data.objects),
    "saved_blend": True,
}
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("P06_RESULT_JSON=" + json.dumps(result, ensure_ascii=False))
print("P06_REPORT=" + str(REPORT))
