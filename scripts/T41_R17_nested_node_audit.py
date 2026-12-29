# Read-only recursive audit of nested shader groups.
import bpy,json,os
path=r'D:\software\blender\projects\models\T41_white_terminal_detail_r16.blend'
out=r'D:\software\blender\projects\reports\T41_R17_nested_node_audit.json'
bpy.ops.wm.open_mainfile(filepath=path)
def collect(tree,prefix,stack):
    if tree is None or tree.name in stack:return []
    result=[]
    next_stack=stack+(tree.name,)
    for n in tree.nodes:
        loc=prefix+'/'+n.name
        if n.type=='TEX_IMAGE':
            result.append({'node_path':loc,'node':n.name,'image':n.image.name if n.image else None,
                           'colorspace':n.image.colorspace_settings.name if n.image else None,
                           'packed':bool(n.image and n.image.packed_file)})
        elif n.type=='GROUP' and n.node_tree:
            result.extend(collect(n.node_tree,loc,next_stack))
    return result
items=[]
for m in sorted(bpy.data.materials,key=lambda x:x.name):
    if not m.use_nodes or not m.node_tree:continue
    imgs=collect(m.node_tree,m.name,())
    if imgs:
        items.append({'material':m.name,'image_node_count_recursive':len(imgs),
                      'image_nodes':imgs,
                      'top_level_groups':[n.name+' -> '+n.node_tree.name for n in m.node_tree.nodes if n.type=='GROUP' and n.node_tree]})
multi=[m for m in items if m['image_node_count_recursive']>1]
obj_map={}
for obj in bpy.data.objects:
    if obj.type!='MESH':continue
    names=[s.material.name for s in obj.material_slots if s.material]
    for m in multi:
        if m['material'] in names:obj_map.setdefault(m['material'],[]).append(obj.name)
for m in multi:m['objects_using_material']=sorted(obj_map.get(m['material'],[]))
summary={'materials_with_recursive_image_nodes':len(items),'total_recursive_image_nodes':sum(m['image_node_count_recursive'] for m in items),
         'multi_image_material_count':len(multi),'multi_image_materials':multi}
with open(out,'w',encoding='utf-8') as f:json.dump(summary,f,ensure_ascii=False,indent=2)
print('R17_NESTED_NODE_AUDIT',json.dumps(summary,ensure_ascii=False))
