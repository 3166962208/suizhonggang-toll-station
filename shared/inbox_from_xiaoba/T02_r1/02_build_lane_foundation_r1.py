"""T02 r1: single-lane architectural foundation. All dimensions provisional, metres."""
import bpy, math, json
from mathutils import Vector
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
MODELS=ROOT/'models'; RENDERS=ROOT/'renders'; LOGS=ROOT/'logs'
for p in (MODELS,RENDERS,LOGS): p.mkdir(exist_ok=True)
P=dict(lane_width=3.5,island_width=1.5,island_length=22.0,island_height=0.25,
       road_width=13.0,road_length=42.0,canopy_width=10.0,canopy_depth=13.0,
       truss_bottom=5.9,truss_depth=0.85,walkway_floor=5.25,walkway_y=9.6)
X=(P['lane_width']+P['island_width'])/2
Z=P['truss_bottom']; TOP=Z+P['truss_depth']; RZ=TOP+.20
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene; scene.unit_settings.system='METRIC'; scene.unit_settings.length_unit='METERS'

def col(name):
    c=bpy.data.collections.new(name); scene.collection.children.link(c); return c
C={k:col(v) for k,v in {'road':'01_Road','island':'02_Traffic_Islands','column':'03_Columns','truss':'04_Steel_Trusses','roof':'05_Roof','walk':'06_Maintenance_Walkway','light':'07_Lighting','camera':'08_Cameras'}.items()}

def mat(name,color,rough=.5,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; return m

def concrete(name,low,high,scale):
    m=mat(name,high,.87); n=m.node_tree.nodes; l=m.node_tree.links; p=n.get('Principled BSDF')
    t=n.new('ShaderNodeTexCoord'); a=n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=scale; a.inputs['Detail'].default_value=3
    l.new(t.outputs['Object'],a.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.12; r.color_ramp.elements[0].color=(*low,1); r.color_ramp.elements[1].position=.88; r.color_ramp.elements[1].color=(*high,1)
    l.new(a.outputs['Fac'],r.inputs['Fac']); l.new(r.outputs['Color'],p.inputs['Base Color'])
    b=n.new('ShaderNodeTexNoise'); b.inputs['Scale'].default_value=95; b.inputs['Detail'].default_value=2; l.new(t.outputs['Object'],b.inputs['Vector'])
    bump=n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.24; bump.inputs['Distance'].default_value=.003; l.new(b.outputs['Fac'],bump.inputs['Height']); l.new(bump.outputs['Normal'],p.inputs['Normal']); return m
M={'road':concrete('Concrete_Pavement',(.29,.30,.30),(.47,.47,.45),1.8), 'island':concrete('Concrete_Island',(.27,.27,.25),(.51,.50,.47),6), 'seam':mat('Expansion_Joint',(.10,.105,.105),.92), 'red':mat('Curb_Safety_Red',(.48,.031,.025),.57), 'black':mat('Curb_Black',(.027,.029,.031),.68), 'white':mat('Worn_White_Paint',(.78,.79,.76),.78), 'yellow':mat('Road_Ochre_Paint',(.77,.38,.035),.78), 'steel':mat('Galvanized_Steel',(.37,.40,.42),.40,.72), 'column':mat('Silver_Gray_Column_Panel',(.62,.64,.65),.38,.35), 'roof':mat('Silver_Gray_Roof_Panel',(.69,.71,.73),.43,.32), 'panel_seam':mat('Panel_Seam',(.30,.32,.33),.50,.40), 'walk':mat('Walkway_Galvanized_Deck',(.25,.28,.30),.58,.55), 'earth':concrete('Shoulder_Dry_Earth',(.12,.105,.075),(.23,.20,.15),1.4)}

def mesh(name,verts,faces,materials,group):
    me=bpy.data.meshes.new(name+'_Mesh'); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); C[group].objects.link(ob)
    for material in materials: me.materials.append(material)
    return ob

def bevel(ob,r):
    if r:
        mod=ob.modifiers.new('Edge_Radius','BEVEL'); mod.width=r; mod.segments=2
        mod=ob.modifiers.new('Weighted_Corner_Normals','WEIGHTED_NORMAL'); mod.keep_sharp=True
    return ob

# Direct mesh primitives avoid repeated dependency-graph evaluation.
BOXF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(name,loc,dims,m,g,r=0):
    a,b,c=(v/2 for v in dims)
    v=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
    ob=mesh(name,v,BOXF,[M[m]],g); ob.location=loc; return bevel(ob,r)

def tube_mesh(a,b,r,n=10):
    a,b=Vector(a),Vector(b); d=b-a
    if d.length<1e-7: return [],[]
    q=d.to_track_quat('Z','Y'); v=[]
    for base in (a,b):
        for i in range(n):
            th=2*math.pi*i/n; v.append(tuple(base+q@Vector((r*math.cos(th),r*math.sin(th),0))))
    f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))]; return v,f

def tubes(name,segments,m,g,n=10):
    vs=[]; fs=[]
    for a,b,r in segments:
        v,f=tube_mesh(a,b,r,n); base=len(vs); vs.extend(v); fs.extend(tuple(base+i for i in face) for face in f)
    ob=mesh(name,vs,fs,[M[m]],g)
    for face in ob.data.polygons: face.use_smooth=(len(face.vertices)==4)
    return ob

def stripe(name,a,b,w,m):
    ax,ay=a; bx,by=b; ob=box(name,((ax+bx)/2,(ay+by)/2,.006),(math.hypot(bx-ax,by-ay),w,.004),m,'road'); ob.rotation_euler.z=math.atan2(by-ay,bx-ax)

# Road and surrounding shoulders (crop, not a complete plaza).
box('Road_Main_Concrete',(0,0,-.15),(P['road_width'],P['road_length'],.30),'road','road')
for side in (-1,1): box(f'Shoulder_{side}',(side*9.25,0,-.23),(5.5,42,.30),'earth','road')
for y in range(-20,21,5): box(f'Joint_Y_{y}',(0,y,.001),(13,.013,.002),'seam','road')
for x in (-4.4,0,4.4): box(f'Joint_X_{x}',(x,0,.001),(.013,42,.002),'seam','road')
for x in (-1.69,1.69):
    for y in (-19,-15,-12,12,15,19): box(f'White_Dash_{x}_{y}',(x,y,.004),(.12,2.2,.004),'white','road')
for i,y in enumerate((-18,-16.4,-14.8)):
    stripe(f'Chevron_{i}_L',(-1.15,y),(0,y+.70),.14,'yellow'); stripe(f'Chevron_{i}_R',(0,y+.70),(1.15,y),.14,'yellow')

# Rounded islands, segmented red/black vertical curb and concrete top.
def island(name,x):
    r=P['island_width']/2; end=P['island_length']/2-r; h=P['island_height']; pts=[]
    for i in range(19):
        a=math.pi*i/18; pts.append((x+r*math.cos(a),end+r*math.sin(a)))
    for i in range(19):
        a=math.pi+math.pi*i/18; pts.append((x+r*math.cos(a),-end+r*math.sin(a)))
    boundary=[]
    for i,a in enumerate(pts):
        b=pts[(i+1)%len(pts)]; k=max(1,math.ceil(math.dist(a,b)/.48))
        for j in range(k): boundary.append((a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k))
    n=len(boundary); v=[(a,b,.001) for a,b in boundary]+[(a,b,h) for a,b in boundary]
    f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,2*n)),tuple(reversed(range(n)))]
    ob=mesh(name,v,f,[M['red'],M['black'],M['island']],'island'); dist=0
    for i in range(n):
        length=math.dist(boundary[i],boundary[(i+1)%n]); ob.data.polygons[i].material_index=int((dist+length/2)/.64)%2; dist+=length
    ob.data.polygons[n].material_index=2; ob.data.polygons[n+1].material_index=2; bevel(ob,.014)
for side,x in [('L',-X),('R',X)]: island('Island_'+side,x)

# Clad columns, connected to lower chord nodes, base and fasteners.
for side,x in [('L',-X),('R',X)]:
    box(f'Column_{side}_Footing',(x,0,.37),(.94,.94,.24),'island','column',.018)
    box(f'Column_{side}_BasePlate',(x,0,.525),(.76,.76,.07),'steel','column',.008)
    for u in (-.30,.30):
        for v in (-.30,.30): tubes(f'Column_{side}_Bolt_{u}_{v}',[((x+u,v,.55),(x+u,v,.62),.035)],'steel','column',6)
    count=7; a=.56; h=(Z-a)/count
    for i in range(count): box(f'Column_{side}_Cladding_{i:02d}',(x,0,a+(i+.5)*h),(.60,.60,h-.006),'column','column',.004)
    box(f'Column_{side}_Head',(x,0,Z),(.72,.72,.12),'steel','column',.008)

# Double-layer pyramid space frame. Lower nodes centred in upper grid cells.
xs=[-5,-3.75,-1.25,1.25,3.75,5]; ys=[-6.5,-4.5,-2.5,-1.1,1.1,2.5,4.5,6.5]
xc=[(a+b)/2 for a,b in zip(xs,xs[1:])]; yc=[(a+b)/2 for a,b in zip(ys,ys[1:])]
def grid_segments(xs,ys,z,r):
    return [((a,y,z),(b,y,z),r) for y in ys for a,b in zip(xs,xs[1:])]+[((x,a,z),(x,b,z),r) for x in xs for a,b in zip(ys,ys[1:])]
tubes('Truss_Upper_Chords',grid_segments(xs,ys,TOP,.047),'steel','truss')
tubes('Truss_Lower_Chords',grid_segments(xc,yc,Z,.048),'steel','truss')
web=[]
for i,x in enumerate(xc):
    for j,y in enumerate(yc):
        for a in (xs[i],xs[i+1]):
            for b in (ys[j],ys[j+1]): web.append(((x,y,Z),(a,b,TOP),.032))
tubes('Truss_Diagonal_Webs',web,'steel','truss')
joints=[]
for xx,yy,zz in [(x,y,TOP) for x in xs for y in ys]+[(x,y,Z) for x in xc for y in yc]:
    joints.append(((xx,yy,zz-.045),(xx,yy,zz+.045),.069))
tubes('Truss_Node_Connectors',joints,'steel','truss',12)

# Roof panels and front/rear fascia, thin red lower trim.
box('Roof_Deck',(0,0,RZ),(10.24,13.24,.16),'roof','roof',.010)
for i in range(21): box(f'Roof_Standing_Seam_{i:02d}',(-5+i*.50,0,RZ+.093),(.022,13.19,.026),'roof','roof',.003)
for side,y in [('Front',-6.60),('Rear',6.60)]:
    for i in range(14):
        w=10.24/14; box(f'Fascia_{side}_{i:02d}',(-5.12+(i+.5)*w,y,RZ-.08),(w-.007,.12,.49),'roof','roof',.003)
    box(f'Red_Trim_{side}',(0,y+(-.07 if y<0 else .07),RZ-.273),(10.24,.036,.056),'red','roof',.002)
for side,x in [('L',-5.12),('R',5.12)]: box(f'Roof_Side_Edge_{side}',(x,0,RZ-.08),(.08,13.15,.42),'roof','roof',.005)

# Elevated maintenance walkway behind canopy. Stair is along island.
wy=P['walkway_y']; wz=P['walkway_floor']; box('Walkway_Deck',(0,wy,wz),(10.0,1.18,.14),'walk','walk',.008)
for side,x in [('L',-X),('R',X)]:
    box(f'Walkway_Column_{side}',(x,wy,(wz+.25)/2),(.21,.23,wz-.25),'steel','walk',.006)
    box(f'Walkway_Foot_{side}',(x,wy,.30),(.42,.42,.10),'steel','walk',.006)
rail=[]
for y in (wy-.56,wy+.56):
    spans=[(-5,5)] if y>wy else [(-5,X-.48),(X+.48,5)]
    for a,b in spans:
        for z in (wz+.16,wz+.61,wz+1.10): rail.append(((a,y,z),(b,y,z),.018 if z<wz+1 else .026))
        k=math.ceil((b-a)/.40)
        for i in range(k+1):
            x=a+(b-a)*i/k; rail.append(((x,y,wz+.08),(x,y,wz+1.10),.018))
tubes('Walkway_Rails',rail,'steel','walk')
start=1.15; end=wy-.59; z0=.25; z1=wz+.07; steps=26; run=(end-start)/steps; rise=(z1-z0)/steps
for i in range(steps): box(f'Stair_Tread_{i+1:02d}',(X,start+(i+.5)*run,z0+(i+1)*rise-.023),(.86,run-.008,.046),'walk','walk',.004)
for side,x in [('L',X-.46),('R',X+.46)]:
    seg=[((x,start,z0-.035),(x,end,z1-.035),.064),((x,start,z0+1.0),(x,end,z1+1.0),.026),((x,start,z0+.50),(x,end,z1+.50),.020)]
    for i in range(0,steps+1,3):
        y=start+i*run; z=z0+i*rise; seg.append(((x,y,z),(x,y,z+1.0),.019))
    tubes(f'Stair_Stringer_Handrail_{side}',seg,'steel','walk')

# Lighting: neutral overcast, no photographic background compositing.
def move(ob,g):
    for c in list(ob.users_collection): c.objects.unlink(ob)
    C[g].objects.link(ob)
def aim(ob,target): ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
scene.world=bpy.data.worlds.new('Overcast_Daylight'); scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value=(.78,.83,.91,1); bg.inputs['Strength'].default_value=.70
bpy.ops.object.light_add(type='SUN'); sun=bpy.context.object; sun.name='Diffuse_Sun'; sun.data.energy=.52; sun.data.angle=math.radians(22); sun.rotation_euler=(math.radians(25),math.radians(-20),math.radians(-25)); move(sun,'light')
bpy.ops.object.camera_add(location=(8.8,-19.5,6.0)); cam=bpy.context.object; cam.name='Foundation_Review'; cam.data.lens=35; cam.data.clip_end=150; aim(cam,(0,1,2.9)); move(cam,'camera'); scene.camera=cam
bpy.ops.object.camera_add(location=(0,-19.5,1.85)); cam2=bpy.context.object; cam2.name='Lane_Driver_Review'; cam2.data.lens=30; aim(cam2,(0,1.5,3.0)); move(cam2,'camera')
scene.camera=cam
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=12; scene.cycles.use_denoising=True; scene.cycles.max_bounces=5; scene.cycles.diffuse_bounces=2; scene.cycles.glossy_bounces=2
scene.render.threads_mode='FIXED'; scene.render.threads=2
scene.render.resolution_x=720; scene.render.resolution_y=480; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.filepath=str(RENDERS/'T02_foundation_preview.png'); scene.render.film_transparent=False; scene.view_settings.view_transform='AgX'
scene['project']='Suizhonggang Toll Station'; scene['stage']='T02 r1 foundation'; scene['dimension_status']='Provisional photo-based estimates; NOT construction drawings'; scene['parameters_m']=json.dumps(P,ensure_ascii=False)
report={'stage':'T02_r1','parameters_m':P,'objects':len(scene.objects),'mesh_objects':sum(o.type=='MESH' for o in scene.objects),'base_vertices':sum(len(o.data.vertices) for o in scene.objects if o.type=='MESH'),'dimension_status':'provisional, no surveyed dimensions'}
(LOGS/'T02_geometry.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(MODELS/'T02_lane_foundation.blend')); print('MODEL SAVED',json.dumps(report),flush=True)
print('RENDER START',flush=True); bpy.ops.render.render(write_still=True); print('T02 COMPLETED',flush=True)
