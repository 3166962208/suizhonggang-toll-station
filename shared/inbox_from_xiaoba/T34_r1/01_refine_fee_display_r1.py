from pathlib import Path
from mathutils import Vector
import bpy, json, math
SCRIPT=Path(__file__).resolve()
ROOT=next((p for p in SCRIPT.parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INPUT=ROOT/"models"/"T33_lpr_camera_refined.blend"
OUTPUT=ROOT/"models"/"T34_fee_display_refined.blend"
REPORT=ROOT/"logs"/"T34_fee_display_report.json"
RENDER=ROOT/"renders"/"T34_fee_display_preview.png"
if Path(bpy.data.filepath).resolve()!=INPUT.resolve(): raise RuntimeError("Unexpected input blend: "+bpy.data.filepath)
required=["Fee_Display_Post","Fee_Display_Housing","Fee_Display_Screen","Fee_Display_Upper_Visor"]
missing=[n for n in required if bpy.data.objects.get(n) is None]
if missing: raise RuntimeError("Existing fee display components missing: "+repr(missing))
if len(bpy.context.scene.objects)!=560: raise RuntimeError("Unexpected base object count")
if bpy.data.collections.get("T34_Fee_Display_Details") or any(o.name.startswith("T34_Fee_") for o in bpy.data.objects):
    raise RuntimeError("T34 details already exist; refusing duplicate run")
scene=bpy.context.scene
base_objects=len(scene.objects)
detail_col=bpy.data.collections.new("T34_Fee_Display_Details")
scene.collection.children.link(detail_col)
created=[]
def mat(name,color,metallic=0.0,rough=0.35,emission=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1.0); m.use_nodes=True
    bsdf=m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value=(*color,1.0)
    bsdf.inputs["Metallic"].default_value=metallic; bsdf.inputs["Roughness"].default_value=rough
    if emission:
        if "Emission Color" in bsdf.inputs: bsdf.inputs["Emission Color"].default_value=(*emission,1.0)
        if "Emission Strength" in bsdf.inputs: bsdf.inputs["Emission Strength"].default_value=1.6
    return m
M={"steel":mat("T34_Fee_Brushed_Steel",(0.48,0.53,0.56),0.78),
   "dark":mat("T34_Fee_Matte_Charcoal",(0.025,0.032,0.038),0.28),
   "green":mat("T34_Fee_LED_Green",(0.12,0.82,0.32),0,0.22,(0.08,0.9,0.22)),
   "amber":mat("T34_Fee_Status_Amber",(0.95,0.42,0.035),0,0.2,(1.0,0.3,0.015))}
def link_mesh(obj,name,material):
    obj.name=name; obj.data.materials.append(material)
    for c in list(obj.users_collection): c.objects.unlink(obj)
    detail_col.objects.link(obj); created.append(obj); return obj
def box(name,loc,dims,material,bevel=0.002):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); obj=bpy.context.object
    obj.dimensions=dims; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    link_mesh(obj,name,material)
    if bevel:
        mod=obj.modifiers.new("Precision_Edge_Radius","BEVEL")
        mod.width=min(bevel,min(dims)*0.2); mod.segments=2
        obj.modifiers.new("Weighted_Normals","WEIGHTED_NORMAL")
    return obj
def cylinder(name,loc,radius,depth,material,axis_y=True):
    rot=(math.pi/2,0,0) if axis_y else (0,0,0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=radius,depth=depth,location=loc,rotation=rot)
    obj=link_mesh(bpy.context.object,name,material)
    bevel=obj.modifiers.new("Machined_Edge","BEVEL")
    bevel.width=min(0.0015,radius*0.18,depth*0.18); bevel.segments=2
    obj.modifiers.new("Weighted_Normals","WEIGHTED_NORMAL"); return obj
def tube(name,start,end,radius,material):
    a,b=Vector(start),Vector(end); d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=radius,depth=d.length,
        location=(a+b)*0.5,rotation=d.to_track_quat("Z","Y").to_euler())
    return link_mesh(bpy.context.object,name,material)
# Audited screen bounds: X 2.14..2.86, Y -6.105, Z 1.94..2.30.
for name,loc,dims in (
 ("Frame_Top",(2.50,-6.121,2.305),(0.76,0.032,0.018)),
 ("Frame_Bottom",(2.50,-6.121,1.935),(0.76,0.032,0.018)),
 ("Frame_Left",(2.13,-6.121,2.12),(0.018,0.032,0.37)),
 ("Frame_Right",(2.87,-6.121,2.12),(0.018,0.032,0.37))):
    box("T34_Fee_"+name,loc,dims,M["steel"])
for i,(x,z) in enumerate(((2.14,1.95),(2.14,2.29),(2.86,1.95),(2.86,2.29))):
    cylinder("T34_Fee_Front_Screw_%02d"%i,(x,-6.140,z),0.006,0.006,M["steel"])
def digit(prefix,cx,value):
    seg={"A":((0,2.235),(0.075,0.012)),"G":((0,2.120),(0.075,0.012)),
         "D":((0,2.005),(0.075,0.012)),"F":((-0.040,2.1775),(0.012,0.105)),
         "B":((0.040,2.1775),(0.012,0.105)),"E":((-0.040,2.0625),(0.012,0.105)),
         "C":((0.040,2.0625),(0.012,0.105))}
    pattern={"5":"AFGCD","0":"ABCDEF"}
    for key in pattern[value]:
        off,dims=seg[key]
        box("T34_Fee_Digit_%s_%s"%(prefix,key),(cx+off[0],-6.111,off[1]),
            (dims[0],0.012,dims[1]),M["green"],0.001)
digit("5",2.30,"5"); digit("0A",2.52,"0"); digit("0B",2.70,"0")
box("T34_Fee_Decimal_Point",(2.415,-6.111,2.005),(0.018,0.012,0.018),M["green"],0.003)
box("T34_Fee_Status_Green",(2.91,-6.096,2.19),(0.022,0.012,0.022),M["green"],0.004)
box("T34_Fee_Status_Amber",(2.91,-6.096,2.08),(0.022,0.012,0.022),M["amber"],0.004)
for i,z in enumerate((1.99,2.03,2.07,2.11)):
    box("T34_Fee_Side_Vent_%02d"%i,(2.966,-6.00,z),(0.012,0.055,0.008),M["dark"],0.001)
box("T34_Fee_Rear_Service_Panel",(2.50,-5.923,2.12),(0.54,0.025,0.34),M["dark"],0.004)
for i,(x,z) in enumerate(((2.27,1.99),(2.73,1.99),(2.27,2.25),(2.73,2.25))):
    cylinder("T34_Fee_Rear_Screw_%02d"%i,(x,-5.9075,z),0.006,0.005,M["steel"])
for i,z in enumerate((1.78,1.86)):
    bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,
        location=(2.50,-6.00,z),major_radius=0.060,minor_radius=0.006)
    link_mesh(bpy.context.object,"T34_Fee_Pole_Collar_%02d"%i,M["steel"])
tube("T34_Fee_Cable_Conduit",(2.80,-5.90,1.96),(2.80,-5.90,1.78),0.010,M["steel"])
cylinder("T34_Fee_Cable_Gland",(2.80,-5.90,1.96),0.018,0.025,M["dark"])
box("T34_Fee_Visor_Clip_L",(2.12,-6.13,2.42),(0.02,0.035,0.04),M["steel"],0.002)
box("T34_Fee_Visor_Clip_R",(2.88,-6.13,2.42),(0.02,0.035,0.04),M["steel"],0.002)
if len(created)!=43 or any(o.type!="MESH" for o in created):
    raise RuntimeError("Expected exactly 43 new mesh objects; got %d"%len(created))
REPORT.parent.mkdir(parents=True,exist_ok=True); RENDER.parent.mkdir(parents=True,exist_ok=True)
old_camera=scene.camera
old_render=(scene.render.filepath,scene.render.resolution_x,scene.render.resolution_y,
    scene.render.resolution_percentage,scene.render.image_settings.file_format)
old_samples=scene.cycles.samples if scene.render.engine=="CYCLES" else None
cam_data=bpy.data.cameras.new("T34_Temporary_Fee_Camera_Data")
camera=bpy.data.objects.new("T34_Temporary_Fee_Camera",cam_data); scene.collection.objects.link(camera)
render_ok,render_error=False,None
try:
    target=Vector((2.50,-6.00,2.12)); camera.location=Vector((2.50,-10.0,2.65))
    camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler()
    cam_data.type="ORTHO"; cam_data.ortho_scale=1.55; scene.camera=camera
    scene.render.filepath=str(RENDER); scene.render.image_settings.file_format="PNG"
    scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=1200,800,75
    if old_samples is not None: scene.cycles.samples=min(old_samples,24)
    bpy.ops.render.render(write_still=True); render_ok=RENDER.is_file() and RENDER.stat().st_size>0
except Exception as exc: render_error=repr(exc)
finally:
    scene.camera=old_camera
    (scene.render.filepath,scene.render.resolution_x,scene.render.resolution_y,
     scene.render.resolution_percentage,scene.render.image_settings.file_format)=old_render
    if old_samples is not None: scene.cycles.samples=old_samples
    bpy.data.objects.remove(camera,do_unlink=True); bpy.data.cameras.remove(cam_data)
total_objects=len(scene.objects); bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
model_saved=OUTPUT.is_file() and OUTPUT.stat().st_size>0
report={"stage":"T34_r1","input_model":str(INPUT.relative_to(ROOT)),
 "output_model":str(OUTPUT.relative_to(ROOT)),"preview":str(RENDER.relative_to(ROOT)),
 "base_objects":base_objects,"added_objects":len(created),"added_mesh_objects":len(created),
 "total_objects":total_objects,"total_mesh_objects":sum(o.type=="MESH" for o in scene.objects),"created_names":[o.name for o in created],
 "render_ok":render_ok,"render_error":render_error,"model_saved":model_saved,
 "original_fee_components_preserved":all(bpy.data.objects.get(n) for n in required),
 "validation_passed":total_objects==base_objects+43 and render_ok and model_saved}
REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T34 RESULT",json.dumps({k:report[k] for k in
 ("added_objects","total_objects","render_ok","model_saved","validation_passed")},ensure_ascii=False))
if not report["validation_passed"]: raise RuntimeError("T34 validation failed; inspect report and render")
