# T41 R5 - photo-based enclosure corrections, preserve entire scene.
import bpy, os, math, hashlib, json, bmesh
from mathutils import Vector
ROOT=r'D:\software\blender\projects'
SRC=os.path.join(ROOT,'models','T41_white_terminal_geometry_r4.blend')
DST=os.path.join(ROOT,'models','T41_white_terminal_geometry_r5.blend')
OUT=os.path.join(ROOT,'renders','T41_r5')
EXPECTED='10a95f01667ecf983cf038d52f20275e7e6fe455a47c2e1b0523c80553a92e34'
P='T41_WHITE_01_'
N='T41_R5_'
def sha(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(SRC)==EXPECTED
scene=bpy.context.scene
c=bpy.data.collections['T41_WHITE_TERMINAL']
os.makedirs(OUT,exist_ok=True)
review_only=bpy.data.filepath.lower()==DST.lower()
assert review_only or bpy.data.filepath.lower()==SRC.lower()
if not review_only:
    assert not os.path.exists(DST)
    before=set(o.name for o in c.objects)
    def signature():
        return {o.name:(tuple(v for row in o.matrix_world for v in row),o.hide_render,o.data.name if o.data else None) for o in scene.objects if o.name not in {x.name for x in c.objects}}
    other=signature()
    def get(n): return bpy.data.objects[n]
    def remove(*names):
        for name in names:
            o=bpy.data.objects.get(name)
            if o: 
                assert o.name in c.objects
                bpy.data.objects.remove(o,do_unlink=True)
    def mat(n): return bpy.data.materials[n]
    # Plane bases (horizontal, vertical, outward depth); all coordinates in world space.
    axes={'front':(Vector((0,1,0)),Vector((0,0,1)),Vector((1,0,0))),
          'rear':(Vector((0,-1,0)),Vector((0,0,1)),Vector((-1,0,0))),
          'service':(Vector((-1,0,0)),Vector((0,0,1)),Vector((0,1,0))),
          'mark':(Vector((1,0,0)),Vector((0,0,1)),Vector((0,-1,0)))}
    def point(face,u,z,d):
        a,b,n=axes[face]; return a*u+b*z+n*d
    def outline(u,z,w,h,r):
        # radii: bottom left, bottom right, top right, top left
        if isinstance(r,(float,int)): r=(r,)*4
        pts=[]
        for (cu,cz,a0),rad in zip([(u-w/2,z-h/2,180),(u+w/2,z-h/2,270),(u+w/2,z+h/2,0),(u-w/2,z+h/2,90)],r):
            sx=1 if cu<u else -1; sz=1 if cz<z else -1
            rad=min(rad,w*.49,h*.49)
            if rad<=0: pts.append((cu,cz)); continue
            cu+=sx*rad; cz+=sz*rad
            for j in range(9):
                ang=math.radians(a0+90*j/8)
                pts.append((cu+rad*math.cos(ang),cz+rad*math.sin(ang)))
        return pts
    def mesh(name,verts,faces,material):
        m=bpy.data.meshes.new(N+name+'_mesh'); m.from_pydata(verts,[],faces); m.update()
        bm=bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(m); bm.free()
        o=bpy.data.objects.new(N+name,m); c.objects.link(o); m.materials.append(mat(material)); return o
    def prism(name,face,u,z,w,h,d0,d1,material,r=.006):
        p=outline(u,z,w,h,r); k=len(p)
        verts=[point(face,x,y,d) for d in (d0,d1) for x,y in p]
        faces=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
        return mesh(name,verts,faces,material)
    def ring(name,face,u,z,w,h,iw,ih,d0,d1,material,r=.008,ir=.005):
        outer=outline(u,z,w,h,r); inner=outline(u,z,iw,ih,ir); k=len(outer)
        assert len(inner)==k
        verts=[point(face,x,y,d) for d in (d0,d1) for p in (outer,inner) for x,y in p]
        faces=[]
        for i in range(k):
            j=(i+1)%k
            faces.extend([(i,j,j+k,i+k),(i+2*k,i+3*k,j+3*k,j+2*k),(i,i+2*k,j+2*k,j),(i+k,j+k,j+3*k,i+3*k)])
        return mesh(name,verts,faces,material)
    def actual_bounds(o):
        if o.type!='MESH': return [[min((o.matrix_world@Vector(v))[i] for v in o.bound_box),max((o.matrix_world@Vector(v))[i] for v in o.bound_box)] for i in range(3)]
        p=[o.matrix_world@v.co for v in o.data.vertices]
        return [[min(v[i] for v in p),max(v[i] for v in p)] for i in range(3)]
    def shift(o,dx=0,dy=0,dz=0): o.location+=Vector((dx,dy,dz))
    def flatten(o,x): 
        if o.type=='MESH':
            b=actual_bounds(o)
            shift(o,dx=x-b[0][1])
    def fit(o,axis,lo,hi):
        b=actual_bounds(o)[axis]; inv=o.matrix_world.inverted()
        assert o.type=='MESH' and b[1]-b[0]>1e-7
        if o.data.users>1: o.data=o.data.copy()
        for v in o.data.vertices:
            p=o.matrix_world@v.co; p[axis]=lo+(p[axis]-b[0])*(hi-lo)/(b[1]-b[0]); v.co=inv@p
        o.data.update()
    # Front photo: continuous dark fascia, curved upper right, no lower floating block.
    remove(P+'front_main_panel',P+'front_panel_lower',P+'right_column_panel')
    prism('front_fascia_trim','front',-7.249,1.411,.662,1.922,-4.691,-4.661,'silver_dark',(.018,.018,.125,.045))
    prism('front_fascia','front',-7.253,1.407,.640,1.894,-4.663,-4.645,'white_panel',(.014,.014,.116,.038))
    # Right column is the cabinet itself, no raised overlapping panel.
    for name in ['T41_R3_front_brand_photo_decal','T41_R3_front_chevrons_upper','T41_R3_front_chevrons_lower',P+'right_access_hatch']:
        o=bpy.data.objects.get(name)
        if o: flatten(o,-4.681)
    # Keep the lower brand on the continuous panel and above the base.
    for name in [P+'front_brand_logo_1',P+'front_brand_logo_2',P+'front_brand_text']:
        o=get(name); shift(o,dz=.155); flatten(o,-4.642)
    # R4 screen stack was proud of the face. Replace solid bezel with open ring and a recessed glass.
    for side,zc,wzc in [('upper',2.038,1.636),('lower',1.214,.821)]:
        remove(P+side+'_screen_bezel','T41_R4_'+side+'_screen_outer_trim',P+side+'_screen_glass')
        ring(side+'_screen_surround','front',-7.2458,zc,.444,.342,.407,.305,-4.646,-4.631,'silver_dark',.016,.012)
        ring(side+'_screen_bezel','front',-7.2458,zc,.409,.307,.359,.255,-4.639,-4.620,'screen_bezel',.012,.007)
        prism(side+'_screen_glass','front',-7.2458,zc,.358,.254,-4.642,-4.630,'screen_glass',.006)
        flatten(get(P+side+'_screen_ui'),-4.629)
        flatten(get(P+side+'_screen_status_led'),-4.619)
        # Outer equipment module sits shallow against fascia; reduce previous projection.
        for o in list(c.objects):
            n=o.name
            if (n.startswith(P+side+'_workstation_') or n.startswith('T41_R4_'+side+'_etc_') or n.startswith('T41_R4_'+side+'_qr_') or n.startswith('T41_R4_'+side+'_card_') or n.startswith('T41_R2_'+side+'_workstation_')):
                shift(o,dx=-.022)
        remove('T41_R4_'+side+'_workstation_outer_trim',P+side+'_workstation_panel')
        prism(side+'_module_back','front',-7.2458,wzc,.509,.338,-4.65,-4.637,'black',.018)
        ring(side+'_module_edge','front',-7.2458,wzc,.514,.344,.480,.310,-4.644,-4.626,'screen_bezel',.019,.011)
        # A real opening in the yellow guide, instead of a yellow solid with a black decal.
        remove(P+side+'_workstation_card_slot_frame',P+side+'_workstation_card_slot')
        cy=-7.3908; cz=wzc+.045
        ring(side+'_card_recess_housing','front',cy,cz,.155,.091,.125,.058,-4.636,-4.607,'silver_dark',.012,.007)
        ring(side+'_card_yellow_guide','front',cy,cz,.131,.063,.110,.036,-4.615,-4.603,'yellow',.008,.005)
        prism(side+'_card_dark_cavity','front',cy,cz,.109,.035,-4.637,-4.628,'slot_black',.004)
    # Rear original photo 11: tall upper door, shorter lower door, full perimeter gaps.
    remove(*[o.name for o in list(c.objects) if o.name.startswith(P+'rear_')])
    prism('rear_frame','rear',7.1308,1.445,.847,1.968,5.405,5.416,'white_shell',.013)
    for side,zc,h in [('upper',1.763,1.084),('lower',.842,.710)]:
        prism('rear_'+side+'_gap','rear',7.1308,zc,.727,h,5.416,5.420,'silver_dark',.006)
        prism('rear_'+side+'_door','rear',7.1308,zc,.713,h-.014,5.420,5.428,'white_shell',.004)
        # Two rectangular hinge leaves per door; photo shows right-side hinge hardware.
        for i,z in enumerate((zc-h/2+.125,zc+h/2-.125)):
            prism('rear_'+side+'_hinge_'+str(i),'rear',7.474,z,.037,.077,5.428,5.446,'silver',.005)
            prism('rear_'+side+'_hinge_pin_'+str(i),'rear',7.482,z,.012,.080,5.446,5.450,'silver_dark',.004)
        prism('rear_'+side+'_lock_plate','rear',6.848,zc,.042,.137,5.428,5.435,'silver_dark',.008)
        prism('rear_'+side+'_handle','rear',6.848,zc,.021,.105,5.435,5.446,'silver_light',.006)
    # Service side original photo 12: dark door, upper left round corner, three pairs of metal fittings, blue strip left.
    remove(P+'side_access_outer',P+'side_blue_led',*[o.name for o in list(c.objects) if o.name.startswith('T41_R2_service_')])
    prism('service_door_frame','service',5.106,1.447,.560,1.815,-6.682,-6.670,'silver_dark',(.010,.010,.018,.110))
    prism('service_dark_door','service',5.110,1.448,.530,1.781,-6.670,-6.657,'black',(.006,.006,.012,.095))
    prism('service_blue_strip','service',4.846,1.400,.017,1.620,-6.657,-6.650,'blue_led',.005)
    # Center line visible in reference: shallow seam, not a claim about internal construction.
    prism('service_central_seam','service',5.116,1.385,.005,1.675,-6.656,-6.654,'slot_black',.001)
    for i,z in enumerate((.660,1.430,2.160)):
        for label,u in [('left',4.879),('right',5.348)]:
            prism('service_'+label+'_fitting_'+str(i),'service',u,z,.026,.054,-6.657,-6.646,'silver',.004)
    prism('service_handle_plate','service',5.116,1.315,.044,.126,-6.654,-6.646,'silver_dark',.008)
    prism('service_handle','service',5.116,1.315,.018,.094,-6.646,-6.636,'silver_light',.004)
    # Marking-side photo 13: upper inset grille and rectangular lower section.
    remove(P+'side_marking_panel',P+'side_marking_arrow_shaft',P+'side_marking_arrow_head',P+'side_marking_red_strip')
    prism('marking_panel','mark',-5.045,1.432,.647,1.810,7.580,7.601,'T41_graphite_side_panel',(.008,.008,.022,.022))
    prism('marking_module_surround','mark',-5.085,1.925,.350,.598,7.601,7.613,'silver_dark',.010)
    prism('marking_grille_dark','mark',-5.085,2.010,.302,.360,7.613,7.619,'slot_black',.006)
    # Visible horizontal grille slats, count is photo-derived approximation.
    for i in range(13):
        prism('marking_grille_slat_%02d'%i,'mark',-5.085,1.854+i*.026,.278,.006,7.619,7.623,'silver_dark',.002)
    prism('marking_lower_inset','mark',-5.085,1.708,.280,.142,7.613,7.620,'white_panel',.004)
    # Existing marking image has a transparent label. Seat it below the grille.
    o=get(P+'side_marking_text'); fit(o,2,.930,1.545); b=actual_bounds(o); shift(o,dy=-7.606-b[1][0])
    prism('marking_red_reflector','mark',-4.805,1.035,.036,.273,7.601,7.609,'red',.004)
    # Simple right-pointing arrow as photographed (without an added shaft).
    u=-5.065; z=.773
    pts=[(u-.038,z-.076),(u+.049,z),(u-.038,z+.076),(u-.012,z)]
    mesh('marking_arrow',[point('mark',x,y,7.611) for x,y in pts],[(0,1,2,3)],'white_highlight')
    # R4 cylinder was rotated sideways. Seat vertical beacon directly on base, retaining red color.
    o=get('T41_R4_round_red_beacon'); o.rotation_euler=(0,0,0); o.location.z=2.585
    # Keep top cap and base; rear/side photo confirms dark continuous plinth; no invented feet.
    # Make camera a circular front-facing module as visible on photo 10.
    remove(P+'camera_housing')
    ring('camera_trim','front',-7.145,2.347,.073,.073,.050,.050,-4.689,-4.672,'silver_dark',.035,.024)
    for name in ['T41_R4_camera_lens_outer','T41_R4_camera_lens_inner','T41_R4_camera_lens_glass']:
        o=get(name); shift(o,dx=-.060,dy=.1008,dz=.007)
    bpy.context.view_layer.update()
    assert signature()==other
    assert sha(SRC)==EXPECTED
    # Save before temporary review lighting. No final material edits.
    bpy.ops.wm.save_as_mainfile(filepath=DST)

# Fast geometry-review renders, all four views, temporary studio only.
center=Vector((-5.04,-7.13,1.48))
tmp=bpy.data.collections.new('T41_R5_TEMP'); scene.collection.children.link(tmp)
camd=bpy.data.cameras.new('T41_R5_REVIEW'); cam=bpy.data.objects.new('T41_R5_REVIEW',camd); tmp.objects.link(cam)
scene.camera=cam; camd.type='ORTHO'; camd.ortho_scale=2.70
for o in scene.objects:
    if o.name not in c.objects and o!=cam: o.hide_render=True
for o in c.objects: o.hide_render=False
scene.render.engine='BLENDER_WORKBENCH'
sh=scene.display.shading
sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_shadows=True; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.background_type='WORLD'
scene.render.resolution_x=640; scene.render.resolution_y=840; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'
renders=[]
for name,offset in [('01_front',(4,0,0)),('02_rear',(-4,0,0)),('03_service',(0,4,0)),('04_marking',(0,-4,0)),('05_three_quarter',(4,3,1))]:
    cam.location=center+Vector(offset); cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    p=os.path.join(OUT,name+'.png'); scene.render.filepath=p; bpy.ops.render.render(write_still=True); renders.append({'file':os.path.basename(p),'bytes':os.path.getsize(p),'sha256':sha(p)})
report={'batch':'T41_R5','input_sha256':EXPECTED,'input_unchanged':sha(SRC)==EXPECTED,'output':DST,'output_sha256':sha(DST),'output_bytes':os.path.getsize(DST),'target_meshes':sum(o.type=='MESH' for o in c.objects),'target_objects':len(c.objects),'non_target_signature_unchanged_before_save':True,'geometry_1to1_accepted':False,'final_material_lighting_polish':False,'references':['10_white_terminal_front.jpg','11_white_terminal_rear.webp','12_white_terminal_side_door.webp','13_white_terminal_side_marking.jpg'],'changes':['continuous rounded fascia','open screen bezels','recessed card guides','rear tall upper and short lower doors','service door curved edge and fittings','marking-side grille','upright beacon'],'limitations':['photo-derived dimensions; grille count approximate; internal hardware unknown','review renders use solid material colors, not final lighting'],'renders':renders}
with open(os.path.join(OUT,'T41_geometry_r5_audit.json'),'w',encoding='utf8') as f: json.dump(report,f,indent=2)
print('T41_R5_COMPLETE',json.dumps(report))
