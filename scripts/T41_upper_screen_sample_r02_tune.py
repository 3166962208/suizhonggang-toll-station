import bpy, os, json, hashlib

ROOT = r"D:\software\blender\projects"
INPUT = os.path.join(ROOT, "models", "T41_upper_screen_sample_r01.blend")
OUTPUT = os.path.join(ROOT, "models", "T41_upper_screen_sample_r02.blend")
REPORT = os.path.join(ROOT, "reports", "T41_upper_screen_sample_r02_tuning.json")
EXPECTED_INPUT_SHA256 = "ed85fb7400cbd40a5a8515aa2fd419d5c7034fc37911fe3695c6bcf24a1cb1ec"

def sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

assert sha(INPUT) == EXPECTED_INPUT_SHA256
if bpy.data.filepath != INPUT:
    bpy.ops.wm.open_mainfile(filepath=INPUT)

# Darken the screen frame while retaining its fine, scale-correct polymer texture.
for name, color, rough in [
    ("T41_SCREEN_SAMPLE_Outer_Graphite_Polymer", (0.010,0.013,0.016,1.0), 0.35),
    ("T41_SCREEN_SAMPLE_Bezel_Satin_ABS", (0.0035,0.0045,0.006,1.0), 0.27),
]:
    mat=bpy.data.materials[name]
    bsdf=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value=color
    bsdf.inputs["Roughness"].default_value=rough

# Anti-glare cover glass: retain physical Fresnel reflections but soften their peak
# so the display remains readable under product-photography softboxes.
glass=bpy.data.materials.new("T41_SCREEN_SAMPLE_Cover_Glass_AntiGlare")
glass.use_nodes=True
nodes=glass.node_tree.nodes
nodes.clear()
out=nodes.new("ShaderNodeOutputMaterial")
bsdf=nodes.new("ShaderNodeBsdfPrincipled")
bsdf.inputs["Base Color"].default_value=(0.92,0.95,0.97,1.0)
bsdf.inputs["Metallic"].default_value=0.0
bsdf.inputs["Roughness"].default_value=0.11
bsdf.inputs["IOR"].default_value=1.49
bsdf.inputs["Transmission Weight"].default_value=0.90
bsdf.inputs["Coat Weight"].default_value=0.0
bsdf.inputs["Specular IOR Level"].default_value=0.5
glass.node_tree.links.new(bsdf.outputs["BSDF"],out.inputs["Surface"])
bpy.data.objects["T41_R7_upper_screen_glass"].data.materials.clear()
bpy.data.objects["T41_R7_upper_screen_glass"].data.materials.append(glass)

# The LCD emits its own image; no diffuse response from the studio lights.
# The cover glass above it supplies the physical reflection and transmission.
image=bpy.data.images.get("T41_ScreenSample_UI_16x9")
assert image is not None and tuple(image.size)==(512,288)
ui=bpy.data.materials.new("T41_SCREEN_SAMPLE_LCD_Emission_R02")
ui.use_nodes=True
nodes=ui.node_tree.nodes
nodes.clear()
out=nodes.new("ShaderNodeOutputMaterial")
em=nodes.new("ShaderNodeEmission")
em.inputs["Strength"].default_value=0.24
tex=nodes.new("ShaderNodeTexImage")
tex.image=image
tex.interpolation="Linear"
tex.extension="CLIP"
ui.node_tree.links.new(tex.outputs["Color"],em.inputs["Color"])
ui.node_tree.links.new(em.outputs["Emission"],out.inputs["Surface"])
bpy.data.objects["T41_WHITE_01_upper_screen_ui"].data.materials.clear()
bpy.data.objects["T41_WHITE_01_upper_screen_ui"].data.materials.append(ui)

# Reduce total incident light and remove the broad, nearly frontal reflection.
light_power={
    "T41_ScreenSample_Key_Softbox":250.0,
    "T41_ScreenSample_Fill_Softbox":95.0,
    "T41_ScreenSample_Rim_Strip":190.0,
    "T41_ScreenSample_Glass_Reflection":18.0,
}
for name,power in light_power.items():
    obj=bpy.data.objects.get(name)
    assert obj and obj.type=="LIGHT",name
    obj.data.energy=power

world=bpy.context.scene.world
bg=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
bg.inputs["Color"].default_value=(0.18,0.20,0.22,1.0)
bg.inputs["Strength"].default_value=0.25

scene=bpy.context.scene
scene.view_settings.exposure=-0.75
scene.cycles.samples=48
scene.cycles.use_denoising=True
scene.cycles.device="GPU"
os.makedirs(os.path.dirname(OUTPUT),exist_ok=True)
os.makedirs(os.path.dirname(REPORT),exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT)
output_sha=sha(OUTPUT)
report={
 "status":"R02_TUNED_PREVIEW_READY",
 "input":INPUT,"input_sha256":EXPECTED_INPUT_SHA256,
 "output":OUTPUT,"output_bytes":os.path.getsize(OUTPUT),"output_sha256":output_sha,
 "changes":{
  "glass":{"roughness":0.11,"ior":1.49,"transmission":0.90,"description":"anti-glare cover glass with softened Fresnel reflection"},
  "lcd":{"shader":"Emission","strength":0.24,"image":image.name,"resolution":list(image.size)},
  "lighting":light_power,
  "world_strength":0.25,"exposure":-0.75
 },
 "geometry_changed":False,
 "other_robot_geometry_changed":False,
 "formal_A02_started":False,
 "R04_R05_R06_R01_preserved":True
}
with open(REPORT,"w",encoding="utf-8") as f:json.dump(report,f,ensure_ascii=False,indent=2)
print("SCREEN_SAMPLE_R02_TUNED",json.dumps(report,ensure_ascii=False))
