import bpy,json,hashlib
from pathlib import Path
root=Path("D:/software/blender/projects")
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
models=root/"models"
src=models/"T41_upper_screen_sample_r03.blend"
dst=models/"T41_upper_screen_sample_r04.blend"
assert Path(bpy.data.filepath)==dst
hashes={"T41_upper_screen_sample_r01.blend":"ed85fb7400cbd40a5a8515aa2fd419d5c7034fc37911fe3695c6bcf24a1cb1ec","T41_upper_screen_sample_r02.blend":"a6edae387ce3a8e7cb0c6e29d4363e8887d264731ac69e33c037c715fcb34b8f","T41_upper_screen_sample_r03.blend":"7df2e7dc7eaa0d7996a9ef15b4b6cfd4060a466f5e05796e2d78929324ce6a7f","T41_white_terminal_standalone_r04_p07_reflector_ratio_fix.blend":"7ddf1ea3b6033e2444d4d32762a57e57bc2ebfe06579b6a53fb704bf7ebf001a","T41_white_terminal_standalone_A01_r06.blend":"3447093c8e4090481cf6b4f59b88366ea3613511fe03e7cca71d0faf3b18a57b","T41_upper_screen_sample_r04.blend":"fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227"}
def signature():
 targets={"T41_R7_upper_screen_surround","T41_R7_upper_screen_bezel","T41_R7_upper_screen_glass","T41_WHITE_01_upper_screen_ui"}
 return {o.name:hashlib.sha256(str((o.type,tuple(tuple(r) for r in o.matrix_world),list(o.dimensions),[tuple(v.co) for v in o.data.vertices] if o.type=="MESH" else [],[tuple(p.vertices) for p in o.data.polygons] if o.type=="MESH" else [],[(m.name if m else None) for m in o.data.materials] if hasattr(o.data,"materials") else [])).encode()).hexdigest() for o in bpy.data.collections["T41_WHITE_TERMINAL_ASSET"].all_objects if o.name not in targets}
for f,h in hashes.items():assert sha(models/f)==h,f
r05s=list(models.glob("T41_white_terminal_standalone_A01_r05*.blend"))
r05={p.name:sha(p) for p in r05s}
g=bpy.data.objects["T41_R7_upper_screen_glass"];n=next(n for n in g.data.materials[0].node_tree.nodes if n.type=="BSDF_PRINCIPLED")
assert abs(n.inputs["IOR"].default_value-1.49)<1e-5 and abs(n.inputs["Roughness"].default_value-.025)<1e-5 and n.inputs["Transmission Weight"].default_value==1
im=bpy.data.images["T41_ScreenSample_UI_R04"];assert tuple(im.size)==(512,296) and im.packed_file
a=signature();bpy.ops.wm.open_mainfile(filepath=str(src));assert a==signature()
report={"status":"PASS","R04_sha256":hashes[dst.name],"verified_hashes":hashes,"robot_R05_observed_hashes":r05,"non_target_asset_objects_unchanged":len(a),"packed_ui":True,"glass_optics_preserved":True,"read_only":True}
p=root/"reports/T41_upper_screen_sample_r04_verify.json";assert not p.exists();p.write_text(json.dumps(report,indent=2),encoding="utf-8");print("R04_VERIFY",json.dumps(report),flush=True)
