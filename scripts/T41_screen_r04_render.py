import bpy,hashlib,json,time,sys
from pathlib import Path
root=Path("D:/software/blender/projects")
src=root/"models/T41_upper_screen_sample_r04.blend"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert Path(bpy.data.filepath)==src and sha(src)=="fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227"
mode=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "preview"
assert mode in ("preview","installed","detail")
out=root/"renders/T41_upper_screen_sample_r04";out.mkdir(parents=True,exist_ok=True)
settings={"preview":("Closeup",800,600,32,"r04_closeup_preview.png"),"detail":("Closeup",1200,900,64,"r04_closeup_final.png"),"installed":("Front",900,1200,64,"r04_installed_front.png")}
cam,w,h,samples,name=settings[mode]
p=out/name;rp=root/("reports/T41_upper_screen_sample_r04_"+mode+"_render.json")
assert not p.exists() and not rp.exists()
s=bpy.context.scene;s.camera=bpy.data.objects["T41_ScreenSample_"+cam+"_Camera"]
s.render.engine="CYCLES";s.cycles.device="GPU";s.cycles.samples=samples;s.cycles.use_denoising=True
s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.image_settings.file_format="PNG";s.render.filepath=str(p)
t=time.time();bpy.ops.render.render(write_still=True)
assert p.exists() and p.stat().st_size>1000 and sha(src)=="fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227"
report={"mode":mode,"engine":"CYCLES","device":s.cycles.device,"resolution":[w,h],"samples":samples,"seconds":round(time.time()-t,2),"path":str(p),"sha256":sha(p),"bytes":p.stat().st_size,"model_unchanged":True,"status":"RENDERED_PENDING_VISUAL_REVIEW"}
rp.write_text(json.dumps(report,indent=2),encoding="utf-8");print("R04_RENDER",json.dumps(report),flush=True)
