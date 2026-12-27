from pathlib import Path
from collections import Counter
from mathutils import Vector
import bpy, json

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T38_r4b_canopy_supports_expanded.blend"
REP=ROOT/"logs/T38_r4c1_structure_audit.json"
IMG=ROOT/"renders/T38_r4c1_structure_audit_preview.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
scene=bpy.context.scene
if len(scene.objects)!=784 or sum(o.type=="MESH" for o in scene.objects)!=745:
    raise RuntimeError("Unexpected T38_r4b baseline")

TRUSS=("Truss_Diagonal_Webs","Truss_Lower_Chords","Truss_Node_Connectors","Truss_Upper_Chords")
ROOF=("Roof_Deck","Roof_Side_Edge_L","Roof_Side_Edge_R")+tuple("Roof_Standing_Seam_%02d"%i for i in range(21))
LABELS=("M22_5","M17_5","M12_5","M7_5","P7_5","P12_5","P17_5")
EXPECTED_X=(-22.5,-17.5,-12.5,-7.5,-2.5,2.5,7.5,12.5,17.5)
def bounds(obj,points=None):
    pts=points if points is not None else [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return {"min":[round(min(p[i] for p in pts),5) for i in range(3)],
            "max":[round(max(p[i] for p in pts),5) for i in range(3)]}
def mesh_points(obj):
    return [obj.matrix_world @ v.co for v in obj.data.vertices]
def axis_stats(points):
    result={}
    for i,axis in enumerate(("x","y","z")):
        c=Counter(round(p[i],3) for p in points); values=sorted(c)
        result[axis]={"unique_levels":len(values),"min":values[0],"max":values[-1],
          "common_levels":[[v,n] for v,n in c.most_common(16)],
          "sample_levels":values if len(values)<=40 else values[:12]+values[-12:]}
    return result
def components(obj,points):
    n=len(obj.data.vertices); parent=list(range(n)); sizes=[1]*n
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for edge in obj.data.edges:
        a,b=edge.vertices; ra,rb=find(a),find(b)
        if ra!=rb:
            if sizes[ra]<sizes[rb]: ra,rb=rb,ra
            parent[rb]=ra; sizes[ra]+=sizes[rb]
    groups={}
    for i in range(n): groups.setdefault(find(i),[]).append(i)
    items=[]
    for ids in groups.values():
        if not ids: continue
        items.append({"vertices":len(ids),"bounds":bounds(obj,[points[i] for i in ids])})
    items.sort(key=lambda x:x["vertices"],reverse=True)
    return {"count":len(items),"largest":items[:24]}
def record(name):
    obj=bpy.data.objects.get(name)
    if not obj or obj.type!="MESH": raise RuntimeError("Missing/non-mesh structural object: "+name)
    pts=mesh_points(obj)
    return {"name":name,"vertices":len(obj.data.vertices),"edges":len(obj.data.edges),
      "polygons":len(obj.data.polygons),"bounds":bounds(obj,pts),
      "materials":[m.name if m else None for m in obj.data.materials],
      "modifiers":[{"name":m.name,"type":m.type} for m in obj.modifiers],
      "axis_distribution":axis_stats(pts),"connected_components":components(obj,pts)}
for name in TRUSS+ROOF:
    if not bpy.data.objects.get(name): raise RuntimeError("Required truss/roof object missing: "+name)
if sum(1 for o in scene.objects if o.name.startswith("Truss_"))!=4: raise RuntimeError("Unexpected truss inventory")
if sum(1 for o in scene.objects if o.name.startswith("Roof_"))!=24: raise RuntimeError("Unexpected roof inventory")
heads=[o for o in scene.objects if o.type=="MESH" and
       (o.name in ("Column_L_Head","Column_R_Head") or
        (o.name.startswith("Column_Expanded_") and o.name.endswith("_Head")))]
head_records=[]
for obj in heads:
    b=bounds(obj); head_records.append({"name":obj.name,"center_x":round((b["min"][0]+b["max"][0])/2,3),
      "center_y":round((b["min"][1]+b["max"][1])/2,3),"bounds":b})
head_records.sort(key=lambda x:x["center_x"])
centers=tuple(x["center_x"] for x in head_records)
if len(head_records)!=9 or centers!=EXPECTED_X: raise RuntimeError("Nine support head centers do not match island centers")
for label in LABELS:
    if sum(o.name.startswith("Column_Expanded_"+label+"_") for o in scene.objects)!=14:
        raise RuntimeError("Expanded support assembly inventory mismatch: "+label)

audit={"stage":"T38_r4c1","purpose":"read_only_truss_roof_topology_audit",
 "input_model":str(INP.relative_to(ROOT)),"model_saved":False,
 "objects_before":len(scene.objects),"meshes_before":sum(o.type=="MESH" for o in scene.objects),
 "truss_objects":[record(n) for n in TRUSS],"roof_objects":[record(n) for n in ROOF],
 "support_heads":head_records,"support_centers_match_islands":True,
 "target_canopy_center_x_m":-2.5,"target_canopy_width_m":44.0,
 "target_roof_x_bounds_m":[-24.5,19.5],
 "geometry_audit_passed":True,"preview_ok":False,"preview_status":"pending",
 "render_engine":"CYCLES","render_device":"CPU","render_samples":8,
 "render_resolution_percentage":50,"render_threads":2,"render_error":None,
 "validation_passed":False}
REP.parent.mkdir(parents=True,exist_ok=True); IMG.parent.mkdir(parents=True,exist_ok=True)
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
old_camera=scene.camera; old_world=scene.world; old_engine=scene.render.engine
old={"filepath":scene.render.filepath,"rx":scene.render.resolution_x,"ry":scene.render.resolution_y,
 "pct":scene.render.resolution_percentage,"format":scene.render.image_settings.file_format,
 "threads_mode":scene.render.threads_mode,"threads":scene.render.threads,
 "view":scene.view_settings.view_transform,"samples":scene.cycles.samples,
 "device":scene.cycles.device,"denoise":scene.cycles.use_denoising}
visibility={o.name:o.hide_render for o in scene.objects}
cam_data=bpy.data.cameras.new("T38R4C1_Audit_Camera_Data"); cam_data.type="ORTHO"; cam_data.ortho_scale=62
cam=bpy.data.objects.new("T38R4C1_Audit_Camera",cam_data); scene.collection.objects.link(cam)
cam.location=(43,-55,38)
cam.rotation_euler=(Vector((-2.5,1.5,3.4))-cam.location).to_track_quat("-Z","Y").to_euler()
sun_data=bpy.data.lights.new("T38R4C1_Audit_Sun_Data","SUN"); sun_data.energy=2
sun=bpy.data.objects.new("T38R4C1_Audit_Sun",sun_data); scene.collection.objects.link(sun)
sun.rotation_euler=(.18,-.22,-.35)
world=bpy.data.worlds.new("T38R4C1_Audit_World"); world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
if bg: bg.inputs["Color"].default_value=(.72,.75,.78,1); bg.inputs["Strength"].default_value=.8
try:
    for obj in scene.objects:
        if obj.name not in (cam.name,sun.name):
            obj.hide_render=not obj.name.startswith(("Road_Main_Concrete","Shoulder_","Island_","Column_","Truss_","Roof_","Walkway_"))
    scene.camera=cam; scene.world=world; scene.render.engine="CYCLES"; scene.cycles.device="CPU"
    scene.cycles.samples=8; scene.cycles.use_denoising=False
    scene.render.threads_mode="FIXED"; scene.render.threads=2
    scene.render.resolution_x=1400; scene.render.resolution_y=900; scene.render.resolution_percentage=50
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
    bpy.data.cameras.remove(cam_data); bpy.data.lights.remove(sun_data); bpy.data.worlds.remove(world)
audit["validation_passed"]=audit["geometry_audit_passed"] and audit["preview_ok"]
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T38 R4C1 RESULT",json.dumps({"truss_objects":len(audit["truss_objects"]),
 "roof_objects":len(audit["roof_objects"]),"support_centers":list(centers),
 "preview_ok":audit["preview_ok"],"validation_passed":audit["validation_passed"]},ensure_ascii=False))
if not audit["validation_passed"]: raise RuntimeError("T38 r4c1 incomplete; inspect report")
