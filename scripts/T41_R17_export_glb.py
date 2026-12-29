# T41 R17: re-export GLBs with tangent export disabled (no normal maps in scene).
# R16 Blend is read-only and remains the source of truth.
import bpy,os,json,struct,hashlib
ROOT=r'D:\software\blender\projects'
MODEL=os.path.join(ROOT,'models','T41_white_terminal_detail_r16.blend')
FULL=os.path.join(ROOT,'exports','T41_suizhonggang_full_station_r17.glb')
ROBOT=os.path.join(ROOT,'exports','T41_white_terminal_robot_r17.glb')
EXPECTED='ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28'
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read_glb(p):
    with open(p,'rb') as f:
        h=f.read(12);assert h[:4]==b'glTF'
        ver,total=struct.unpack('<II',h[4:12]);assert ver==2 and total==os.path.getsize(p)
        n,kind=struct.unpack('<II',f.read(8));assert kind==0x4E4F534A
        return json.loads(f.read(n).decode('utf-8'))
assert sha(MODEL)==EXPECTED
assert not os.path.exists(FULL) and not os.path.exists(ROBOT)
bpy.ops.wm.open_mainfile(filepath=MODEL)
target=bpy.data.collections['T41_WHITE_TERMINAL']
common={
 'export_format':'GLB','export_cameras':False,'export_lights':False,
 'export_materials':'EXPORT','export_image_format':'AUTO',
 'export_texcoords':True,'export_normals':True,'export_tangents':False,
 'export_apply':True,'export_yup':True,'export_animations':False,
 'export_skins':False,'export_extras':True,'export_current_frame':True,
 'export_use_gltfpack':False,'export_draco_mesh_compression_enable':False,
 'use_active_scene':True,'use_renderable':False,'use_visible':False
}
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.export_scene.gltf(filepath=FULL,use_selection=False,**common)
bpy.ops.object.select_all(action='DESELECT')
for o in target.objects:o.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in target.objects if o.type=='MESH')
bpy.ops.export_scene.gltf(filepath=ROBOT,use_selection=True,**common)
full=read_glb(FULL);robot=read_glb(ROBOT)
def stats(p,d):
    primitives=[prim for mesh in d.get('meshes',[]) for prim in mesh.get('primitives',[])]
    return {'path':p,'bytes':os.path.getsize(p),'sha256':sha(p),
      'nodes':len(d.get('nodes',[])),'meshes':len(d.get('meshes',[])),
      'materials':len(d.get('materials',[])),'textures':len(d.get('textures',[])),
      'images':len(d.get('images',[])),
      'cameras':sum(1 for n in d.get('nodes',[]) if 'camera' in n),
      'lights':sum(1 for n in d.get('nodes',[]) if 'extensions' in n and 'KHR_lights_punctual' in n['extensions']),
      'tangent_attributes':sum(1 for x in primitives if 'TANGENT' in x.get('attributes',{})),
      'base_color_textures':sum(1 for m in d.get('materials',[]) if 'baseColorTexture' in m.get('pbrMetallicRoughness',{})),
      'normal_textures':sum(1 for m in d.get('materials',[]) if 'normalTexture' in m)}
a=stats(FULL,full);b=stats(ROBOT,robot)
assert (a['nodes'],a['meshes'],a['materials'],a['images'])==(1576,932,371,25)
assert (b['nodes'],b['meshes'],b['materials'],b['images'])==(146,146,35,14)
assert a['tangent_attributes']==0 and b['tangent_attributes']==0
assert a['cameras']==a['lights']==b['cameras']==b['lights']==0
assert b['base_color_textures']==14 and b['normal_textures']==0
assert sha(MODEL)==EXPECTED
print('T41_R17_GLB_EXPORT_COMPLETE')
print(json.dumps({'source_model_sha256':sha(MODEL),'full_station':a,'robot':b,
 'export_tangents':False,'source_model_saved':False},ensure_ascii=False))
