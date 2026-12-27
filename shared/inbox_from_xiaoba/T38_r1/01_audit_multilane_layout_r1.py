from pathlib import Path
from mathutils import Vector
import bpy, json

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T37_pavement_markings_corrected.blend"
REP=ROOT/"logs/T38_r1_lane_layout_audit.json"
IMG=ROOT/"renders/T38_r1_lane_layout_preview.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
src=bpy.context.scene
if len(src.objects)!=679: raise RuntimeError("Expected 679 objects, got %d"%len(src.objects))
if sum(o.type=="MESH" for o in src.objects)!=640: raise RuntimeError("Expected 640 mesh objects")

def bounds(name):
    o=bpy.data.objects.get(name)
    if o is None: raise RuntimeError("Missing required object: "+name)
    pts=[o.matrix_world @ Vector(c) for c in o.bound_box]
    return {"min":[round(min(p[i] for p in pts),4) for i in range(3)],
            "max":[round(max(p[i] for p in pts),4) for i in range(3)],
            "dimensions":[round(max(p[i] for p in pts)-min(p[i] for p in pts),4) for i in range(3)]}

required=["Road_Main_Concrete","Shoulder_-1","Shoulder_1","Island_L","Island_R",
          "TollBooth_T03_Root","ATS_T03_Root","Barrier_T03_Root",
          "ETC_Overhead_T03_Root","LPRCamera_T03_Root","Fee_Display_Housing",
          "Lane_Indicator_Housing","T17_Silver_Sedan_Root"]
for name in required:
    if bpy.data.objects.get(name) is None: raise RuntimeError("Missing audited base object: "+name)

road=bounds("Road_Main_Concrete"); left=bounds("Island_L"); right=bounds("Island_R")
lane_clear=round(right["min"][0]-left["max"][0],3)
island_width=round(left["dimensions"][0],3)
if abs(lane_clear-3.5)>0.03 or abs(island_width-1.5)>0.03:
    raise RuntimeError("Current lane geometry differs from audited 3.5m/1.5m basis")
lane_count=8; lane_width=3.5; island_w=1.5; pitch=lane_width+island_w
lane_centers=[-20.0,-15.0,-10.0,-5.0,0.0,5.0,10.0,15.0]
island_centers=[-22.5,-17.5,-12.5,-7.5,-2.5,2.5,7.5,12.5,17.5]
road_center_x=-2.5; road_width=48.0; road_y_min=-30.0; road_y_max=22.0
occupied_min=island_centers[0]-island_w/2; occupied_max=island_centers[-1]+island_w/2
outer_margin=round((road_width-(occupied_max-occupied_min))/2,3)
if abs(outer_margin-3.25)>0.01: raise RuntimeError("Layout width arithmetic mismatch")
plan={"lane_count":lane_count,"bank_a_lanes":4,"bank_b_lanes":4,
 "direction_labels":"A/B only; inbound/outbound not inferred",
 "lane_width_m":lane_width,"island_width_m":island_w,"lane_pitch_m":pitch,
 "lane_centers_x_m":lane_centers,"island_centers_x_m":island_centers,
 "central_divider_x_m":-2.5,"occupied_island_span_m":round(occupied_max-occupied_min,3),
 "road_center_x_m":road_center_x,"road_width_m":road_width,
 "road_x_bounds_m":[-26.5,21.5],"road_y_bounds_m":[road_y_min,road_y_max],
 "road_length_m":road_y_max-road_y_min,"outer_margin_each_side_m":outer_margin,
 "shoulder_width_each_side_m":5.5,"canopy_target_width_m":44.0,
 "existing_lane_mapping":{"lane_number":5,"bank":"B","center_x_m":0.0,
  "left_island_x_m":-2.5,"right_island_x_m":2.5},
 "basis":"Derived from the current model: 3.5m clear lane + 1.5m island = 5.0m pitch; 8 lanes + 9 islands + 3.25m outer margins. Photo supports a 4+4 visual arrangement. Modeling proposal, not an as-built survey."}
audit={"stage":"T38_r1","purpose":"read_only_multilane_layout_audit_and_plan_preview",
 "input_model":str(INP.relative_to(ROOT)),"model_modified":False,
 "base_objects":len(src.objects),"mesh_objects":sum(o.type=="MESH" for o in src.objects),
 "existing_bounds":{"road":road,"island_left":left,"island_right":right,
  "canopy_column_left":bounds("Column_L_Footing"),"canopy_column_right":bounds("Column_R_Footing"),
  "booth":bounds("Booth_Blue_Plinth"),"ats":bounds("ATS_Main_Cabinet"),
  "vehicle":bounds("T17_Body_Shell")},
 "current_lane_clear_width_m":lane_clear,"current_island_width_m":island_width,
 "target_layout":plan,"preview":str(IMG.relative_to(ROOT))}

_preview_materials={}
def preview_material(color):
    key=tuple(round(float(v),3) for v in color[:3])
    if key not in _preview_materials:
        mat=bpy.data.materials.new("T38R1_Preview_Mat_%02d"%len(_preview_materials))
        mat.diffuse_color=(key[0],key[1],key[2],1.0)
        mat.use_nodes=True
        shader=mat.node_tree.nodes.get("Principled BSDF")
        if shader:
            shader.inputs["Base Color"].default_value=(key[0],key[1],key[2],1.0)
            shader.inputs["Roughness"].default_value=0.82
        _preview_materials[key]=mat
    return _preview_materials[key]

def box(scene,name,center,size,color):
    x,y,z=size; cx,cy,cz=center
    verts=[(-x/2,-y/2,-z/2),(x/2,-y/2,-z/2),(x/2,y/2,-z/2),(-x/2,y/2,-z/2),
           (-x/2,-y/2,z/2),(x/2,-y/2,z/2),(x/2,y/2,z/2),(-x/2,y/2,z/2)]
    faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    mesh=bpy.data.meshes.new(name+"_Mesh"); mesh.from_pydata(verts,[],faces); mesh.update()
    obj=bpy.data.objects.new(name,mesh); scene.collection.objects.link(obj)
    obj.location=(cx,cy,cz); obj.color=color
    obj.data.materials.append(preview_material(color))
    return obj

def label(scene,name,body,location,size=0.8):
    curve=bpy.data.curves.new(name+"_Font","FONT"); curve.body=body
    curve.size=size; curve.align_x="CENTER"; curve.extrude=0
    obj=bpy.data.objects.new(name,curve); scene.collection.objects.link(obj)
    obj.location=location; obj.color=(0.08,0.08,0.08,1)
    obj.data.materials.append(preview_material((0.08,0.08,0.08,1)))
    return obj

preview=bpy.data.scenes.new("T38R1_Layout_Preview")
# Cycles CPU only: avoid Workbench/Vulkan/EGL initialization on the headless host.
preview.render.engine="CYCLES"
preview.cycles.device="CPU"
preview.cycles.samples=8
preview.cycles.use_denoising=False
preview.render.threads_mode="FIXED"; preview.render.threads=2
preview.render.resolution_x=1400; preview.render.resolution_y=1000
preview.render.resolution_percentage=70
preview.render.image_settings.file_format="PNG"
preview.render.film_transparent=False
preview.view_settings.view_transform="Standard"
if preview.world is None: preview.world=bpy.data.worlds.new("T38R1_World")
preview.world.use_nodes=True
bg=preview.world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value=(0.72,0.75,0.78,1.0)
    bg.inputs["Strength"].default_value=0.8
sun_data=bpy.data.lights.new("T38R1_Sun_Data","SUN")
sun_data.energy=2.0; sun_data.angle=0.12
sun=bpy.data.objects.new("T38R1_Sun",sun_data); preview.collection.objects.link(sun)
sun.rotation_euler=(0.35,-0.25,-0.45)
preview.render.filepath=str(IMG)
cx,cy=road_center_x,(road_y_min+road_y_max)/2
box(preview,"Road_Base",(cx,cy,-0.12),(road_width,52,0.2),(0.34,0.36,0.38,1))
for side,sign in (("L",-1),("R",1)):
    sx=cx+sign*(road_width/2+2.75)
    box(preview,"Shoulder_"+side,(sx,cy,-0.18),(5.5,52,0.12),(0.48,0.43,0.34,1))
for i,x in enumerate(island_centers):
    col=(0.72,0.70,0.64,1) if i!=4 else (0.86,0.68,0.30,1)
    box(preview,"Island_%02d"%i,(x,0,0.08),(island_w,22,0.32),col)
for i,x in enumerate(lane_centers):
    box(preview,"Lane_Guide_%02d"%i,(x,-4,0.002),(0.06,42,0.012),(0.94,0.94,0.88,1))
    label(preview,"Lane_Label_%02d"%i,("A" if i<4 else "B")+str(i%4+1),(x,-27,0.015),0.85)
box(preview,"Stop_Line",(cx,2,0.012),(road_width,0.18,0.018),(0.95,0.95,0.9,1))
# Canopy footprint outline only; actual roof and supports are handled in a later batch.
roof_w=44.0; roof_x0=road_center_x-roof_w/2; roof_x1=road_center_x+roof_w/2
roof_y0=-6.62; roof_y1=9.715
for name,x,y,sx,sy in [
 ("Roof_Front",road_center_x,roof_y0,roof_w,0.16),("Roof_Rear",road_center_x,roof_y1,roof_w,0.16),
 ("Roof_Left",roof_x0,(roof_y0+roof_y1)/2,0.16,roof_y1-roof_y0),
 ("Roof_Right",roof_x1,(roof_y0+roof_y1)/2,0.16,roof_y1-roof_y0)]:
    box(preview,name,(x,y,0.015),(sx,sy,0.035),(0.25,0.38,0.52,1))
label(preview,"Bank_A_Label","BANK A  |  4 LANES",(road_center_x-12.5,17.5,0.02),1.2)
label(preview,"Bank_B_Label","BANK B  |  4 LANES",(road_center_x+12.5,17.5,0.02),1.2)
cam_data=bpy.data.cameras.new("T38R1_Camera_Data"); cam_data.type="ORTHO"; cam_data.ortho_scale=74
cam=bpy.data.objects.new("T38R1_Camera",cam_data); preview.collection.objects.link(cam)
cam.location=(cx,cy,90); cam.rotation_euler=(0,0,0); preview.camera=cam
# Persist the geometry audit before rendering. A native renderer crash must not erase it.
REP.parent.mkdir(parents=True,exist_ok=True); IMG.parent.mkdir(parents=True,exist_ok=True)
audit.update({"geometry_audit_passed":True,"preview_ok":False,"preview_status":"pending",
 "render_engine":"CYCLES","render_device":"CPU","render_samples":8,
 "render_resolution_percentage":70,"render_threads":2,"render_error":None,
 "validation_passed":False})
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
render_error=None
try:
    bpy.ops.render.render(write_still=True,scene=preview.name)
    audit["preview_ok"]=IMG.is_file() and IMG.stat().st_size>0
    audit["preview_status"]="rendered" if audit["preview_ok"] else "missing_output"
except Exception as exc:
    audit["preview_ok"]=False
    audit["preview_status"]="failed"
    render_error=repr(exc)
audit["render_error"]=render_error
audit["validation_passed"]=audit["geometry_audit_passed"] and audit["preview_ok"] and len(src.objects)==679 and audit["mesh_objects"]==640
bpy.data.scenes.remove(preview,do_unlink=True)
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T38 R1 RESULT",json.dumps({"model_modified":False,"objects":len(src.objects),
 "meshes":audit["mesh_objects"],"lane_count":lane_count,"road_width_m":road_width,
 "road_length_m":plan["road_length_m"],"lane_centers_x_m":lane_centers,
 "island_centers_x_m":island_centers,"preview_ok":audit["preview_ok"],
 "validation_passed":audit["validation_passed"]},ensure_ascii=False))
if not audit["validation_passed"]: raise RuntimeError("T38 r1 layout audit failed; inspect report")
