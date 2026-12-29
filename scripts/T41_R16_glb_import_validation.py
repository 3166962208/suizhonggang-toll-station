import bpy,json,os
full=r'D:\software\blender\projects\exports\T41_suizhonggang_full_station_r16.glb'
robot=r'D:\software\blender\projects\exports\T41_white_terminal_robot_r16.glb'
out={}
for label,path in [('full_station',full),('robot',robot)]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    objs=list(bpy.context.scene.objects)
    out[label]={
      'objects':len(objs),'meshes':sum(o.type=='MESH' for o in objs),
      'materials':len(bpy.data.materials),'images':len(bpy.data.images),
      'cameras':sum(o.type=='CAMERA' for o in objs),'lights':sum(o.type=='LIGHT' for o in objs),
      'new_grilles':[o.name for o in objs if 'speaker_grille' in o.name.lower()]
    }
assert out['full_station']['objects']==1576 and out['full_station']['meshes']==932
assert out['robot']['objects']==146 and out['robot']['meshes']==146
assert len(out['robot']['new_grilles'])==2
print('R16_GLB_IMPORT_VALIDATION',json.dumps(out,ensure_ascii=False))
