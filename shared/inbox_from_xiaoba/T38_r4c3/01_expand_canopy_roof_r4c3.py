from pathlib import Path
from mathutils import Vector
import bpy, json

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T38_r4c2_canopy_truss_expanded.blend"
OUT=ROOT/"models/T38_r4c3_canopy_roof_expanded.blend"
REP=ROOT/"logs/T38_r4c3_roof_report.json"
IMG=ROOT/"renders/T38_r4c3_roof_preview.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
scene=bpy.context.scene
if len(scene.objects)!=784 or sum(o.type=="MESH" for o in scene.objects)!=745:
    raise RuntimeError("Unexpected T38_r4c2 baseline")
XMIN,XMAX=-24.5,19.5
CENTER=(XMIN+XMAX)/2
DECK=bpy.data.objects.get("Roof_Deck")
LEFT=bpy.data.objects.get("Roof_Side_Edge_L")
RIGHT=bpy.data.objects.get("Roof_Side_Edge_R")
SEAMS=sorted((o for o in scene.objects if o.name.startswith("Roof_Standing_Seam_")),key=lambda o:o.name)
if not DECK or not LEFT or not RIGHT or len(SEAMS)!=21: raise RuntimeError("Roof inventory mismatch")
ROOF=[DECK,LEFT,RIGHT]+SEAMS
if any(o.type!="MESH" for o in ROOF): raise RuntimeError("Non-mesh roof object")
def world_bounds(obj):
    pts=[obj.matrix_world@Vector(c) for c in obj.bound_box]
    return [[min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]]
def material_names(obj):
    return [m.name if m else None for m in obj.data.materials]
def modifier_sig(obj):
    out=[]
    for m in obj.modifiers:
        row={"name":m.name,"type":m.type}
        if m.type=="BEVEL": row.update({"width":round(m.width,6),"segments":m.segments,"limit_method":m.limit_method})
        out.append(row)
    return out
def matrix_sig(obj):
    return tuple(round(v,7) for row in obj.matrix_world for v in row)
snap={o.name:{"materials":material_names(o),"modifiers":modifier_sig(o),"matrix":matrix_sig(o)} for o in ROOF}
base={o.name:world_bounds(o) for o in ROOF}
if any(snap[o.name]["materials"]!=["Silver_Gray_Roof_Panel"] for o in ROOF):
    raise RuntimeError("Unexpected roof material slots")
if any(len(o.data.vertices)!=8 or len(o.data.polygons)!=6 for o in [DECK,LEFT,RIGHT]+SEAMS):
    raise RuntimeError("Unexpected source roof mesh topology")
if DECK.data.shape_keys: raise RuntimeError("Roof deck shape keys require separate handling")
y0,y1=base[DECK.name][0][1],base[DECK.name][1][1]
z0,z1=base[DECK.name][0][2],base[DECK.name][1][2]
deck_center=(base[DECK.name][0][0]+base[DECK.name][1][0])/2
deck_width=base[DECK.name][1][0]-base[DECK.name][0][0]
if abs(deck_width-10.24)>0.02: raise RuntimeError("Unexpected source roof deck width")
# Expand the flat deck in X only; keep Y, Z, object transform and modifiers unchanged.
DECK.data=DECK.data.copy(); inv=DECK.matrix_world.inverted()
scale=(XMAX-XMIN)/deck_width
for v in DECK.data.vertices:
    p=DECK.matrix_world@v.co; p.x=CENTER+(p.x-deck_center)*scale; v.co=inv@p
DECK.data.update()
# Move both fascia/edge beams to the new roof boundaries, retaining their original cross-section.
for obj,target in ((LEFT,XMIN),(RIGHT,XMAX)):
    obj.data=obj.data.copy(); b=base[obj.name]; old_center=(b[0][0]+b[1][0])/2
    inv=obj.matrix_world.inverted(); dx=target-old_center
    for v in obj.data.vertices:
        p=obj.matrix_world@v.co; p.x+=dx; v.co=inv@p
    obj.data.update()
# Keep 88 standing seams at nearly the original 0.5 m pitch, inset 0.12 m from each roof edge.
first,last=XMIN+0.12,XMAX-0.12
seam_x=[first+i*(last-first)/87 for i in range(88)]
groups=[[] for _ in SEAMS]
for i,x in enumerate(seam_x): groups[i%len(SEAMS)].append(x)
def rebuild_seam_mesh(obj,centers):
    src=obj.data; mats=list(src.materials); mat_index=src.polygons[0].material_index
    smooth=src.polygons[0].use_smooth; b=base[obj.name]
    width=b[1][0]-b[0][0]; sy0,sy1=b[0][1],b[1][1]; sz0,sz1=b[0][2],b[1][2]
    inv=obj.matrix_world.inverted(); verts=[]; faces=[]
    face_template=((0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5))
    for cx in centers:
        pts=((cx-width/2,sy0,sz0),(cx+width/2,sy0,sz0),(cx+width/2,sy1,sz0),(cx-width/2,sy1,sz0),
             (cx-width/2,sy0,sz1),(cx+width/2,sy0,sz1),(cx+width/2,sy1,sz1),(cx-width/2,sy1,sz1))
        start=len(verts); verts.extend([tuple(inv@Vector(p)) for p in pts])
        faces.extend([tuple(start+j for j in f) for f in face_template])
    mesh=bpy.data.meshes.new(obj.name+"_ExpandedData"); mesh.from_pydata(verts,[],faces); mesh.update()
    for mat in mats: mesh.materials.append(mat)
    for poly in mesh.polygons: poly.material_index=mat_index; poly.use_smooth=smooth
    old=obj.data; obj.data=mesh
    if old.users==0: bpy.data.meshes.remove(old)
for obj,centers in zip(SEAMS,groups): rebuild_seam_mesh(obj,centers)
# Structural checks: dimensions, fascia placement, seam inventory/pitch, support alignment.
deck_b=world_bounds(DECK); left_b=world_bounds(LEFT); right_b=world_bounds(RIGHT)
if abs(deck_b[0][0]-XMIN)>0.002 or abs(deck_b[1][0]-XMAX)>0.002: raise RuntimeError("Roof deck X bounds mismatch")
if abs(deck_b[0][1]-y0)>0.002 or abs(deck_b[1][1]-y1)>0.002 or abs(deck_b[0][2]-z0)>0.002 or abs(deck_b[1][2]-z1)>0.002:
    raise RuntimeError("Roof deck Y/Z dimensions changed")
if abs((left_b[0][0]+left_b[1][0])/2-XMIN)>0.002 or abs((right_b[0][0]+right_b[1][0])/2-XMAX)>0.002:
    raise RuntimeError("Roof side edges are not at target boundaries")
if sum(len(o.data.vertices) for o in SEAMS)!=88*8 or sum(len(o.data.polygons) for o in SEAMS)!=88*6:
    raise RuntimeError("Standing seam geometry count mismatch")
pitch=(last-first)/87
if not 0.49<pitch<0.51: raise RuntimeError("Standing seam pitch outside design tolerance")
heads=[o for o in scene.objects if o.type=="MESH" and (o.name in ("Column_L_Head","Column_R_Head") or
       (o.name.startswith("Column_Expanded_") and o.name.endswith("_Head")))]
support_x=sorted(round((world_bounds(o)[0][0]+world_bounds(o)[1][0])/2,3) for o in heads)
expected=[-22.5,-17.5,-12.5,-7.5,-2.5,2.5,7.5,12.5,17.5]
if support_x!=expected or any(x<XMIN or x>XMAX for x in support_x): raise RuntimeError("Support heads do not align with expanded roof")
for o in ROOF:
    if material_names(o)!=snap[o.name]["materials"] or modifier_sig(o)!=snap[o.name]["modifiers"] or matrix_sig(o)!=snap[o.name]["matrix"]:
        raise RuntimeError("Roof material/modifier/object transform changed: "+o.name)
if len(scene.objects)!=784 or sum(o.type=="MESH" for o in scene.objects)!=745: raise RuntimeError("Scene inventory changed")
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
audit={"stage":"T38_r4c3","input_model":str(INP.relative_to(ROOT)),"output_model":str(OUT.relative_to(ROOT)),
 "objects_before":784,"objects_after":len(scene.objects),"meshes_before":745,"meshes_after":sum(o.type=="MESH" for o in scene.objects),
 "roof_deck_bounds":deck_b,"roof_target_x_bounds":[XMIN,XMAX],"roof_center_x":CENTER,
 "roof_y_bounds":[y0,y1],"roof_z_bounds":[z0,z1],"side_edge_bounds":{"left":left_b,"right":right_b},
 "standing_seam_count":len(seam_x),"standing_seam_pitch_m":pitch,"standing_seam_x_centers":seam_x,
 "standing_seam_object_count":len(SEAMS),"standing_seam_vertices":sum(len(o.data.vertices) for o in SEAMS),
 "standing_seam_faces":sum(len(o.data.polygons) for o in SEAMS),"support_centers_x_m":support_x,
 "materials_and_modifiers_preserved":True,"model_saved":OUT.is_file(),"geometry_passed":True,
 "preview_ok":False,"preview_status":"pending","render_engine":"CYCLES","render_device":"CPU",
 "render_samples":8,"render_resolution_percentage":50,"render_threads":2,"render_error":None,"validation_passed":False}
REP.parent.mkdir(parents=True,exist_ok=True); IMG.parent.mkdir(parents=True,exist_ok=True)
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
old_camera=scene.camera; old_world=scene.world; old_engine=scene.render.engine
old={"filepath":scene.render.filepath,"rx":scene.render.resolution_x,"ry":scene.render.resolution_y,
 "pct":scene.render.resolution_percentage,"format":scene.render.image_settings.file_format,
 "threads_mode":scene.render.threads_mode,"threads":scene.render.threads,
 "view":scene.view_settings.view_transform,"samples":scene.cycles.samples,
 "device":scene.cycles.device,"denoise":scene.cycles.use_denoising}
visibility={o.name:o.hide_render for o in scene.objects}
cam_data=bpy.data.cameras.new("T38R4C3_Camera_Data"); cam_data.type="ORTHO"; cam_data.ortho_scale=62
cam=bpy.data.objects.new("T38R4C3_Camera",cam_data); scene.collection.objects.link(cam)
cam.location=(43,-57,39); cam.rotation_euler=(Vector((CENTER,0,3.3))-cam.location).to_track_quat("-Z","Y").to_euler()
sun_data=bpy.data.lights.new("T38R4C3_Sun_Data","SUN"); sun_data.energy=2
sun=bpy.data.objects.new("T38R4C3_Sun",sun_data); scene.collection.objects.link(sun); sun.rotation_euler=(.18,-.22,-.35)
world=bpy.data.worlds.new("T38R4C3_World"); world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
if bg: bg.inputs["Color"].default_value=(.72,.75,.78,1); bg.inputs["Strength"].default_value=.8
try:
    for o in scene.objects:
        if o.name in (cam.name,sun.name): o.hide_render=False
        else: o.hide_render=not o.name.startswith(("Road_Main_Concrete","Shoulder_","Island_","Column_","Truss_","Roof_","Walkway_"))
    scene.camera=cam; scene.world=world; scene.render.engine="CYCLES"; scene.cycles.device="CPU"
    scene.cycles.samples=8; scene.cycles.use_denoising=False
    scene.render.threads_mode="FIXED"; scene.render.threads=2
    scene.render.resolution_x=1400; scene.render.resolution_y=900; scene.render.resolution_percentage=50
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
audit["validation_passed"]=audit["geometry_passed"] if "geometry_passed" in audit else audit["model_saved"] and audit["preview_ok"]
audit["validation_passed"]=audit["model_saved"] and audit["preview_ok"] and len(scene.objects)==784 and sum(o.type=="MESH" for o in scene.objects)==745
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T38 R4C3 RESULT",json.dumps({"roof_x":audit["roof_deck_bounds"],"seams":audit["standing_seam_count"],
 "pitch":round(pitch,6),"supports":support_x,"preview_ok":audit["preview_ok"],
 "validation_passed":audit["validation_passed"]},ensure_ascii=False))
if not audit["validation_passed"]: raise RuntimeError("T38 r4c3 incomplete; inspect report")
