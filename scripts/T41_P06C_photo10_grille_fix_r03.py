# P06-C geometry correction from photo 10.
# Opens the protected R02 baseline and saves a new R03. Never overwrites R02.
# No render is performed by this script.
import bpy
import json
import hashlib
from pathlib import Path
from collections import defaultdict
from mathutils import Vector

ROOT = Path("D:/software/blender/projects")
SOURCE = ROOT / "models/T41_white_terminal_standalone_r02_reflector_fix.blend"
OUTPUT = ROOT / "models/T41_white_terminal_standalone_r03_p06c_photo10_grille_fix.blend"
PHOTO = ROOT / "_T40_source/T40/source/user_photos/02_\u767d\u8272\u81ea\u52a9\u7f34\u8d39\u7ec8\u7aef/10_white_terminal_front.jpg"
REPORT = ROOT / "reports/T41_P06C_photo10_grille_fix_r03.json"
EXPECTED_SOURCE_SHA = "7c7e7a8c183d7de9e63235c8c5c6991167147f09a5600fa73da8c1c464ab639c"
CHEVRON_NAMES = (
    "T41_R3_front_chevrons_upper",
    "T41_R3_front_chevrons_lower",
)
UNSUPPORTED_DOT_GRILLES = (
    "T41_R16_front_speaker_grille_upper",
    "T41_R16_front_speaker_grille_lower",
)

def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def connected_components(mesh):
    adjacency = [[] for _ in mesh.vertices]
    for edge in mesh.edges:
        a, b = edge.vertices
        adjacency[a].append(b)
        adjacency[b].append(a)
    unseen = set(range(len(mesh.vertices)))
    result = []
    while unseen:
        root = unseen.pop()
        stack = [root]
        ids = [root]
        while stack:
            current = stack.pop()
            for other in adjacency[current]:
                if other in unseen:
                    unseen.remove(other)
                    stack.append(other)
                    ids.append(other)
        result.append(ids)
    return result

def component_center_world(obj, ids):
    points = [obj.matrix_world @ obj.data.vertices[i].co for i in ids]
    return Vector((
        sum(p.x for p in points) / len(points),
        sum(p.y for p in points) / len(points),
        sum(p.z for p in points) / len(points),
    ))

def inspect_chevrons(obj):
    mesh = obj.data
    comps = connected_components(mesh)
    by_y = defaultdict(list)
    centers = {}
    for ci, ids in enumerate(comps):
        center = component_center_world(obj, ids)
        centers[ci] = center
        by_y[round(center.y, 5)].append((center.z, ci, ids))
    y_columns = sorted(by_y)
    if len(y_columns) != 6:
        raise RuntimeError(f"{obj.name}: expected 6 source columns, got {len(y_columns)}")
    rows_by_y = {}
    for y in y_columns:
        items = sorted(by_y[y], key=lambda x: x[0])
        if len(items) != 6:
            raise RuntimeError(f"{obj.name}: column {y} expected 6 arm components, got {len(items)}")
        pairs = [(items[i], items[i + 1]) for i in (0, 2, 4)]
        # Each arrow glyph is two disconnected slanted arms, paired by their close Z centres.
        for a, b in pairs:
            if abs(a[0] - b[0]) < 0.005 or abs(a[0] - b[0]) > 0.010:
                raise RuntimeError(f"{obj.name}: unexpected chevron-arm spacing {abs(a[0]-b[0]):.6f}")
            if len(a[2]) != 8 or len(b[2]) != 8:
                raise RuntimeError(f"{obj.name}: unexpected arm vertex count")
        rows_by_y[y] = pairs
    row_centers = []
    for row_index in range(3):
        zvals = []
        for y in y_columns:
            pair = rows_by_y[y][row_index]
            zvals.append((pair[0][0] + pair[1][0]) / 2)
        row_centers.append(sum(zvals) / len(zvals))
    if not (row_centers[0] < row_centers[1] < row_centers[2]):
        raise RuntimeError(f"{obj.name}: row order invalid")
    return {
        "components": comps,
        "centers": centers,
        "columns": y_columns,
        "rows_by_y": rows_by_y,
        "row_centers": row_centers,
        "glyphs_before": len(comps) // 2,
    }

def rebuild_3x7(obj, info):
    old_mesh = obj.data
    if len(old_mesh.uv_layers) > 0:
        raise RuntimeError(f"{obj.name}: UV layers present; refusing a reconstruction that could discard UVs")
    if old_mesh.shape_keys is not None:
        raise RuntimeError(f"{obj.name}: shape keys present; refusing a destructive reconstruction")
    components = info["components"]
    comp_for_vertex = {}
    for ci, ids in enumerate(components):
        for vi in ids:
            comp_for_vertex[vi] = ci
    faces_by_component = defaultdict(list)
    for pi, poly in enumerate(old_mesh.polygons):
        component_ids = {comp_for_vertex[v] for v in poly.vertices}
        if len(component_ids) != 1:
            raise RuntimeError(f"{obj.name}: polygon crosses disconnected components")
        faces_by_component[next(iter(component_ids))].append(pi)

    y_columns = info["columns"]
    target_columns = [
        y_columns[0] + (y_columns[-1] - y_columns[0]) * i / 6.0
        for i in range(7)
    ]
    world_to_local = obj.matrix_world.inverted().to_3x3()
    new_vertices = []
    new_faces = []
    face_metadata = []
    source_component_count = 0

    for target_y in target_columns:
        source_y = min(y_columns, key=lambda y: abs(y - target_y))
        for row_index in range(3):
            for arm_record in info["rows_by_y"][source_y][row_index]:
                _, ci, ids = arm_record
                source_center = info["centers"][ci]
                world_delta = Vector((0.0, target_y - source_center.y, 0.0))
                local_delta = world_to_local @ world_delta
                vertex_map = {}
                for old_index in ids:
                    vertex_map[old_index] = len(new_vertices)
                    new_vertices.append(tuple(old_mesh.vertices[old_index].co + local_delta))
                for pi in faces_by_component[ci]:
                    poly = old_mesh.polygons[pi]
                    new_faces.append([vertex_map[v] for v in poly.vertices])
                    face_metadata.append((poly.material_index, poly.use_smooth))
                source_component_count += 1

    new_mesh = bpy.data.meshes.new(old_mesh.name + "_PHOTO10_3X7")
    new_mesh.from_pydata(new_vertices, [], new_faces)
    new_mesh.update()
    for material in old_mesh.materials:
        new_mesh.materials.append(material)
    for poly, metadata in zip(new_mesh.polygons, face_metadata):
        poly.material_index = metadata[0]
        poly.use_smooth = metadata[1]
    obj.data = new_mesh
    if old_mesh.users == 0:
        bpy.data.meshes.remove(old_mesh)

    after_components = connected_components(new_mesh)
    if len(after_components) != 42:
        raise RuntimeError(f"{obj.name}: expected 42 arm components after 3x7 rebuild, got {len(after_components)}")
    if len(new_mesh.vertices) != 336 or len(new_mesh.polygons) != 252:
        raise RuntimeError(f"{obj.name}: unexpected rebuilt topology {len(new_mesh.vertices)}v/{len(new_mesh.polygons)}p")
    return {
        "before": {
            "components": len(components),
            "arrow_glyphs": info["glyphs_before"],
            "columns": 6,
            "rows": 3,
            "vertices": 288,
            "polygons": 216,
        },
        "after": {
            "components": len(after_components),
            "arrow_glyphs": len(after_components) // 2,
            "columns": 7,
            "rows": 3,
            "vertices": len(new_mesh.vertices),
            "polygons": len(new_mesh.polygons),
            "dimensions_world_m": [round(float(v), 6) for v in obj.dimensions],
        },
        "target_column_centers_world_y": [round(v, 6) for v in target_columns],
        "row_centers_world_z": [round(v, 6) for v in info["row_centers"]],
        "preserved_overall_width": True,
    }

if not SOURCE.is_file():
    raise FileNotFoundError(str(SOURCE))
if Path(bpy.data.filepath).resolve() != SOURCE.resolve():
    raise RuntimeError("Unexpected Blend loaded: " + bpy.data.filepath)
if OUTPUT.exists():
    raise FileExistsError("Refusing to overwrite existing R03: " + str(OUTPUT))
if REPORT.exists():
    raise FileExistsError("Refusing to overwrite existing report: " + str(REPORT))
if not PHOTO.is_file():
    raise FileNotFoundError(str(PHOTO))

source_sha_before = sha256_file(SOURCE)
if source_sha_before != EXPECTED_SOURCE_SHA:
    raise RuntimeError("Protected R02 SHA mismatch: " + source_sha_before)
photo_sha = sha256_file(PHOTO)

asset = bpy.data.collections.get("T41_WHITE_TERMINAL_ASSET")
if asset is None:
    raise RuntimeError("Robot asset collection missing")
asset_parts_before = len([o for o in asset.all_objects if o.type in {"MESH", "CURVE", "FONT"}])
if asset_parts_before != 149:
    raise RuntimeError(f"Expected 149 asset parts before edit, got {asset_parts_before}")

chevron_results = {}
for name in CHEVRON_NAMES:
    obj = bpy.data.objects.get(name)
    if obj is None or obj.type != "MESH":
        raise RuntimeError("Missing chevron mesh: " + name)
    info = inspect_chevrons(obj)
    chevron_results[name] = rebuild_3x7(obj, info)

removed_speaker_grilles = []
for name in UNSUPPORTED_DOT_GRILLES:
    obj = bpy.data.objects.get(name)
    if obj is None or obj.type != "MESH":
        raise RuntimeError("Missing expected dot grille mesh: " + name)
    before = {
        "name": name,
        "vertices": len(obj.data.vertices),
        "edges": len(obj.data.edges),
        "polygons": len(obj.data.polygons),
        "connected_components": len(connected_components(obj.data)),
        "dimensions_world_m": [round(float(v), 6) for v in obj.dimensions],
    }
    if before["connected_components"] != 56:
        raise RuntimeError(f"{name}: expected 56 dot components, got {before['connected_components']}")
    bpy.data.objects.remove(obj, do_unlink=True)
    removed_speaker_grilles.append(before)

asset_parts_after = len([o for o in asset.all_objects if o.type in {"MESH", "CURVE", "FONT"}])
if asset_parts_after != 147:
    raise RuntimeError(f"Expected 147 asset parts after removing two unsupported dot grids, got {asset_parts_after}")
if any(bpy.data.objects.get(name) is not None for name in UNSUPPORTED_DOT_GRILLES):
    raise RuntimeError("Unsupported circular dot grille object still exists")

# Save as a new revision; the protected R02 file is never written.
save_result = bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
if "FINISHED" not in save_result or not OUTPUT.is_file():
    raise RuntimeError("Saving R03 failed: " + repr(save_result))
output_sha = sha256_file(OUTPUT)
source_sha_after = sha256_file(SOURCE)
if source_sha_after != source_sha_before:
    raise RuntimeError("Protected R02 baseline changed during R03 save")

report = {
    "status": "P06C_PHOTO10_FRONT_GRILLE_GEOMETRY_CORRECTED_R03",
    "date": "2026-12-29",
    "source_model": str(SOURCE),
    "source_model_sha256_before": source_sha_before,
    "source_model_sha256_after": source_sha_after,
    "source_model_bytes": SOURCE.stat().st_size,
    "output_model": str(OUTPUT),
    "output_model_sha256": output_sha,
    "output_model_bytes": OUTPUT.stat().st_size,
    "source_photo": str(PHOTO),
    "source_photo_sha256": photo_sha,
    "photo_evidence": {
        "visible_groups": 2,
        "arrow_rows_per_group": 3,
        "arrow_glyphs_per_row": 7,
        "arrow_glyphs_per_group": 21,
        "description": "Photo 10 shows two separate chevron-slot arrays on the white front strip; each array has three rows of seven right-pointing arrow glyphs. The R02 render additionally showed two circular-dot arrays that are not present in the visible photo area."
    },
    "chevron_geometry": chevron_results,
    "removed_unsupported_dot_grilles": removed_speaker_grilles,
    "asset_parts_before": asset_parts_before,
    "asset_parts_after": asset_parts_after,
    "render_performed": False,
    "r02_overwritten": False,
    "materials_modified": False,
    "user_acceptance": False,
    "physical_1_to_1_verified": False,
    "notes": [
        "Each arrow glyph in R02 is represented by two disconnected slanted arm components; therefore 36 connected components mean 18 arrow glyphs, not 36 arrows.",
        "The R02 chevron arrays were 3 rows by 6 arrow glyphs. Each was rebuilt as 3 rows by 7 arrow glyphs (42 arm components) while preserving the original overall width and row centres.",
        "The two separate 7x8 circular-dot speaker grille meshes were visible in the R02 render but have no corresponding circular-hole arrays in photo 10; those unsupported meshes were removed from R03.",
        "No new render was produced. R02 remains the immutable baseline; R03 is the corrected working revision."
    ]
}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("P06C_R03_RESULT=" + json.dumps({
    "status": report["status"],
    "source_sha256_unchanged": source_sha_after == source_sha_before,
    "output_model": str(OUTPUT),
    "output_sha256": output_sha,
    "output_bytes": OUTPUT.stat().st_size,
    "asset_parts_before": asset_parts_before,
    "asset_parts_after": asset_parts_after,
    "chevrons": {k: v["after"] for k, v in chevron_results.items()},
    "removed_dot_grilles": removed_speaker_grilles,
    "report": str(REPORT)
}, ensure_ascii=False))
