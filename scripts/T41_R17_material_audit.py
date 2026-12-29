# T41 R17 Phase 1 - read-only material graph and tangent diagnostics.
# Opens R16, inspects Blender node connections and exported GLB material bindings.
# No model save, no geometry/material changes.
import bpy, os, json, struct, hashlib, collections

ROOT=r'D:\software\blender\projects'
MODEL=os.path.join(ROOT,'models','T41_white_terminal_detail_r16.blend')
FULL=os.path.join(ROOT,'exports','T41_suizhonggang_full_station_r16.glb')
ROBOT=os.path.join(ROOT,'exports','T41_white_terminal_robot_r16.glb')
OUT=os.path.join(ROOT,'reports')
JSON_OUT=os.path.join(OUT,'T41_R17_material_audit.json')
MD_OUT=os.path.join(OUT,'T41_R17_material_audit.md')
os.makedirs(OUT,exist_ok=True)

def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def glb_json(path):
    with open(path,'rb') as f:
        head=f.read(12)
        assert head[:4]==b'glTF'
        version,total=struct.unpack('<II',head[4:12])
        assert version==2 and total==os.path.getsize(path)
        n,kind=struct.unpack('<II',f.read(8))
        assert kind==0x4E4F534A
        return json.loads(f.read(n).decode('utf-8'))

assert os.path.exists(MODEL) and os.path.exists(FULL) and os.path.exists(ROBOT)
bpy.ops.wm.open_mainfile(filepath=MODEL)
assert bpy.app.version_string.startswith('5.3')

def upstream_images(node):
    found=set()
    todo=[node]
    visited=set()
    while todo:
        cur=todo.pop()
        if cur.name in visited:continue
        visited.add(cur.name)
        if cur.type=='TEX_IMAGE':
            found.add(cur.name)
        for inp in cur.inputs:
            if inp.is_linked:
                for link in inp.links:todo.append(link.from_node)
    return found

materials=[]
for mat in sorted(bpy.data.materials,key=lambda m:m.name):
    if not mat.use_nodes or not mat.node_tree:continue
    nodes=mat.node_tree.nodes
    tex_nodes=[n for n in nodes if n.type=='TEX_IMAGE']
    principled=[n for n in nodes if n.type=='BSDF_PRINCIPLED']
    image_usage=collections.defaultdict(list)
    principled_inputs=[]
    for bsdf in principled:
        for sock in bsdf.inputs:
            if not sock.is_linked:continue
            for link in sock.links:
                for tex_name in upstream_images(link.from_node):
                    image_usage[tex_name].append(bsdf.name+'.'+sock.name)
                    principled_inputs.append(bsdf.name+'.'+sock.name)
    images=[]
    for node in tex_nodes:
        img=node.image
        images.append({
          'node':node.name,
          'image':img.name if img else None,
          'filepath':img.filepath if img else None,
          'packed':bool(img and img.packed_file),
          'colorspace':img.colorspace_settings.name if img else None,
          'alpha_mode':img.alpha_mode if img else None,
          'reachable_principled_inputs':sorted(set(image_usage.get(node.name,[]))),
          'linked_outputs':[l.to_node.name+'.'+l.to_socket.name for l in node.outputs for l in l.links]
        })
    if tex_nodes or principled:
        materials.append({
          'name':mat.name,
          'image_node_count':len(tex_nodes),
          'principled_count':len(principled),
          'images':images,
          'unconnected_image_nodes':[x['node'] for x in images if not x['reachable_principled_inputs'] and not x['linked_outputs']],
          'multi_image':len(tex_nodes)>1
        })

# UV/tangent diagnostic. Test only the eight screw meshes implicated by the exporter warning.
mesh_diag=[]
mesh_uv_summary={'mesh_objects':0,'with_uv':0,'without_uv':0,'robot_meshes':0,'robot_without_uv':0}
robot_collection=bpy.data.collections.get('T41_WHITE_TERMINAL')
robot_names=set(o.name for o in robot_collection.objects) if robot_collection else set()
for obj in sorted(bpy.data.objects,key=lambda o:o.name):
    if obj.type!='MESH':continue
    me=obj.data
    uv_count=len(me.uv_layers)
    mesh_uv_summary['mesh_objects']+=1
    mesh_uv_summary['with_uv' if uv_count else 'without_uv']+=1
    if obj.name in robot_names:
        mesh_uv_summary['robot_meshes']+=1
        if not uv_count:mesh_uv_summary['robot_without_uv']+=1
    if 'screw' in obj.name.lower():
        uv=me.uv_layers.active if uv_count else None
        zero_uv_faces=0
        if uv:
            for poly in me.polygons:
                coords=[uv.data[i].uv for i in poly.loop_indices]
                area=0.0
                for j in range(len(coords)):
                    a=coords[j];b=coords[(j+1)%len(coords)]
                    area+=a.x*b.y-b.x*a.y
                if abs(area)*0.5<1e-12:zero_uv_faces+=1
        zero_geom_faces=sum(1 for p in me.polygons if p.area<1e-12)
        tangent_test='not_run'
        tangent_error=None
        try:
            if not uv:raise RuntimeError('missing UV layer')
            me.calc_tangents(uvmap=uv.name)
            tangent_test='success'
            me.free_tangents()
        except Exception as e:
            tangent_test='failed'
            tangent_error=str(e)
        mesh_diag.append({
          'object':obj.name,'mesh':me.name,'uv_layers':uv_count,
          'vertices':len(me.vertices),'loops':len(me.loops),'polygons':len(me.polygons),
          'materials':[m.name if m else None for m in me.materials],
          'zero_uv_area_faces':zero_uv_faces,'zero_geometry_area_faces':zero_geom_faces,
          'tangent_test':tangent_test,'tangent_error':tangent_error
        })

glb_results={}
for label,path in [('full_station',FULL),('robot',ROBOT)]:
    data=glb_json(path)
    images=data.get('images',[])
    textures=data.get('textures',[])
    bindings=[]
    for m in data.get('materials',[]):
        pbr=m.get('pbrMetallicRoughness',{})
        fields={}
        for key in ('baseColorTexture','metallicRoughnessTexture'):
            if key in pbr:
                ti=pbr[key]['index']; tex=textures[ti]
                si=tex.get('source')
                fields[key]={'texture_index':ti,'image_index':si,'image':images[si].get('name') if si is not None else None}
        for key in ('normalTexture','occlusionTexture','emissiveTexture'):
            if key in m:
                ti=m[key]['index']; tex=textures[ti]; si=tex.get('source')
                fields[key]={'texture_index':ti,'image_index':si,'image':images[si].get('name') if si is not None else None}
        bindings.append({'name':m.get('name'),'alphaMode':m.get('alphaMode','OPAQUE'),'doubleSided':m.get('doubleSided',False),'bindings':fields})
    glb_results[label]={
      'path':path,'bytes':os.path.getsize(path),'sha256':sha(path),
      'material_count':len(data.get('materials',[])),
      'texture_count':len(textures),'image_count':len(images),
      'materials_with_base_color_texture':sum(1 for x in bindings if 'baseColorTexture' in x['bindings']),
      'materials_with_normal_texture':sum(1 for x in bindings if 'normalTexture' in x['bindings']),
      'materials':bindings
    }

multi=[m for m in materials if m['multi_image']]
unused=[{'material':m['name'],'nodes':m['unconnected_image_nodes']} for m in materials if m['unconnected_image_nodes']]
summary={
 'batch':'T41_R17_PHASE1_READ_ONLY_MATERIAL_AUDIT',
 'blender_version':bpy.app.version_string,
 'model':{'path':MODEL,'bytes':os.path.getsize(MODEL),'sha256':sha(MODEL)},
 'scene':{'objects':len(bpy.context.scene.objects),'materials':len(bpy.data.materials)},
 'blender_materials_inspected':len(materials),
 'total_image_texture_nodes':sum(m['image_node_count'] for m in materials),
 'materials_with_image_nodes':[m for m in materials if m['image_node_count']>0],
 'multi_image_material_count':len(multi),
 'multi_image_materials':multi,
 'materials_with_unconnected_image_nodes':unused,
 'uv_mesh_summary':mesh_uv_summary,
 'screw_tangent_diagnostics':mesh_diag,
 'glb':glb_results,
 'mutations':{'model_saved':False,'geometry_changed':False,'materials_changed':False},
 'next_phase':'Select only confirmed broken material graphs for isolated correction in R17b; retain R16 as immutable baseline.'
}
with open(JSON_OUT,'w',encoding='utf-8') as f:json.dump(summary,f,ensure_ascii=False,indent=2)
lines=[
 '# T41 R17 材质/纹理只读审计',
 '',
 '- 本阶段只读打开 R16；未保存 Blend、未改几何、未改材质。',
 '- Blender：'+bpy.app.version_string,
 '- R16 SHA-256：'+summary['model']['sha256'],
 '- 检查材质节点数：'+str(len(materials)),
 '- 多图像节点材质数：'+str(len(multi)),
 '- 存在未连接图像节点的材质数：'+str(len(unused)),
 '- UV/切线风险候选网格数：'+str(len(mesh_diag)),
 '',
 '## 多图像节点材质',
 ''
]
for m in multi:
    lines.append('### '+m['name'])
    for im in m['images']:
        lines.append('- '+str(im['node'])+' → '+str(im['image'])+'；colorspace='+str(im['colorspace'])+'；packed='+str(im['packed'])+'；shader inputs='+(', '.join(im['reachable_principled_inputs']) or '无'))
    if m['unconnected_image_nodes']:lines.append('- 未连接节点：'+', '.join(m['unconnected_image_nodes']))
    lines.append('')
lines += ['## Blender 图像纹理节点','']
for m in [x for x in materials if x['image_node_count']>0]:
    lines.append('- '+m['name']+': '+str(m['image_node_count'])+' image nodes')
    for im in m['images']:
        lines.append('  - '+str(im['node'])+' → '+str(im['image'])+'; shader inputs='+(', '.join(im['reachable_principled_inputs']) or 'none'))
lines += ['','## GLB 导出绑定概况','']
for k,v in glb_results.items():
    lines.append('- '+k+': materials='+str(v['material_count'])+', textures='+str(v['texture_count'])+', images='+str(v['image_count'])+', baseColorTexture materials='+str(v['materials_with_base_color_texture'])+', normalTexture materials='+str(v['materials_with_normal_texture']))
lines += ['','## UV/切线候选','']
for x in mesh_diag:
    lines.append('- '+x['object']+' / '+x['mesh']+'：UV='+str(x['uv_layers'])+', polygons='+str(x['polygons'])+', zero UV area='+str(x['zero_uv_area_faces'])+', tangent test='+x['tangent_test']+', error='+str(x['tangent_error']))
lines += ['','## 下一步','',summary['next_phase']]
with open(MD_OUT,'w',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
print('R17_PHASE1_AUDIT_COMPLETE')
print(json.dumps({
 'json':JSON_OUT,'markdown':MD_OUT,
 'model_sha256':summary['model']['sha256'],
 'blender_materials_inspected':len(materials),
 'multi_image_material_count':len(multi),
 'unconnected_image_material_count':len(unused),
 'image_texture_node_count':sum(m['image_node_count'] for m in materials),
 'materials_with_images':len([m for m in materials if m['image_node_count']>0]),
 'uv_mesh_summary':mesh_uv_summary,
 'screw_tangent_diagnostics':mesh_diag,
 'glb':{k:{x:v[x] for x in ('material_count','texture_count','image_count','materials_with_base_color_texture','materials_with_normal_texture')} for k,v in glb_results.items()}
},ensure_ascii=False))
