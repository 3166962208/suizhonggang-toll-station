from pathlib import Path
from mathutils import Vector
import bpy, json, math

ROOT = next((p for p in Path(__file__).resolve().parents if (p / "models").is_dir()), None)
if ROOT is None: raise RuntimeError("Project root not found")
INP = ROOT / "models/T34_fee_display_refined.blend"
OUT = ROOT / "models/T35_ats_refined.blend"
REP = ROOT / "logs/T35_ats_report.json"
IMG = ROOT / "renders/T35_ats_preview.png"
if Path(bpy.data.filepath).resolve() != INP.resolve(): raise RuntimeError("Unexpected input blend")
sc = bpy.context.scene
if len(sc.objects) != 603: raise RuntimeError("Expected 603 base objects, got %d" % len(sc.objects))
req = ["ATS_Main_Cabinet","ATS_Black_Base","ATS_Top_Cap","ATS_Orange_Fascia",
       "ATS_Touch_Screen","ATS_Card_Slot","ATS_Receipt_Slot","ATS_Status_Beacon"]
if any(bpy.data.objects.get(n) is None for n in req): raise RuntimeError("ATS base component missing")
if any(o.name.startswith("T35_ATS_") for o in sc.objects): raise RuntimeError("T35 already exists")

def bounds(o):
    p = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return tuple(min(v[i] for v in p) for i in range(3)) + tuple(max(v[i] for v in p) for i in range(3))
b = bounds(bpy.data.objects["ATS_Touch_Screen"])
exp = (2.184,-3.650,1.260,2.202,-3.380,1.540)
if any(abs(x-y)>0.012 for x,y in zip(b,exp)): raise RuntimeError("ATS screen bounds mismatch: %r" % (b,))
cb = bounds(bpy.data.objects["ATS_Main_Cabinet"])
if abs(cb[0]-2.22)>0.02 or abs(cb[3]-2.78)>0.02: raise RuntimeError("ATS front orientation mismatch")
base = len(sc.objects)
col = bpy.data.collections.new("T35_ATS_Details")
sc.collection.children.link(col)
made = []

def material(name, color, metal=0.0, rough=0.3, emit=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    s=m.node_tree.nodes["Principled BSDF"]; s.inputs["Base Color"].default_value=(*color,1)
    s.inputs["Metallic"].default_value=metal; s.inputs["Roughness"].default_value=rough
    if emit and "Emission Color" in s.inputs:
        s.inputs["Emission Color"].default_value=(*emit,1); s.inputs["Emission Strength"].default_value=1.5
    return m
M={"steel":material("T35_ATS_Steel",(0.48,0.53,0.56),0.78),
   "dark":material("T35_ATS_Dark",(0.025,0.032,0.038),0.25),
   "green":material("T35_ATS_Green",(0.08,0.78,0.22),0,0.22,(0.05,0.8,0.12)),
   "amber":material("T35_ATS_Amber",(0.95,0.42,0.035),0,0.22,(1.0,0.3,0.01)),
   "blue":material("T35_ATS_Blue",(0.10,0.42,0.72),0.15,0.22,(0.04,0.18,0.4))}

def attach(o,n,m):
    o.name=n; o.data.materials.append(m)
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); made.append(o); return o
def box(n,p,d,m,bev=0.0015):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p); o=bpy.context.object
    o.dimensions=d; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    attach(o,n,m)
    if bev:
        q=o.modifiers.new("Edge_Radius","BEVEL"); q.width=min(bev,min(d)*0.2); q.segments=2
        o.modifiers.new("Weighted_Normals","WEIGHTED_NORMAL")
    return o
def cyl(n,p,r,h,m,axis="X"):
    rot=(0,math.pi/2,0) if axis=="X" else (0,0,0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=h,location=p,rotation=rot)
    o=attach(bpy.context.object,n,m); q=o.modifiers.new("Machined_Edge","BEVEL")
    q.width=min(0.0012,r*0.18,h*0.18); q.segments=2
    o.modifiers.new("Weighted_Normals","WEIGHTED_NORMAL"); return o

# T30 measured orientation: ATS front is -X; screen centre=(2.193,-3.515,1.400).
fx=2.178
front_boxes=[
("Screen_Frame_Top",(fx,-3.515,1.548),(0.012,0.294,0.012),"steel"),
("Screen_Frame_Bottom",(fx,-3.515,1.252),(0.012,0.294,0.012),"steel"),
("Screen_Frame_Left",(fx,-3.658,1.400),(0.012,0.012,0.296),"steel"),
("Screen_Frame_Right",(fx,-3.372,1.400),(0.012,0.012,0.296),"steel"),
("NFC_Pad",(2.174,-3.305,1.400),(0.012,0.070,0.090),"blue"),
("NFC_Frame_Top",(2.178,-3.305,1.449),(0.010,0.082,0.006),"steel"),
("NFC_Frame_Bottom",(2.178,-3.305,1.351),(0.010,0.082,0.006),"steel"),
("NFC_Frame_Left",(2.178,-3.348,1.400),(0.010,0.006,0.104),"steel"),
("NFC_Frame_Right",(2.178,-3.262,1.400),(0.010,0.006,0.104),"steel"),
("Card_Frame_Top",(2.177,-3.515,1.133),(0.010,0.180,0.006),"steel"),
("Card_Frame_Bottom",(2.177,-3.515,1.067),(0.010,0.180,0.006),"steel"),
("Card_Frame_Left",(2.177,-3.607,1.100),(0.010,0.006,0.072),"steel"),
("Card_Frame_Right",(2.177,-3.423,1.100),(0.010,0.006,0.072),"steel"),
("Card_LED_Green",(2.171,-3.405,1.112),(0.010,0.012,0.012),"green"),
("Card_LED_Amber",(2.171,-3.405,1.084),(0.010,0.012,0.012),"amber"),
("Receipt_Frame_Top",(2.177,-3.515,0.908),(0.010,0.200,0.006),"steel"),
("Receipt_Frame_Bottom",(2.177,-3.515,0.852),(0.010,0.200,0.006),"steel"),
("Receipt_Frame_Left",(2.177,-3.618,0.880),(0.010,0.006,0.062),"steel"),
("Receipt_Frame_Right",(2.177,-3.412,0.880),(0.010,0.006,0.062),"steel")]
for n,p,d,m in front_boxes: box("T35_ATS_"+n,p,d,M[m])
for i,z in enumerate((1.370,1.390,1.410,1.430)):
    box("T35_ATS_Speaker_Slot_%02d"%i,(2.177,-3.705,z),(0.008,0.060,0.004),M["dark"],0.0008)
for i,(y,z) in enumerate(((-3.642,1.274),(-3.388,1.274),(-3.642,1.526),(-3.388,1.526))):
    cyl("T35_ATS_Screen_Screw_%02d"%i,(2.167,y,z),0.0045,0.006,M["dark"])
for i,z in enumerate((1.180,1.235,1.290,1.345,1.400)):
    box("T35_ATS_Side_Vent_%02d"%i,(2.786,-3.500,z),(0.012,0.240,0.009),M["dark"],0.001)
for i,(x,y) in enumerate(((2.25,-3.82),(2.75,-3.82),(2.25,-3.18),(2.75,-3.18))):
    cyl("T35_ATS_Top_Cap_Bolt_%02d"%i,(x,y,1.966),0.006,0.010,M["steel"],"Z")
for i,(x,y) in enumerate(((2.27,-3.79),(2.73,-3.79),(2.27,-3.21),(2.73,-3.21))):
    cyl("T35_ATS_Base_Bolt_%02d"%i,(x,y,0.465),0.008,0.010,M["steel"],"Z")
if len(made)!=40 or any(o.type!="MESH" for o in made):
    raise RuntimeError("Expected 40 new mesh objects, got %d"%len(made))

REP.parent.mkdir(parents=True,exist_ok=True); IMG.parent.mkdir(parents=True,exist_ok=True)
oldcam=sc.camera
old=(sc.render.filepath,sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,sc.render.image_settings.file_format)
samples=sc.cycles.samples if sc.render.engine=="CYCLES" else None
cd=bpy.data.cameras.new("T35_ATS_Temp_Camera_Data")
cam=bpy.data.objects.new("T35_ATS_Temp_Camera",cd); sc.collection.objects.link(cam)
ok=False; err=None
try:
    target=Vector((2.50,-3.50,1.12)); cam.location=Vector((0.35,-3.88,1.42))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    cd.type="ORTHO"; cd.ortho_scale=2.05; sc.camera=cam
    sc.render.filepath=str(IMG); sc.render.image_settings.file_format="PNG"
    sc.render.resolution_x=900; sc.render.resolution_y=1100; sc.render.resolution_percentage=75
    if samples is not None: sc.cycles.samples=min(samples,24)
    bpy.ops.render.render(write_still=True); ok=IMG.is_file() and IMG.stat().st_size>0
except Exception as e: err=repr(e)
finally:
    sc.camera=oldcam
    sc.render.filepath,sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,sc.render.image_settings.file_format=old
    if samples is not None: sc.cycles.samples=samples
    bpy.data.objects.remove(cam,do_unlink=True); bpy.data.cameras.remove(cd)

total=len(sc.objects); meshes=sum(o.type=="MESH" for o in sc.objects)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT)); saved=OUT.is_file() and OUT.stat().st_size>0
report={"stage":"T35_r1","input_model":str(INP.relative_to(ROOT)),"output_model":str(OUT.relative_to(ROOT)),
"preview":str(IMG.relative_to(ROOT)),"base_objects":base,"added_objects":len(made),"added_mesh_objects":len(made),
"total_objects":total,"total_mesh_objects":meshes,"ats_base_components_preserved":all(bpy.data.objects.get(n) for n in req),
"ats_screen_world_bounds":list(b),"created_names":[o.name for o in made],"render_ok":ok,"render_error":err,
"model_saved":saved,"validation_passed":total==643 and meshes==604 and len(made)==40 and ok and saved}
REP.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T35 RESULT",json.dumps({k:report[k] for k in ("added_objects","total_objects","total_mesh_objects","render_ok","model_saved","validation_passed")},ensure_ascii=False))
if not report["validation_passed"]: raise RuntimeError("T35 validation failed; inspect report and render")
