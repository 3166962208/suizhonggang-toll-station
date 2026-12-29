# T41 R18 GLB export: full station and robot, tangent attributes disabled.
# No model edits; R18 Blend is opened read-only.
import bpy,os,json,struct,hashlib
ROOT=r'D:\software\blender\projects'
MODEL=os.path.join(ROOT,'models','T41_white_terminal_detail_r18.blend')
FULL=os.path.join(ROOT,'exports','T41_suizhonggang_full_station_r18.glb')
ROBOT=os.path.join(ROOT,'exports','T41_white_terminal_robot_r18.glb')
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read_glb(p):
 with open(p,'rb') as f:
  h=f.read(12);assert h[:4]==b'glTF'
  ver,total=struct.unpack('<II',h[4:12]);assert ver==2 and total==os.path.getsize(p)
  n,kind=struct.unpack('<II',f.read(8));assert kind==0x4E4F534A
  return json.loads(f.read(n).decode('utf-8'))
assert not os.path.exists(FULL) and not os.path.exists(ROBOT)
bpy.ops.wm.open_mainfile(filepath=MODEL)
target=bpy.data.collections['T41_WHITE_TERMINAL']
assert len(target.objects)==149
assert bpy.data.objects.get('T41_R18_power_cable_loop')
common={'export_format':'GLB','export_cameras':False,'export_lights':False,
 'export_materials':'EXPORT','export_image_format':'AUTO','export_texcoords':True,
 'export_normals':True,'export_tangents':False,'export_apply':True,'export_yup':True,
 'export_animations':False,'export_skins':False,'export_extras':True,'export_current_frame':True,
 'export_use_gltfpack':False,'export_draco_mesh_compression_enable':False,
 'use_active_scene':True,'use_renderable':False,'use_visible':False}
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.export_scene.gltf(filepath=FULL,use_selection=False,**common)
bpy.ops.object.select_all(action='DESELECT')
for o in target.objects:o.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in target.objects if o.type=='MESH')
bpy.ops.export_scene.gltf(filepath=ROBOT,use_selection=True,**common)
def stats(path):
 d=read_glb(path);prims=[p for m in d.get('meshes',[]) for p in m.get('primitives',[])]
 return {'path':path,'bytes':os.path.getsize(path),'sha256':sha(path),
  'nodes':len(d.get('nodes',[])),'meshes':len(d.get('meshes',[])),
  'materials':len(d.get('materials',[])),'textures':len(d.get('textures',[])),
  'images':len(d.get('images',[])),
  'base_color_textures':sum(1 for m in d.get('materials',[]) if 'baseColorTexture' in m.get('pbrMetallicRoughness',{})),
  'normal_textures':sum(1 for m in d.get('materials',[]) if 'normalTexture' in m),
  'tangent_attributes':sum(1 for p in prims if 'TANGENT' in p.get('attributes',{})),
  'cameras':sum(1 for n in d.get('nodes',[]) if 'camera' in n),
  'lights':sum(1 for n in d.get('nodes',[]) if 'extensions' in n and 'KHR_lights_punctual' in n.get('extensions',{}))}
a=stats(FULL);b=stats(ROBOT)
assert (a['nodes'],a['meshes'],a['materials'])==(1579,935,372)
assert (b['nodes'],b['meshes'],b['materials'])==(149,149,36)
assert a['tangent_attributes']==b['tangent_attributes']==0
assert a['normal_textures']==b['normal_textures']==0
assert a['cameras']==a['lights']==b['cameras']==b['lights']==0
print('R18_GLB_EXPORT_COMPLETE',json.dumps({'full_station':a,'robot':b,'export_tangents':False},ensure_ascii=False))
