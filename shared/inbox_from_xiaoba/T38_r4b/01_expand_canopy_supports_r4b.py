from pathlib import Path
from mathutils import Vector
import bpy, json

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T38_r3_toll_islands_expanded.blend"
OUT=ROOT/"models/T38_r4b_canopy_supports_expanded.blend"
REP=ROOT/"logs/T38_r4b_supports_report.json"
IMG=ROOT/"renders/T38_r4b_supports_preview.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
scene=bpy.context.scene
if len(scene.objects)!=686 or sum(o.type=="MESH" for o in scene.objects)!=647:
    raise RuntimeError("Unexpected T38_r3 baseline")
TARGETS={
 "M22_5":("Island_A_Outer_L",-22.5),"M17_5":("Island_A_Separator_01",-17.5),
 "M12_5":("Island_A_Separator_02",-12.5),"M7_5":("Island_A_Separator_03",-7.5),
 "P7_5":("Island_B_Separator_01",7.5),"P12_5":("Island_B_Separator_02",12.5),
 "P17_5":("Island_B_Outer_R",17.5)}
SUFFIXES={"BasePlate","Footing","Head"}|{"Bolt_%s_%s"%(x,y) for x in ("-0.3","0.3") for y in ("-0.3","0.3")}|{"Cladding_%02d"%i for i in range(7)}

def bounds(obj):
    pts=[obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return {"min":[min(p[i] for p in pts) for i in range(3)],
            "max":[max(p[i] for p in pts) for i in range(3)]}
def close(a,b,tol=.01): return abs(a-b)<=tol
def mats(obj): return [m.name if m else None for m in obj.data.materials]
def mod_sig(obj): return [(m.name,m.type) for m in obj.modifiers]
def snapshot(obj):
    return {"matrix":[round(v,6) for row in obj.matrix_world for v in row],
      "data":obj.data.name if obj.type=="MESH" and obj.data else None,
      "materials":mats(obj) if obj.type=="MESH" else [],"hide_render":obj.hide_render}
def check_island(obj,cx):
    if not obj or obj.type!="MESH" or obj.parent: raise RuntimeError("Invalid target island")
    b=bounds(obj)
    expected={"min":[cx-.75,-11,.001],"max":[cx+.75,11,.25]}
    for key in ("min","max"):
        for i in range(3):
            if not close(b[key][i],expected[key][i],.015):
                raise RuntimeError("%s bounds mismatch at %s[%d]"%(obj.name,key,i))
    return b

left={o.name[len("Column_L_"):]:o for o in scene.objects if o.name.startswith("Column_L_")}
right={o.name[len("Column_R_"):]:o for o in scene.objects if o.name.startswith("Column_R_")}
if set(left)!=SUFFIXES or set(right)!=SUFFIXES:
    raise RuntimeError("Main support source inventory mismatch")
if len(left)!=14 or len(right)!=14: raise RuntimeError("Expected 14 objects per original support")
for suffix in sorted(SUFFIXES):
    a,b=left[suffix],right[suffix]
    if a.type!="MESH" or b.type!="MESH" or a.parent or b.parent:
        raise RuntimeError("Unexpected support object type/parent: "+suffix)
    if mats(a)!=mats(b) or mod_sig(a)!=mod_sig(b):
        raise RuntimeError("Left/right support material or modifier mismatch: "+suffix)
    ba,bb=bounds(a),bounds(b)
    for key in ("min","max"):
        for i in range(3):
            if not close(bb[key][i],ba[key][i]+(5 if i==0 else 0),.002):
                raise RuntimeError("Left/right support geometry mismatch: "+suffix)
for name,cx in (("Island_L",-2.5),("Island_R",2.5)):
    check_island(bpy.data.objects.get(name),cx)
for label,(island_name,cx) in TARGETS.items():
    check_island(bpy.data.objects.get(island_name),cx)
if len([o for o in scene.objects if o.name.startswith(("Column_L_","Column_R_"))])!=28:
    raise RuntimeError("Unexpected original main support count")
original={o.name:snapshot(o) for o in scene.objects}
created=[]
for label,(island_name,cx) in TARGETS.items():
    dx=cx-(-2.5)
    for suffix,src in sorted(left.items()):
        clone=src.copy()
        clone.name="Column_Expanded_%s_%s"%(label,suffix)
        if clone.data.as_pointer()!=src.data.as_pointer(): raise RuntimeError("Expected linked mesh data for low-memory copy")
        if not src.users_collection: raise RuntimeError("Source object has no collection: "+src.name)
        for collection in src.users_collection: collection.objects.link(clone)
        clone.location.x+=dx
        created.append(clone)
bpy.context.view_layer.update()
if len(created)!=98 or any(o.type!="MESH" for o in created):
    raise RuntimeError("Expected 98 new support mesh objects")
for label,(island_name,cx) in TARGETS.items():
    group=[o for o in created if o.name.startswith("Column_Expanded_"+label+"_")]
    if len(group)!=14: raise RuntimeError("Support assembly count mismatch: "+label)
    foot=bpy.data.objects["Column_Expanded_"+label+"_Footing"]
    fb,ib=bounds(foot),bounds(bpy.data.objects[island_name])
    if fb["min"][0]<ib["min"][0] or fb["max"][0]>ib["max"][0] or fb["min"][1]<ib["min"][1] or fb["max"][1]>ib["max"][1]:
        raise RuntimeError("Support footing does not fit island: "+label)
    for obj in group:
        suffix=obj.name.split("_",4)[-1]
        src=left[suffix]; a,b=bounds(src),bounds(obj); dx=cx+2.5
        for key in ("min","max"):
            for i in range(3):
                if not close(b[key][i],a[key][i]+(dx if i==0 else 0),.002):
                    raise RuntimeError("Copied support transform mismatch: "+obj.name)
        if mats(obj)!=mats(src) or mod_sig(obj)!=mod_sig(src):
            raise RuntimeError("Copied support material/modifier mismatch: "+obj.name)
for name,state in original.items():
    if snapshot(bpy.data.objects.get(name))!=state: raise RuntimeError("Original object changed: "+name)
if len(scene.objects)!=784 or sum(o.type=="MESH" for o in scene.objects)!=745:
    raise RuntimeError("Expected 784 objects/745 mesh objects after support expansion")

REP.parent.mkdir(parents=True,exist_ok=True); OUT.parent.mkdir(parents=True,exist_ok=True); IMG.parent.mkdir(parents=True,exist_ok=True)
audit={"stage":"T38_r4b","input_model":str(INP.relative_to(ROOT)),"output_model":str(OUT.relative_to(ROOT)),
 "objects_before":len(original),"objects_after":len(scene.objects),"mesh_objects_before":647,
 "mesh_objects_after":sum(o.type=="MESH" for o in scene.objects),"new_support_objects":len(created),
 "new_support_meshes":len(created),"support_assemblies_added":7,"support_assemblies_total":9,
 "support_centers_x_m":[-22.5,-17.5,-12.5,-7.5,-2.5,2.5,7.5,12.5,17.5],
 "new_support_island_map":{label:{"island":v[0],"center_x":v[1]} for label,v in TARGETS.items()},
 "source_assembly_objects":14,"linked_mesh_data":True,"materials_and_modifiers_preserved":True,
 "footings_fit_islands":True,"walkway_structure_unchanged":True,
 "original_objects_unchanged":True,"model_saved":False,"geometry_passed":True,
 "preview_ok":False,"preview_status":"pending","render_engine":"CYCLES","render_device":"CPU",
 "render_samples":8,"render_resolution_percentage":55,"render_threads":2,"render_error":None,
 "validation_passed":False}
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
result=bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
if "FINISHED" not in result or not OUT.is_file(): raise RuntimeError("Expanded support model save failed")
audit["model_saved"]=True
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

old_camera=scene.camera; old_world=scene.world; old_engine=scene.render.engine
old={"filepath":scene.render.filepath,"rx":scene.render.resolution_x,"ry":scene.render.resolution_y,
 "pct":scene.render.resolution_percentage,"format":scene.render.image_settings.file_format,
 "threads_mode":scene.render.threads_mode,"threads":scene.render.threads,
 "view":scene.view_settings.view_transform,"samples":scene.cycles.samples,
 "device":scene.cycles.device,"denoise":scene.cycles.use_denoising}
visibility={o.name:o.hide_render for o in scene.objects}
cam_data=bpy.data.cameras.new("T38R4B_Preview_Camera_Data"); cam_data.type="ORTHO"; cam_data.ortho_scale=62
cam=bpy.data.objects.new("T38R4B_Preview_Camera",cam_data); scene.collection.objects.link(cam)
cam.location=(43,-55,38); cam.rotation_euler=(Vector((0,1.5,3.4))-cam.location).to_track_quat("-Z","Y").to_euler()
light_data=bpy.data.lights.new("T38R4B_Preview_Sun_Data","SUN"); light_data.energy=2
sun=bpy.data.objects.new("T38R4B_Preview_Sun",light_data); scene.collection.objects.link(sun); sun.rotation_euler=(.18,-.22,-.35)
world=bpy.data.worlds.new("T38R4B_Preview_World"); world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
if bg: bg.inputs["Color"].default_value=(.72,.75,.78,1); bg.inputs["Strength"].default_value=.8
try:
    for obj in scene.objects:
        if obj.name not in (cam.name,sun.name): obj.hide_render=not obj.name.startswith(("Road_Main_Concrete","Shoulder_","Island_","Column_","Truss_","Roof_","Walkway_"))
    scene.camera=cam; scene.world=world; scene.render.engine="CYCLES"; scene.cycles.device="CPU"
    scene.cycles.samples=8; scene.cycles.use_denoising=False
    scene.render.threads_mode="FIXED"; scene.render.threads=2
    scene.render.resolution_x=1400; scene.render.resolution_y=900; scene.render.resolution_percentage=55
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
    scene.render.filepath=old["filepath"]; scene.render.resolution_x=old["rx"]; scene.render.resolution_y=old["ry"]
    scene.render.resolution_percentage=old["pct"]; scene.render.image_settings.file_format=old["format"]
    scene.render.threads_mode=old["threads_mode"]; scene.render.threads=old["threads"]
    scene.view_settings.view_transform=old["view"]; scene.cycles.samples=old["samples"]
    scene.cycles.device=old["device"]; scene.cycles.use_denoising=old["denoise"]
    bpy.data.objects.remove(cam,do_unlink=True); bpy.data.objects.remove(sun,do_unlink=True)
    bpy.data.cameras.remove(cam_data); bpy.data.lights.remove(light_data); bpy.data.worlds.remove(world)
audit["validation_passed"]=audit["model_saved"] and audit["geometry_passed"] and audit["preview_ok"]
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T38 R4B RESULT",json.dumps({k:audit[k] for k in ("model_saved","objects_after","mesh_objects_after","new_support_objects","support_assemblies_total","preview_ok","validation_passed")},ensure_ascii=False))
if not audit["validation_passed"]: raise RuntimeError("T38 r4b incomplete; inspect report")
