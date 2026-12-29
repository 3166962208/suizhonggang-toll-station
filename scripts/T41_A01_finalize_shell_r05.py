import bpy, os, json, hashlib, struct
from mathutils import Vector
root=r'D:\software\blender\projects'
src=os.path.join(root,'models','T41_white_terminal_standalone_r04_p07_reflector_ratio_fix.blend')
dst=os.path.join(root,'models','T41_white_terminal_standalone_A01_r05.blend')
report_path=os.path.join(root,'reports','T41_A01_shell_r05.json')
def file_sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def geom_sha(exclude=()):
 h=hashlib.sha256()
 for o in sorted(bpy.data.objects,key=lambda x:x.name):
  if o.type!='MESH' or o.name in exclude:continue
  h.update(o.name.encode('utf-8'))
  for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
  for p in o.data.polygons:
   h.update(struct.pack('<I',len(p.vertices)))
   for i in p.vertices:h.update(struct.pack('<I',i))
 return h.hexdigest()
assert bpy.data.filepath.lower()==src.lower(),bpy.data.filepath
input_sha=file_sha(src)
expected='7ddf1ea3b6033e2444d4d32762a57e57bc2ebfe06579b6a53fb704bf7ebf001a'
assert input_sha==expected,(input_sha,expected)
shell=bpy.data.objects.get('T41_WHITE_01_cabinet_shell')
assert shell and shell.type=='MESH'
before_non_target=geom_sha({'T41_WHITE_01_cabinet_shell','A01_Studio_Floor'})
before_dims=[round(float(v),6) for v in shell.dimensions]
bevel=next((m for m in shell.modifiers if m.type=='BEVEL'),None)
if bevel is None:bevel=shell.modifiers.new('A01_Cabinet_Edge_Radius','BEVEL')
bevel.name='A01_Cabinet_Edge_Radius'
bevel.width=0.014
bevel.segments=6
bevel.profile=0.5
bevel.limit_method='ANGLE'
bevel.angle_limit=0.436332
if hasattr(bevel,'harden_normals'):bevel.harden_normals=True
if hasattr(bevel,'loop_slide'):bevel.loop_slide=True
if hasattr(bevel,'use_clamp_overlap'):bevel.use_clamp_overlap=True
for p in shell.data.polygons:p.use_smooth=True
wn=next((m for m in shell.modifiers if m.type=='WEIGHTED_NORMAL'),None)
if wn is None:wn=shell.modifiers.new('A01_Cabinet_Weighted_Normals','WEIGHTED_NORMAL')
wn.name='A01_Cabinet_Weighted_Normals'
wn.keep_sharp=True
wn.weight=50
mat=bpy.data.materials.get('T41_A01_White_PowderCoat_Final') or bpy.data.materials.new('T41_A01_White_PowderCoat_Final')
mat.diffuse_color=(0.82,0.84,0.83,1)
mat.use_nodes=True
nt=mat.node_tree
nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial');out.location=(700,80)
bs=nt.nodes.new('ShaderNodeBsdfPrincipled');bs.location=(420,80)
bs.inputs['Base Color'].default_value=(0.82,0.84,0.83,1)
bs.inputs['Metallic'].default_value=0.0
bs.inputs['Roughness'].default_value=0.32
bs.inputs['IOR'].default_value=1.47
for k,v in [('Coat Weight',0.10),('Coat Roughness',0.24),('Specular IOR Level',0.42)]:
 if bs.inputs.get(k):bs.inputs[k].default_value=v
tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-800,40)
noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-560,40)
noise.inputs['Scale'].default_value=420
noise.inputs['Detail'].default_value=2.0
noise.inputs['Roughness'].default_value=0.62
nt.links.new(tex.outputs['Generated'],noise.inputs['Vector'])
bump=nt.nodes.new('ShaderNodeBump');bump.location=(160,-100)
bump.inputs['Strength'].default_value=0.08
bump.inputs['Distance'].default_value=0.00006
nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
rmap=nt.nodes.new('ShaderNodeMapRange');rmap.location=(-100,180)
rmap.inputs['From Min'].default_value=0.0;rmap.inputs['From Max'].default_value=1.0
rmap.inputs['To Min'].default_value=0.29;rmap.inputs['To Max'].default_value=0.35
nt.links.new(noise.outputs['Fac'],rmap.inputs['Value'])
nt.links.new(rmap.outputs['Result'],bs.inputs['Roughness'])
nt.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
shell.data.materials.clear();shell.data.materials.append(mat)
rig=bpy.data.collections.get('A01_STUDIO_RIG') or bpy.data.collections.new('A01_STUDIO_RIG')
if rig.name not in [c.name for c in bpy.context.scene.collection.children]:bpy.context.scene.collection.children.link(rig)
def move_to_rig(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 rig.objects.link(o)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,target,power,color,size):
 bpy.ops.object.light_add(type='AREA',location=loc)
 o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;move_to_rig(o);aim(o,target);return o
scene=bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-0.003))
floor=bpy.context.object;floor.name='A01_Studio_Floor';move_to_rig(floor)
fm=bpy.data.materials.get('A01_Studio_Floor_Matte') or bpy.data.materials.new('A01_Studio_Floor_Matte')
fm.diffuse_color=(0.13,0.14,0.15,1);fm.use_nodes=True
fbs=fm.node_tree.nodes.get('Principled BSDF')
fbs.inputs['Base Color'].default_value=(0.13,0.14,0.15,1);fbs.inputs['Roughness'].default_value=0.82
floor.data.materials.clear();floor.data.materials.append(fm)
area('A01_Key_Softbox',(2.8,-3.2,4.2),(0,0,1.2),1150,(1.0,0.92,0.84),3.0)
area('A01_Fill_Softbox',(2.2,3.0,2.8),(0,0,1.2),850,(0.80,0.88,1.0),3.5)
area('A01_Rim_Softbox',(-2.8,1.2,3.5),(0,0,1.3),1400,(1.0,1.0,1.0),2.2)
area('A01_Top_Softbox',(0,-0.2,4.8),(0,0,1.0),600,(1.0,1.0,1.0),2.8)
def camera(name,loc,target,lens):
 bpy.ops.object.camera_add(location=loc)
 c=bpy.context.object;c.name=name;c.data.lens=lens;c.data.sensor_width=36;c.data.dof.use_dof=False;move_to_rig(c);aim(c,target);return c
hero=camera('A01_Camera_Hero',(3.8,-4.1,2.55),(0,0,1.17),58)
rear=camera('A01_Camera_Rear_Install',(-3.8,3.8,2.55),(0,0,1.17),58)
macro=camera('A01_Camera_Shell_Corner_Macro',(1.65,-2.1,2.32),(0.16,-0.10,1.98),75)
scene.camera=hero
world=scene.world or bpy.data.worlds.new('A01_Studio_World');scene.world=world;world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(0.18,0.19,0.20,1);bg.inputs['Strength'].default_value=0.30
scene.render.engine='CYCLES';scene.cycles.device='GPU';scene.cycles.samples=96;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=1800;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.compression=18
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0;scene.view_settings.gamma=1
after_non_target=geom_sha({'T41_WHITE_01_cabinet_shell','A01_Studio_Floor'})
assert before_non_target==after_non_target,'Non-target geometry changed'
assert [round(float(v),6) for v in shell.dimensions]==before_dims,'Shell dimensions changed'
os.makedirs(os.path.dirname(dst),exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=dst)
output_sha=file_sha(dst)
pts=[shell.matrix_world@Vector(c) for c in shell.bound_box]
mn=[round(min(float(p[i]) for p in pts),6) for i in range(3)]
mx=[round(max(float(p[i]) for p in pts),6) for i in range(3)]
report={'task':'T41 A01 Main Cabinet Shell','status':'MODEL_READY_RENDER_PENDING','input_model':src,'input_sha256':input_sha,'output_model':dst,'output_sha256':output_sha,'output_bytes':os.path.getsize(dst),'blender':bpy.app.version_string,'asset_collection_objects':len(bpy.data.collections.get('T41_WHITE_TERMINAL_ASSET').objects),'total_objects_with_studio':len(bpy.data.objects),'mesh_objects':len([o for o in bpy.data.objects if o.type=='MESH']),'target_object':shell.name,'target_world_bounds_min':mn,'target_world_bounds_max':mx,'target_dimensions_m':before_dims,'geometry_changes':{'bevel_width_m_before':0.008,'bevel_width_m_after':0.014,'bevel_segments_before':3,'bevel_segments_after':6,'weighted_normals_added':True,'mesh_vertex_positions_changed':False,'other_asset_geometry_sha256_before':before_non_target,'other_asset_geometry_sha256_after':after_non_target,'other_asset_geometry_unchanged':True},'material':{'name':mat.name,'base_color_linear':[0.82,0.84,0.83],'metallic':0.0,'roughness_range':[0.29,0.35],'clearcoat_weight':0.10,'clearcoat_roughness':0.24,'procedural_micrograin':{'noise_scale':420,'bump_strength':0.08,'bump_distance_m':0.00006}},'source_photos':{'front':'045796cdfc2ff6993dd4298dac3a0c2352a65f1cc09536623ed7b98586b4f6c0','rear':'bccbec952bcb2c83712e005a0c3a8a68cf5d5f37d81263c34046942a9dcaf196','service_side':'e95b999c00c6008ca1d4d5ddf48e854e482f6e81c931520ad6fa5b48e60754c9','marking_side':'7e5996a8d7675a051e6b4ed131d405366a02e88d5c8ee25ceec6c9d8c54bd5bc'},'render_settings':{'engine':'CYCLES','device':'GPU','samples':96,'denoising':True,'resolution':[1440,1800],'color_management':'AgX / Medium High Contrast'},'render_views':{'hero':'renders/T41_A01/A01_r05_hero_front_three_quarter.png','rear':'renders/T41_A01/A01_r05_rear_three_quarter.png','macro':'renders/T41_A01/A01_r05_shell_corner_macro.png'},'acceptance':{'technical_validation':'PENDING','user_visual_acceptance':False,'physical_1_to_1_verified':False},'scope':{'external_only':True,'internal_parts_created':False,'paid_assets_used':False,'other_toll_station_facilities_touched':False,'A02_started':False}}
with open(report_path,'w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print('A01_MODEL_READY',json.dumps({'output':dst,'bytes':os.path.getsize(dst),'sha256':output_sha,'non_target_geometry_unchanged':before_non_target==after_non_target,'bevel_width':bevel.width,'bevel_segments':bevel.segments,'material':mat.name,'asset_objects':len(bpy.data.collections.get('T41_WHITE_TERMINAL_ASSET').objects)},ensure_ascii=False))
