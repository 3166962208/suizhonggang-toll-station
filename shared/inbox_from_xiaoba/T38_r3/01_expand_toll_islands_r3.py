from pathlib import Path
from mathutils import Vector
import bpy, json

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T38_r2_road_base_expanded.blend"
OUT=ROOT/"models/T38_r3_toll_islands_expanded.blend"
REP=ROOT/"logs/T38_r3_toll_islands_report.json"
IMG=ROOT/"renders/T38_r3_toll_islands_preview.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
scene=bpy.context.scene
if len(scene.objects)!=679 or sum(o.type=="MESH" for o in scene.objects)!=640:
    raise RuntimeError("Unexpected T38_r2 object baseline")
TARGETS={
 "Island_A_Outer_L":-22.5,"Island_A_Separator_01":-17.5,
 "Island_A_Separator_02":-12.5,"Island_A_Separator_03":-7.5,
 "Island_B_Separator_01":7.5,"Island_B_Separator_02":12.5,
 "Island_B_Outer_R":17.5}
KEEP={"Road_Main_Concrete","Shoulder_-1","Shoulder_1","Island_L","Island_R"}|set(TARGETS)
def bounds(obj):
    pts=[obj.matrix_world @ v.co for v in obj.data.vertices]
    if not pts: raise RuntimeError("Empty island mesh: "+obj.name)
    return {"min":[min(p[i] for p in pts) for i in range(3)],
            "max":[max(p[i] for p in pts) for i in range(3)]}
def close(a,b,tol=.01): return abs(a-b)<=tol
def materials(obj):
    if obj.type!="MESH": return []
    return [m.name if m else None for m in obj.data.materials]
def faces(obj): return [p.material_index for p in obj.data.polygons]
def mods(obj):
    out=[]
    for m in obj.modifiers:
        d={"name":m.name,"type":m.type}
        if m.type=="BEVEL": d.update(width=round(m.width,6),segments=m.segments)
        if m.type=="WEIGHTED_NORMAL": d.update(keep_sharp=m.keep_sharp)
        out.append(d)
    return out
def snap(obj):
    return {"matrix":[round(v,6) for row in obj.matrix_world for v in row],
      "materials":materials(obj),"vertices":len(obj.data.vertices) if obj.type=="MESH" else 0}
def verify_bounds(obj,cx):
    b=bounds(obj)
    expected={"min":[cx-.75,-11,.001],"max":[cx+.75,11,.25]}
    for key in ("min","max"):
        for i in range(3):
            if not close(b[key][i],expected[key][i]):
                raise RuntimeError("%s %s[%d] expected %.4f got %.4f"%(obj.name,key,i,expected[key][i],b[key][i]))
    return b

src=bpy.data.objects.get("Island_L"); other=bpy.data.objects.get("Island_R")
if not src or not other or src.type!="MESH" or other.type!="MESH": raise RuntimeError("Original island meshes missing")
if src.parent or other.parent: raise RuntimeError("Unexpected island parent hierarchy")
left=verify_bounds(src,-2.5); right=verify_bounds(other,2.5)
base_materials=materials(src); base_faces=faces(src); base_mods=mods(src)
if not {"Curb_Safety_Red","Curb_Black","Concrete_Island"}.issubset(set(base_materials)):
    raise RuntimeError("Island curb/concrete material slots missing")
if not any(m["type"]=="BEVEL" for m in base_mods): raise RuntimeError("Rounded island bevel modifier missing")
if materials(other)!=base_materials or faces(other)!=base_faces or mods(other)!=base_mods:
    raise RuntimeError("Existing left/right island material or modifier mismatch")
original={o.name:snap(o) for o in scene.objects}
for name in TARGETS:
    if bpy.data.objects.get(name): raise RuntimeError("Target island name already exists: "+name)
created={}
source_center=(left["min"][0]+left["max"][0])/2
for name,cx in TARGETS.items():
    obj=src.copy(); obj.data=src.data.copy(); obj.name=name; obj.data.name=name+"_Mesh"
    for collection in src.users_collection: collection.objects.link(obj)
    obj.location.x += cx-source_center
    created[name]=obj
bpy.context.view_layer.update()
island_bounds={"Island_L":verify_bounds(src,-2.5),"Island_R":verify_bounds(other,2.5)}
for name,cx in TARGETS.items():
    obj=created[name]
    if obj.data==src.data: raise RuntimeError("Island mesh data must be independent: "+name)
    if materials(obj)!=base_materials or faces(obj)!=base_faces or mods(obj)!=base_mods:
        raise RuntimeError("Island material/face/modifier copy mismatch: "+name)
    island_bounds[name]=verify_bounds(obj,cx)
for name,state in original.items():
    if snap(bpy.data.objects[name])!=state: raise RuntimeError("Existing object changed: "+name)
if len(scene.objects)!=686 or sum(o.type=="MESH" for o in scene.objects)!=647:
    raise RuntimeError("Expected 686 objects/647 meshes after adding seven islands")
if len([n for n in island_bounds if n.startswith("Island_")])!=9:
    raise RuntimeError("Expected exactly nine island bodies")

REP.parent.mkdir(parents=True,exist_ok=True); OUT.parent.mkdir(parents=True,exist_ok=True); IMG.parent.mkdir(parents=True,exist_ok=True)
audit={"stage":"T38_r3","input_model":str(INP.relative_to(ROOT)),"output_model":str(OUT.relative_to(ROOT)),
 "existing_islands_preserved":["Island_L","Island_R"],"new_islands":list(TARGETS.items()),
 "island_count":9,"island_centers_x_m":[-22.5,-17.5,-12.5,-7.5,-2.5,2.5,7.5,12.5,17.5],
 "island_width_m":1.5,"island_length_m":22.0,"rounded_ends_preserved":True,
 "material_slots_preserved":base_materials,"face_material_indices_preserved":True,
 "modifier_stack_preserved":base_mods,"island_bounds":island_bounds,
 "objects_before":len(original),"objects_after":len(scene.objects),
 "meshes_before":640,"meshes_after":sum(o.type=="MESH" for o in scene.objects),
 "all_original_object_transforms_materials_and_vertex_counts_unchanged":True,
 "model_saved":False,"preview_ok":False,"preview_status":"pending",
 "render_engine":"CYCLES","render_device":"CPU","render_samples":8,
 "render_resolution_percentage":70,"render_threads":2,"render_error":None,
 "geometry_passed":True,"validation_passed":False}
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
result=bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
if "FINISHED" not in result or not OUT.is_file(): raise RuntimeError("Expanded island model save failed")
audit["model_saved"]=True
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# Focused top-down preview: show road, shoulders and all nine islands only.
old_camera=scene.camera; old_world=scene.world; old_engine=scene.render.engine
visibility={o.name:o.hide_render for o in scene.objects}
cam_data=bpy.data.cameras.new("T38R3_Preview_Camera_Data"); cam_data.type="ORTHO"; cam_data.ortho_scale=66
cam=bpy.data.objects.new("T38R3_Preview_Camera",cam_data); scene.collection.objects.link(cam)
cam.location=(-2.5,-4,80); cam.rotation_euler=(0,0,0)
light_data=bpy.data.lights.new("T38R3_Preview_Sun_Data","SUN"); light_data.energy=2.0
sun=bpy.data.objects.new("T38R3_Preview_Sun",light_data); scene.collection.objects.link(sun)
sun.rotation_euler=(.18,-.22,-.35)
world=bpy.data.worlds.new("T38R3_Preview_World"); world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
if bg: bg.inputs["Color"].default_value=(.72,.75,.78,1); bg.inputs["Strength"].default_value=.8
try:
    for obj in scene.objects: obj.hide_render=(obj.name not in KEEP and obj not in (cam,sun))
    scene.camera=cam; scene.world=world; scene.render.engine="CYCLES"; scene.cycles.device="CPU"
    scene.cycles.samples=8; scene.cycles.use_denoising=False
    scene.render.threads_mode="FIXED"; scene.render.threads=2
    scene.render.resolution_x=1400; scene.render.resolution_y=1200; scene.render.resolution_percentage=70
    scene.render.image_settings.file_format="PNG"; scene.render.filepath=str(IMG)
    scene.view_settings.view_transform="Standard"
    bpy.ops.render.render(write_still=True)
    audit["preview_ok"]=IMG.is_file() and IMG.stat().st_size>0
    audit["preview_status"]="rendered" if audit["preview_ok"] else "missing_output"
except Exception as exc:
    audit["render_error"]=repr(exc); audit["preview_status"]="failed"
finally:
    for name,value in visibility.items():
        if bpy.data.objects.get(name): bpy.data.objects[name].hide_render=value
    scene.camera=old_camera; scene.world=old_world; scene.render.engine=old_engine
    bpy.data.objects.remove(cam,do_unlink=True); bpy.data.objects.remove(sun,do_unlink=True)
    bpy.data.cameras.remove(cam_data); bpy.data.lights.remove(light_data); bpy.data.worlds.remove(world)
audit["validation_passed"]=audit["model_saved"] and audit["geometry_passed"] and audit["preview_ok"]
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T38 R3 RESULT",json.dumps({"model_saved":audit["model_saved"],"objects":len(scene.objects),
 "meshes":sum(o.type=="MESH" for o in scene.objects),"island_count":audit["island_count"],
 "new_islands":list(TARGETS),"preview_ok":audit["preview_ok"],
 "validation_passed":audit["validation_passed"]},ensure_ascii=False))
if not audit["validation_passed"]: raise RuntimeError("T38 r3 incomplete; inspect report")
