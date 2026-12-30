import bpy,math,hashlib,json
import numpy as np
from mathutils import Matrix,Vector
from pathlib import Path
root=Path("D:/software/blender/projects")
src=root/"models/T41_upper_interaction_sample_r01.blend"
dst=root/"models/T41_upper_interaction_sample_r02.blend"
report_path=root/"reports/T41_upper_interaction_sample_r02_build.json"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert Path(bpy.data.filepath)==src and sha(src)=="fc2c763bcba2c50ba7570f7308ac55a0d243156760a5a7812c69b9f014ef929c"
assert not dst.exists() and not report_path.exists()
asset=bpy.data.collections["T41_WHITE_TERMINAL_ASSET"]
prefix="T41_Interaction_R01_"
qr_name="T41_WHITE_01_upper_workstation_qr_code"
def target(o):return o.name.startswith(prefix) or o.name==qr_name
def signature(o):
 return hashlib.sha256(repr((o.type,tuple(tuple(r) for r in o.matrix_world),tuple(o.dimensions),[tuple(v.co) for v in o.data.vertices] if o.type=="MESH" else [],[tuple(p.vertices) for p in o.data.polygons] if o.type=="MESH" else [],o.data.body if o.type=="FONT" else None,[m.name if m else None for m in o.data.materials] if hasattr(o.data,"materials") else [])).encode()).hexdigest()
before={o.name:signature(o) for o in asset.all_objects if not target(o)}
sy=.550/.514;sz=.304/.344
old_center=Vector((.445,-.1138,1.306));new_center=Vector((.445,-.1138,1.320))
def moved(p):
 d=p-old_center;return new_center+Vector((d.x,d.y*sy,d.z*sz))
skip=("plate_badge","temp_text","plate_text","up_arrow")
circular=("etc_sensor","help_button","number_disc","contactless_ring")
for o in list(asset.all_objects):
 if not target(o):continue
 tag=o.name[len(prefix):] if o.name.startswith(prefix) else "qr_code"
 if tag.startswith(skip):continue
 if tag.startswith(circular) or tag in ("qr_code","qr_white_back"):
  # Preserve circular apertures/buttons and square scan graphic while moving
  # their centers with the overall photograph-proportion correction.
  corners=[o.matrix_world@Vector(v) for v in o.bound_box]
  c=sum(corners,Vector())/len(corners)
  A=Matrix.Translation(moved(c))@Matrix.Diagonal((1,sy,sy,1))@Matrix.Translation(-c)
 else:
  A=Matrix.Translation(new_center)@Matrix.Diagonal((1,sy,sz,1))@Matrix.Translation(-old_center)
 if tag.startswith(("card_cast_recess","card_dark_back","yellow_")):
  A=Matrix.Translation(Vector((.445,0,0)))@Matrix.Diagonal((.78,1,1,1))@Matrix.Translation(Vector((-.445,0,0)))@A
 o.matrix_world=A@o.matrix_world
# Warm gray diffuse finish and less blue studio reflection.
for name,col,metal,rough in [
 ("muted_silver_panel",(.48,.46,.37),.23,.48),
 ("cast_slot_alloy",(.40,.39,.33),.46,.39)]:
 old=bpy.data.materials[prefix+name];m=old.copy();m.name="T41_Interaction_R02_"+name
 b=m.node_tree.nodes.get("Principled BSDF");b.inputs["Base Color"].default_value=(*col,1);b.inputs["Metallic"].default_value=metal;b.inputs["Roughness"].default_value=rough
 for o in asset.all_objects:
  if target(o) and hasattr(o.data,"materials"):
   for i,x in enumerate(o.data.materials):
    if x==old:o.data.materials[i]=m
# Deliberately non-functional QR-like artwork, higher visual density.
# No URL, invoice identifier or live QR payload is encoded.
N=33;Q=2;S=12
rng=np.random.default_rng(4126)
g=rng.integers(0,2,(N,N),dtype=np.uint8)
for y,x in ((0,0),(0,N-7),(N-7,0)):
 g[max(0,y-1):min(N,y+8),max(0,x-1):min(N,x+8)]=0
 g[y:y+7,x:x+7]=1;g[y+1:y+6,x+1:x+6]=0;g[y+2:y+5,x+2:x+5]=1
# Unlike a valid QR, timing/format data are intentionally not encoded.
rgb=np.ones(((N+Q*2)*S,(N+Q*2)*S,4),dtype=np.float32);rgb[:,:,:3]=(.91,.92,.87)
for y in range(N):
 for x in range(N):
  if g[y,x]:rgb[(y+Q)*S:(y+Q+1)*S,(x+Q)*S:(x+Q+1)*S,:3]=(.015,.018,.014)
c=rgb.shape[0]//2;Y,X=np.ogrid[:rgb.shape[0],:rgb.shape[1]];d=(X-c)**2+(Y-c)**2
rgb[d<(S*4.2)**2,:3]=(.94,.95,.91)
rgb[(d<(S*2.3)**2)&(d>(S*1.2)**2)&(X<c+S*1.8),:3]=(.06,.48,.48)
im=bpy.data.images.new("T41_Interaction_R02_nonfunctional_scan_pattern",width=rgb.shape[1],height=rgb.shape[0],alpha=True)
im.pixels.foreach_set(rgb[::-1].copy().ravel());im.update();im.pack()
m=bpy.data.materials.new("T41_Interaction_R02_scan_artwork");m.use_nodes=True
nt=m.node_tree;b=nt.nodes.get("Principled BSDF");b.inputs["Roughness"].default_value=.64
tex=nt.nodes.new("ShaderNodeTexImage");tex.image=im;tex.interpolation="Closest";nt.links.new(tex.outputs["Color"],b.inputs["Base Color"])
qr=bpy.data.objects[qr_name];qr.data=qr.data.copy();qr.data.materials.clear();qr.data.materials.append(m)
bpy.context.view_layer.update()
assert before=={n:signature(bpy.data.objects[n]) for n in before}
assert sha(src)=="fc2c763bcba2c50ba7570f7308ac55a0d243156760a5a7812c69b9f014ef929c"
bpy.ops.wm.save_as_mainfile(filepath=str(dst))
rec={"status":"BUILT_PENDING_VERIFY","source":str(src),"source_sha256":sha(src),"model":str(dst),"sha256":sha(dst),"bytes":dst.stat().st_size,"non_target_objects_unchanged":len(before),"accepted_screen_preserved":True,"outer_frame_dimensions_m":[.550,.304],"outer_frame_aspect":.550/.304,"changes":["panel aspect closer to photo","shallower slot and proportion correction","warmer panel material","dense non-functional scan pattern"],"physical_1to1_verified":False,"A02_started":False,"A03_started":False}
report_path.write_text(json.dumps(rec,indent=2),encoding="utf-8");print("INTERACTION_R02_BUILD",json.dumps(rec),flush=True)
