# T41 R18: one isolated Cycles close-up of the new photo-referenced power cable.
# No save to the Blend file; temporary camera/ground are render-only.
import bpy,os,json,hashlib
from mathutils import Vector
ROOT=r'D:\software\blender\projects'
MODEL=os.path.join(ROOT,'models','T41_white_terminal_detail_r18.blend')
OUT=os.path.join(ROOT,'renders','T41_r18_detail','01_power_cable_detail_r18.png')
REPORT=os.path.join(ROOT,'reports','T41_R18_power_cable_render.json')
os.makedirs(os.path.dirname(OUT),exist_ok=True)
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
bpy.ops.wm.open_mainfile(filepath=MODEL)
scene=bpy.context.scene
robot=bpy.data.collections['T41_WHITE_TERMINAL']
rig=bpy.data.collections['T41_R11_RENDER_RIG']
assert len(robot.objects)==149
assert bpy.data.objects.get('T41_R18_power_cable_loop')
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='CUDA';prefs.get_devices()
cuda=[d for d in prefs.devices if d.type=='CUDA'];assert cuda
for d in prefs.devices:d.use=(d.type=='CUDA')
# Temporary ground plane, render-only.
gm=bpy.data.meshes.new('T41_R18_TEMP_GROUND_MESH')
gm.from_pydata([(-8,-10,0.325),(-2,-10,0.325),(-2,-4,0.325),(-8,-4,0.325)],[],[(0,1,2,3)])
gm.update()
ground=bpy.data.objects.new('T41_R18_TEMP_GROUND',gm);rig.objects.link(ground)
mat=bpy.data.materials.new('T41_R18_TEMP_GROUND_MAT');mat.diffuse_color=(0.13,0.15,0.17,1);mat.use_nodes=True
bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value=(0.13,0.15,0.17,1)
bsdf.inputs['Roughness'].default_value=0.78
gm.materials.append(mat)
# Dedicated oblique side/down camera.
cd=bpy.data.cameras.new('T41_R18_CAMERA_POWER_CABLE_DATA')
cam=bpy.data.objects.new('T41_R18_CAMERA_POWER_CABLE',cd);rig.objects.link(cam)
cam.location=(-5.30,-9.70,0.92)
target=Vector((-5.31,-7.77,0.40))
cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
cd.lens=70;cd.sensor_width=36;cd.dof.use_dof=False
old_hide={o.name:o.hide_render for o in scene.objects}
allowed=set(o.name for o in robot.objects)|set(o.name for o in rig.objects)|{ground.name}
for o in scene.objects:o.hide_render=(o.name not in allowed)
ground.hide_render=False
scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.device='GPU'
scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.render.resolution_x=1200;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.view_settings.exposure=-0.55;scene.view_settings.gamma=1.0
scene.render.filepath=OUT
bpy.ops.render.render(write_still=True)
result={'model_sha256':sha(MODEL),'render':OUT,'bytes':os.path.getsize(OUT),'sha256':sha(OUT),
 'resolution':[1200,900],'samples':32,'engine':'Cycles','device':'CUDA','gpu':'NVIDIA GeForce 940MX',
 'denoiser':'OPENIMAGEDENOISE','render_only_temporary_ground_and_camera':True}
with open(REPORT,'w',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print('R18_POWER_CABLE_RENDER_COMPLETE',json.dumps(result,ensure_ascii=False))
