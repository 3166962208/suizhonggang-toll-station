import bpy,json,os
root=r'D:\software\blender\projects\exports'
tests=[('full_station','T41_suizhonggang_full_station_r18.glb',1579,935,372,25),
       ('robot','T41_white_terminal_robot_r18.glb',149,149,36,14)]
out={}
for label,name,nodes,meshes,mats,images in tests:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=os.path.join(root,name))
 objs=list(bpy.context.scene.objects)
 cables=sorted(o.name for o in objs if 'power_cable' in o.name.lower())
 out[label]={'objects':len(objs),'mesh_objects':sum(o.type=='MESH' for o in objs),
  'materials':len(bpy.data.materials),'images':len(bpy.data.images),
  'cameras':sum(o.type=='CAMERA' for o in objs),'lights':sum(o.type=='LIGHT' for o in objs),
  'power_cable_objects':cables}
 assert (len(objs),out[label]['mesh_objects'],out[label]['materials'],out[label]['images'])==(nodes,meshes,mats,images)
 assert out[label]['cameras']==out[label]['lights']==0
 if label=='robot':
  assert len(cables)==3 and any('loop' in x for x in cables)
print('R18_GLB_REIMPORT_VALIDATION',json.dumps(out,ensure_ascii=False))
