import bpy,json
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=r'D:\software\blender\projects\models\T41_white_terminal_detail_r16.blend')
c=bpy.data.collections['T41_WHITE_TERMINAL']
keywords=['cable','wire','cord','power','conduit','gland','connector','strain','marking_text','service_dark_door','black_base','cabinet_shell']
out={}
for key in keywords:
 out[key]=[]
 for o in sorted(c.objects,key=lambda x:x.name):
  if key in o.name.lower():
   pts=[o.matrix_world@Vector(v) for v in o.bound_box]
   out[key].append({'name':o.name,'type':o.type,'min':[round(min(p[i] for p in pts),5) for i in range(3)],'max':[round(max(p[i] for p in pts),5) for i in range(3)],'dims':[round(x,5) for x in o.dimensions]})
print('R18_CABLE_AND_ORIENTATION_AUDIT',json.dumps(out,ensure_ascii=False))
