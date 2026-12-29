import bpy,json,os
root=r'D:\software\blender\projects\exports'
tests=[('full_station','T41_suizhonggang_full_station_r17.glb',1576,932,371,25),
       ('robot','T41_white_terminal_robot_r17.glb',146,146,35,14)]
out={}
for label,name,nodes,meshes,mats,images in tests:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(root,name))
    objs=list(bpy.context.scene.objects)
    out[label]={'objects':len(objs),'mesh_objects':sum(o.type=='MESH' for o in objs),
                'materials':len(bpy.data.materials),'images':len(bpy.data.images),
                'cameras':sum(o.type=='CAMERA' for o in objs),
                'lights':sum(o.type=='LIGHT' for o in objs),
                'new_grilles':sorted(o.name for o in objs if 'speaker_grille' in o.name.lower())}
    assert (len(objs),out[label]['mesh_objects'],out[label]['materials'],out[label]['images'])==(nodes,meshes,mats,images)
    assert out[label]['cameras']==out[label]['lights']==0
    if label=='robot':assert len(out[label]['new_grilles'])==2
print('R17_GLB_REIMPORT_VALIDATION',json.dumps(out,ensure_ascii=False))
