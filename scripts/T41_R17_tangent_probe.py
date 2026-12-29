# Read-only test: can a Triangulate modifier make the eight screw meshes tangent-safe?
import bpy,json
path=r'D:\software\blender\projects\models\T41_white_terminal_detail_r16.blend'
bpy.ops.wm.open_mainfile(filepath=path)
results=[]
for obj in sorted(bpy.data.objects,key=lambda o:o.name):
    if obj.type!='MESH' or 'screw' not in obj.name.lower():continue
    mod=obj.modifiers.new(name='R17_TEMP_TANGENT_TRIANGULATE_TEST',type='TRIANGULATE')
    mod.quad_method='BEAUTY'
    mod.ngon_method='BEAUTY'
    mod.min_vertices=5
    depsgraph=bpy.context.evaluated_depsgraph_get()
    evaluated=obj.evaluated_get(depsgraph)
    mesh=evaluated.to_mesh()
    result={'object':obj.name,'source_polygons':len(obj.data.polygons),'evaluated_polygons':len(mesh.polygons)}
    try:
        uv=mesh.uv_layers.active
        mesh.calc_tangents(uvmap=uv.name if uv else None)
        result['tangent_test']='success'
        mesh.free_tangents()
    except Exception as e:
        result['tangent_test']='failed'
        result['error']=str(e)
    evaluated.to_mesh_clear()
    obj.modifiers.remove(mod)
    results.append(result)
print('R17_TRIANGULATE_PROBE',json.dumps(results,ensure_ascii=False))
assert len(results)==8 and all(x['tangent_test']=='success' for x in results)
