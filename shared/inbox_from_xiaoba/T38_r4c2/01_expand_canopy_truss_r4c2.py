from pathlib import Path
from collections import Counter
from mathutils import Vector
import bpy, bmesh, json

ROOT=next((p for p in Path(__file__).resolve().parents if (p/"models").is_dir()),None)
if ROOT is None: raise RuntimeError("Project root not found")
INP=ROOT/"models/T38_r4b_canopy_supports_expanded.blend"
OUT=ROOT/"models/T38_r4c2_canopy_truss_expanded.blend"
REP=ROOT/"logs/T38_r4c2_truss_report.json"
IMG=ROOT/"renders/T38_r4c2_truss_preview.png"
if Path(bpy.data.filepath).resolve()!=INP.resolve(): raise RuntimeError("Unexpected input blend")
scene=bpy.context.scene
if len(scene.objects)!=784 or sum(o.type=="MESH" for o in scene.objects)!=745:
    raise RuntimeError("Unexpected T38_r4b baseline")
NAMES=("Truss_Diagonal_Webs","Truss_Lower_Chords","Truss_Node_Connectors","Truss_Upper_Chords")
OFFSETS=(-20.0,-10.0,10.0,20.0)
SUPPORTS=(-22.5,-17.5,-12.5,-7.5,-2.5,2.5,7.5,12.5,17.5)
XMIN,XMAX=-24.5,19.5
for name in NAMES:
    if not bpy.data.objects.get(name) or bpy.data.objects[name].type!="MESH":
        raise RuntimeError("Missing truss mesh: "+name)

def components(mesh):
    n=len(mesh.vertices); parent=list(range(n)); size=[1]*n
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for e in mesh.edges:
        a,b=e.vertices; ra,rb=find(a),find(b)
        if ra!=rb:
            if size[ra]<size[rb]: ra,rb=rb,ra
            parent[rb]=ra; size[ra]+=size[rb]
    groups={}
    for i in range(n): groups.setdefault(find(i),[]).append(i)
    return list(groups.values())

def mesh_bounds(obj,mesh=None):
    mesh=mesh or obj.data
    pts=[obj.matrix_world @ v.co for v in mesh.vertices]
    return [[round(min(p[i] for p in pts),5) for i in range(3)],
            [round(max(p[i] for p in pts),5) for i in range(3)]]

def mat_names(mesh):
    return [m.name if m else None for m in mesh.materials]

def expand_object(obj):
    src=obj.data; src_count=len(src.vertices); src_faces=len(src.polygons)
    src_mats=mat_names(src); src_face_slots=Counter(p.material_index for p in src.polygons)
    src_bounds=mesh_bounds(obj,src); comps=components(src)
    comp_of=[-1]*src_count
    for cid,ids in enumerate(comps):
        for i in ids: comp_of[i]=cid
    world=[obj.matrix_world @ v.co for v in src.vertices]
    info=[]
    for ids in comps:
        pts=[world[i] for i in ids]
        info.append({"ids":ids,"cx":sum(p.x for p in pts)/len(pts),
          "minx":min(p.x for p in pts),"maxx":max(p.x for p in pts)})
    new_mesh=src.copy(); new_mesh.name=obj.name+"_ExpandedData"
    bm=bmesh.new(); bm.from_mesh(new_mesh)
    bm.verts.ensure_lookup_table(); bm.verts.index_update(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    if len(bm.verts)!=src_count: raise RuntimeError("BMesh vertex inventory mismatch: "+obj.name)
    geom=[{"verts":[],"edges":[],"faces":[]} for _ in comps]
    for v in bm.verts: geom[comp_of[v.index]]["verts"].append(v)
    for e in bm.edges: geom[comp_of[e.verts[0].index]]["edges"].append(e)
    for f in bm.faces: geom[comp_of[f.verts[0].index]]["faces"].append(f)
    added_components=0; added_vertices=0; copy_report=[]
    inv=obj.matrix_world.inverted().to_3x3()
    for dx in OFFSETS:
        chosen=[]
        for cid,c in enumerate(info):
            if dx<0: module_ok=(-5.001<=c["cx"]<4.999)
            else: module_ok=(-4.999<c["cx"]<=5.001)
            if not module_ok: continue
            if c["minx"]+dx<XMIN-1e-4 or c["maxx"]+dx>XMAX+1e-4: continue
            chosen.append(cid)
        elements=[]
        for cid in chosen:
            elements.extend(geom[cid]["verts"]); elements.extend(geom[cid]["edges"]); elements.extend(geom[cid]["faces"])
        if not elements: raise RuntimeError("No source components selected for "+obj.name+" at "+str(dx))
        dup=bmesh.ops.duplicate(bm,geom=elements)
        new_verts=[g for g in dup["geom"] if isinstance(g,bmesh.types.BMVert)]
        bmesh.ops.translate(bm,verts=new_verts,vec=inv @ Vector((dx,0,0)))
        added_components+=len(chosen); added_vertices+=len(new_verts)
        copy_report.append({"offset_x":dx,"components":len(chosen),"vertices":len(new_verts)})
    bm.to_mesh(new_mesh); bm.free(); new_mesh.update()
    if mat_names(new_mesh)!=src_mats: raise RuntimeError("Material slots changed: "+obj.name)
    after_slots=Counter(p.material_index for p in new_mesh.polygons)
    if any(after_slots[k]<v for k,v in src_face_slots.items()): raise RuntimeError("Original face material indices lost: "+obj.name)
    coord_counts=Counter(tuple(round(v.co[i],6) for i in range(3)) for v in new_mesh.vertices)
    for v in src.vertices:
        key=tuple(round(v.co[i],6) for i in range(3))
        if coord_counts[key]<1: raise RuntimeError("Original source vertex lost: "+obj.name)
    obj.data=new_mesh
    return {"name":obj.name,"source_vertices":src_count,"source_faces":src_faces,
      "source_components":len(comps),"added_components":added_components,
      "added_vertices":added_vertices,"final_vertices":len(new_mesh.vertices),
      "final_faces":len(new_mesh.polygons),"source_bounds":src_bounds,
      "final_bounds":mesh_bounds(obj),"materials_preserved":mat_names(new_mesh)==src_mats,
      "source_face_material_slots":dict(src_face_slots),"copy_modules":copy_report}

results=[expand_object(bpy.data.objects[n]) for n in NAMES]
if len(scene.objects)!=784 or sum(o.type=="MESH" for o in scene.objects)!=745:
    raise RuntimeError("Scene object inventory changed")
lower=bpy.data.objects["Truss_Lower_Chords"]
lower_x=[(lower.matrix_world @ v.co).x for v in lower.data.vertices]
support_check={str(x):round(min(abs(v-x) for v in lower_x),5) for x in SUPPORTS}
if any(v>0.01 for v in support_check.values()): raise RuntimeError("Lower chord does not reach all support centers")
for r in results:
    b=r["final_bounds"]
    if b[0][0]<XMIN-1e-3 or b[1][0]>XMAX+1e-3: raise RuntimeError("Truss exceeds target canopy width: "+r["name"])
    if abs(b[0][1]-r["source_bounds"][0][1])>1e-3 or abs(b[1][1]-r["source_bounds"][1][1])>1e-3:
        raise RuntimeError("Truss depth changed: "+r["name"])
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
audit={"stage":"T38_r4c2","input_model":str(INP.relative_to(ROOT)),
 "output_model":str(OUT.relative_to(ROOT)),"objects_before":784,"objects_after":len(scene.objects),
 "meshes_before":745,"meshes_after":sum(o.type=="MESH" for o in scene.objects),
 "target_x_bounds":[XMIN,XMAX],"module_offsets_x":list(OFFSETS),
 "module_pitch_m":10.0,"support_centers_x_m":list(SUPPORTS),
 "lower_chord_support_alignment_error_m":support_check,
 "truss_objects":results,"model_saved":OUT.is_file(),
 "geometry_passed":True,"preview_ok":False,"preview_status":"pending",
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
cam_data=bpy.data.cameras.new("T38R4C2_Camera_Data"); cam_data.type="ORTHO"; cam_data.ortho_scale=57
cam=bpy.data.objects.new("T38R4C2_Camera",cam_data); scene.collection.objects.link(cam)
cam.location=(43,-57,39); cam.rotation_euler=(Vector((-2.5,0,3.3))-cam.location).to_track_quat("-Z","Y").to_euler()
sun_data=bpy.data.lights.new("T38R4C2_Sun_Data","SUN"); sun_data.energy=2
sun=bpy.data.objects.new("T38R4C2_Sun",sun_data); scene.collection.objects.link(sun); sun.rotation_euler=(.18,-.22,-.35)
world=bpy.data.worlds.new("T38R4C2_World"); world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
if bg: bg.inputs["Color"].default_value=(.72,.75,.78,1); bg.inputs["Strength"].default_value=.8
try:
    for o in scene.objects:
        if o.name in (cam.name,sun.name): o.hide_render=False
        else:
            o.hide_render=not o.name.startswith(("Road_Main_Concrete","Shoulder_","Island_","Column_","Truss_","Walkway_"))
            if o.name.startswith("Roof_"): o.hide_render=True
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
audit["validation_passed"]=audit["geometry_passed"] and audit["model_saved"] and audit["preview_ok"]
REP.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("T38 R4C2 RESULT",json.dumps({"objects":audit["objects_after"],"meshes":audit["meshes_after"],
 "module_offsets":list(OFFSETS),"support_alignment":support_check,
 "truss_bounds":{r["name"]:r["final_bounds"] for r in results},
 "model_saved":audit["model_saved"],"preview_ok":audit["preview_ok"],
 "validation_passed":audit["validation_passed"]},ensure_ascii=False))
if not audit["validation_passed"]: raise RuntimeError("T38 r4c2 incomplete; inspect report")
