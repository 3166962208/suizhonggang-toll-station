import bpy,hashlib,json,time,sys
from pathlib import Path
from mathutils import Vector
root=Path("D:/software/blender/projects")
src=root/"models/T41_upper_interaction_sample_r02.blend"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert Path(bpy.data.filepath)==src and sha(src)=="4ffd2f6c9c252a912da3d1d2dd8a14631ece7c8e510d3a9dad6f0ba8f12d6bf4"
mode=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "preview"
out=root/"renders/T41_upper_interaction_sample_r02";out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
if mode in ("preview","detail"):
 cam=s.camera=bpy.data.objects["T41_ScreenSample_Closeup_Camera"]
 target=Vector((.45,-.1138,1.32))
 cam.location=(1.85,-.24,1.43)
 cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
 cam.data.type="ORTHO";cam.data.ortho_scale=.66
 w,h,samples=(850,650,32) if mode=="preview" else (1300,1000,64)
 # Change temporary photographic illumination only, not saved model.
 for n in ("T41_ScreenSample_Key_Softbox","T41_ScreenSample_Fill_Softbox"):
  o=bpy.data.objects[n];o.rotation_euler=(target-o.location).to_track_quat("-Z","Y").to_euler()
else:
 assert mode=="installed"
 s.camera=bpy.data.objects["T41_ScreenSample_Front_Camera"];w,h,samples=900,1200,64
p=out/("r02_"+mode+".png");rp=root/("reports/T41_upper_interaction_sample_r02_"+mode+"_render.json")
assert not p.exists() and not rp.exists()
s.render.engine="CYCLES";s.cycles.device="GPU";s.cycles.samples=samples;s.cycles.use_denoising=True
s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.image_settings.file_format="PNG";s.render.filepath=str(p)
t=time.time();bpy.ops.render.render(write_still=True)
assert p.exists() and p.stat().st_size>1000 and sha(src)=="4ffd2f6c9c252a912da3d1d2dd8a14631ece7c8e510d3a9dad6f0ba8f12d6bf4"
report={"mode":mode,"engine":"CYCLES","device":s.cycles.device,"resolution":[w,h],"samples":samples,"seconds":round(time.time()-t,2),"path":str(p),"sha256":sha(p),"bytes":p.stat().st_size,"model_unchanged":True,"status":"RENDERED_PENDING_VISUAL_REVIEW"}
rp.write_text(json.dumps(report,indent=2),encoding="utf-8");print("INTERACTION_R02_RENDER",json.dumps(report),flush=True)
