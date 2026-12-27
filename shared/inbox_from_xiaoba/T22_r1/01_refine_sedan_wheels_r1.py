"""T22 r1: rebuild all four sedan wheels as clean five-spoke alloy assemblies."""
from pathlib import Path
import bpy, bmesh, json, math
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
ROOT = next((p for p in SCRIPT.parents if (p / "models").is_dir()), None)
if ROOT is None:
    raise RuntimeError("Repository root not found")
MODELS, RENDERS, LOGS = ROOT/"models", ROOT/"renders", ROOT/"logs"
for folder in (MODELS, RENDERS, LOGS):
    folder.mkdir(parents=True, exist_ok=True)

INPUT = MODELS/"T21_silver_sedan_front_refined.blend"
OUTPUT = MODELS/"T22_silver_sedan_wheels_refined.blend"
RENDER = RENDERS/"T22_silver_sedan_wheel_preview.png"
REPORT = LOGS/"T22_silver_sedan_wheels_report.json"
if not INPUT.is_file() or Path(bpy.data.filepath).resolve() != INPUT.resolve():
    raise RuntimeError("Expected T21_silver_sedan_front_refined.blend")

scene = bpy.context.scene
overview_camera = scene.camera
base_count = len(scene.objects)
if overview_camera is None:
    raise RuntimeError("Original overview camera is missing")
if bpy.data.collections.get("35_T22_Wheel_Refinement"):
    raise RuntimeError("T22 collection already exists; refusing duplicate run")

# Validate the exact T20 wheel assembly before deleting anything.
old_parts = [obj for obj in scene.objects
             if obj.name.startswith(("T20_Front_", "T20_Rear_"))]
if len(old_parts) != 92:
    raise RuntimeError(f"Expected exactly 92 T20 wheel objects, found {len(old_parts)}")

wheel_specs = {}
for axle in ("Front", "Rear"):
    for side in (-1, 1):
        name = f"T20_{axle}_Tire_{side}"
        tire = bpy.data.objects.get(name)
        if tire is None:
            raise RuntimeError("Missing wheel reference object: " + name)
        world = [tire.matrix_world @ Vector(corner) for corner in tire.bound_box]
        mins = [min(p[i] for p in world) for i in range(3)]
        maxs = [max(p[i] for p in world) for i in range(3)]
        center = tuple((mins[i] + maxs[i]) * 0.5 for i in range(3))
        half_width = (maxs[0] - mins[0]) * 0.5
        radius_y = (maxs[1] - mins[1]) * 0.5
        radius_z = (maxs[2] - mins[2]) * 0.5
        radius = max(radius_y, radius_z)
        if not (0.27 <= radius <= 0.36):
            raise RuntimeError(f"Unexpected tire radius for {name}: {radius:.4f}m")
        if not (0.08 <= half_width <= 0.15):
            raise RuntimeError(f"Unexpected tire half-width for {name}: {half_width:.4f}m")
        if abs(radius_y - radius_z) > 0.035:
            raise RuntimeError(f"Wheel is not circular in YZ plane: {name}")
        wheel_specs[(axle, side)] = {
            "center": center, "radius": radius, "half_width": half_width,
            "source": name
        }

collection = bpy.data.collections.new("35_T22_Wheel_Refinement")
scene.collection.children.link(collection)
created, removed = [], []

def make_material(name, color, roughness, metallic=0.0, bump=False):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if bump:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 105.0
        noise.inputs["Detail"].default_value = 2.0
        noise.inputs["Roughness"].default_value = 0.72
        bump_node = nodes.new("ShaderNodeBump")
        bump_node.inputs["Strength"].default_value = 0.10
        bump_node.inputs["Distance"].default_value = 0.012
        links.new(noise.outputs["Fac"], bump_node.inputs["Height"])
        links.new(bump_node.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

rubber = make_material("T22_Tire_Rubber", (0.012, 0.014, 0.016), 0.84, 0.0, True)
groove_mat = make_material("T22_Tread_Groove_Rubber", (0.006, 0.007, 0.008), 0.92)
alloy = make_material("T22_Brushed_Silver_Alloy", (0.52, 0.58, 0.63), 0.24, 0.88)
dark_alloy = make_material("T22_Rim_Inner_Dark_Alloy", (0.075, 0.088, 0.10), 0.34, 0.78)
rotor_mat = make_material("T22_Brake_Rotor_Steel", (0.19, 0.21, 0.23), 0.39, 0.78)
hub_mat = make_material("T22_Hub_Chrome", (0.66, 0.70, 0.73), 0.20, 0.92)
caliper_mat = make_material("T22_Brake_Caliper_Red", (0.34, 0.025, 0.018), 0.31, 0.42)
valve_mat = make_material("T22_Valve_Stem", (0.055, 0.065, 0.072), 0.42, 0.45)

def add_mesh(name, vertices, faces, mat, smooth=False, bevel=0.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(vertices, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    if bm.faces:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj["generated_by"] = "T22_r1"
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True
    if bevel:
        mod = obj.modifiers.new("T22_Soft_Edges", "BEVEL")
        mod.width, mod.segments = bevel, 3
        obj.modifiers.new("T22_Weighted_Normals", "WEIGHTED_NORMAL")
    created.append(obj.name)
    return obj

def torus_x(name, center, x_offset, major_radius, minor_radius, mat,
            major_segments=64, minor_segments=10):
    cx, cy, cz = center
    verts, faces = [], []
    for i in range(major_segments):
        a = 2.0 * math.pi * i / major_segments
        for j in range(minor_segments):
            b = 2.0 * math.pi * j / minor_segments
            x = cx + x_offset + minor_radius * math.cos(b)
            r = major_radius + minor_radius * math.sin(b)
            verts.append((x, cy + r * math.cos(a), cz + r * math.sin(a)))
    for i in range(major_segments):
        ni = (i + 1) % major_segments
        for j in range(minor_segments):
            nj = (j + 1) % minor_segments
            a = i * minor_segments + j
            b = ni * minor_segments + j
            c = ni * minor_segments + nj
            d = i * minor_segments + nj
            faces.append((a, b, c, d))
    return add_mesh(name, verts, faces, mat, smooth=True)

def tire_mesh(name, center, radius, half_width):
    cx, cy, cz = center
    profile = [
        (-half_width, radius*0.72),
        (-half_width*0.98, radius*0.74),
        (-half_width*0.82, radius*0.86),
        (-half_width*0.62, radius*0.95),
        (-half_width*0.32, radius*0.992),
        (0.0, radius),
        (half_width*0.32, radius*0.992),
        (half_width*0.62, radius*0.95),
        (half_width*0.82, radius*0.86),
        (half_width*0.98, radius*0.74),
        (half_width, radius*0.72)
    ]
    segments = 64
    verts, faces = [], []
    for dx, r in profile:
        for i in range(segments):
            a = 2.0 * math.pi * i / segments
            verts.append((cx+dx, cy+r*math.cos(a), cz+r*math.sin(a)))
    for p in range(len(profile)):
        pn = (p+1) % len(profile)
        for i in range(segments):
            ni = (i+1) % segments
            faces.append((p*segments+i, p*segments+ni,
                          pn*segments+ni, pn*segments+i))
    return add_mesh(name, verts, faces, rubber, smooth=True)

def annulus_x(name, center, x_offset, outer_radius, inner_radius, depth, mat,
              segments=64):
    cx, cy, cz = center
    verts, faces = [], []
    x_values = (cx+x_offset-depth*0.5, cx+x_offset+depth*0.5)
    for x in x_values:
        for radius_value in (outer_radius, inner_radius):
            for i in range(segments):
                a = 2.0 * math.pi * i / segments
                verts.append((x, cy+radius_value*math.cos(a),
                              cz+radius_value*math.sin(a)))
    def idx(side, ring, i):
        return side*2*segments + ring*segments + (i % segments)
    for i in range(segments):
        j = (i+1) % segments
        faces.append((idx(0,0,i),idx(0,0,j),idx(1,0,j),idx(1,0,i)))
        faces.append((idx(0,1,i),idx(1,1,i),idx(1,1,j),idx(0,1,j)))
        faces.append((idx(0,0,i),idx(1,0,i),idx(1,1,i),idx(0,1,i)))
        faces.append((idx(0,0,j),idx(0,1,j),idx(1,1,j),idx(1,0,j)))
    return add_mesh(name, verts, faces, mat, smooth=True)

def cylinder_x(name, center, x_offset, radius, depth, mat, sides=32):
    cx, cy, cz = center
    verts, faces = [], []
    for dx in (x_offset-depth*0.5, x_offset+depth*0.5):
        for i in range(sides):
            a = 2.0*math.pi*i/sides
            verts.append((cx+dx, cy+radius*math.cos(a), cz+radius*math.sin(a)))
    for i in range(sides):
        j = (i+1)%sides
        faces.append((i,j,j+sides,i+sides))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple(range(sides,2*sides)))
    return add_mesh(name, verts, faces, mat, smooth=True, bevel=0.0015)

def spoke_mesh(name, center, side, half_width, radius, angle, mat):
    cx, cy, cz = center
    r_inner, r_outer = radius*0.16, radius*0.685
    w_inner, w_outer = 0.023, 0.017
    tangent = Vector((-math.sin(angle), math.cos(angle)))
    radial = Vector((math.cos(angle), math.sin(angle)))
    inner = Vector((cy,cz)) + radial*r_inner
    outer = Vector((cy,cz)) + radial*r_outer
    points = [
        inner-tangent*w_inner, outer-tangent*w_outer,
        outer+tangent*w_outer, inner+tangent*w_inner
    ]
    x_inner = side*half_width*0.58
    x_outer = side*(half_width*0.58+0.028)
    verts = [(cx+x, p.x, p.y) for x in (x_inner,x_outer) for p in points]
    faces = [(0,1,2,3),(7,6,5,4),
             (0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    return add_mesh(name, verts, faces, mat, bevel=0.003)

def box_world(name, center, dims, mat, bevel=0.0):
    x,y,z = center
    dx,dy,dz = (v*0.5 for v in dims)
    verts = [(x-dx,y-dy,z-dz),(x+dx,y-dy,z-dz),
             (x+dx,y+dy,z-dz),(x-dx,y+dy,z-dz),
             (x-dx,y-dy,z+dz),(x+dx,y-dy,z+dz),
             (x+dx,y+dy,z+dz),(x-dx,y+dy,z+dz)]
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),
             (1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return add_mesh(name, verts, faces, mat, bevel=bevel)

# Remove only the 92 validated T20 wheel components.
for obj in list(old_parts):
    removed.append(obj.name)
    bpy.data.objects.remove(obj, do_unlink=True)
if len(removed) != 92:
    raise RuntimeError("T20 wheel removal count changed unexpectedly")

for (axle, side), spec in wheel_specs.items():
    center = spec["center"]
    radius = spec["radius"]
    half_width = spec["half_width"]
    prefix = f"T22_{axle}"
    outward = side * half_width * 0.88

    # Rounded tire carcass with subtle circumferential tread channels.
    tire_mesh(f"{prefix}_Tire_{side}", center, radius, half_width)
    torus_x(f"{prefix}_Sidewall_Ring_{side}", center,
            side*half_width*0.99, radius*0.73, 0.0025, rubber)
    for groove_index, dx in enumerate((-0.035,0.035)):
        torus_x(f"{prefix}_Tread_Groove_{groove_index}_{side}", center,
                dx, radius*0.992, 0.0018, groove_mat)

    # Open barrel and narrow outer lip; no solid face across the wheel.
    annulus_x(f"{prefix}_Rim_Barrel_{side}", center, 0.0,
              radius*0.70, radius*0.61, half_width*1.45, dark_alloy)
    torus_x(f"{prefix}_Rim_Lip_{side}", center, outward,
            radius*0.69, radius*0.018, alloy)

    # Brake rotor remains an annulus so the inner opening is visible.
    annulus_x(f"{prefix}_Brake_Rotor_{side}", center,
              side*half_width*0.22, radius*0.55, radius*0.265,
              0.012, rotor_mat)

    # Five independent radial spokes: deliberately no crossing/double-X pattern.
    for spoke_index in range(5):
        angle = math.pi*0.5 + spoke_index*(2.0*math.pi/5.0)
        spoke_mesh(f"{prefix}_Spoke_{side}_{spoke_index}", center,
                   side, half_width, radius, angle, alloy)

    # Central hub, five lug nuts, caliper and a small valve stem.
    cylinder_x(f"{prefix}_Hub_{side}", center, side*half_width*0.80,
               radius*0.155, 0.035, dark_alloy)
    cylinder_x(f"{prefix}_Center_Cap_{side}", center, side*half_width*0.98,
               radius*0.112, 0.016, hub_mat)
    for lug_index in range(5):
        angle = math.pi*0.5 + math.pi/5.0 + lug_index*(2.0*math.pi/5.0)
        lug_y = center[1] + math.cos(angle)*radius*0.225
        lug_z = center[2] + math.sin(angle)*radius*0.225
        lug_center = (center[0],lug_y,lug_z)
        cylinder_x(f"{prefix}_Lug_{side}_{lug_index}", lug_center,
                   side*half_width*0.98, radius*0.026, 0.014,
                   hub_mat, sides=6)

    caliper_angle = math.radians(48.0)
    caliper_y = center[1] + math.cos(caliper_angle)*radius*0.43
    caliper_z = center[2] + math.sin(caliper_angle)*radius*0.43
    box_world(f"{prefix}_Brake_Caliper_{side}",
              (center[0]+side*half_width*0.34,caliper_y,caliper_z),
              (0.045,0.062,0.105),caliper_mat,0.012)

    valve_angle = math.radians(-42.0)
    valve_y = center[1] + math.cos(valve_angle)*radius*0.61
    valve_z = center[2] + math.sin(valve_angle)*radius*0.61
    cylinder_x(f"{prefix}_Valve_Stem_{side}",
               (center[0],valve_y,valve_z),side*half_width*0.91,
               0.006,0.018,valve_mat,12)

# Wheel geometry is created first: 21 objects per wheel, 84 total.
if len(created) != 84:
    raise RuntimeError(f"Expected 84 wheel geometry objects, created {len(created)}")
geometry_total = base_count - len(removed) + len(created)
if len(scene.objects) != geometry_total:
    raise RuntimeError(f"Geometry-stage scene count mismatch: expected {geometry_total}, got {len(scene.objects)}")
if any(obj.name.startswith(("T20_Front_","T20_Rear_")) for obj in scene.objects):
    raise RuntimeError("Old T20 wheel components remain in the scene")

# Dedicated close-up review camera on the front, right-side wheel.
review_spec = wheel_specs[("Front",1)]
cx, cy, cz = review_spec["center"]
cam_data = bpy.data.cameras.new("T22_Wheel_Review_Data")
cam = bpy.data.objects.new("T22_Wheel_Review",cam_data)
collection.objects.link(cam)
cam.location = (cx+1.05,cy+0.48,cz+0.42)
target = Vector((cx,cy,cz))
cam.rotation_euler = (target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler()
cam_data.lens, cam_data.clip_start, cam_data.clip_end = 58,0.03,100
cam["generated_by"] = "T22_r1"
created.append(cam.name)

light_data = bpy.data.lights.new("T22_Wheel_Softbox_Data","AREA")
light_data.energy, light_data.shape, light_data.size = 210,"DISK",1.25
light = bpy.data.objects.new("T22_Wheel_Softbox",light_data)
collection.objects.link(light)
light.location = (cx+0.72,cy+0.15,cz+0.92)
light.rotation_euler = (target-Vector(light.location)).to_track_quat("-Z","Y").to_euler()
light["generated_by"] = "T22_r1"
created.append(light.name)

# The review camera and softbox are the final two objects.
if len(created) != 86:
    raise RuntimeError(f"Expected 86 total new objects after camera/light, created {len(created)}")
final_expected_total = base_count - len(removed) + len(created)
if len(scene.objects) != final_expected_total:
    raise RuntimeError(f"Final scene count mismatch: expected {final_expected_total}, got {len(scene.objects)}")

report = {
    "stage":"T22_r1",
    "input_model":"models/T21_silver_sedan_front_refined.blend",
    "output_model":"models/T22_silver_sedan_wheels_refined.blend",
    "render":"renders/T22_silver_sedan_wheel_preview.png",
    "base_objects":base_count,
    "removed_count":len(removed),
    "removed_objects":removed,
    "added_count":len(created),
    "added_objects":created,
    "total_objects":len(scene.objects),
    "wheel_design":"four matching five-spoke alloy assemblies; open rims; visible brake rotors, calipers, hubs and lug nuts",
    "wheel_centers_m":{
        f"{axle}_{side}":{
            "center":[round(v,4) for v in spec["center"]],
            "radius":round(spec["radius"],4),
            "half_width":round(spec["half_width"],4)
        } for (axle,side),spec in wheel_specs.items()
    },
    "validation_passed":True
}
REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
scene.camera = overview_camera
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T22 MODEL SAVED",json.dumps(report,ensure_ascii=False),flush=True)

scene.camera = cam
scene.render.filepath = str(RENDER)
scene.render.image_settings.file_format = "PNG"
scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage = 1000,750,100
print("T22 WHEEL RENDER START",flush=True)
bpy.ops.render.render(write_still=True)

scene.camera = overview_camera
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
print("T22 RENDER SAVED",str(RENDER),flush=True)
print("T22 COMPLETED",flush=True)
