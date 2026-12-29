import bpy
import os
import json
import hashlib
import struct

ROOT = r"D:\software\blender\projects"
R04 = os.path.join(ROOT, "models", "T41_white_terminal_standalone_r04_p07_reflector_ratio_fix.blend")
R05 = os.path.join(ROOT, "models", "T41_white_terminal_standalone_A01_r05.blend")
R06 = os.path.join(ROOT, "models", "T41_white_terminal_standalone_A01_r06.blend")
R05_REPORT = os.path.join(ROOT, "reports", "T41_A01_shell_r05.json")
R06_REPORT = os.path.join(ROOT, "reports", "T41_A01_r06_studio.json")
FIT_REPORT = os.path.join(ROOT, "reports", "T41_A01_fit_audit_r06.json")
OUT_JSON = os.path.join(ROOT, "reports", "T41_A01_completion_r06.json")
OUT_MD = os.path.join(ROOT, "reports", "T41_A01_completion_r06.md")

EXPECTED = {
    "r04": "7ddf1ea3b6033e2444d4d32762a57e57bc2ebfe06579b6a53fb704bf7ebf001a",
    "r05": "ec86f371581e8a9763e487c01d35a1d1de9d9318eeff9c7512efacf2e0db6a55",
    "r06": "3447093c8e4090481cf6b4f59b88366ea3613511fe03e7cca71d0faf3b18a57b",
}

RENDERS = [
    {"view": "hero_front_three_quarter", "camera": "A01_Camera_Hero", "file": "A01_r06_hero_front_three_quarter.png", "expected_resolution": [1440, 1800]},
    {"view": "rear_three_quarter", "camera": "A01_Camera_Rear_Install", "file": "A01_r06_rear_three_quarter.png", "expected_resolution": [1440, 1800]},
    {"view": "shell_corner_macro", "camera": "A01_Camera_Shell_Corner_Macro", "file": "A01_r06_shell_corner_macro.png", "expected_resolution": [1440, 1440]},
]

def sha(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def png_size(path):
    with open(path, "rb") as handle:
        header = handle.read(24)
    assert header[:8] == b"\x89PNG\r\n\x1a\n", path
    return list(struct.unpack(">II", header[16:24]))

def file_record(path):
    assert os.path.isfile(path), "Missing file: " + path
    return {"path": path, "bytes": os.path.getsize(path), "sha256": sha(path)}

assert os.path.normcase(os.path.normpath(bpy.data.filepath)) == os.path.normcase(os.path.normpath(R06))
r04_record = file_record(R04)
r05_record = file_record(R05)
r06_record = file_record(R06)
assert r04_record["sha256"] == EXPECTED["r04"], r04_record
assert r05_record["sha256"] == EXPECTED["r05"], r05_record
assert r06_record["sha256"] == EXPECTED["r06"], r06_record

r05_report = json.load(open(R05_REPORT, "r", encoding="utf-8"))
r06_report = json.load(open(R06_REPORT, "r", encoding="utf-8"))
fit = json.load(open(FIT_REPORT, "r", encoding="utf-8"))
assert r06_report["output_sha256"] == r06_record["sha256"]
assert r06_report["asset_mesh_geometry_unchanged"] is True
assert fit["status"] == "PASS_READ_ONLY_A01_FIT_AUDIT"
assert fit["asset_collection_objects"] == 148
assert fit["target_shell"]["non_manifold_edges"] == 0
assert fit["target_shell"]["boundary_edges"] == 0
assert fit["target_shell"]["bevel"]["width_m"] == 0.014
assert fit["target_shell"]["bevel"]["segments"] == 6

render_records = []
for item in RENDERS:
    path = os.path.join(ROOT, "renders", "T41_A01", item["file"])
    record = file_record(path)
    resolution = png_size(path)
    assert resolution == item["expected_resolution"], (item["file"], resolution)
    record.update({
        "view": item["view"],
        "camera": item["camera"],
        "resolution": resolution,
        "engine": "CYCLES",
        "device": "GPU",
        "samples": 128,
        "denoising": True,
    })
    render_records.append(record)

r06_report["status"] = "PASS_A01_R06_STUDIO_MODEL_RENDERED_PENDING_USER_ACCEPTANCE"
r06_report["render_views"] = render_records
r06_report["acceptance"] = {
    "user_visual_acceptance": False,
    "physical_1_to_1_verified": False,
    "A02_started": False,
}
with open(R06_REPORT, "w", encoding="utf-8") as handle:
    json.dump(r06_report, handle, ensure_ascii=False, indent=2)

report = {
    "workflow_version": "3.0",
    "assembly": "A01_MAIN_OUTER_SHELL",
    "status": "TECHNICALLY_COMPLETE_PENDING_USER_VISUAL_ACCEPTANCE",
    "date": "2026-12-30",
    "baseline": {
        "path": R04,
        "bytes": r04_record["bytes"],
        "sha256": r04_record["sha256"],
        "preserved_unchanged": True,
    },
    "intermediate_r05": r05_record,
    "candidate_r06": {
        **r06_record,
        "blender": bpy.app.version_string,
        "local_only": True,
    },
    "geometry": {
        "target_object": fit["target_shell"]["name"],
        "dimensions_m": fit["target_shell"]["dimensions_local_m"],
        "world_bounds_min": fit["target_shell"]["world_bounds"]["min"],
        "world_bounds_max": fit["target_shell"]["world_bounds"]["max"],
        "mesh_vertices": fit["target_shell"]["mesh_vertices"],
        "mesh_polygons": fit["target_shell"]["mesh_polygons"],
        "non_manifold_edges": fit["target_shell"]["non_manifold_edges"],
        "boundary_edges": fit["target_shell"]["boundary_edges"],
        "bevel_before": {"width_m": 0.008, "segments": 3},
        "bevel_after": {"width_m": 0.014, "segments": 6, "limit_method": "ANGLE"},
        "weighted_normals": fit["target_shell"]["weighted_normals"],
        "shell_mesh_vertex_positions_changed": False,
        "asset_mesh_geometry_unchanged_in_r06": r06_report["asset_mesh_geometry_unchanged"],
        "interface_audit": "PASS_AABB_INTERFACE_REVIEW",
        "interface_audit_report": FIT_REPORT,
        "interface_parts": fit["assembly_parts"],
    },
    "material": r06_report["material"],
    "studio": r06_report["studio"],
    "render_settings": r06_report["render"],
    "render_views": render_records,
    "source_photo_evidence": r05_report.get("source_photos", {}),
    "scripts": {
        "finalize_shell_r05": {"path": "scripts/T41_A01_finalize_shell_r05.py", "commit": "40508fd205566e98d33bce5cef2c9b07c0eb4961"},
        "update_studio_r05": {"path": "scripts/T41_A01_update_studio_r05.py", "commit": "daa3455bf71b8270e9c79daeb4f723f2f38ce5b7"},
        "fit_audit_r05": {"path": "scripts/T41_A01_fit_audit_r05.py", "commit": "3063ae1277b431007d7bda8bb0abd74977af1454"},
        "finalize_render_r06": {"path": "scripts/T41_A01_finalize_render_r06.py", "commit": "6f5ae062d49bc1875d4bd3aec4f831036bf9c6be"},
        "render_view_r06": {"path": "scripts/T41_A01_render_view_r06.py", "commit": "4e785d58efc2cc67182ff73334797244967b4781"},
        "fit_audit_r06": {"path": "scripts/T41_A01_fit_audit_r06.py", "commit": "416b472839538bca4d54d8227ecf7e356b225fee"},
    },
    "scope": {
        "one_white_terminal_only": True,
        "external_only": True,
        "internal_parts_created": False,
        "paid_assets_used": False,
        "other_station_facilities_touched": False,
        "A02_started": False,
        "existing_adjacent_panels_used_for_fit_context_only": True,
    },
    "acceptance": {
        "technical_validation": "PASS",
        "user_visual_acceptance": False,
        "assembly_locked": False,
        "physical_1_to_1_verified": False,
        "accepted_assemblies": [],
        "current_assembly_status": "PENDING_USER_ACCEPTANCE",
        "next_action": "等待李总验收A01；如有反馈仅修改A01。未经明确批准不得开始A02。",
    },
}

with open(OUT_JSON, "w", encoding="utf-8") as handle:
    json.dump(report, handle, ensure_ascii=False, indent=2)

lines = [
    "# T41 A01 主体外壳总成 R06 技术交付记录",
    "",
    "- 工作流：V3.0",
    "- 状态：技术验证通过，等待李总视觉验收；尚未锁定。",
    "- 基线：R04 保留不变。",
    "- 候选模型：models/T41_white_terminal_standalone_A01_r06.blend",
    "- R06 SHA-256：" + r06_record["sha256"],
    "- R06 文件大小：" + str(r06_record["bytes"]) + " bytes",
    "",
    "## 外部几何与装配",
    "",
    "- 主体外壳：0.90 × 0.72 × 2.08 m（照片比例建模值，不是厂家实测尺寸）。",
    "- 外壳边缘倒角：8 mm / 3 segments 调整为 14 mm / 6 segments；增加 Weighted Normal。",
    "- 外壳网格：58 vertices / 112 polygons；非流形边 0、边界边 0。",
    "- 未移动外壳网格顶点；R06 全部资产网格几何与 R05 一致。",
    "- 顶盖、底座、前饰框、后框、侧面板及检修门仅用于接口包围盒核查；没有修改其他总成几何。",
    "",
    "## 最终材质",
    "",
    "- PBR 白色缎面喷粉涂层，非金属；粗糙度范围 0.34–0.40。",
    "- 使用程序化微颗粒纹理，不依赖外部付费贴图。",
    "- 采用 AgX / Medium High Contrast，并重新平衡摄影棚灯光以保留白色外壳边缘层次。",
    "",
    "## Cycles 渲染",
    "",
    "- Blender " + bpy.app.version_string + "；Cycles GPU；128 samples；Denoising 开启。",
    "- 三张实际渲染：正面三分之四、背面三分之四、主体外壳上角微距。",
]
for item in render_records:
    lines.extend([
        "",
        "### " + item["view"],
        "",
        "- 文件：" + os.path.relpath(item["path"], ROOT).replace("\\", "/"),
        "- 分辨率：" + str(item["resolution"][0]) + " × " + str(item["resolution"][1]),
        "- 大小：" + str(item["bytes"]) + " bytes",
        "- SHA-256：" + item["sha256"],
    ])
lines.extend([
    "",
    "## 边界与验收",
    "",
    "- 只处理 A01 主体外壳；不制作内部结构、不采购资产、不触碰收费站其他设施。",
    "- A02/A03 等现有外部部件只作为整机安装状态和接口背景，没有启动或修改其总成任务。",
    "- 绝对物理 1:1 尚未由厂家尺寸图或现场测量验证。",
    "- 技术验证通过，但用户视觉验收尚未完成；A01 未锁定，A02 未启动。",
    "- 下一步：等待李总验收；反馈仅在 A01 范围内返修。",
    "",
])
with open(OUT_MD, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines))

print("A01_COMPLETION_REPORT_READY", json.dumps({
    "json": OUT_JSON,
    "markdown": OUT_MD,
    "render_count": len(render_records),
    "render_files": [{"view": item["view"], "bytes": item["bytes"], "sha256": item["sha256"], "resolution": item["resolution"]} for item in render_records],
    "R04_preserved": r04_record["sha256"] == EXPECTED["r04"],
    "R06_sha256": r06_record["sha256"],
    "status": report["status"],
}, ensure_ascii=False))
