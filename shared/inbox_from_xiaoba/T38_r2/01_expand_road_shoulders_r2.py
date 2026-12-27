from pathlib import Path
from mathutils import Vector
import bpy, json

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T37_pavement_markings_corrected.blend"
OUT=ROOT/"models/T38_r2_road_base_expanded.blend"
REP=ROOT/"logs/T38_r2_road_base_report.json"
IMG=ROOT/"renders/T38_r2_road_base_preview.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
scene=bpy.context.scene
if len(scene.objects)!=679: raise RuntimeError("Expected 679 objects, got %d"%len(scene.objects))
if sum(o.type=="MESH" for o in scene.objects)!=640: raise RuntimeError("Expected 640 mesh objects")

TARGETS={
 "Road_Main_Concrete":{"old_min":[-6.5,-21.0,-0.3],"old_max":[6.5,21.0,0.0],
  "min":[-26.5,-30.0,-0.3],"max":[21.5,22.0,0.0]},
 "Shoulder_-1":{"old_min":[-12.0,-21.0,-0.38],"old_max":[-6.5,21.0,-0.08],
  "min":[-32.0,-30.0,-0.38],"max":[-26.5,22.0,-0.08]},
 "Shoulder_1":{"old_min":[6.5,-21.0,-0.38],"old_max":[12.0,21.0,-0.08],
  "min":[21.5,-30.0,-0.38],"max":[27.0,22.0,-0.08]}
}
def bounds(obj):
    pts=[obj.matrix_world @ v.co for v in obj.data.vertices]
    if not pts: raise RuntimeError("Empty mesh: "+obj.name)
    return {"min":[min(p[i] for p in pts) for i in range(3)],
            "max":[max(p[i] for p in pts) for i in range(3)]}
def close(a,b,tol=0.035): return abs(a-b)<=tol
def check_bounds(obj,expected,label):
    b=bounds(obj)
    for key in ("min","max"):
        for i in range(3):
            if not close(b[key][i],expected[key][i]):
                raise RuntimeError("%s %s[%d] expected %.4f got %.4f"%(label,key,i,expected[key][i],b[key][i]))
    return b
def snap(obj):
    return {"type":obj.type,"matrix":[round(v,6) for row in obj.matrix_world for v in row],
      "dimensions":[round(v,6) for v in obj.dimensions],
      "materials":[m.name if m else None for m in obj.data.materials] if obj.type=="MESH" else [],
      "vertices":len(obj.data.vertices) if obj.type=="MESH" else 0}
def resize_world_bounds(obj,target):
    old=bounds(obj); inv=obj.matrix_world.inverted(); mw=obj.matrix_world.copy()
    spans=[old["max"][i]-old["min"][i] for i in range(3)]
    if any(v<=1e-7 for v in spans): raise RuntimeError("Degenerate mesh bounds: "+obj.name)
    for vert in obj.data.vertices:
        p=mw @ vert.co
        q=Vector([target["min"][i]+(p[i]-old["min"][i])/spans[i]*(target["max"][i]-target["min"][i]) for i in range(3)])
        vert.co=inv @ q
    obj.data.update()
    bpy.context.view_layer.update()
    return bounds(obj)

before_objects=len(scene.objects)
before_meshes=sum(o.type=="MESH" for o in scene.objects)
before={}; target_materials={}
for name,spec in TARGETS.items():
    obj=scene.objects.get(name)
    if obj is None or obj.type!="MESH": raise RuntimeError("Missing mesh: "+name)
    if obj.modifiers or obj.data.shape_keys: raise RuntimeError("Unexpected modifier/shape keys on "+name)
    before[name]=check_bounds(obj,{"min":spec["old_min"],"max":spec["old_max"]},name)
    target_materials[name]=[m.name if m else None for m in obj.data.materials]
    if obj.data.users>1: obj.data=obj.data.copy()
untouched={o.name:snap(o) for o in scene.objects if o.name not in TARGETS}
after={}
for name,spec in TARGETS.items():
    obj=scene.objects[name]
    after[name]=resize_world_bounds(obj,{"min":spec["min"],"max":spec["max"]})
    for key in ("min","max"):
        for i in range(3):
            if not close(after[name][key][i],spec[key][i],0.01):
                raise RuntimeError("Expanded bounds failed: "+name)
    mats=[m.name if m else None for m in obj.data.materials]
    if mats!=target_materials[name]: raise RuntimeError("Material slots changed: "+name)
if len(scene.objects)!=before_objects or sum(o.type=="MESH" for o in scene.objects)!=before_meshes:
    raise RuntimeError("Object/mesh count changed")
for name,state in untouched.items():
    if snap(scene.objects[name])!=state: raise RuntimeError("Untouched object changed: "+name)

REP.parent.mkdir(parents=True,exist_ok=True); OUT.parent.mkdir(parents=True,exist_ok=True); IMG.parent.mkdir(parents=True,exist_ok=True)
audit={"stage":"T38_r2","input_model":str(INP.relative_to(ROOT)),"output_model":str(OUT.relative_to(ROOT)),
 "modified_objects":list(TARGETS),"modified_object_count":3,"objects_before":before_objects,
 "objects_after":len(scene.objects),"meshes_before":before_meshes,"meshes_after":sum(o.type=="MESH" for o in scene.objects),
 "before_bounds":before,"after_bounds":after,"target_bounds":{n:{"min":v["min"],"max":v["max"]} for n,v in TARGETS.items()},
 "material_slots_preserved":True,"all_other_object_transforms_materials_and_vertex_counts_unchanged":True,
 "model_saved":False,"preview_ok":False,"preview_status":"pending","render_engine":"CYCLES",
 "render_device":"CPU","render_samples":8,"render_resolution_percentage":70,"render_threads":2,
 "render_error":None,"geometry_passed":True,"validation_passed":False}
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
result=bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
if "FINISHED" not in result or not OUT.is_file(): raise RuntimeError("Expanded model save failed")
audit["model_saved"]=True
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# Render only after saving the model; a renderer crash cannot lose the geometry result.
old_camera=scene.camera; old_world=scene.world; old_engine=scene.render.engine
cam_data=bpy.data.cameras.new("T38R2_Preview_Camera_Data"); cam_data.type="ORTHO"; cam_data.ortho_scale=100
cam=bpy.data.objects.new("T38R2_Preview_Camera",cam_data); scene.collection.objects.link(cam)
target=Vector((-2.5,-4.0,0.0)); cam.location=(70,-80,85)
cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
light_data=bpy.data.lights.new("T38R2_Preview_Sun_Data","SUN"); light_data.energy=2.0; light_data.angle=0.12
sun=bpy.data.objects.new("T38R2_Preview_Sun",light_data); scene.collection.objects.link(sun)
sun.rotation_euler=(0.35,-0.25,-0.45)
world=bpy.data.worlds.new("T38R2_Preview_World"); world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
if bg: bg.inputs["Color"].default_value=(0.72,0.75,0.78,1.0); bg.inputs["Strength"].default_value=0.8
try:
    scene.camera=cam; scene.world=world; scene.render.engine="CYCLES"; scene.cycles.device="CPU"
    scene.cycles.samples=8; scene.cycles.use_denoising=False
    scene.render.threads_mode="FIXED"; scene.render.threads=2
    scene.render.resolution_x=1400; scene.render.resolution_y=1000; scene.render.resolution_percentage=70
    scene.render.image_settings.file_format="PNG"; scene.render.filepath=str(IMG)
    scene.view_settings.view_transform="Standard"
    bpy.ops.render.render(write_still=True)
    audit["preview_ok"]=IMG.is_file() and IMG.stat().st_size>0
    audit["preview_status"]="rendered" if audit["preview_ok"] else "missing_output"
except Exception as exc:
    audit["render_error"]=repr(exc); audit["preview_status"]="failed"
finally:
    scene.camera=old_camera; scene.world=old_world; scene.render.engine=old_engine
    bpy.data.objects.remove(cam,do_unlink=True); bpy.data.objects.remove(sun,do_unlink=True)
    bpy.data.cameras.remove(cam_data); bpy.data.lights.remove(light_data); bpy.data.worlds.remove(world)
audit["validation_passed"]=audit["model_saved"] and audit["geometry_passed"] and audit["preview_ok"]
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T38 R2 RESULT",json.dumps({"model_saved":audit["model_saved"],"objects":len(scene.objects),
 "meshes":sum(o.type=="MESH" for o in scene.objects),"modified_objects":list(TARGETS),
 "preview_ok":audit["preview_ok"],"validation_passed":audit["validation_passed"]},ensure_ascii=False))
if not audit["validation_passed"]: raise RuntimeError("T38 r2 incomplete; inspect report")
