# R17 export-options test only: robot GLB with tangents disabled.
# R16 model remains read-only and is never saved.
import bpy,os,struct,json,hashlib
root=r'D:\software\blender\projects'
model=os.path.join(root,'models','T41_white_terminal_detail_r16.blend')
out=os.path.join(root,'exports','_T41_R17_robot_tangent_off_test.glb')
bpy.ops.wm.open_mainfile(filepath=model)
target=bpy.data.collections['T41_WHITE_TERMINAL']
bpy.ops.object.select_all(action='DESELECT')
for obj in target.objects:obj.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in target.objects if o.type=='MESH')
bpy.ops.export_scene.gltf(
 filepath=out,use_selection=True,export_format='GLB',
 export_cameras=False,export_lights=False,export_materials='EXPORT',
 export_image_format='AUTO',export_texcoords=True,export_normals=True,
 export_tangents=False,export_apply=True,export_yup=True,
 export_animations=False,export_skins=False,export_extras=True,
 export_current_frame=True,export_use_gltfpack=False,
 export_draco_mesh_compression_enable=False,use_active_scene=True,
 use_renderable=False,use_visible=False
)
with open(out,'rb') as f:
 h=f.read(12);assert h[:4]==b'glTF'
 version,total=struct.unpack('<II',h[4:12]);n,kind=struct.unpack('<II',f.read(8));assert kind==0x4E4F534A
 d=json.loads(f.read(n).decode('utf-8'))
assert len(d.get('nodes',[]))==146 and len(d.get('meshes',[]))==146
assert len(d.get('images',[]))==14 and len(d.get('textures',[]))==15
assert not any('TANGENT' in a.get('attributes',{}) for m in d['meshes'] for p in m.get('primitives',[]) for a in [p])
print('R17_TANGENT_OFF_TEST_OK',json.dumps({
 'bytes':os.path.getsize(out),'sha256':hashlib.file_digest(open(out,'rb'),'sha256').hexdigest(),
 'nodes':len(d['nodes']),'meshes':len(d['meshes']),'materials':len(d['materials']),
 'textures':len(d['textures']),'images':len(d['images']),
 'materials_with_baseColorTexture':sum(1 for m in d['materials'] if 'baseColorTexture' in m.get('pbrMetallicRoughness',{})),
 'materials_with_emissiveTexture':sum(1 for m in d['materials'] if 'emissiveTexture' in m),
 'tangent_attributes':sum(1 for m in d['meshes'] for p in m.get('primitives',[]) if 'TANGENT' in p.get('attributes',{}))
},ensure_ascii=False))
