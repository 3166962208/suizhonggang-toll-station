from pathlib import Path
from mathutils import Vector
import bpy, json

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T37_pavement_markings_refined.blend"
OUT=ROOT/"models/T37_pavement_markings_corrected.blend"
REP=ROOT/"logs/T37_pavement_markings_r2_report.json"
IMG1=ROOT/"renders/T37_r2_road_markings_overview.png"
IMG2=ROOT/"renders/T37_r2_markings_detail.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
sc=bpy.context.scene
if len(sc.objects)!=679: raise RuntimeError("Expected 679 objects, got %d"%len(sc.objects))
if sum(o.type=="MESH" for o in sc.objects)!=640: raise RuntimeError("Expected 640 mesh objects")
if any(o.name.startswith("T37R2_") for o in sc.objects): raise RuntimeError("T37 r2 already applied")

dashes=["White_Dash_%s_%s"%(x,y) for x in ("-1.69","1.69") for y in ("-19","-15","-12","12","15","19")]
chevrons=["Chevron_%d_%s"%(i,s) for i in range(3) for s in ("L","R")]
joints=["Joint_Y_%s"%y for y in ("-20","-15","-10","-5","0","5","10","15","20")]+["Joint_X_%s"%x for x in ("-4.4","0","4.4")]
islands=["Island_L","Island_R"]
delineators=["Delineator_%s_%02d"%(s,i) for s in ("L","R") for i in range(4)]
red_bands=["Delineator_Red_Band_%s_%02d"%(s,i) for s in ("L","R") for i in range(4)]
bases=["Delineator_Base_%s_%02d"%(s,i) for s in ("L","R") for i in range(4)]
groups={
"road_concrete":["Road_Main_Concrete"],"shoulder_earth":["Shoulder_-1","Shoulder_1"],
"white_dashes":dashes,"yellow_chevrons":chevrons,
"stop_line":["T04_Vehicle_Stop_Line"],"forward_arrow":["T05_Lane_Forward_Arrow"]}
all_required=sum(groups.values(),[])+joints+islands+delineators+red_bands+bases
missing=[n for n in all_required if bpy.data.objects.get(n) is None]
if missing: raise RuntimeError("Missing audited objects: "+", ".join(missing))

# T37 r1 replaced three original material datablocks. Use the actual materials in the r1 blend.
material_map={
"road_concrete":"Concrete_Island","shoulder_earth":"T37_Shoulder",
"white_dashes":"Worn_White_Paint","yellow_chevrons":"Road_Ochre_Paint",
"stop_line":"Worn_White_Paint","forward_arrow":"T37_Marking_White"}
required_materials=sorted(set(material_map.values())|{"Expansion_Joint","Curb_Safety_Red","Curb_Black","Concrete_Island"})
missing_mats=[n for n in required_materials if bpy.data.materials.get(n) is None]
if missing_mats: raise RuntimeError("Missing actual T37 materials: "+", ".join(missing_mats))

def mesh_signature(name):
    o=bpy.data.objects[name]
    return {"materials":[m.name if m else None for m in o.data.materials],
            "polygon_material_indices":[p.material_index for p in o.data.polygons]}
preserved_names=joints+islands+delineators+red_bands+bases
preserved_before={n:mesh_signature(n) for n in preserved_names}

def assign_exact(names,material_name):
    m=bpy.data.materials[material_name]; done=[]
    for name in names:
        o=bpy.data.objects[name]
        if o.type!="MESH": raise RuntimeError(name+" is not a mesh")
        if o.data.users>1: o.data=o.data.copy()
        o.data.materials.clear(); o.data.materials.append(m); done.append(name)
    return done

assigned={}
for group,names in groups.items():
    assigned[group]=assign_exact(names,material_map[group])

# Island meshes retain the original red/black/concrete slots and polygon assignments.
island_audit={}
for name in islands:
    sig=mesh_signature(name); slots=sig["materials"]
    required={"Curb_Safety_Red","Curb_Black","Concrete_Island"}
    if not required.issubset(set(slots)):
        raise RuntimeError(name+" lost curb/concrete slots: "+str(slots))
    usage={slot:0 for slot in slots}
    for index in sig["polygon_material_indices"]:
        if index>=len(slots): raise RuntimeError(name+" has invalid material index")
        usage[slots[index]]+=1
    island_audit[name]={"slots":slots,"polygon_usage":usage}

preserved_after={n:mesh_signature(n) for n in preserved_names}
preservation_check=preserved_before==preserved_after
joint_check=all("Expansion_Joint" in preserved_after[n]["materials"] for n in joints)
delineator_check=all(preserved_after[n]["materials"] for n in delineators+red_bands+bases)
if not preservation_check: raise RuntimeError("Untouched island/joint/delineator material assignments changed")
if not joint_check: raise RuntimeError("Expansion joint material missing")
if not delineator_check: raise RuntimeError("A delineator component has no material")

assignment_check=all(
 [bpy.data.objects[n].data.materials[:][0].name==material_map[group]
  for group,names in groups.items() for n in names])
if not assignment_check: raise RuntimeError("Exact material assignment verification failed")

oldcam=sc.camera
old=(sc.render.filepath,sc.render.resolution_x,sc.render.resolution_y,
 sc.render.resolution_percentage,sc.render.image_settings.file_format)
samples=sc.cycles.samples if sc.render.engine=="CYCLES" else None
cd=bpy.data.cameras.new("T37R2_Temp_Camera_Data")
cam=bpy.data.objects.new("T37R2_Temp_Camera",cd); sc.collection.objects.link(cam)
render_results=[]; render_errors=[]
def render_view(path,location,target,lens):
    cam.location=Vector(location); cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cd.type="PERSP"; cd.lens=lens; sc.camera=cam; sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    ok=path.is_file() and path.stat().st_size>0
    render_results.append({"path":str(path.relative_to(ROOT)),"ok":ok})
try:
    sc.render.image_settings.file_format="PNG"; sc.render.resolution_x=1100
    sc.render.resolution_y=800; sc.render.resolution_percentage=65
    if samples is not None: sc.cycles.samples=min(samples,20)
    try: render_view(IMG1,(8,-25,5.2),(0,-11,0.2),42)
    except Exception as e: render_errors.append("overview: "+repr(e))
    try: render_view(IMG2,(6,-21,3.6),(0,-15.8,0.15),55)
    except Exception as e: render_errors.append("detail: "+repr(e))
finally:
    sc.camera=oldcam
    sc.render.filepath,sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage,sc.render.image_settings.file_format=old
    if samples is not None: sc.cycles.samples=samples
    bpy.data.objects.remove(cam,do_unlink=True); bpy.data.cameras.remove(cd)

total=len(sc.objects); meshes=sum(o.type=="MESH" for o in sc.objects)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT)); saved=OUT.is_file() and OUT.stat().st_size>0
assigned_count=sum(len(v) for v in assigned.values())
report={"stage":"T37_r2","input_model":str(INP.relative_to(ROOT)),"output_model":str(OUT.relative_to(ROOT)),
"base_objects":679,"total_objects":total,"total_mesh_objects":meshes,
"assigned_material_object_count":assigned_count,"material_map":material_map,"assigned_objects":assigned,
"island_material_audit":island_audit,"expansion_joints_preserved":joint_check,
"delineator_materials_preserved":delineator_check,"untouched_material_assignments_preserved":preservation_check,
"assignment_check":assignment_check,"renders":render_results,"render_errors":render_errors,
"model_saved":saved,"validation_passed":total==679 and meshes==640 and assigned_count==23 and
joint_check and delineator_check and preservation_check and assignment_check and
len(island_audit)==2 and len(render_results)==2 and all(x["ok"] for x in render_results) and saved}
REP.parent.mkdir(parents=True,exist_ok=True)
REP.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T37 R2 RESULT",json.dumps({k:report[k] for k in
("total_objects","total_mesh_objects","assigned_material_object_count","material_map",
"expansion_joints_preserved","delineator_materials_preserved","untouched_material_assignments_preserved",
"assignment_check","renders","model_saved","validation_passed")},ensure_ascii=False))
if not report["validation_passed"]: raise RuntimeError("T37 r2 validation failed; inspect report")
