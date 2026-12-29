# T41 R19: short Cycles rear-view comparison render, no model save.
import bpy,os,json,hashlib
from mathutils import Vector
ROOT=r'D:\software\blender\projects'
MODEL=os.path.join(ROOT,'models','T41_white_terminal_detail_r18.blend')
OUT=os.path.join(ROOT,'renders','T41_r19_audit','01_robot_rear_compare.png')
REPORT=os.path.join(ROOT,'reports','T41_R19_rear_render.json')
os.makedirs(os.path.dirname(OUT),exist_ok=True)
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
bpy.ops.wm.open_mainfile(filepath=MODEL)
scene=bpy.context.scene
robot=bpy.data.collections['T41_WHITE_TERMINAL'];rig=bpy.data.collections['T41_R11_RENDER_RIG']
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='CUDA';prefs.get_devices()
cuda=[d for d in prefs.devices if d.type=='CUDA'];assert cuda
for d in prefs.devices:d.use=(d.type=='CUDA')
# Render-only ground.
gm=bpy.data.meshes.new('T41_R19_TEMP_GROUND_MESH')
gm.from_pydata([(-9,-10,0.325),(-2,-10,0.325),(-2,-4,0.325),(-9,-4,0.325)],[],[(0,1,2,3)])
gm.update()
ground=bpy.data.objects.new('T41_R19_TEMP_GROUND',gm);rig.objects.link(ground)
m=bpy.data.materials.new('T41_R19_TEMP_GROUND_MAT');m.use_nodes=True
bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=(0.14,0.16,0.18,1);bs.inputs['Roughness'].default_value=0.78
gm.materials.append(m)
cd=bpy.data.cameras.new('T41_R19_CAMERA_REAR_DATA')
cam=bpy.data.objects.new('T41_R19_CAMERA_REAR',cd);rig.objects.link(cam)
cam.location=(-8.4,-7.12,1.55)
target=Vector((-5.25,-7.12,1.38))
cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
cd.lens=70;cd.sensor_width=36;cd.dof.use_dof=False
allowed=set(o.name for o in robot.objects)|set(o.name for o in rig.objects)|{ground.name}
for o in scene.objects:o.hide_render=(o.name not in allowed)
ground.hide_render=False
scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.device='GPU';scene.cycles.samples=16
scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.render.resolution_x=900;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.view_settings.exposure=-0.55;scene.view_settings.gamma=1.0
scene.render.filepath=OUT
bpy.ops.render.render(write_still=True)
result={'model_sha256':sha(MODEL),'render':OUT,'bytes':os.path.getsize(OUT),'sha256':sha(OUT),
 'resolution':[900,1200],'samples':16,'engine':'Cycles','device':'CUDA','denoiser':'OPENIMAGEDENOISE'}
with open(REPORT,'w',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print('R19_REAR_RENDER_COMPLETE',json.dumps(result,ensure_ascii=False))
