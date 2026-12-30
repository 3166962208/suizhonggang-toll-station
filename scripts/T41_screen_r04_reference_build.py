import bpy, bmesh, hashlib, json, math
import numpy as np
from mathutils import Vector
from pathlib import Path
root=Path("D:/software/blender/projects")
src=root/"models/T41_upper_screen_sample_r03.blend"
dst=root/"models/T41_upper_screen_sample_r04.blend"
rp=root/"reports/T41_upper_screen_sample_r04_build.json"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert Path(bpy.data.filepath)==src and sha(src)=="7df2e7dc7eaa0d7996a9ef15b4b6cfd4060a466f5e05796e2d78929324ce6a7f"
assert not dst.exists() and not rp.exists()
asset=bpy.data.collections["T41_WHITE_TERMINAL_ASSET"]
names=["T41_R7_upper_screen_surround","T41_R7_upper_screen_bezel","T41_R7_upper_screen_glass","T41_WHITE_01_upper_screen_ui"]
def sig():
 return {o.name:hashlib.sha256(str((tuple(tuple(r) for r in o.matrix_world),[tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[m.name if m else None for m in o.data.materials])).encode()).hexdigest() for o in asset.all_objects if o.type=="MESH" and o.name not in names}
before=sig()
cy=-0.1138; cz=1.725; lcz=1.729
def loop(x,w,h,r,z):
 pts=[]
 for iy,iz,angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
  for j in range(9):
   a=math.radians(angle+j*90/8)
   pts.append((x,cy+iy*(w/2-r)+r*math.cos(a),z+iz*(h/2-r)+r*math.sin(a)))
 return pts
def replace_mesh(o,profiles,solid=False):
 verts=[p for x,w,h,r,z in profiles for p in loop(x,w,h,r,z)]
 n=36; faces=[]
 for a in range(len(profiles)-1 if solid else len(profiles)):
  b=(a+1)%len(profiles)
  for j in range(n):
   k=(j+1)%n
   faces.append((a*n+j,a*n+k,b*n+k,b*n+j))
 if solid: faces.extend([tuple(reversed(range(n))),tuple(range((len(profiles)-1)*n,len(profiles)*n))])
 inv=o.matrix_world.inverted()
 mesh=bpy.data.meshes.new(o.name+"_R04")
 mesh.from_pydata([inv@Vector(p) for p in verts],[],faces); mesh.update()
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
 mats=list(o.data.materials);o.data=mesh
 for m in mats:mesh.materials.append(m)
# Photo 10: outer screen rectangular, display approx 86% width, 77% height.
# Maintain installed envelope and existing optical depth ordering.
replace_mesh(bpy.data.objects[names[0]],[(.410,.560,.360,.012,cz),(.425,.560,.360,.012,cz),(.425,.490,.290,.006,lcz),(.410,.490,.290,.006,lcz)])
replace_mesh(bpy.data.objects[names[1]],[(.417,.550,.350,.010,cz),(.4345,.550,.350,.010,cz),(.436,.547,.347,.009,cz),(.436,.484,.281,.004,lcz),(.4345,.481,.278,.003,lcz),(.417,.481,.278,.003,lcz)])
replace_mesh(bpy.data.objects[names[2]],[(.423,.480,.277,.003,lcz),(.426,.480,.277,.003,lcz)],solid=True)
ui=bpy.data.objects[names[3]]
ui.data=ui.data.copy()
for v in ui.data.vertices:
 p=ui.matrix_world@v.co
 p.y=cy+(p.y-cy)*(.478/.440);p.z=lcz+(p.z-cz)*(.275/.2475)
 v.co=ui.matrix_world.inverted()@p
ui.data.update()
# Recompose only the existing UI artwork: blue surround, pale centered panel,
# smaller two lines and small muted vehicle graphic. No photo baked onto the model.
old=bpy.data.images["T41_ScreenSample_UI_16x9"]
a=np.empty(len(old.pixels),dtype=np.float32);old.pixels.foreach_get(a)
a=a.reshape(288,512,4)[::-1,:,:3]
W,H=512,296
canvas=np.ones((H,W,4),dtype=np.float32)
canvas[:,:,:3]=[.34,.52,.74]
canvas[56:239,73:439,:3]=[.60,.68,.75]
def resize(im,w,h):
 yy=np.linspace(0,im.shape[0]-1,h);xx=np.linspace(0,im.shape[1]-1,w)
 y0=np.floor(yy).astype(int);x0=np.floor(xx).astype(int)
 y1=np.minimum(y0+1,im.shape[0]-1);x1=np.minimum(x0+1,im.shape[1]-1)
 fy=(yy-y0)[:,None,None];fx=(xx-x0)[None,:,None]
 return (im[y0[:,None],x0[None,:]]*(1-fx)+im[y0[:,None],x1[None,:]]*fx)*(1-fy)+(im[y1[:,None],x0[None,:]]*(1-fx)+im[y1[:,None],x1[None,:]]*fx)*fy
def text_patch(rect,w,h,x,y):
 x0,y0,x1,y1=rect
 p=resize(a[y0:y1,x0:x1],w,h)
 # Source has a light background; recover text alpha from luminance.
 alpha=np.clip((.72-p.mean(axis=2))/.55,0,1)[...,None]
 d=canvas[y:y+h,x:x+w,:3]
 d[:]=d*(1-alpha)+np.array([.16,.23,.32])*alpha
text_patch((20,94,150,130),128,31,192,105)
text_patch((20,140,283,190),184,33,164,155)
p=resize(a[68:260,310:498],76,76)
alpha=np.clip((.73-p.mean(axis=2))/.62,0,.52)[...,None]
d=canvas[176:252,390:466,:3];d[:]=d*(1-alpha)+np.array([.18,.28,.40])*alpha
im=bpy.data.images.new("T41_ScreenSample_UI_R04",width=W,height=H,alpha=True)
im.pixels.foreach_set(canvas[::-1].copy().ravel());im.update();im.pack()
m=ui.data.materials[0].copy();m.name="T41_SCREEN_SAMPLE_LCD_R04";ui.data.materials[0]=m
tex=next(n for n in m.node_tree.nodes if n.type=="TEX_IMAGE");tex.image=im
# Keep R03 transmission, tint, emission, exposure and lighting unchanged.
assert before==sig()
bpy.ops.wm.save_as_mainfile(filepath=str(dst))
report={"status":"MODEL_SAVED_PENDING_INDEPENDENT_VERIFICATION","source":str(src),"source_sha256":sha(src),"model":str(dst),"sha256":sha(dst),"bytes":dst.stat().st_size,"blender":bpy.app.version_string,"non_target_meshes_unchanged":len(before),"target_objects":names,"reference":"photo 10, cropped upper screen; visual proportions, not measured","outer_frame_m":[.56,.36],"glass_m":[.48,.277],"ui_m":[.478,.275],"ui_layout":"existing text and icon recomposed, blue surround and pale centered panel; not exact UI source","glass_optics":"unchanged from R03","A02_started":False}
rp.write_text(json.dumps(report,indent=2),encoding="utf-8");print("R04_BUILD",json.dumps(report),flush=True)
