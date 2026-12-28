from pathlib import Path
from mathutils import Vector
import bpy, hashlib, json, math
from math import pi, sin, cos

BASE = Path("D:/software/blender/projects/T38_r4c3_canopy_roof_expanded.blend")
ROOT = BASE.parent
OUT = ROOT / "models" / "V02A_booth_realism.blend"
IMG = ROOT / "renders" / "V02A"
EXPECTED = "cc7db6f910c72f9a3dd95280bf78ac79ab253e0387c840d002e82270088106c1"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
if Path(bpy.data.filepath).resolve() != BASE.resolve() or sha(BASE) != EXPECTED:
    raise RuntimeError("Wrong baseline")
s = bpy.context.scene
if len(s.objects) != 784 or sum(o.type=="MESH" for o in s.objects)!=745:
    raise RuntimeError("Unexpected baseline inventory")
if OUT.exists(): raise RuntimeError("Output exists; do not overwrite")
OUT.parent.mkdir(parents=True,exist_ok=True)
IMG.mkdir(parents=True,exist_ok=True)
bpy.context.view_layer.update()

def bounds(o):
    p=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [[min(v[i] for v in p) for i in range(3)],[max(v[i] for v in p) for i in range(3)]]

required=("Booth_Blue_Plinth","Booth_Floor","Booth_Interior_Desk","Booth_Service_Glass",
          "Booth_Front_Glass","Booth_Roof_Cap","Road_Main_Concrete")
for n in required:
    if not bpy.data.objects.get(n): raise RuntimeError("Missing "+n)
old=bounds(bpy.data.objects["Booth_Front_Glass"])
if abs(old[0][1]+4.381)>.03 or abs(old[0][0]+2.8)>.03:
    raise RuntimeError("Unexpected booth transform")
road=bpy.data.objects["Road_Main_Concrete"]
rb=bounds(road)

# Entirely self-generated materials. Noise is world-scale (Texture Coordinate/Object
# from a unit-transform empty) rather than stretched per cube.
col=bpy.data.collections.new("V02A_Booth_and_Context")
s.collection.children.link(col)
ref=bpy.data.objects.new("V02A_Meter_Coordinates",None); col.objects.link(ref)

def material(name,color,rough=.4,metal=0,trans=0,coat=0):
    m=bpy.data.materials.new("V02A_"+name); m.use_nodes=True
    b=m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value=(*color,1)
    b.inputs["Roughness"].default_value=rough
    b.inputs["Metallic"].default_value=metal
    b.inputs["Transmission Weight"].default_value=trans
    b.inputs["IOR"].default_value=1.46
    b.inputs["Coat Weight"].default_value=coat
    m.diffuse_color=(*color,1)
    return m

def textured(name,low,high,rough,scale,bump_strength,bump_dist,metal=0,grain_scale=115):
    m=material(name,low,rough,metal)
    ns=m.node_tree.nodes; l=m.node_tree.links; bs=ns.get("Principled BSDF")
    tc=ns.new("ShaderNodeTexCoord"); tc.object=ref
    coarse=ns.new("ShaderNodeTexNoise"); coarse.inputs["Scale"].default_value=scale
    coarse.inputs["Detail"].default_value=4; coarse.inputs["Roughness"].default_value=.7
    l.new(tc.outputs["Object"],coarse.inputs["Vector"])
    ramp=ns.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=.22; ramp.color_ramp.elements[0].color=(*low,1)
    ramp.color_ramp.elements[1].position=.80; ramp.color_ramp.elements[1].color=(*high,1)
    l.new(coarse.outputs["Fac"],ramp.inputs["Fac"]); l.new(ramp.outputs["Color"],bs.inputs["Base Color"])
    grain=ns.new("ShaderNodeTexNoise"); grain.inputs["Scale"].default_value=grain_scale
    grain.inputs["Detail"].default_value=2; l.new(tc.outputs["Object"],grain.inputs["Vector"])
    bump=ns.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=bump_strength
    bump.inputs["Distance"].default_value=bump_dist
    l.new(grain.outputs["Fac"],bump.inputs["Height"]); l.new(bump.outputs["Normal"],bs.inputs["Normal"])
    return m

blue=material("Cobalt_Enamel",(.018,.045,.23),.26,.16,coat=.35)
blue_edge=material("Blue_Edge",(.009,.025,.105),.33,.12,coat=.2)
steel=textured("Satin_Stainless",(.32,.34,.36),(.48,.50,.52),.27,3,.12,.00012,.82,450)
panel=material("Warm_Silver_Panel",(.46,.48,.48),.37,.46,coat=.1)
glass=material("Clear_Glazing",(.88,.94,.97),.075,0,1)
rubber=material("EPDM",(.015,.019,.022),.65)
black=material("Powdercoat_Black",(.019,.022,.026),.29,.28,coat=.25)
yellow=material("Safety_Yellow",(.78,.42,.016),.31,.10,coat=.23)
white=material("Sign_White",(.82,.85,.86),.35)
concrete=textured("Concrete_MeterScale",(.19,.19,.18),(.39,.38,.35),.83,2.8,.30,.0018,grain_scale=95)
earth=textured("Dry_Field",(.055,.069,.028),(.17,.15,.074),.92,.20,.25,.03,grain_scale=6)

def move_collection(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
def box(n,loc,dim,mat,bevel=.008):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name="V02A_"+n
    o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        b=o.modifiers.new("Manufactured_Edges","BEVEL")
        b.width=min(bevel,min(dim)*.25); b.segments=3
        b=o.modifiers.new("Weighted_Normals","WEIGHTED_NORMAL")
    move_collection(o)
    return o

# Replace only the external booth shell; retain the original booth base, floor,
# operator workstation, card reader/intercom and counter accessories.
keep={"Booth_Blue_Plinth","Booth_Floor","Booth_Interior_Desk","Booth_Interior_Monitor",
      "Booth_Service_Counter"}
remove=[]
for o in list(s.objects):
    if o.type=="MESH" and ((o.name.startswith("Booth_") and o.name not in keep)
            or o.name.startswith("T06_Service_Frame_") or o.name.startswith("T08_Window_")):
        remove.append(o.name); bpy.data.objects.remove(o,do_unlink=True)
if len(remove)<25: raise RuntimeError("Unexpected booth shell inventory")
for n,mat in [("Booth_Blue_Plinth",blue),("Booth_Service_Counter",steel)]:
    o=bpy.data.objects[n]; o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat)

# Booth footprint follows the existing 1.5 m island; dimensions estimated from photo.
xc,yc=-2.5,-3.5
xl,xr=-3.06,-1.94
yf,yr=-4.36,-2.64
zbase,ztop=.67,2.76
# Each side: lower cladding, a large glazed opening, metal perimeter and top cap.
# Axis "Y" = frontage, normal along Y. Axis "X" = service/rear longitudinal faces.
def wall(label,axis,fixed,lo,hi,sill,top,subdivide=True):
    span=hi-lo; mid=(lo+hi)/2
    def piece(name,u,z,w,h,depth,mat,offset=0,bevel=.004):
        if axis=="Y": loc=(u,fixed+offset,z); d=(w,depth,h)
        else: loc=(fixed+offset,u,z); d=(depth,w,h)
        return box(label+"_"+name,loc,d,mat,bevel)
    outward=(-1 if (axis=="Y" and fixed<yc) or (axis=="X" and fixed<xc) else 1)
    piece("Lower",mid,(zbase+sill)/2,span,sill-zbase,.065,panel)
    piece("BlueKick",mid,.83,span,.29,.035,blue,outward*.043)
    piece("Upper",mid,(top+ztop)/2,span,ztop-top,.065,blue)
    f=.048
    for u in (lo+f/2,hi-f/2):
        piece("Jamb_"+str(round(u,3)),u,(sill+top)/2,f,top-sill,.077,steel)
    for z in (sill+f/2,top-f/2):
        piece("Rail_"+str(round(z,3)),mid,z,span-2*f,f,.077,steel)
    edges=[lo+f,hi-f]
    if subdivide:
        piece("Mullion",mid,(sill+top)/2,.037,top-sill-2*f,.066,steel)
        edges=[lo+f,mid-.019,mid+.019,hi-f]
    for i in range(0,len(edges),2):
        a,b=edges[i:i+2]
        piece("Gasket_"+str(i), (a+b)/2,(sill+top)/2,b-a,top-sill-2*f,.028,rubber,bevel=.002)
        # Gasket is a perimeter, not an opaque sheet: replace last solid with four strips.
        gasket=bpy.data.objects["V02A_"+label+"_Gasket_"+str(i)]
        bpy.data.objects.remove(gasket,do_unlink=True)
        for u in (a+.006,b-.006):
            piece("Seal_"+str(i)+"_"+str(round(u,3)),u,(sill+top)/2,.012,top-sill-2*f,.021,rubber,bevel=.001)
        for z in (sill+f+.006,top-f-.006):
            piece("SealH_"+str(i)+"_"+str(round(z,3)),(a+b)/2,z,b-a-.024,.012,.021,rubber,bevel=.001)
        piece("Glass_"+str(i),(a+b)/2,(sill+top)/2,b-a-.024,top-sill-2*f-.024,.008,glass,bevel=.001)
wall("Front","Y",yf,xl,xr,1.18,2.46,True)
wall("Back","Y",yr,xl,xr,1.24,2.46,True)
wall("Outer","X",xl,yf+.037,yr-.037,1.18,2.46,True)
wall("Service","X",xr,yf+.037,yr-.037,1.25,2.46,True)
# Round and panel-seamed blue upper fascia, stainless belt and rubber roof seam.
box("Fascia",(xc,yc,2.87),(1.38,1.98,.27),blue,.045)
box("Fascia_Lower_Belt",(xc,yc,2.724),(1.39,1.99,.035),steel,.008)
box("Roof",(xc,yc,3.025),(1.36,1.96,.065),blue_edge,.025)
for y in (yf-.036,yr+.036):
    box("Lower_Trim_"+str(y),(xc,y,1.17),(1.14,.022,.045),steel,.006)
# Door visual seam and handle on outer face (location is an approximation).
for y in (-3.84,-3.16):
    box("Door_Seam_"+str(y),(xl-.037,y,.92),(.009,.009,.50),rubber,.001)
box("Door_Handle",(xl-.068,-3.20,1.09),(.055,.16,.028),steel,.01)
# Optional local Chinese font; convert text to mesh, no external font dependency.
font=None
for fn in ("simhei.ttf","msyh.ttc","simsun.ttc"):
    fp=Path("C:/Windows/Fonts")/fn
    if fp.exists():
        try: font=bpy.data.fonts.load(str(fp)); break
        except RuntimeError: pass
label_added=False
if font:
    for name,body,loc,rot,width in [
        ("Front_Label","绥中港站",(xc,yf-.136,2.87),(pi/2,0,0),.95),
        ("Side_Label","凌通辽西  绥达山海",(xr+.137,yc,2.87),(pi/2,0,pi/2),1.50)]:
        cu=bpy.data.curves.new("V02A_"+name,"FONT")
        cu.body=body; cu.font=font; cu.align_x="CENTER"; cu.align_y="CENTER"; cu.size=.13
        cu.extrude=.0003; cu.materials.append(white)
        ob=bpy.data.objects.new("V02A_"+name,cu); col.objects.link(ob); ob.location=loc; ob.rotation_euler=rot
        bpy.context.view_layer.update()
        if ob.dimensions.length>0:
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True); bpy.context.view_layer.objects.active=ob
            bpy.ops.object.convert(target="MESH")
            label_added=True

# Seamless swept round steel guard tubes: U-shaped sides with alternating paint.
# The same mesh has continuous vertices at paint boundaries, not stacked cylinders.
def guard(name,x):
    r=.16; za=3.29; ya=-4.49; yb=-2.51
    path=[Vector((x,ya,.28)),Vector((x,ya,za-r))]
    for i in range(1,13):
        a=(pi/2)*i/12; path.append(Vector((x,ya+r-r*cos(a),za-r+r*sin(a))))
    path.append(Vector((x,yb-r,za)))
    for i in range(1,13):
        a=(pi/2)*i/12; path.append(Vector((x,yb-r+r*sin(a),za-r+r*cos(a))))
    path.append(Vector((x,yb,.28)))
    distances=[0.]
    for a,b in zip(path,path[1:]): distances.append(distances[-1]+(b-a).length)
    total=distances[-1]
    cuts=sorted(set(distances+[min(i*.29,total) for i in range(1,math.ceil(total/.29)+1)]))
    pts=[]; j=0
    for d in cuts:
        while j<len(distances)-2 and d>distances[j+1]+1e-9: j+=1
        t=(d-distances[j])/(distances[j+1]-distances[j])
        pts.append(path[j].lerp(path[j+1],max(0,min(1,t))))
    verts=[]; faces=[]; inds=[]; sides=24
    for i,p in enumerate(pts):
        tang=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        a=Vector((1,0,0)); b=tang.cross(a).normalized()
        for k in range(sides):
            angle=2*pi*k/sides; verts.append(tuple(p+.052*(cos(angle)*a+sin(angle)*b)))
    for i in range(len(pts)-1):
        for k in range(sides):
            q=(k+1)%sides; faces.append((i*sides+k,i*sides+q,(i+1)*sides+q,(i+1)*sides+k))
            inds.append(int(((cuts[i]+cuts[i+1])/2)/.29)%2)
    faces.extend((tuple(reversed(range(sides))),tuple((len(pts)-1)*sides+k for k in range(sides))))
    inds.extend((0,0))
    m=bpy.data.meshes.new("V02A_"+name); m.from_pydata(verts,[],faces); m.update()
    o=bpy.data.objects.new("V02A_"+name,m); col.objects.link(o)
    m.materials.append(black); m.materials.append(yellow)
    for p,idx in zip(m.polygons,inds): p.material_index=idx; p.use_smooth=len(p.vertices)==4
    for y in (ya,yb):
        box(name+"_Foot_"+str(y),(x,y,.27),(.15,.15,.04),steel,.006)
guard("Guard_Outer",-3.19); guard("Guard_Service",-1.81)

# Meter-scale surface variation, a distant terrain context (not the final landscape).
road.data=road.data.copy(); road.data.materials.clear(); road.data.materials.append(concrete)
for p in road.data.polygons: p.material_index=0
box("Context_Field",(-2.5,0,rb[0][2]-.16),(320,420,.15),earth,0)
# Review daylight in scene, remove obsolete artificial review lights from illumination.
for o in s.objects:
    if o.type=="LIGHT": o.hide_render=True
world=bpy.data.worlds.new("V02A_Sky"); world.use_nodes=True; s.world=world
ns=world.node_tree.nodes; l=world.node_tree.links; bg=ns.get("Background")
sky=ns.new("ShaderNodeTexSky")
skytype=None
try:
    options={x.identifier for x in sky.bl_rna.properties["sky_type"].enum_items}
    for candidate in ("MULTIPLE_SCATTERING","NISHITA","SINGLE_SCATTERING"):
        if candidate in options: sky.sky_type=candidate; skytype=candidate; break
except Exception: pass
if hasattr(sky,"sun_elevation"): sky.sun_elevation=math.radians(34)
if hasattr(sky,"sun_rotation"): sky.sun_rotation=math.radians(230)
if hasattr(sky,"sun_disc"): sky.sun_disc=False
l.new(sky.outputs["Color"],bg.inputs["Color"]); bg.inputs["Strength"].default_value=.32
sun_data=bpy.data.lights.new("V02A_Daylight","SUN"); sun_data.energy=2.1; sun_data.angle=math.radians(2.5)
sun=bpy.data.objects.new("V02A_Daylight",sun_data); col.objects.link(sun)
sun.rotation_euler=Vector((-.45,.70,-.75)).to_track_quat("-Z","Y").to_euler()
cam_data=bpy.data.cameras.new("V02A_Camera"); cam=bpy.data.objects.new("V02A_Camera",cam_data)
col.objects.link(cam); s.camera=cam; cam_data.clip_end=500
s.render.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=16; s.cycles.use_denoising=True
s.render.threads_mode="FIXED"; s.render.threads=4
s.render.resolution_x=1200; s.render.resolution_y=720; s.render.resolution_percentage=100
s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGB"
s.render.film_transparent=False; s.render.use_border=False; s.render.use_compositing=False
s.view_settings.view_transform="AgX"; s.view_settings.exposure=0; s.view_settings.gamma=1
views=[("01_lane_comparison",(4,-23,3.2),(0,-3,2),39),
       ("02_booth_closeup",(.45,-8.7,2.05),(-2.5,-3.5,1.85),38)]
def set_view(v):
    name,pos,target,lens=v; cam.location=pos; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam_data.lens=lens; s.render.filepath=str(IMG/(name+".png"))
set_view(views[0])
bpy.context.view_layer.update()
if len([o for o in col.objects if o.type=="MESH"])<40: raise RuntimeError("Incomplete booth build")
if sha(BASE)!=EXPECTED: raise RuntimeError("Baseline changed")
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print("V02A_MODEL",json.dumps({"path":str(OUT),"sha256":sha(OUT),"bytes":OUT.stat().st_size,"objects":len(s.objects),"removed_shell_objects":len(remove),"label_added":label_added,"sky_type":skytype}),flush=True)
renders=[]
for v in views:
    set_view(v); print("V02A START",v[0],flush=True); bpy.ops.render.render(write_still=True)
    p=IMG/(v[0]+".png")
    if not p.is_file() or p.stat().st_size<1000: raise RuntimeError("Render missing "+str(p))
    renders.append({"file":str(p),"bytes":p.stat().st_size,"sha256":sha(p)})
if sha(BASE)!=EXPECTED: raise RuntimeError("Baseline changed")
print("V02A_RESULT",json.dumps({"baseline_unchanged":True,"baseline_sha256":EXPECTED,"model":str(OUT),"model_sha256":sha(OUT),"model_bytes":OUT.stat().st_size,"objects":len(s.objects),"meshes":sum(o.type=="MESH" for o in s.objects),"removed_shell_objects":len(remove),"label_added":label_added,"sky_type":skytype,"renders":renders}),flush=True)
