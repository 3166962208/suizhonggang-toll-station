# T41 R21 Phase 16: driver-eye close-up from R21c for final material/geometry evaluation.
# Temporary visibility/camera only; no model changes or save.
import bpy, os, json, hashlib, time
from mathutils import Vector

ROOT = r"D:\software\blender\projects"
MODEL = os.path.join(ROOT, "models", "T41_lane05_prototype_r21c.blend")
OUT = os.path.join(ROOT, "renders", "T41_R21", "13_lane05_r21c_driver_eye_detail.png")

def sha256(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def bounds(obj):
    if obj.type not in {"MESH","CURVE","FONT","SURFACE","META"}:
        return None
    pts=[obj.matrix_world @ Vector(c) for c in obj.bound_box]
    if not pts:return None
    return {"min":[min(p[i] for p in pts) for i in range(3)],
            "max":[max(p[i] for p in pts) for i in range(3)]}

def intersects_region(b):
    if not b:return False
    return not (b["max"][0]<-8.0 or b["min"][0]>1.5 or
                b["max"][1]<-22.0 or b["min"][1]>5.0)

bpy.ops.wm.open_mainfile(filepath=MODEL)
model_hash=sha256(MODEL)
scene=bpy.context.scene
cam=bpy.data.objects.get("T41_R21B_LANE05_DRIVER_EYE_CAMERA")
if cam is None:
    raise RuntimeError("Saved R21b driver-eye camera missing")
scene.camera=cam

robot_collection=bpy.data.collections.get("T41_WHITE_TERMINAL")
rig_collection=bpy.data.collections.get("T41_R11_RENDER_RIG")
kept,hidden,vehicle_shell_hidden=[],[],[]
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
    keep_context=in_robot or in_rig or is_lane or is_island or is_vehicle or is_road or local_overhead
    if is_vehicle:
        keep_vehicle=any(t in n for t in ("__windows__","__window_pillar__","__mirror__"))
        obj.hide_render=not keep_vehicle
        if not keep_vehicle:vehicle_shell_hidden.append(obj.name)
    else:
        obj.hide_render=not keep_context
    (kept if not obj.hide_render else hidden).append(obj.name)

scene.render.engine="CYCLES"
scene.render.resolution_x=1200
scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGBA"
scene.render.image_settings.compression=18
scene.render.filepath=OUT

gpu_mode="GPU"
try:
    prefs=bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type="CUDA"
    prefs.get_devices()
    enabled=0
    for dev in prefs.devices:
        dev.use=True
        if dev.type!="CPU":enabled+=1
    if enabled==0:
        scene.cycles.device="CPU"
        gpu_mode="CPU_FALLBACK_NO_CUDA_DEVICE"
    else:scene.cycles.device="GPU"
except Exception as exc:
    scene.cycles.device="CPU"
    gpu_mode="CPU_FALLBACK_"+str(exc)[:120]

os.makedirs(os.path.dirname(OUT),exist_ok=True)
start=time.time()
bpy.ops.render.render(write_still=True)
elapsed=round(time.time()-start,2)
result={
 "batch":"T41_R21_PHASE16_R21C_DRIVER_EYE_DETAIL",
 "model":MODEL,
 "model_sha256":model_hash,
 "model_modified":False,
 "saved_blend":False,
 "camera":{"name":cam.name,"location":[round(float(v),4) for v in cam.location],
           "target":[round(float(v),4) for v in (cam.matrix_world @ Vector((0,0,-10)))],
           "lens_mm":cam.data.lens},
 "vehicle_shell_temporarily_hidden":vehicle_shell_hidden,
 "render":{"path":OUT,"bytes":os.path.getsize(OUT),"sha256":sha256(OUT),
           "engine":"CYCLES","resolution":[1200,900],"samples":24,
           "device":gpu_mode,"denoising":True,"elapsed_seconds":elapsed},
 "isolation":{"kept_objects":len(kept),"temporarily_hidden_objects":len(hidden)}
}
print("R21_PHASE16_DRIVER_EYE_DETAIL_COMPLETE",json.dumps(result,ensure_ascii=False))
