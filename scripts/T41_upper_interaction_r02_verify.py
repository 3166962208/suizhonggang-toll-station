import bpy,hashlib,json
from pathlib import Path
root=Path("D:/software/blender/projects")
src=root/"models/T41_upper_interaction_sample_r01.blend"
dst=root/"models/T41_upper_interaction_sample_r02.blend"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert Path(bpy.data.filepath)==dst
assert sha(root/"models/T41_upper_screen_sample_r04.blend")=="fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227"
assert bpy.data.images["T41_Interaction_R02_nonfunctional_scan_pattern"].packed_file
assert sha(src)=="fc2c763bcba2c50ba7570f7308ac55a0d243156760a5a7812c69b9f014ef929c"
assert sha(dst)=="4ffd2f6c9c252a912da3d1d2dd8a14631ece7c8e510d3a9dad6f0ba8f12d6bf4"
def target(o):
 n=o.name
 return any(n.startswith(p) for p in ("T41_Interaction_R01_","T41_WHITE_01_upper_workstation_","T41_R2_upper_workstation_screw_","T41_R4_upper_etc_","T41_R4_upper_qr_code_frame","T41_R4_upper_card_","T41_R5_upper_module_","T41_R5_upper_card_","T41_R4_upper_screen_label_","T41_R4_upper_label_chevron_"))
def signature(o):
 return hashlib.sha256(repr((o.type,tuple(tuple(r) for r in o.matrix_world),tuple(o.dimensions),[tuple(v.co) for v in o.data.vertices] if o.type=="MESH" else [],[tuple(p.vertices) for p in o.data.polygons] if o.type=="MESH" else [],o.data.body if o.type=="FONT" else None,[m.name if m else None for m in o.data.materials] if hasattr(o.data,"materials") else [])).encode()).hexdigest()
def snapshot():
 bpy.context.view_layer.update()
 return {o.name:signature(o) for o in bpy.data.collections["T41_WHITE_TERMINAL_ASSET"].all_objects if not target(o)}
a=snapshot()
asset=bpy.data.collections["T41_WHITE_TERMINAL_ASSET"]
new=[o.name for o in asset.all_objects if o.name.startswith("T41_Interaction_R01_")]
assert len(new)>=30
screen=["T41_R7_upper_screen_surround","T41_R7_upper_screen_bezel","T41_R7_upper_screen_glass","T41_WHITE_01_upper_screen_ui"]
assert all(n in a for n in screen)
bpy.ops.wm.open_mainfile(filepath=str(src))
assert a==snapshot()
report={"status":"PASS","non_target_objects_unchanged":len(a),"accepted_screen_objects_unchanged":screen,"new_target_objects":len(new),"source_sha256":sha(src),"candidate_sha256":sha(dst),"A02_started":False,"A03_started":False}
rp=root/"reports/T41_upper_interaction_sample_r02_verify.json";assert not rp.exists();rp.write_text(json.dumps(report,indent=2),encoding="utf-8");print("INTERACTION_R02_VERIFY",json.dumps(report),flush=True)
