import bpy,json,hashlib,time
from pathlib import Path
from mathutils import Vector
root=Path("D:/software/blender/projects")
src=root/"models/T41_upper_screen_sample_r02.blend"
dst=root/"models/T41_upper_screen_sample_r03.blend"
out=root/"renders/T41_upper_screen_sample_r03"
assert Path(bpy.data.filepath)==src
assert hashlib.sha256(src.read_bytes()).hexdigest()=="a6edae387ce3a8e7cb0c6e29d4363e8887d264731ac69e33c037c715fcb34b8f"
assert not dst.exists()
s=bpy.context.scene
asset=bpy.data.collections["T41_WHITE_TERMINAL_ASSET"]
targets={"T41_R7_upper_screen_glass","T41_WHITE_01_upper_screen_ui"}
def sig():
 return {o.name:hashlib.sha256(str((tuple(tuple(r) for r in o.matrix_world),[tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[m.name if m else None for m in o.data.materials])).encode()).hexdigest() for o in asset.all_objects if o.type=="MESH" and o.name not in targets}
before=sig()
# Diagnostic shows that unglazed LCD is readable and glass without illumination is readable.
# Keep real dielectric transmission, reduce haze, and move light sources outside mirror directions.
glass=bpy.data.objects["T41_R7_upper_screen_glass"]
glass.data=glass.data.copy()
m=glass.data.materials[0].copy();m.name="T41_SCREEN_SAMPLE_Clear_Cover_R03"
glass.data.materials[0]=m
bs=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
bs.inputs["Base Color"].default_value=(0.98,0.99,1,1)
bs.inputs["Transmission Weight"].default_value=1.0
bs.inputs["Roughness"].default_value=0.025
bs.inputs["IOR"].default_value=1.49
# Realistic bluish LCD appearance, modest radiance. Keep existing graphic and UVs.
ui=bpy.data.objects["T41_WHITE_01_upper_screen_ui"]
ui.data=ui.data.copy()
m=ui.data.materials[0].copy();m.name="T41_SCREEN_SAMPLE_LCD_R03"
ui.data.materials[0]=m
nt=m.node_tree
tex=next(n for n in nt.nodes if n.type=="TEX_IMAGE")
em=next(n for n in nt.nodes if n.type=="EMISSION")
tint=nt.nodes.new("ShaderNodeMixRGB");tint.blend_type="MULTIPLY";tint.inputs[0].default_value=1
tint.inputs[2].default_value=(0.63,0.81,1,1)
nt.links.new(tex.outputs["Color"],tint.inputs[1]);nt.links.new(tint.outputs[0],em.inputs["Color"])
em.inputs["Strength"].default_value=0.32
target=Vector((0.42,-0.114,1.725))
settings={
 "T41_ScreenSample_Key_Softbox":((2.0,-2.7,3.15),200,1.0,1.4),
 "T41_ScreenSample_Fill_Softbox":((1.2,2.8,2.6),65,0.65,1.15),
 "T41_ScreenSample_Rim_Strip":((-1.8,-0.45,2.4),140,0.35,1.8),
 "T41_ScreenSample_Glass_Reflection":((0.9,1.3,2.55),12,0.18,0.75)
}
for n,(loc,energy,w,h) in settings.items():
 o=bpy.data.objects[n];o.location=loc;o.rotation_euler=(target-o.location).to_track_quat("-Z","Y").to_euler();o.data.energy=energy;o.data.size=w;o.data.size_y=h
bg=next(n for n in s.world.node_tree.nodes if n.type=="BACKGROUND")
bg.inputs["Strength"].default_value=0.16
s.view_settings.exposure=-0.55
s.camera=bpy.data.objects["T41_ScreenSample_Closeup_Camera"]
s.render.engine="CYCLES";s.cycles.device="GPU";s.cycles.samples=32;s.cycles.use_denoising=True
s.render.resolution_x=800;s.render.resolution_y=600;s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG"
p=out/"r03_closeup_preview.png";assert not p.exists()
s.render.filepath=str(p)
assert before==sig()
bpy.ops.wm.save_as_mainfile(filepath=str(dst))
report={"model":str(dst),"sha256":hashlib.sha256(dst.read_bytes()).hexdigest(),"bytes":dst.stat().st_size,"non_target_meshes_unchanged":len(before),"source_model":str(src),"glass":{"roughness":0.025,"transmission":1,"ior":1.49},"lcd":{"tint":[0.63,0.81,1],"emission":0.32},"lights":settings,"world_strength":0.16,"exposure":-0.55,"status":"MODEL_SAVED"}
rp=root/"reports/T41_upper_screen_sample_r03_build.json";assert not rp.exists()
rp.write_text(json.dumps(report,indent=2),encoding="utf-8")
print("R03_BUILT",json.dumps(report),flush=True)
t=time.time();bpy.ops.render.render(write_still=True)
report["render"]={"path":str(p),"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"bytes":p.stat().st_size,"seconds":round(time.time()-t,2),"resolution":[800,600],"samples":32};report["status"]="PREVIEW_RENDERED"
rp.write_text(json.dumps(report,indent=2),encoding="utf-8")
print("R03_PREVIEW_DONE",json.dumps(report["render"]),flush=True)
