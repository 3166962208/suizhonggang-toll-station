import os,json,struct,hashlib
root=r'D:\software\blender\projects\exports'
files=['T41_suizhonggang_full_station_r17.glb','T41_white_terminal_robot_r17.glb','_T41_R17_robot_tangent_off_test.glb']
for name in files:
 p=os.path.join(root,name)
 if not os.path.exists(p):print('MISSING',name);continue
 with open(p,'rb') as f:
  h=f.read(12);assert h[:4]==b'glTF'
  v,total=struct.unpack('<II',h[4:12]);n,kind=struct.unpack('<II',f.read(8));assert v==2 and kind==0x4E4F534A
  d=json.loads(f.read(n).decode('utf-8'))
 prim=[x for m in d.get('meshes',[]) for x in m.get('primitives',[])]
 out={'file':name,'bytes':os.path.getsize(p),'sha256':hashlib.file_digest(open(p,'rb'),'sha256').hexdigest(),
  'nodes':len(d.get('nodes',[])),'meshes':len(d.get('meshes',[])),'materials':len(d.get('materials',[])),
  'textures':len(d.get('textures',[])),'images':len(d.get('images',[])),
  'tangent_attributes':sum(1 for x in prim if 'TANGENT' in x.get('attributes',{})),
  'base_color_textures':sum(1 for m in d.get('materials',[]) if 'baseColorTexture' in m.get('pbrMetallicRoughness',{})),
  'normal_textures':sum(1 for m in d.get('materials',[]) if 'normalTexture' in m),
  'cameras':sum(1 for x in d.get('nodes',[]) if 'camera' in x),
  'lights':sum(1 for x in d.get('nodes',[]) if 'extensions' in x and 'KHR_lights_punctual' in x.get('extensions',{}))}
 print('GLB_AUDIT',json.dumps(out))
