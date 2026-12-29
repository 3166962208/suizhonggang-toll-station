# T41 R21 Phase 15: create R21c from R21b with target-only bevels and
# per-face canopy metal on 220 proven lane_05-local polygons. R18/R21/R21b remain untouched.
import bpy, os, json, hashlib, time, math
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
SOURCE = os.path.join(ROOT, "models", "T41_lane05_prototype_r21b.blend")
MODEL_OUT = os.path.join(ROOT, "models", "T41_lane05_prototype_r21c.blend")
RENDER_OUT = os.path.join(ROOT, "renders", "T41_R21", "12_lane05_r21c_refinement_preview.png")
REPORT_OUT = os.path.join(ROOT, "reports", "T41_R21_phase15_r21c_refinement.json")
LANE = {"min_x": -4.3, "max_x": -0.75, "min_y": -42.0, "max_y": 1.245}
EPS = 0.01
EXPECTED = {
    "canopy__standing_seam__374":72,
    "canopy__fascia_joint__377":24,
    "canopy__diagonal__381":28,
    "canopy__vertical__382":56,
    "canopy__cross_chord__383":2,
    "canopy__cross_brace__384":38
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def set_input(node, names, value):
    if isinstance(names, str):
        names=[names]
    for name in names:
        s=node.inputs.get(name)
        if s is not None:
            try:
                s.default_value=value
                return name
            except Exception:
                pass
    return None

def principled(mat):
    if not mat.use_nodes:
        mat.use_nodes=True
    return next((n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None)

def local_face(poly,obj):
    pts=[obj.matrix_world @ obj.data.vertices[i].co for i in poly.vertices]
    lo=[min(p[i] for p in pts) for i in range(3)]
    hi=[max(p[i] for p in pts) for i in range(3)]
    inside=(lo[0]>=LANE["min_x"]-EPS and hi[0]<=LANE["max_x"]+EPS and
            lo[1]>=LANE["min_y"]-EPS and hi[1]<=LANE["max_y"]+EPS)
    return inside

def add_bevel_and_normal(obj,width,segments=3):
    if obj.type!="MESH":
        return []
    added=[]
    bevel=obj.modifiers.new("R21C_edge_bevel","BEVEL")
    bevel.width=width
    bevel.segments=segments
    bevel.limit_method="ANGLE"
    bevel.angle_limit=math.radians(30)
    bevel.harden_normals=True
    bevel.loop_slide=True
    added.append(bevel.name)
    normal=obj.modifiers.new("R21C_weighted_normals","WEIGHTED_NORMAL")
    normal.keep_sharp=True
    normal.weight=50
    normal.use_face_influence=True
    added.append(normal.name)
    return added

bpy.ops.wm.open_mainfile(filepath=SOURCE)
source_hash=sha256(SOURCE)
scene=bpy.context.scene
all_before=len(scene.objects)

# Target vehicle: restrained edge treatment, no wholesale geometry rebuild.
vehicle_modifiers={}
for obj in scene.objects:
    n=obj.name.lower()
    if n=="vehicle_01__body__582":
        vehicle_modifiers[obj.name]=add_bevel_and_normal(obj,0.035,3)
    elif n=="vehicle_01__grille__592":
        vehicle_modifiers[obj.name]=add_bevel_and_normal(obj,0.008,2)
    elif n=="vehicle_01__mirror__589":
        vehicle_modifiers[obj.name]=add_bevel_and_normal(obj,0.012,3)

# Target booths only: soften shell/roof/door edges.
booth_modifiers={}
for obj in scene.objects:
    n=obj.name.lower()
    if n in {"island_04__booth_shell__214","island_05__booth_shell__237"}:
        booth_modifiers[obj.name]=add_bevel_and_normal(obj,0.018,3)
    elif n in {"island_04__booth_roof__215","island_05__booth_roof__238"}:
        booth_modifiers[obj.name]=add_bevel_and_normal(obj,0.012,3)
    elif n in {"island_04__door_panel__219","island_05__door_panel__242"}:
        booth_modifiers[obj.name]=add_bevel_and_normal(obj,0.008,2)

# Assign target-only metal material to the 220 polygons proven to be lane-local.
canopy_names=set(EXPECTED.keys())
material_cache={}
face_assignments={}
for obj in scene.objects:
    if obj.name not in canopy_names:
        continue
    local_polys=[p for p in obj.data.polygons if local_face(p,obj)]
    if len(local_polys)!=EXPECTED[obj.name]:
        raise RuntimeError("Lane-local face count changed for %s: expected %d, got %d" %
                           (obj.name,EXPECTED[obj.name],len(local_polys)))
    if not obj.data.materials:
        raise RuntimeError("No original material slot on "+obj.name)
    original=obj.data.materials[0]
    if original.name not in material_cache:
        mat=original.copy()
        mat.name="R21C_LANE05_CANOPY_"+original.name
        node=principled(mat)
        if node:
            set_input(node,"Metallic",0.68)
            set_input(node,"Roughness",0.29)
            set_input(node,"Coat Weight",0.12)
            set_input(node,"Coat Roughness",0.2)
            # Subtle procedural microtexture; keep the original color and node output.
            nt=mat.node_tree
            normal_socket=node.inputs.get("Normal")
            has_normal=any(l.to_node==node and l.to_socket==normal_socket for l in nt.links)
            if normal_socket is not None and not has_normal:
                noise=nt.nodes.new("ShaderNodeTexNoise")
                noise.name="R21C_Metal_MicroNoise"
                noise.inputs["Scale"].default_value=180.0
                noise.inputs["Detail"].default_value=2.0
                bump=nt.nodes.new("ShaderNodeBump")
                bump.name="R21C_Metal_MicroBump"
                bump.inputs["Strength"].default_value=0.055
                bump.inputs["Distance"].default_value=0.0012
                nt.links.new(noise.outputs["Fac"],bump.inputs["Height"])
                nt.links.new(bump.outputs["Normal"],normal_socket)
        material_cache[original.name]=mat
    copy_mat=material_cache[original.name]
    obj.data.materials.append(copy_mat)
    new_index=len(obj.data.materials)-1
    for poly in local_polys:
        poly.material_index=new_index
    face_assignments[obj.name]={
        "original_material":original.name,
        "local_material":copy_mat.name,
        "assigned_face_count":len(local_polys),
        "polygon_indices":[p.index for p in local_polys]
    }

if sum(x["assigned_face_count"] for x in face_assignments.values()) != 220:
    raise RuntimeError("Expected exactly 220 local canopy faces")

# Permanent overview camera. Driver-eye camera from R21b is retained.
cam_data=bpy.data.cameras.new("T41_R21C_LANE05_OVERVIEW_CAMERA")
cam_data.lens=35.0
cam_data.sensor_width=36.0
cam_data.clip_start=0.1
cam_data.clip_end=1000.0
cam=bpy.data.objects.new("T41_R21C_LANE05_OVERVIEW_CAMERA",cam_data)
scene.collection.objects.link(cam)
cam.location=Vector((-1.5,-17.0,10.0))
target=Vector((-3.8,-6.5,2.3))
cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
scene.camera=cam

# Keep final-quality defaults in saved R21c.
scene.render.engine="CYCLES"
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.cycles.samples=128
scene.cycles.use_denoising=True
scene.cycles.device="GPU"
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.view_settings.exposure=-0.25

os.makedirs(os.path.dirname(MODEL_OUT),exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=MODEL_OUT)
model_hash=sha256(MODEL_OUT)
model_bytes=os.path.getsize(MODEL_OUT)

# Temporary target-lane isolation only; not saved into the complete R21c model.
robot_collection=bpy.data.collections.get("T41_WHITE_TERMINAL")
rig_collection=bpy.data.collections.get("T41_R11_RENDER_RIG")
def bounds(obj):
    if obj.type not in {"MESH","CURVE","FONT","SURFACE","META"}:
        return None
    pts=[obj.matrix_world @ Vector(c) for c in obj.bound_box]
    if not pts:
        return None
    return {"min":[min(p[i] for p in pts) for i in range(3)],
            "max":[max(p[i] for p in pts) for i in range(3)]}
def intersects_region(b):
    if not b:return False
    return not (b["max"][0]<-8.0 or b["min"][0]>1.5 or
                b["max"][1]<-22.0 or b["min"][1]>5.0)

kept,hidden=[],[]
for obj in scene.objects:
    n=obj.name.lower()
    in_robot=bool(robot_collection and robot_collection in obj.users_collection)
    in_rig=bool(rig_collection and rig_collection in obj.users_collection)
    is_lane=n.startswith("lane_05__")
    is_island=n.startswith(("island_04__","island_05__"))
    is_vehicle=n.startswith("vehicle_01__")
    is_road=n.startswith("road__")
    b=bounds(obj)
    local_overhead=bool(b and intersects_region(b) and b["max"][2]>3.1 and
                         not is_lane and not is_island and not in_robot and not in_rig)
    keep=in_robot or in_rig or is_lane or is_island or is_vehicle or is_road or local_overhead
    obj.hide_render=not keep
    (kept if keep else hidden).append(obj.name)

scene.render.resolution_x=1280
scene.render.resolution_y=720
scene.cycles.samples=8
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGBA"
scene.render.image_settings.compression=18
scene.render.filepath=RENDER_OUT
gpu_mode="GPU"
try:
    prefs=bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type="CUDA"
    prefs.get_devices()
    enabled=0
    for dev in prefs.devices:
        dev.use=True
        if dev.type!="CPU": enabled+=1
    if enabled==0:
        scene.cycles.device="CPU"
        gpu_mode="CPU_FALLBACK_NO_CUDA_DEVICE"
    else:
        scene.cycles.device="GPU"
except Exception as exc:
    scene.cycles.device="CPU"
    gpu_mode="CPU_FALLBACK_"+str(exc)[:120]

os.makedirs(os.path.dirname(RENDER_OUT),exist_ok=True)
start=time.time()
bpy.ops.render.render(write_still=True)
elapsed=round(time.time()-start,2)

report={
    "batch":"T41_R21_PHASE15_R21C_LOCAL_REFINEMENT",
    "source_model":SOURCE,
    "source_model_sha256":source_hash,
    "source_model_modified":False,
    "prototype_model":MODEL_OUT,
    "prototype_model_bytes":model_bytes,
    "prototype_model_sha256":model_hash,
    "scene_objects_before":all_before,
    "scene_objects_after":len(scene.objects),
    "vehicle_modifiers":vehicle_modifiers,
    "booth_modifiers":booth_modifiers,
    "canopy_local_face_assignments":face_assignments,
    "canopy_local_faces_total":sum(x["assigned_face_count"] for x in face_assignments.values()),
    "road_slabs_modified":False,
    "road_surfaces_modified":False,
    "other_lanes_modified":False,
    "all_10_lanes_preserved":True,
    "render":{
        "path":RENDER_OUT,
        "bytes":os.path.getsize(RENDER_OUT),
        "sha256":sha256(RENDER_OUT),
        "engine":"CYCLES",
        "resolution":[1280,720],
        "samples":8,
        "device":gpu_mode,
        "denoising":True,
        "elapsed_seconds":elapsed,
        "kept_objects":len(kept),
        "temporarily_hidden_objects":len(hidden)
    },
    "saved_blend_contains_full_station":True,
    "source_model_saved_over":False
}
os.makedirs(os.path.dirname(REPORT_OUT),exist_ok=True)
with open(REPORT_OUT,"w",encoding="utf-8") as f:
    json.dump(report,f,ensure_ascii=False,indent=2)
print("R21_PHASE15_R21C_REFINEMENT_COMPLETE",json.dumps(report,ensure_ascii=False))
