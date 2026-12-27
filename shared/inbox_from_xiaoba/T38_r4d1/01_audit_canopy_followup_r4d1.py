from pathlib import Path
from mathutils import Vector
import bpy, json

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T38_r4c3_canopy_roof_expanded.blend"
REP=ROOT/"logs/T38_r4d1_canopy_followup_audit.json"
IMG=ROOT/"renders/T38_r4d1_canopy_underside_preview.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
scene=bpy.context.scene
if len(scene.objects)!=784 or sum(o.type=="MESH" for o in scene.objects)!=745:
    raise RuntimeError("Unexpected T38_r4c3 scene inventory")
def bounds(obj):
    pts=[obj.matrix_world@v.co for v in obj.data.vertices]
    return [[round(min(p[i] for p in pts),5) for i in range(3)],
            [round(max(p[i] for p in pts),5) for i in range(3)]]
def components(obj):
    mesh=obj.data; n=len(mesh.vertices); parent=list(range(n)); size=[1]*n
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for edge in mesh.edges:
        a,b=edge.vertices; ra,rb=find(a),find(b)
        if ra!=rb:
            if size[ra]<size[rb]: ra,rb=rb,ra
            parent[rb]=ra; size[ra]+=size[rb]
    groups={}
    for i in range(n): groups.setdefault(find(i),[]).append(i)
    out=[]
    for ids in groups.values():
        pts=[obj.matrix_world@mesh.vertices[i].co for i in ids]
        out.append({"vertices":len(ids),"min_x":round(min(p.x for p in pts),5),
          "max_x":round(max(p.x for p in pts),5),"center_x":round(sum(p.x for p in pts)/len(pts),5),
          "min_y":round(min(p.y for p in pts),5),"max_y":round(max(p.y for p in pts),5)})
    return sorted(out,key=lambda x:x["min_x"])
names=("Truss_Lower_Chords","Truss_Upper_Chords","Truss_Node_Connectors","Truss_Diagonal_Webs",
       "Roof_Deck","Walkway_Deck","Walkway_Rails","Walkway_Column_L","Walkway_Column_R",
       "Walkway_Foot_L","Walkway_Foot_R")
missing=[n for n in names if not bpy.data.objects.get(n)]
if missing: raise RuntimeError("Missing expected canopy objects: "+str(missing))
lower=bpy.data.objects["Truss_Lower_Chords"]; upper=bpy.data.objects["Truss_Upper_Chords"]
lb,ub=bounds(lower),bounds(upper); roof=bounds(bpy.data.objects["Roof_Deck"])
lc=components(lower)
heads=[o for o in scene.objects if o.type=="MESH" and o.name.startswith("Column_") and o.name.endswith("_Head")]
support_x=sorted(round((bounds(o)[0][0]+bounds(o)[1][0])/2,3) for o in heads)
expected=[-22.5,-17.5,-12.5,-7.5,-2.5,2.5,7.5,12.5,17.5]
if support_x!=expected: raise RuntimeError("Unexpected canopy support head centers: "+str(support_x))
walkway={n:bounds(bpy.data.objects[n]) for n in names if n.startswith("Walkway_")}
walkway_columns=[o for o in scene.objects if o.type=="MESH" and o.name.startswith("Walkway_Column_")]
walkway_feet=[o for o in scene.objects if o.type=="MESH" and o.name.startswith("Walkway_Foot_")]
walkway_column_centers=sorted(round((bounds(o)[0][0]+bounds(o)[1][0])/2,3) for o in walkway_columns)
walkway_foot_centers=sorted(round((bounds(o)[0][0]+bounds(o)[1][0])/2,3) for o in walkway_feet)
walkway_components=components(bpy.data.objects["Walkway_Rails"])
left_overhang=round(support_x[0]-lb[0][0],5)
right_overhang=round(lb[1][0]-support_x[-1],5)
audit={"stage":"T38_r4d1","purpose":"Read-only lower chord endpoint and rear walkway topology audit",
 "input_model":str(INP.relative_to(ROOT)),"model_saved":False,
 "objects":len(scene.objects),"mesh_objects":sum(o.type=="MESH" for o in scene.objects),
 "roof_deck_bounds":roof,"lower_chord_bounds":lb,"upper_chord_bounds":ub,
 "lower_chord_component_count":len(lc),"lower_chord_left_end_components":lc[:8],
 "lower_chord_right_end_components":lc[-8:],"support_centers_x_m":support_x,
 "lower_chord_left_overhang_from_outer_support_m":left_overhang,
 "lower_chord_right_overhang_from_outer_support_m":right_overhang,
 "lower_chord_left_gap_to_roof_edge_m":round(lb[0][0]-roof[0][0],5),
 "lower_chord_right_gap_to_roof_edge_m":round(roof[1][0]-lb[1][0],5),
 "lower_chord_end_asymmetry_m":round(abs(left_overhang-right_overhang),5),
 "walkway_bounds":walkway,"walkway_column_centers_x_m":walkway_column_centers,\n "walkway_footing_centers_x_m":walkway_foot_centers,"walkway_rail_component_count":len(walkway_components),
 "walkway_rail_components_near_ends":walkway_components[:6]+walkway_components[-6:],
 "walkway_target_x_bounds":[-24.5,19.5],
 "walkway_expansion_required":round(walkway["Walkway_Deck"][1][0]-walkway["Walkway_Deck"][0][0],3)<43.9,
 "geometry_audit_passed":True,"preview_ok":False,"preview_status":"pending",
 "render_engine":"CYCLES","render_device":"CPU","render_samples":8,
 "render_resolution_percentage":50,"render_threads":2,"render_error":None,"validation_passed":False}
REP.parent.mkdir(parents=True,exist_ok=True); IMG.parent.mkdir(parents=True,exist_ok=True)
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
old_camera=scene.camera; old_world=scene.world; old_engine=scene.render.engine
old={"filepath":scene.render.filepath,"rx":scene.render.resolution_x,"ry":scene.render.resolution_y,
 "pct":scene.render.resolution_percentage,"format":scene.render.image_settings.file_format,
 "threads_mode":scene.render.threads_mode,"threads":scene.render.threads,
 "view":scene.view_settings.view_transform,"samples":scene.cycles.samples,
 "device":scene.cycles.device,"denoise":scene.cycles.use_denoising}
visibility={o.name:o.hide_render for o in scene.objects}
cam_data=bpy.data.cameras.new("T38R4D1_Camera_Data"); cam_data.type="ORTHO"; cam_data.ortho_scale=57
cam=bpy.data.objects.new("T38R4D1_Camera",cam_data); scene.collection.objects.link(cam)
cam.location=(35,-38,2.4); cam.rotation_euler=(Vector((-2.5,1.5,5.65))-cam.location).to_track_quat("-Z","Y").to_euler()
sun_data=bpy.data.lights.new("T38R4D1_Sun_Data","SUN"); sun_data.energy=1.7
sun=bpy.data.objects.new("T38R4D1_Sun",sun_data); scene.collection.objects.link(sun); sun.rotation_euler=(.12,-.28,-.35)
world=bpy.data.worlds.new("T38R4D1_World"); world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
if bg: bg.inputs["Color"].default_value=(.72,.75,.78,1); bg.inputs["Strength"].default_value=.8
try:
    for o in scene.objects:
        o.hide_render=not (o.name in (cam.name,sun.name) or o.name.startswith(("Column_","Truss_","Walkway_")))
    scene.camera=cam; scene.world=world; scene.render.engine="CYCLES"; scene.cycles.device="CPU"
    scene.cycles.samples=8; scene.cycles.use_denoising=False
    scene.render.threads_mode="FIXED"; scene.render.threads=2
    scene.render.resolution_x=1600; scene.render.resolution_y=1000; scene.render.resolution_percentage=50
    scene.render.image_settings.file_format="PNG"; scene.render.filepath=str(IMG)
    scene.view_settings.view_transform="Standard"; bpy.ops.render.render(write_still=True)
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
audit["validation_passed"]=audit["geometry_audit_passed"] and audit["preview_ok"] and len(scene.objects)==784 and sum(o.type=="MESH" for o in scene.objects)==745
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T38 R4D1 RESULT",json.dumps({"lower_chord_bounds":lb,"left_overhang":left_overhang,
 "right_overhang":right_overhang,"end_asymmetry":audit["lower_chord_end_asymmetry_m"],
 "walkway_bounds":walkway,"rail_components":len(walkway_components),
 "preview_ok":audit["preview_ok"],"validation_passed":audit["validation_passed"]},ensure_ascii=False))
if not audit["validation_passed"]: raise RuntimeError("T38 r4d1 audit incomplete; inspect report")
