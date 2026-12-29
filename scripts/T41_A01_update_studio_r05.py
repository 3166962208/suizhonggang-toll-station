import bpy,os,json,hashlib
root=r'D:\software\blender\projects'
p=os.path.join(root,'models','T41_white_terminal_standalone_A01_r05.blend')
rp=os.path.join(root,'reports','T41_A01_shell_r05.json')
s=bpy.context.scene
for n,e,c in [('A01_Key_Softbox',950,(1.0,0.96,0.91)),('A01_Fill_Softbox',650,(0.90,0.93,1.0)),('A01_Rim_Softbox',1150,(1.0,1.0,1.0)),('A01_Top_Softbox',400,(1.0,1.0,1.0))]:
 o=bpy.data.objects[n];o.data.energy=e;o.data.color=c
floor=bpy.data.objects['A01_Studio_Floor'];fm=floor.data.materials[0]
fbs=fm.node_tree.nodes.get('Principled BSDF');fbs.inputs['Base Color'].default_value=(0.12,0.13,0.14,1);fbs.inputs['Roughness'].default_value=0.86
bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(0.14,0.15,0.16,1);bg.inputs['Strength'].default_value=0.25
s.view_settings.exposure=-0.20
cam=bpy.data.objects['A01_Camera_Shell_Corner_Macro']
cam.location=(1.5,-1.8,2.15)
from mathutils import Vector
cam.rotation_euler=(Vector((0.34,-0.43,1.82))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=80
s.camera=bpy.data.objects['A01_Camera_Hero']
bpy.ops.wm.save_as_mainfile(filepath=p)
h=hashlib.sha256(open(p,'rb').read()).hexdigest()
r=json.load(open(rp,encoding='utf-8'));r['output_sha256']=h;r['output_bytes']=os.path.getsize(p)
r['studio_rig_update']={'key_w':950,'fill_w':650,'rim_w':1150,'top_w':400,'world_color':[0.14,0.15,0.16],'world_strength':0.25,'floor_color':[0.12,0.13,0.14],'exposure':-0.20,'macro_camera_target':[0.34,-0.43,1.82]}
r['render_settings']['exposure']=-0.20
with open(rp,'w',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
print('A01_STUDIO_UPDATED',h,os.path.getsize(p))
