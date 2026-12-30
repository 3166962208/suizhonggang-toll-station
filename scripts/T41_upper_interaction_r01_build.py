import bpy, bmesh, math, json, hashlib
from pathlib import Path
from mathutils import Vector, Matrix
root=Path("D:/software/blender/projects")
src=root/"models/T41_upper_screen_sample_r04.blend"
dst=root/"models/T41_upper_interaction_sample_r01.blend"
rp=root/"reports/T41_upper_interaction_sample_r01_build.json"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert Path(bpy.data.filepath)==src and sha(src)=="fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227"
assert not dst.exists() and not rp.exists()
asset=bpy.data.collections["T41_WHITE_TERMINAL_ASSET"]
prefix="T41_Interaction_R01_"
def target(o):
 n=o.name
 return any(n.startswith(p) for p in ("T41_WHITE_01_upper_workstation_","T41_R2_upper_workstation_screw_","T41_R4_upper_etc_","T41_R4_upper_qr_code_frame","T41_R4_upper_card_","T41_R5_upper_module_","T41_R5_upper_card_","T41_R4_upper_screen_label_","T41_R4_upper_label_chevron_"))
def signature(o):
 return hashlib.sha256(repr((o.type,tuple(tuple(r) for r in o.matrix_world),tuple(o.dimensions),[tuple(v.co) for v in o.data.vertices] if o.type=="MESH" else [],[tuple(p.vertices) for p in o.data.polygons] if o.type=="MESH" else [],o.data.body if o.type=="FONT" else None,[m.name if m else None for m in o.data.materials] if hasattr(o.data,"materials") else [])).encode()).hexdigest()
before={o.name:signature(o) for o in asset.all_objects if not target(o)}
qr=bpy.data.objects["T41_WHITE_01_upper_workstation_qr_code"]
qr.data=qr.data.copy()
for v in qr.data.vertices:
 p=qr.matrix_world@v.co
 p.x=.446; p.y=.027+(p.y-.0112)*(.126/.112);p.z=1.315+(p.z-1.341)*(.126/.112)
 v.co=qr.matrix_world.inverted()@p
qr.data.update()
removed=[]
for o in list(asset.all_objects):
 if target(o) and o!=qr:
  removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
def mat(name,col,metal=0,rough=.45,bump=0):
 m=bpy.data.materials.new(prefix+name);m.use_nodes=True
 n=m.node_tree.nodes;links=m.node_tree.links
 b=n.get("Principled BSDF");b.inputs["Base Color"].default_value=(*col,1);b.inputs["Metallic"].default_value=metal;b.inputs["Roughness"].default_value=rough
 if bump:
  t=n.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=380;t.inputs["Detail"].default_value=2
  bn=n.new("ShaderNodeBump");bn.inputs["Strength"].default_value=.14;bn.inputs["Distance"].default_value=bump
  links.new(t.outputs["Fac"],bn.inputs["Height"]);links.new(bn.outputs["Normal"],b.inputs["Normal"])
 return m
black=mat("black_satin",(.022,.024,.023),.15,.32,.000035)
silver=mat("muted_silver_panel",(.42,.43,.39),.45,.48,.000025)
rim=mat("satin_metal_trim",(.46,.47,.45),.75,.32)
slot=mat("cast_slot_alloy",(.36,.37,.34),.55,.39,.00004)
yellow=mat("guide_yellow",(.86,.53,.012),0,.34)
dark=mat("slot_dark",(.004,.004,.003),0,.74)
sensor=mat("sensor_dark_gloss",(.008,.011,.010),.1,.20)
ink=mat("ink_black",(.012,.014,.012),0,.68)
white=mat("marking_white",(.75,.76,.70),0,.54)
blue=mat("etc_blue",(.025,.20,.36),0,.38)
green=mat("etc_green",(.06,.32,.12),0,.46)
def mesh(name,verts,faces,m):
 me=bpy.data.meshes.new(prefix+name);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(prefix+name,me);asset.objects.link(o);me.materials.append(m);return o
def loop(x,y,z,w,h,r):
 pts=[]
 for sy,sz,a in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
  for i in range(9):
   t=math.radians(a+i*90/8)
   pts.append((x,y+sy*(w/2-r)+r*math.cos(t),z+sz*(h/2-r)+r*math.sin(t)))
 return pts
def profile(name,rows,m,solid=False):
 vs=[p for row in rows for p in loop(*row)];n=36;fs=[]
 for a in range(len(rows)-1 if solid else len(rows)):
  b=(a+1)%len(rows)
  fs.extend((a*n+i,a*n+(i+1)%n,b*n+(i+1)%n,b*n+i) for i in range(n))
 if solid:fs.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))])
 return mesh(name,vs,fs,m)
def plate(name,x0,x1,y,z,w,h,r,m):
 d=min(.0015,(x1-x0)*.24,r*.24)
 return profile(name,[(x0,y,z,w-2*d,h-2*d,r-d),(x0+d,y,z,w,h,r),(x1-d,y,z,w,h,r),(x1,y,z,w-2*d,h-2*d,r-d)],m,True)
def circle(name,x0,x1,y,z,r,m):
 return plate(name,x0,x1,y,z,2*r,2*r,r,m)
def text(name,body,x,y,z,size,m,maxw=None):
 c=bpy.data.curves.new(prefix+name,"FONT");c.body=body;c.font=bpy.data.fonts["SimHei Regular"];c.align_x="CENTER";c.align_y="CENTER";c.size=size;c.resolution_u=6
 o=bpy.data.objects.new(prefix+name,c);asset.objects.link(o);o.rotation_euler=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_euler();o.location=(x,y,z);c.materials.append(m);bpy.context.view_layer.update()
 if maxw and o.dimensions.y>maxw:c.size*=maxw/o.dimensions.y
 return o
def triangle(name,x,y,z,w,h,m,up=True):
 s=1 if up else -1
 return mesh(name,[(x,y-w/2,z-s*h/2),(x,y+w/2,z-s*h/2),(x,y,z+s*h/2)],[(0,1,2)],m)
# Existing installation envelope, three panels mapped from the photographed proportions.
plate("outer_trim",.408,.430,-.1138,1.306,.514,.344,.009,rim)
plate("black_inset",.430,.438,-.1138,1.306,.505,.335,.007,black)
plate("card_panel",.438,.445,-.229,1.306,.190,.310,.007,silver)
plate("etc_panel",.438,.445,-.092,1.306,.078,.310,.005,silver)
plate("qr_panel",.438,.445,.023,1.306,.146,.310,.006,silver)
# Upper temporary plate badge; existing screen geometry untouched.
plate("plate_badge_trim",.397,.422,-.1138,1.497,.172,.047,.023,rim)
plate("plate_badge",.421,.425,-.1138,1.497,.168,.043,.021,black)
text("temp_text","临时",.426,-.161,1.497,.020,white,.043)
text("plate_text","车牌",.426,-.067,1.497,.020,white,.043)
for i in range(3):triangle("up_arrow_"+str(i),.4265,-.114,1.485+i*.010,.016,.007,white)
# Card recess: sloped cast perimeter, yellow guide on sides and bottom,
# dark closed backing represents the visible opening only.
yc=-.224;zc=1.332
profile("card_cast_recess",[(.444,yc,zc,.161,.137,.015),(.458,yc,zc,.157,.130,.014),(.478,yc,zc+.010,.149,.101,.010),(.477,yc,zc+.010,.131,.079,.005),(.450,yc,zc+.004,.118,.069,.004),(.444,yc,zc+.004,.118,.069,.004)],slot)
plate("card_dark_back",.445,.448,yc,zc+.004,.120,.071,.004,dark)
# yellow U-shaped lip with three sloped surfaces (top edge remains dark)
y0=yc-.065;y1=yc+.065;zb=zc-.028;zt=zc+.050
for nm,v in [("yellow_left",[(.478,y0,zb),(.478,y0-.007,zb),(.462,y0+.004,zt),(.464,y0+.010,zt)]),("yellow_right",[(.478,y1+.007,zb),(.478,y1,zb),(.464,y1-.010,zt),(.462,y1-.004,zt)]),("yellow_bottom",[(.478,y0,zb),(.478,y1,zb),(.475,y1,zb-.007),(.475,y0,zb-.007)])]:
 o=mesh(nm,v,[(0,1,2,3)],yellow);mod=o.modifiers.new("lip_thickness","SOLIDIFY");mod.thickness=.0015
# button, status dash, numbers and printed instructions.
circle("help_button_rim",.445,.451,-.221,1.213,.012,rim)
circle("help_button",.451,.455,-.221,1.213,.0085,slot)
text("help","求助",.446,-.221,1.179,.019,ink,.052)
text("insert_mark","投   卡",.446,-.224,1.414,.024,white,.103)
triangle("insert_down",.447,-.224,1.410,.021,.011,white,False)
plate("card_led",.445,.447,-.212,1.445,.044,.008,.004,white)
text("left_insert","投",.439,-.350,1.350,.027,white,.024)
text("left_card","卡",.439,-.350,1.270,.027,white,.024)
mesh("side_chevron",[(.439,-.358,1.320),(.439,-.341,1.306),(.439,-.358,1.292)],[(0,1,2)],white)
# ETC external reader, tapered circular sensing aperture and lower label.
plate("etc_reader",.445,.453,-.092,1.301,.067,.230,.004,black)
plate("etc_status",.453,.455,-.092,1.405,.058,.014,.002,black)
for i,m in enumerate([green,white,blue,white]):
 plate("status_mark_"+str(i),.455,.456,-.116+i*.015,1.405,.009,.006,.001,m)
plate("etc_led",.445,.447,-.092,1.445,.045,.008,.004,white)
def ringcircle(name,rows,m):
 vs=[];n=64
 for x,y,z,r in rows:
  vs.extend((x,y+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n)) for i in range(n))
 fs=[(a*n+i,a*n+(i+1)%n,((a+1)%len(rows))*n+(i+1)%n,((a+1)%len(rows))*n+i) for a in range(len(rows)) for i in range(n)]
 return mesh(name,vs,fs,m)
ringcircle("etc_sensor_rim",[(.453,-.092,1.337,.034),(.462,-.092,1.337,.035),(.465,-.092,1.337,.026),(.456,-.092,1.337,.022)],black)
circle("etc_sensor_black_window",.453,.456,-.092,1.337,.024,sensor)
# lower contactless graphic: visible simple rings and ETC text
for i in range(3):
 ringcircle("contactless_ring_"+str(i),[(.454,-.092,1.252,.008+i*.004),(.455,-.092,1.252,.008+i*.004),(.455,-.092,1.252,.0072+i*.004),(.454,-.092,1.252,.0072+i*.004)],blue)
text("etc_mark","ETC卡",.455,-.092,1.222,.014,white,.049)
# QR is the existing model artwork, NOT a verified live invoice code.
plate("qr_white_back",.445,.4458,.027,1.315,.134,.134,.0015,white)
text("qr_title","扫码开具电子发票",.446,.023,1.418,.018,ink,.133)
text("qr_footer","高速通向未来",.446,.023,1.192,.013,ink,.111)
for i,y in enumerate([-.309,-.120,.023],1):
 circle("number_disc_"+str(i),.445,.447,y,1.449,.008,ink)
 text("number_"+str(i),str(i),.448,y,1.449,.012,white,.008)
bpy.context.view_layer.update()
after={n:signature(bpy.data.objects[n]) for n in before}
assert before==after, [n for n in before if before[n]!=after[n]]
bpy.ops.wm.save_as_mainfile(filepath=str(dst))
report={"status":"BUILT_PENDING_VERIFY","source":str(src),"source_sha256":sha(src),"model":str(dst),"sha256":sha(dst),"bytes":dst.stat().st_size,"removed_target_objects":removed,"new_target_objects":[o.name for o in asset.all_objects if o.name.startswith(prefix)],"non_target_objects_unchanged":len(before),"accepted_screen_preserved":True,"qr_artwork":"existing visual placeholder; not verified functional","scope":"upper interaction area only","physical_1to1_verified":False,"A02_started":False,"A03_started":False}
rp.write_text(json.dumps(report,indent=2),encoding="utf-8");print("INTERACTION_BUILD",json.dumps({k:v for k,v in report.items() if k not in ("removed_target_objects","new_target_objects")}),flush=True)
