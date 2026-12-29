# T41 R18 Phase 1: read-only lower-cabinet/base inventory.
import bpy,os,json,hashlib
ROOT=r'D:\software\blender\projects'
MODEL=os.path.join(ROOT,'models','T41_white_terminal_detail_r16.blend')
OUT=os.path.join(ROOT,'reports','T41_R18_base_detail_inventory.json')
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
bpy.ops.wm.open_mainfile(filepath=MODEL)
c=bpy.data.collections['T41_WHITE_TERMINAL']
keywords=['base','foot','caster','wheel','plinth','skirt','mount','level','support','bottom','beacon','lamp','led','screw','bolt']
matches={}
for key in keywords:
 matches[key]=[]
 for o in sorted(c.objects,key=lambda x:x.name):
  if key in o.name.lower():
   bb=[o.matrix_world @ __import__('mathutils').Vector(v) for v in o.bound_box]
   matches[key].append({
    'name':o.name,'type':o.type,'dimensions':[round(v,5) for v in o.dimensions],
    'location':[round(v,5) for v in o.location],
    'world_z_min':round(min(p.z for p in bb),5),'world_z_max':round(max(p.z for p in bb),5),
    'materials':[m.name if m else None for m in o.data.materials] if o.type=='MESH' else [],
    'polygons':len(o.data.polygons) if o.type=='MESH' else None
   })
result={
 'batch':'T41_R18_PHASE1_READ_ONLY_BASE_INVENTORY',
 'model_sha256':sha(MODEL),'robot_collection_objects':len(c.objects),
 'matches':matches,
 'candidate_counts':{k:len(v) for k,v in matches.items()},
 'decision_note':'Do not add wheels/casters/feet unless the stored user photos visibly support them. Confirm base and ground-contact geometry before any edit.',
 'model_modified':False
}
with open(OUT,'w',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print('R18_BASE_INVENTORY_COMPLETE',json.dumps({'report':OUT,'model_sha256':result['model_sha256'],'candidate_counts':result['candidate_counts'],'base_objects':matches['base'],'foot_objects':matches['foot'],'caster_objects':matches['caster'],'wheel_objects':matches['wheel'],'plinth_objects':matches['plinth'],'skirt_objects':matches['skirt']},ensure_ascii=False))
