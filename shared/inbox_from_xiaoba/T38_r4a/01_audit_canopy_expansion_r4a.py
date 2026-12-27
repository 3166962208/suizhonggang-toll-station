from pathlib import Path
from mathutils import Vector
import bpy, json

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T38_r3_toll_islands_expanded.blend"
REP=ROOT/"logs/T38_r4a_canopy_audit.json"
IMG=ROOT/"renders/T38_r4a_canopy_audit_preview.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
scene=bpy.context.scene
if len(scene.objects)!=686 or sum(o.type=="MESH" for o in scene.objects)!=647:
    raise RuntimeError("Unexpected T38_r3 baseline")

expected=set()
for side in ("L","R"):
    expected.update({"Column_"+side+"_Footing","Column_"+side+"_BasePlate","Column_"+side+"_Head"})
    expected.update("Column_"+side+"_Bolt_"+x+"_"+y for x in ("-0.3","0.3") for y in ("-0.3","0.3"))
    expected.update("Column_"+side+"_Cladding_%02d"%i for i in range(7))
expected.update({"Truss_Upper_Chords","Truss_Lower_Chords","Truss_Diagonal_Webs","Truss_Node_Connectors",
                 "Roof_Deck","Roof_Side_Edge_L","Roof_Side_Edge_R","Walkway_Column_L","Walkway_Column_R",
                 "Walkway_Deck","Walkway_Foot_L","Walkway_Foot_R","Walkway_Rails"})
expected.update("Roof_Standing_Seam_%02d"%i for i in range(21))
canopy=sorted([o for o in scene.objects if o.name.startswith(("Column_","Truss_","Roof_","Walkway_"))],key=lambda o:o.name)
names={o.name for o in canopy}
missing=sorted(expected-names); unexpected=sorted(names-expected)
if len(canopy)!=62 or missing or unexpected: raise RuntimeError("Canopy inventory mismatch: count=%d missing=%s unexpected=%s"%(len(canopy),missing,unexpected))
if any(o.type!="MESH" for o in canopy): raise RuntimeError("Non-MESH object found in canopy inventory")

def bounds(obj):
    pts=[obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return {"min":[round(min(p[i] for p in pts),5) for i in range(3)],
            "max":[round(max(p[i] for p in pts),5) for i in range(3)]}
def record(obj):
    mats=[m.name if m else None for m in obj.data.materials]
    face_counts={}
    for p in obj.data.polygons:
        k=str(p.material_index); face_counts[k]=face_counts.get(k,0)+1
    mods=[{"name":m.name,"type":m.type} for m in obj.modifiers]
    return {"name":obj.name,"type":obj.type,"parent":obj.parent.name if obj.parent else None,
      "location":[round(v,5) for v in obj.location],"dimensions":[round(v,5) for v in obj.dimensions],
      "world_bounds":bounds(obj),"vertices":len(obj.data.vertices),"polygons":len(obj.data.polygons),
      "materials":mats,"face_material_index_counts":face_counts,"modifiers":mods,
      "hide_render":obj.hide_render}
records=[record(o) for o in canopy]
def union(items):
    return {"min":[min(x["world_bounds"]["min"][i] for x in items) for i in range(3)],
            "max":[max(x["world_bounds"]["max"][i] for x in items) for i in range(3)]}
groups={
 "columns":[x for x in records if x["name"].startswith("Column_")],
 "truss":[x for x in records if x["name"].startswith("Truss_")],
 "roof":[x for x in records if x["name"].startswith("Roof_")],
 "walkway_columns":[x for x in records if x["name"].startswith("Walkway_Column_")],
 "walkway_deck":[x for x in records if x["name"]=="Walkway_Deck"],
 "walkway_footings":[x for x in records if x["name"].startswith("Walkway_Foot_")],
 "walkway_rails":[x for x in records if x["name"]=="Walkway_Rails"]}
road_names=("Road_Main_Concrete","Shoulder_-1","Shoulder_1")
road={n:bounds(bpy.data.objects[n]) for n in road_names if bpy.data.objects.get(n)}
islands={o.name:bounds(o) for o in scene.objects if o.name.startswith("Island_") and o.type=="MESH"}
audit={"stage":"T38_r4a","purpose":"read_only_canopy_inventory_before_expansion",
 "input_model":str(INP.relative_to(ROOT)),"model_saved":False,
 "objects_before":len(scene.objects),"meshes_before":sum(o.type=="MESH" for o in scene.objects),
 "canopy_object_count":len(canopy),"canopy_bounds":union(records),
 "group_counts":{k:len(v) for k,v in groups.items()},
 "group_bounds":{k:union(v) for k,v in groups.items() if v},
 "road_bounds":road,"island_count":len(islands),"island_bounds":islands,
 "existing_objects":records,"missing_canopy_names":missing,"unexpected_canopy_names":unexpected,
 "preview_ok":False,"preview_status":"pending","render_engine":"CYCLES","render_device":"CPU",
 "render_samples":8,"render_resolution_percentage":60,"render_threads":2,"render_error":None,
 "geometry_audit_passed":True,"validation_passed":False}
REP.parent.mkdir(parents=True,exist_ok=True); IMG.parent.mkdir(parents=True,exist_ok=True)
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
old_camera=scene.camera; old_world=scene.world; old_engine=scene.render.engine
old_settings={"filepath":scene.render.filepath,"resolution_x":scene.render.resolution_x,
 "resolution_y":scene.render.resolution_y,"resolution_percentage":scene.render.resolution_percentage,
 "file_format":scene.render.image_settings.file_format,"threads_mode":scene.render.threads_mode,
 "threads":scene.render.threads,"view_transform":scene.view_settings.view_transform,
 "samples":scene.cycles.samples,"device":scene.cycles.device,"denoise":scene.cycles.use_denoising}
visibility={o.name:o.hide_render for o in scene.objects}
cam_data=bpy.data.cameras.new("T38R4A_Audit_Camera_Data"); cam_data.type="ORTHO"; cam_data.ortho_scale=58
cam=bpy.data.objects.new("T38R4A_Audit_Camera",cam_data); scene.collection.objects.link(cam)
cam.location=(38,-48,31); cam.rotation_euler=(Vector((0,0,3))-cam.location).to_track_quat("-Z","Y").to_euler()
sun_data=bpy.data.lights.new("T38R4A_Audit_Sun_Data","SUN"); sun_data.energy=2
sun=bpy.data.objects.new("T38R4A_Audit_Sun",sun_data); scene.collection.objects.link(sun)
sun.rotation_euler=(.2,-.3,-.4)
world=bpy.data.worlds.new("T38R4A_Audit_World"); world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
if bg: bg.inputs["Color"].default_value=(.72,.75,.78,1); bg.inputs["Strength"].default_value=.8
try:
    scene.camera=cam; scene.world=world; scene.render.engine="CYCLES"; scene.cycles.device="CPU"
    scene.cycles.samples=8; scene.cycles.use_denoising=False
    scene.render.threads_mode="FIXED"; scene.render.threads=2
    scene.render.resolution_x=1400; scene.render.resolution_y=900; scene.render.resolution_percentage=60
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
    scene.render.filepath=old_settings["filepath"]
    scene.render.resolution_x=old_settings["resolution_x"]; scene.render.resolution_y=old_settings["resolution_y"]
    scene.render.resolution_percentage=old_settings["resolution_percentage"]
    scene.render.image_settings.file_format=old_settings["file_format"]
    scene.render.threads_mode=old_settings["threads_mode"]; scene.render.threads=old_settings["threads"]
    scene.view_settings.view_transform=old_settings["view_transform"]
    scene.cycles.samples=old_settings["samples"]; scene.cycles.device=old_settings["device"]
    scene.cycles.use_denoising=old_settings["denoise"]
    bpy.data.objects.remove(cam,do_unlink=True); bpy.data.objects.remove(sun,do_unlink=True)
    bpy.data.cameras.remove(cam_data); bpy.data.lights.remove(sun_data); bpy.data.worlds.remove(world)
audit["validation_passed"]=audit["geometry_audit_passed"] and audit["preview_ok"]
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T38 R4A RESULT",json.dumps({"canopy_objects":len(canopy),"canopy_bounds":audit["canopy_bounds"],
 "group_counts":audit["group_counts"],"island_count":len(islands),"preview_ok":audit["preview_ok"],
 "validation_passed":audit["validation_passed"]},ensure_ascii=False))
if not audit["validation_passed"]: raise RuntimeError("T38 r4a audit/preview incomplete; inspect report")
