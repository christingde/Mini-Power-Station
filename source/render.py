"""Blender 5.3 --background --factory-startup -P render.py. Render the verified exported solids."""
import bpy as b, math, sys, json
from mathutils import Vector, Quaternion
from math import radians, pi, sin, cos
from pathlib import Path
out=Path(__file__).resolve().parents[1]
data=json.loads((out/'source'/'params.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
# Keep the author's workstation paths out of the scene and PNG metadata.
for screen in b.data.screens:
    for area in screen.areas:
        for space in area.spaces:
            if space.type == 'FILE_BROWSER' and space.params:
                # A shorter path alone leaves the old suffix in Blender's fixed-size buffer.
                space.params.directory = b'./' * 128
                space.params.directory = b'//'
sc.render.use_stamp_filename=False
sc.render.use_stamp_hostname=False
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=.001
sc.unit_settings.length_unit='MILLIMETERS'
sc.render.engine='CYCLES'
sc.cycles.samples=32
sc.cycles.max_bounces=6
sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.15
sc.render.film_transparent=False
sc.world=b.data.worlds.new("Soft grey")
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.64,.7,.85,1)
sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.55
try:
    pref=b.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for dev in pref.devices:dev.use=(dev.type=='OPTIX')
    if any(dev.use for dev in pref.devices):sc.cycles.device='GPU'
except Exception as e:print(e)
def col(n,top=None):
    c=b.data.collections.new(n)
    (top or sc.collection).children.link(c)
    return c
def move(a,c):
    for old in list(a.users_collection):old.objects.unlink(a)
    c.objects.link(a)
def rgb(s):
    return tuple((int(s[k:k+2],16)/255)**2.2 for k in [0,2,4])+(1,)
def mat(n,h,r=.4,met=0,grain=False,e=0):
    a=b.data.materials.new(n)
    a.diffuse_color=rgb(h)
    a.use_nodes=True
    t=a.node_tree
    p=t.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgb(h)
    p.inputs['Roughness'].default_value=r
    p.inputs['Metallic'].default_value=met
    if e:
        p.inputs['Emission Color'].default_value=rgb(h)
        p.inputs['Emission Strength'].default_value=e
    if grain:
        coord=t.nodes.new('ShaderNodeTexCoord')
        bump=t.nodes.new('ShaderNodeBump')
        tex=t.nodes.new('ShaderNodeTexNoise')
        coord.location=(-860,-100);tex.location=(-640,-100);bump.location=(-345,-110)
        tex.inputs['Scale'].default_value=6
        tex.inputs['Detail'].default_value=2
        bump.inputs['Strength'].default_value=.26
        bump.inputs['Distance'].default_value=.055
        t.links.new(coord.outputs['Object'],tex.inputs['Vector'])
        t.links.new(tex.outputs['Fac'],bump.inputs['Height'])
        t.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return a
coal=mat('Basalt / PETG','363B41',.43,grain=True)
ivory=mat('Porcelain / PETG','DCDCD4',.46,grain=True)
night=mat('Midnight','26303D',.41,grain=True)
grey=mat('Warm grey','BFC5C5',.4,grain=True)
rubber=mat('Elastomer','151922',.58)
graph=mat('Keys','1C2229',.36)
black=mat('Shadow','080A10',.63)
glass=mat('Dark LCD','050E18',.19,.15)
red=mat('Carmine','E21D25',.29,grain=True)
silver=mat('Nickel','DCE1E6',.25,.91)
gun=mat('Gunmetal','62686C',.31,.78)
gold=mat('Brass','DCA252',.26,.85)
board=mat('Solder mask','473572',.5)
green=mat('FR4','1A5650',.46)
textink=mat('Pad print','E9EBE8',.36)
mint=mat('Display mint','53F6AC',.35,e=1.25)
yellow=mat('Display amber','FFCB52',.37,e=1.3)
aqua=mat('Display ice','6DD9FF',.37,e=1.1)
coral=mat('Display red','FF656B',.37,e=1.35)
paper=mat('Backdrop','BCC4CC',.71)
stage=col('Studio')
c=stage
par=None
def setup(obj,n,m,edge=0):
    obj.name=n
    obj.parent=par
    move(obj,c)
    obj.data.materials.append(m)
    if edge:
        mod=obj.modifiers.new('Soft edge','BEVEL')
        mod.width=edge;mod.segments=3;mod.limit_method='ANGLE'
        mod.harden_normals=True
        mod.use_clamp_overlap=True
        obj.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return obj
def mesh(n,verts,faces,m,edge=0):
    me=b.data.meshes.new(n)
    me.from_pydata(verts,[],faces)
    me.update()
    ob=b.data.objects.new(n,me)
    return setup(ob,n,m,edge)
def rect(n,x,y,z,w,d,h,r,m,edge=.09):
    # rounded rectangle on XZ, depth along Y
    pts=[]
    for i,(cx,cz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for j in range(13):
            a=pi/2*(i+j/12)
            pts.append((cx*(w/2-r)+r*cos(a),cz*(h/2-r)+r*sin(a)))
    N=len(pts)
    v=[(u,dy,k) for dy in [-d/2,d/2] for u,k in pts]
    f=[list(range(N)),list(reversed(range(N,2*N)))]+[(i,i+N,(i+1)%N+N,(i+1)%N) for i in range(N)]
    ob=mesh(n,v,f,m,edge);ob.location=(x,y,z)
    return ob
def cyl(n,x,y,z,r,d,m,edge=.08,ax='y',count=64):
    b.ops.mesh.primitive_cylinder_add(radius=r,depth=d,vertices=count,location=(x,y,z))
    o=b.context.object
    o.rotation_euler={'x':(0,pi/2,0),'y':(pi/2,0,0),'z':(0,0,0)}[ax]
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return setup(o,n,m,edge)
def ring(n,x,y,z,ri,ro,d,m,edge=.06,teeth=0):
    N=teeth*4 if teeth else 80
    v=[];f=[]
    for j,(r,k) in enumerate([(ro,-d/2),(ro,d/2),(ri,d/2),(ri,-d/2)]):
        for i in range(N):
            t=2*pi*i/N
            rad=r-(.22 if teeth and j<2 and (i%4 in [0,1]) else 0)
            v.append((rad*cos(t),k,rad*sin(t)))
            f.append((j*N+i,((j+1)%4)*N+i,((j+1)%4)*N+(i+1)%N,j*N+(i+1)%N))
    ob=mesh(n,v,f,m,edge);ob.location=(x,y,z)
    return ob
def empty(n,p=None):
    a=b.data.objects.new(n,None);c.objects.link(a);a.parent=p
    a.empty_display_size=5;return a
def screw(x,y,z,kind,ang=0):
    """Visible head only. Datum is the bearing face. Dimensions from the two supplier drawings."""
    spec,diameter,height,length={
        'USB': ('M2.5 x 8',3.9,1.4,8), 'Rear': ('M3 x 10',4.9,1.8,10)
    }[kind]
    r=diameter/2
    # Include the inner and outer corners of the cross in the radial samples.
    a=math.atan(.14/.58)
    angles=sorted({2*pi*i/64 for i in range(64)} |
                  {k*pi/2+t for k in range(4) for t in (a,pi/2-a)})
    n=len(angles)
    verts=[];faces=[]
    for radius,h in [(.93,0),(.99,.07),(1,.22),(.99,.39),(.94,.56),
                     (.84,.71),(.71,.84),(.61,.92),(None,1),(None,.34)]:
        for t in angles:
            c0,s0=cos(t),sin(t)
            rho=radius or min(.58/max(abs(c0),abs(s0)),.14/max(.001,min(abs(c0),abs(s0))))
            verts.append((r*rho*c0,r*rho*s0,height*h))
    for j in range(9):
        for i in range(n):
            u=j*n+i;v=j*n+(i+1)%n
            faces.append((u,v,v+n,u+n))
    faces.extend([tuple(reversed(range(n))),tuple(range(9*n,10*n))])
    ob=mesh(kind+' / '+spec+' / cross recess',verts,faces,silver)
    ob.location=(x,y,z);ob.rotation_euler=(pi/2,0,ang)
    ob.data.materials.append(graph)
    for poly in ob.data.polygons:
        poly.use_smooth=poly.index<8*n
        if 8*n<=poly.index<9*n or poly.index==9*n+1:poly.material_index=1
    ob['head_diameter_mm']=diameter
    ob['head_height_mm']=height
    ob['under_head_length_mm']=length
def label(s,x,y,z,h,m,maxw=0):
    t=b.data.curves.new('Legend','FONT')
    t.body=s
    t.size=h
    t.align_x='CENTER';t.align_y='CENTER'
    a=b.data.objects.new(s,t)
    setup(a,s,m);a.location=(x,y,z);a.rotation_euler=(pi/2,0,0)
    if maxw:
        b.context.view_layer.update()
        if a.dimensions.x>maxw:a.scale.x=maxw/a.dimensions.x
    return a
def panel(light):
    m=grey if light else night
    ink=night if light else grey
    rect('SX150C housing',sx,12.4,sz,77.85,24.8,43.8,1.5,graph,.2)
    rect('Front lip 83 x 48',sx,-1.14,sz,83,2.28,48,2.7,m,.35)
    rect('Lip recess',sx,-2.27,sz,80.2,.15,45.2,2.2,rubber,.05)
    rect('Control surface',sx,-2.39,sz,79.8,.34,44.8,2,m,.12)
    x=sx-3.6
    rect('LCD surround',x,-2.62,sz,41,.96,33.2,1.2,graph,.3)
    rect('LCD',x,-3.12,sz,38.8,.15,31.1,.55,glass,.04)
    for i,(txt,clr) in enumerate([('12.00 V',mint),('0.250 A',yellow),('3.00 W',coral)]):
        label(txt,x-6.2,-3.221,sz+10.5-8.2*i,6.96,clr,23.6)
    rect('Divider',x+6.45,-3.21,sz+2.6,.16,.02,24,.05,aqua,0)
    for i,(txt,clr) in enumerate([('V-SET',mint),('12.00 V',mint),('I-SET',yellow),('1.000 A',yellow),('OVP',aqua),('15.00 V',aqua)]):
        label(txt,x+12.8,-3.222,sz+12.4-i*3.75,2.75,clr,11.1)
    for j,txt in enumerate(['M0','CV','COM','ON']):
        rect('Status tile',x-14+j*9.3,-3.216,sz-12.1,8.6,.02,4.9,.32,night,0)
        label(txt,x-14+j*9.3,-3.24,sz-12.1,2.75,textink,7.4)
    for j,txt in enumerate(['M / +','V-SET','I-SET','OK / -']):
        z=sz+14.2-j*9.5
        rect('Key '+txt,sx-31.7,-3.94,z,8,3.85,5.7,1.72,graph,.62)
        label(txt,sx-31.7,-5.9,z,1.93,textink,6.95)
    x=sx+30.3
    cyl('Encoder seat',x,-3.35,sz+9.3,6.8,1.72,black,.23)
    ring('Encoder grip',x,-7.95,sz+9.3,5.6,6.49,8.8,night,.18,18)
    cyl('Encoder end',x,-8.21,sz+9.3,6,8.95,night,.28)
    cyl('Function key',x,-3.75,sz-10,4.77,3.38,ink,.51)
    label('I/O',x,-5.48,sz-10,3.7,m)
    rect('Heat sink',sx,31.6,sz+6,32,13.6,26,.8,silver)
    rect('Fan',sx,42.6,sz+6,31,8.3,30,2,graph)
    cyl('Fan hub',sx,47,sz+6,6,1,black)
    rect('Power terminal',sx,31.7,sz-12,22,13,10,.65,green)
    for i in range(4):cyl('Terminal fastener',sx-7.5+5*i,38.25,sz-12,1.7,.42,silver)
    for i,(x,z) in enumerate(posts):
        m=red if i==0 else graph
        ring('4 mm binding post',x,-3.91,z,3.42,5.5,7.82,m,.32)
        ring('Insulator',x,-4.42,z,3.4,5.68,4.2,m,.12,40)
        ring('Contact',x,-3.9,z,2.05,3.51,8.62,silver,.15)
        cyl('Socket bore',x,.18,z,2.18,.3,black,0)
        cyl('Back stud',x,5.4,z,3.1,10.7,gold)
        cyl('Lock nut',x,3.58,z,5.44,2.5,silver,count=6)

def usb(name,t):
    w,d,h,rec,L=data['USB'][name]
    rect(name+' PCB',0,d/2,(-h-1.65)/2,w,d,h-1.65,.15,board,.045)
    front=-t+rec+.33
    rect('USB-C housing',0,front+3.64,0,9.05,7.28,3.24,1.58,silver,.1)
    rect('USB-C mouth',0,front-.02,0,8.43,.1,2.72,1.34,black,.025)
    rect('USB tongue',0,front-.088,0,6.3,.08,.7,.29,graph if name=='CTRL' else red,.025)
    for i in range(12):rect('Contact',(i-5.5)*.46,front-.13,.27,.24,.03,.11,.025,gold,0)
    rect('IC',0,d*.61,-1,3.8,3.7,1.3,.18,black)
    for i in [-1,1]:
        screw(i*(w/2+(6.65 if name=="PD" else 5.1)),-t,-h+.4,'USB')
        cyl('Pad',i*(w/2-1.4),d-1.4,-1.63,.82,.15,gold,0,'z')
def isolator():
    z=-H/2+data['side']
    rect('Insulated mounting pad',0,66.5,z+.75,21,15,1.5,.15,rubber)
    rect('ISO7721 • example only',0,66.5,z+2.3,25.6,17.6,1.6,.15,green)
    rect('ISO7721 D',0,66.5,z+4.05,4,5,1.9,.2,black)
    for k in [-1,1]:
        rect('Decoupling',4.8*k,65,z+3.55,1.4,2.4,.9,.09,grey)
        for j in range(4):
            cyl('I/O pad',k*10.2,62.69+2.54*j,z+3.14,.83,.16,gold,0,'z')
            rect('IC leg',k*2.6,64.595+1.27*j,z+3.41,1.25,.49,.62,.09,silver)
    a=label('UART     ISO',0,72.6,z+3.13,2.4,textink)
    a.rotation_euler=(0,0,pi)
rigs={}
for style,config in data['models'].items():
    globals().update(config)
    main=col(style+('  |  Landscape' if style=='A' else '  |  Upright'))
    c=main
    root=empty(style+'  /  MOVE ASSEMBLY')
    rigs[style]=(main,root)
    par=root
    c=col(style+'  /  01    Print parts',main)
    for path in sorted((out/'source'/'assembly'/style).glob('*.stl')):
        b.ops.wm.stl_import(filepath=str(path),use_scene_unit=False,global_scale=1)
        o=b.context.object
        setup(o,style+'   '+path.stem,coal if style=='A' else ivory,.1)
        o['print_file']='print/'+style+'/'+path.name
    c=col(style+'  /  02    SX150C & output  •  mockup',main)
    panel(style=='A')
    c=col(style+'  /  03    USB & fixings  •  mockup',main)
    isolator()
    for name,pos,angle,thick in [('PD',(pd,data['rear'],0),pi,data['back']),('CTRL',(W/2-data['side'],data['cy'],0),pi/2,data['side'])]:
        par=empty(name+' / datum',root);par.rotation_euler.z=angle;par.location=pos
        usb(name,thick)
    par=root
    for i in [-1,1]:
        for j in [-1,1]:
            screw(i*(W/2-6.2),data['rear']+data['back'],j*(H/2-6.2),'Rear',pi)
            cyl('Rubber pad',i*(W/2-11),42+30*j,-H/2-1,5,2,rubber,.3,'z')
par=None;c=stage
b.ops.mesh.primitive_plane_add(size=6000,location=(0,0,-.01))
plane=setup(b.context.object,'Studio sweep',paper)
def track(a,point):
    a.rotation_euler=(Vector(point)-a.location).to_track_quat('-Z','Y').to_euler()
def light(name,x,y,z,power,size,h,color):
    d=b.data.lights.new(name,'AREA')
    d.shape='RECTANGLE';d.energy=power;d.size=size;d.size_y=h;d.color=color
    a=b.data.objects.new(name,d);c.objects.link(a);a.location=(x,y,z)
    track(a,(0,40,26));return a
light('Softbox L',-146,-140,246,720000,210,160,(1,.94,.88))
light('Overhead',40,186,238,880000,205,92,(.94,.97,1))
light('Edge R',193,-36,120,265000,88,170,(.82,.92,1))
light('Front fill',-10,-189,46,145000,180,78,(1,.98,.95))
ca=b.data.cameras.new('Studio camera')
cam=b.data.objects.new('Studio camera',ca)
c.objects.link(cam)
sc.camera=cam
ca.clip_end=4000
ca.lens=68
def pose(tag,x,y,angle,hide=False):
    co,a=rigs[tag]
    co.hide_render=hide;co.hide_viewport=hide
    a.location=Vector((x,y,data['models'][tag]['H']/2+2)) - Quaternion((0,0,1),radians(angle))@Vector((0,42,0))
    a.rotation_euler.z=radians(angle)
def frame(pos,aim,w,h,lens=68):
    cam.location=pos;track(cam,aim)
    ca.lens=lens;sc.render.resolution_x=w;sc.render.resolution_y=h
def render(n):
    sc.render.filepath=str(out/'preview'/(n+'.png'))
    b.ops.render.render(write_still=True)
def both():
    pose('A',-72,-8,-27)
    pose('B',69,8,-29)
    frame((8,-598,268),(0,0,32),1920,980,70)
both()
for a in b.context.screen.areas:
    if a.type=='VIEW_3D':
        v=a.spaces.active
        v.clip_start=.1;v.clip_end=5000
        v.region_3d.view_location=(0,0,32)
        v.region_3d.view_distance=365
        v.region_3d.view_rotation=(Vector((0,0,32))-cam.location).to_track_quat('-Z','Y')
        v.overlay.show_overlays=False
        v.shading.color_type='MATERIAL';v.shading.show_cavity=True
        v.shading.cavity_type='BOTH'
b.ops.object.select_all(action='DESELECT')
b.context.view_layer.objects.active=None
plane.hide_set(True)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'SX150C.blend'),compress=True)
plane.hide_set(False)
render('01_AB')
for style in ['A','B']:
    pose('A',0,0,-29,style!='A');pose('B',0,0,-29,style!='B')
    frame((0,-321,160),(0,0,33 if style=='A' else 39),1520,1160)
    render('02_'+style)
pose('A',0,0,0,True);pose('B',0,0,0)
frame((239,220,134),(0,3,37),1520,1120,66)
render('03_ports')
# Assembly view. Movements are illustrative. The two port cradles stay fitted.
pose("B",0,0,-57)
def translate_group(cname,amount):
    for ob in b.data.collections[cname].objects:
        if ob.parent==rigs['B'][1]:ob.location.y+=amount
for ob in b.data.collections['B  /  01    Print parts'].objects:
    if ob.name.endswith('Trim'):ob.location.y-=25
    if ob.name.endswith(('Rear','PD')):ob.location.y+=58
for ob in b.data.collections['B  /  03    USB & fixings  •  mockup'].objects:
    if ob.parent==rigs['B'][1] and ob.location.y>80:ob.location.y+=58
translate_group('B  /  02    SX150C & output  •  mockup',-92)
for ob in b.data.collections['B  /  02    SX150C & output  •  mockup'].objects:
    if ob.name.startswith('Lock nut'):ob.hide_render=True
frame((0,-502,265),(-13,0,36),1920,1000,65)
render('04_assembly')
# Rear interior, lid temporarily removed.
pose('B',0,42,0)
for ob in b.data.collections['B  /  02    SX150C & output  •  mockup'].objects:
    ob.location.y+=92;ob.hide_render=False
for ob in b.data.collections['B  /  01    Print parts'].objects:
    if ob.name.endswith(('Rear','PD')):ob.hide_render=True
    if ob.name.endswith('Trim'):ob.location.y+=25
for ob in b.data.collections['B  /  03    USB & fixings  •  mockup'].objects:
    if (ob.parent==rigs['B'][1] and ob.location.y>100) or (ob.parent and ob.parent.name.startswith('PD / datum')):ob.hide_render=True
light('Inspection softbox',-40,255,124,380000,120,130,(.98,.98,1))
frame((-51,327,126),(0,61,39),1420,1140,69)
render('05_inside')
