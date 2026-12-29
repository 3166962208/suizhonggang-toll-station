# T41 R19 Phase 1: read-only rear/service-side detail inventory.
import bpy,os,json,hashlib
from mathutils import Vector
ROOT=r'D:\software\blender\projects'
MODEL=os.path.join(ROOT,'models','T41_white_terminal_detail_r18.blend')
OUT=os.path.join(ROOT,'reports','T41_R19_rear_service_inventory.json')
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
bpy.ops.wm.open_mainfile(filepath=MODEL)
c=bpy.data.collections['T41_WHITE_TERMINAL']
keys=['rear','back','service','door','access','hinge','handle','latch','lock','vent','grille','panel','screw','bolt','connector','port','fan','filter','label','marking','cable','grommet']
matches={}
for key in keys:
 items=[]
 for o in sorted(c.objects,key=lambda x:x.name):
  if key not in o.name.lower():continue
  pts=[o.matrix_world@Vector(v) for v in o.bound_box]
  items.append({'name':o.name,'type':o.type,'min':[round(min(p[i] for p in pts),5) for i in range(3)],
   'max':[round(max(p[i] for p in pts),5) for i in range(3)],
   'dimensions':[round(v,5) for v in o.dimensions],
   'materials':[m.name if m else None for m in o.data.materials] if o.type=='MESH' else [],
   'polygons':len(o.data.polygons) if o.type=='MESH' else None,
   'uv_layers':len(o.data.uv_layers) if o.type=='MESH' else None,
   'source_reference':o.get('source_reference')})
 matches[key]=items
result={'batch':'T41_R19_PHASE1_REAR_SERVICE_INVENTORY','model':MODEL,'model_sha256':sha(MODEL),
 'robot_objects':len(c.objects),'keyword_counts':{k:len(v) for k,v in matches.items()},
 'matches':matches,'model_modified':False,
 'next_step':'Compare object coverage against original rear/service-side photos 11 and 12. Do not add parts without visible evidence.'}
with open(OUT,'w',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print('R19_REAR_SERVICE_INVENTORY_COMPLETE',json.dumps({'report':OUT,'model_sha256':result['model_sha256'],'robot_objects':result['robot_objects'],'keyword_counts':result['keyword_counts']},ensure_ascii=False))
