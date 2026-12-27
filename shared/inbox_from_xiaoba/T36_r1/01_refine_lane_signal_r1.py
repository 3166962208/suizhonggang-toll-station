from pathlib import Path
from mathutils import Vector
import bpy, json, math

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T35_ats_refined.blend"
OUT=ROOT/"models/T36_lane_signal_refined.blend"
REP=ROOT/"logs/T36_lane_signal_report.json"
IMG=ROOT/"renders/T36_lane_signal_preview.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
sc=bpy.context.scene
if len(sc.objects)!=643: raise RuntimeError("Expected 643 base objects, got %d"%len(sc.objects))
required=["Lane_Indicator_Hanger_L","Lane_Indicator_Hanger_R","Lane_Indicator_Housing",
          "Lane_Indicator_Green","Lane_Indicator_Red"]
if any(bpy.data.objects.get(n) is None for n in required): raise RuntimeError("Lane signal base object missing")
if any(o.name.startswith("T36_Signal_") for o in sc.objects): raise RuntimeError("T36 already exists")

def bounds(o):
    pts=[o.matrix_world@Vector(c) for c in o.bound_box]
    return tuple(min(v[i] for v in pts) for i in range(3))+tuple(max(v[i] for v in pts) for i in range(3))
expected={
"Lane_Indicator_Housing":(-.64,-4.33,5.21,.64,-4.17,5.63),
"Lane_Indicator_Red":(-.49,-4.349,5.31,-.15,-4.331,5.53),
"Lane_Indicator_Green":(.15,-4.349,5.31,.49,-4.331,5.53),
"Lane_Indicator_Hanger_L":(-.502,-4.2709,5.57,-.458,-4.2291,5.95),
"Lane_Indicator_Hanger_R":(.458,-4.2709,5.57,.502,-4.2291,5.95)}
audited={}
for name,ref in expected.items():
    got=bounds(bpy.data.objects[name]); audited[name]=list(got)
    if any(abs(a-b)>0.015 for a,b in zip(got,ref)):
        raise RuntimeError("%s bounds differ from T30 audit: %r"%(name,got))

base=len(sc.objects)
col=bpy.data.collections.new("T36_Lane_Signal_Details"); sc.collection.children.link(col)
made=[]
def mat(name,color,metal=0.0,rough=.28,emit=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    s=m.node_tree.nodes["Principled BSDF"]; s.inputs["Base Color"].default_value=(*color,1)
    s.inputs["Metallic"].default_value=metal; s.inputs["Roughness"].default_value=rough
    if emit and "Emission Color" in s.inputs:
        s.inputs["Emission Color"].default_value=(*emit,1); s.inputs["Emission Strength"].default_value=2.0
    return m
M={"steel":mat("T36_Signal_Satin_Steel",(.48,.53,.57),.78),
   "dark":mat("T36_Signal_Graphite",(.018,.025,.032),.35),
   "red":mat("T36_Signal_Red_LED",(.95,.025,.018),.05,.2,(1,.008,.004)),
   "green":mat("T36_Signal_Green_LED",(.04,.9,.16),.05,.2,(.015,1,.035))}
def attach(o,n,m):
    o.name=n; o.data.materials.append(m)
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); made.append(o); return o
def box(n,p,d,m,bevel=.0015):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p); o=bpy.context.object
    o.dimensions=d; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    attach(o,n,m)
    if bevel:
        q=o.modifiers.new("Soft_Machined_Edge","BEVEL"); q.width=min(bevel,min(d)*.2); q.segments=2
        o.modifiers.new("Weighted_Normals","WEIGHTED_NORMAL")
    return o
def cyl(n,p,r,h,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=h,location=p,rotation=(math.pi/2,0,0))
    o=attach(bpy.context.object,n,m); q=o.modifiers.new("Fastener_Bevel","BEVEL")
    q.width=min(.0012,r*.18,h*.18); q.segments=2
    o.modifiers.new("Weighted_Normals","WEIGHTED_NORMAL"); return o

# Two independent signal windows: original lenses remain untouched and face -Y.
for side,cx,material_key in (("Red",-.32,"red"),("Green",.32,"green")):
    frame_y=-4.355
    for edge,p,d in (
        ("Top",(cx,frame_y,5.545),(.36,.012,.012)),
        ("Bottom",(cx,frame_y,5.295),(.36,.012,.012)),
        ("Left",(cx-.174,frame_y,5.42),(.012,.012,.24)),
        ("Right",(cx+.174,frame_y,5.42),(.012,.012,.24))):
        box("T36_Signal_%s_Frame_%s"%(side,edge),p,d,M["steel"])
    for i,(dx,dz) in enumerate(((-.165,-.105),(.165,-.105),(-.165,.105),(.165,.105))):
        cyl("T36_Signal_%s_Screw_%02d"%(side,i),(cx+dx,-4.366,5.42+dz),.0055,.006,M["dark"])
    for row,dz in enumerate((-.045,.045)):
        for col_idx,dx in enumerate((-.075,0,.075)):
            box("T36_Signal_%s_LED_%d%d"%(side,row,col_idx),
                (cx+dx,-4.354,5.42+dz),(.022,.006,.022),M[material_key],.003)

# Housing perimeter trim and the central divider between the two signal lenses.
for name,p,d in (
    ("Housing_Trim_Top",(0,-4.341,5.635),(1.30,.018,.014)),
    ("Housing_Trim_Bottom",(0,-4.341,5.205),(1.30,.018,.014)),
    ("Housing_Trim_Left",(-.645,-4.341,5.42),(.014,.018,.42)),
    ("Housing_Trim_Right",(.645,-4.341,5.42),(.014,.018,.42)),
    ("Lens_Central_Divider",(0,-4.341,5.42),(.014,.018,.24))):
    box("T36_Signal_"+name,p,d,M["steel"])
# Two suspension collars around the existing vertical hanger rods.
for side,x in (("L",-.48),("R",.48)):
    bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,
        location=(x,-4.25,5.76),major_radius=.030,minor_radius=.004)
    attach(bpy.context.object,"T36_Signal_Hanger_Collar_"+side,M["steel"])
# Rear cable gland, placed on the housing's +Y rear face.
cyl("T36_Signal_Rear_Cable_Gland",(0,-4.153,5.42),.022,.034,M["dark"])

if len(made)!=36 or any(o.type!="MESH" for o in made):
    raise RuntimeError("Expected 36 new mesh objects, got %d"%len(made))

REP.parent.mkdir(parents=True,exist_ok=True); IMG.parent.mkdir(parents=True,exist_ok=True)
oldcam=sc.camera
old=(sc.render.filepath,sc.render.resolution_x,sc.render.resolution_y,
     sc.render.resolution_percentage,sc.render.image_settings.file_format)
samples=sc.cycles.samples if sc.render.engine=="CYCLES" else None
cd=bpy.data.cameras.new("T36_Signal_Temp_Camera_Data")
cam=bpy.data.objects.new("T36_Signal_Temp_Camera",cd); sc.collection.objects.link(cam)
render_ok=False; render_error=None
try:
    target=Vector((0,-4.25,5.42)); cam.location=Vector((1.45,-8.5,6.25))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    cd.type="ORTHO"; cd.ortho_scale=1.85; sc.camera=cam
    sc.render.filepath=str(IMG); sc.render.image_settings.file_format="PNG"
    sc.render.resolution_x=1100; sc.render.resolution_y=850; sc.render.resolution_percentage=75
    if samples is not None: sc.cycles.samples=min(samples,24)
    bpy.ops.render.render(write_still=True); render_ok=IMG.is_file() and IMG.stat().st_size>0
except Exception as e: render_error=repr(e)
finally:
    sc.camera=oldcam
    sc.render.filepath,sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,sc.render.image_settings.file_format=old
    if samples is not None: sc.cycles.samples=samples
    bpy.data.objects.remove(cam,do_unlink=True); bpy.data.cameras.remove(cd)

total=len(sc.objects); meshes=sum(o.type=="MESH" for o in sc.objects)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT)); saved=OUT.is_file() and OUT.stat().st_size>0
report={"stage":"T36_r1","input_model":str(INP.relative_to(ROOT)),"output_model":str(OUT.relative_to(ROOT)),
"preview":str(IMG.relative_to(ROOT)),"base_objects":base,"added_objects":len(made),
"added_mesh_objects":sum(o.type=="MESH" for o in made),"total_objects":total,"total_mesh_objects":meshes,
"audited_base_bounds":audited,"signal_base_components_preserved":all(bpy.data.objects.get(n) for n in required),
"created_names":[o.name for o in made],"render_ok":render_ok,"render_error":render_error,
"model_saved":saved,"validation_passed":total==679 and meshes==640 and len(made)==36 and render_ok and saved}
REP.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T36 RESULT",json.dumps({k:report[k] for k in
("added_objects","total_objects","total_mesh_objects","render_ok","model_saved","validation_passed")},ensure_ascii=False))
if not report["validation_passed"]: raise RuntimeError("T36 validation failed; inspect report and render")
