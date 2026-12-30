import bpy, json, hashlib, os, time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path("D:/software/blender/projects")
src=root/"models/T41_upper_screen_sample_r02.blend"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="a6edae387ce3a8e7cb0c6e29d4363e8887d264731ac69e33c037c715fcb34b8f"
assert Path(bpy.data.filepath)==src
out=root/"renders/T41_upper_screen_sample_r03/diagnostics"
out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
s.camera=bpy.data.objects["T41_ScreenSample_Closeup_Camera"]
s.render.engine="CYCLES"; s.cycles.device="GPU"; s.cycles.samples=12; s.cycles.use_denoising=True
s.render.resolution_x=400;s.render.resolution_y=300;s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG"
glass=bpy.data.objects["T41_R7_upper_screen_glass"]
ui=bpy.data.objects["T41_WHITE_01_upper_screen_ui"]
center=ui.matrix_world.translation
dg=bpy.context.evaluated_depsgraph_get()
hits=[]
for o in bpy.data.collections["T41_WHITE_TERMINAL_ASSET"].all_objects:
 if o.type!="MESH" or o.hide_render:continue
 eo=o.evaluated_get(dg)
 bvh=BVHTree.FromObject(eo,dg)
 inv=eo.matrix_world.inverted()
 origin=s.camera.matrix_world.translation
 direction=Vector((0.419,-0.114,1.725))-origin
 p,n,i,d=bvh.ray_cast(inv@origin,inv.to_3x3()@direction)
 if p is not None:
  wp=eo.matrix_world@p
  hits.append({"object":o.name,"point":list(wp),"distance":(wp-origin).length})
hits.sort(key=lambda x:x["distance"])
print("CENTER_RAY",json.dumps(hits[:12]),flush=True)
for o in (glass,ui,bpy.data.objects["T41_R7_upper_screen_bezel"]):
 print("OBJECT",o.name,"verts",len(o.data.vertices),"faces",len(o.data.polygons),"uv",[(x.name,len(x.data)) for x in o.data.uv_layers],flush=True)
im=bpy.data.images["T41_ScreenSample_UI_16x9"]
import numpy as np
a=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(a)
print("LCD_IMAGE",json.dumps({"size":list(im.size),"min":float(a.reshape(-1,4)[:,:3].min()),"max":float(a.reshape(-1,4)[:,:3].max()),"mean":float(a.reshape(-1,4)[:,:3].mean())}),flush=True)
records=[]
def render(name):
 p=out/(name+".png")
 assert not p.exists(),str(p)
 s.render.filepath=str(p)
 t=time.time();bpy.ops.render.render(write_still=True)
 rec={"name":name,"path":str(p),"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"bytes":p.stat().st_size,"seconds":round(time.time()-t,2)}
 records.append(rec);print("DIAG_DONE",json.dumps(rec),flush=True)
 # record after each short render
 (out/"diagnostic_progress.json").write_text(json.dumps({"center_ray":hits,"renders":records},indent=2),encoding="utf-8")
render("01_r02_control")
glass.hide_render=True
render("02_lcd_without_glass")
glass.hide_render=False
lights=[o for o in s.objects if o.type=="LIGHT" and not o.hide_render]
for o in lights:o.hide_render=True
bg=next(n for n in s.world.node_tree.nodes if n.type=="BACKGROUND")
bg.inputs["Strength"].default_value=0
render("03_glass_lcd_no_environment")
print("DIAGNOSTIC_COMPLETE",flush=True)
