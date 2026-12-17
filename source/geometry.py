"""SX150C / twin USB-C / v0.1. All distances in mm.
Blender's Python 3.13 + numpy + manifold3d 4.0. No add-ons required to view the .blend.
Run this generator before render.py if a dimension changes.
X right, Y front -> rear, Z up. Origin on center of main front face.
"""
import sys, json, struct, zipfile, itertools
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(OUT/'.build'/'lib'))
import numpy as np
from manifold3d import Manifold as M, CrossSection as C, OpType, Error

# Parameters to verify against the purchased parts
SW, SH, EAR_W, EAR_H, EAR_Z = 78.4,44.4,81.4,12.4,0.
FACE, SIDE, BACK, REAR = 2.2,2.4,2.6,83.4
POST_HOLE, POST_COLLAR = 8.1,12.8
TRIM, TAPE = 1.6,0.15
CY=66.0
# width, PCB length inward, PCB bottom to USB center, wall recess, body to rear stop
USB={'PD':(10,13,2.55,1.50,13.45),'CTRL':(16,17,3.25,0.8,17.45)}
models={
 'A': dict(W=116,H=62,sx=11,sz=0,posts=[(-43.5,12),(-43.5,-12)],pd=-31,fan=9),
 'B': dict(W=98,H=78,sx=0,sz=9,posts=[(9.525,-25),(-9.525,-25)],pd=-31,fan=0)}
R=6.5
def box(w,d,h,x,y,z):
    return M.cube((w,d,h),True).translate((x,y,z))
def add(*parts):return M.batch_boolean(list(parts),OpType.Add)
def cut(a,*parts):return M.batch_boolean([a,*parts],OpType.Subtract)
def rr(w,h,r):
    if not r:return C.square((w,h),True)
    r=min(r,w/2-.001,h/2-.001)
    return C.square((w-2*r,h-2*r),True).offset(r,quality=48)
def yrect(w,h,r,y0,y1,x=0,z=0):
    return rr(w,h,r).extrude(y1-y0).rotate((-90,0,0)).translate((x,y0,z))
def xrect(d,h,r,x0,x1,y,z):
    return rr(d,h,r).extrude(x1-x0).rotate((90,0,90)).translate((x0,y,z))
def zrect(w,d,r,z0,z1,x,y):
    return rr(w,d,r).extrude(z1-z0).translate((x,y,z0))
def bore(d,y0,y1,x,z):
    return M.cylinder(y1-y0,d/2,quality=64).rotate((-90,0,0)).translate((x,y0,z))
def shell(w,h,a,b,cf,cb):
    # Chamfers on outside edges
    slabs=[yrect(w,h,R,a+cf,b-cb)]
    if cf:slabs.append(yrect(w-2*cf,h-2*cf,R-cf,a,a+.04))
    if cb:slabs.append(yrect(w-2*cb,h-2*cb,R-cb,b-.04,b))
    return M.batch_hull(slabs)
def window(x,z):
    return add(yrect(SW,SH,0,-4,5,x,z),yrect(EAR_W,EAR_H,0,-4,5,x,z+EAR_Z))
def span(name):return 6.65 if name=='PD' else 5.1
def holder(name):
    w,d,h,rec,L=USB[name]
    # Screw blocks outboard of strap. Gap in guide rails for 2.5 mm tie.
    r=w/2
    floor=-h-1.4
    base=box(w+4.6,L+1.65,2.2,0,(L+1.65)/2,floor-1.1)
    base=cut(base,box(w-3,L+2,6,0,L+.1,floor))
    arms=[]
    for s in (-1,1):
        arms += [box(1.55,L+.1,1.6,s*(r-.72),(L+.1)/2,-h-.8),
            box(1.7,L+1.65,2.9,s*(r+1.15),(L+1.65)/2,-h-.15),
            box(3.2,1.65,3.8,s*(r+.4),L+.825,-h+.1),
            yrect(6.3+(span(name)-5.1),8.0,1.1,0,9.2,s*(r+(.5*span(name)+2.55)),floor-2.2+4)]
    base=add(base,*arms)
    for s in (-1,1):
        base=cut(base,box(1.9,3.55,18,s*(r+1.065),4.95,0),
                 bore(2.0,-.5,8.25,s*(r+span(name)),floor-2.2+4))
    return base
def opening(name,t):
    w,d,h,rec,L=USB[name]
    return add(yrect(10.3,4.7,2.2,-t-1,1),
               yrect(17.4,8.8,3.1,-t-1,-t+rec),
               *[bore(2.85,-t-1,1,s*(w/2+span(name)),-h+.4) for s in [-1,1]])
def ctrl(a):return a.rotate((0,0,90)).translate((W/2-SIDE,CY,0))
def pdpos(a):return a.rotate((0,0,180)).translate((pd,REAR,0))
# Shallow face lettering, formed from straight strokes with flat ends.
glyph={'P':[(0,0),(0,4),(2,4),(2,2),(0,2)],
       'D':[(0,0),(0,4),(1.4,4),(2,3.4),(2,.6),(1.4,0),(0,0)],
       'I':[(1,0),(1,4)],'N':[(0,0),(0,4),(2,0),(2,4)],
       'C':[(2,4),(0,4),(0,0),(2,0)],'T':[(0,4),(2,4),None,(1,4),(1,0)],
       'R':[(0,0),(0,4),(2,4),(2,2),(0,2),None,(.6,2),(2,0)],'L':[(0,4),(0,0),(2,0)]}
def label(word,t):
    paths=[]
    for i,ch in enumerate(word):
        if ch==' ':continue
        prev=None
        for pt in glyph[ch]:
            if not pt:prev=None;continue
            a=box(.56,.56,.56,(i-len(word)/2)*3.35+.67+pt[0],-t+.15,7.25+pt[1])
            if prev is not None:paths.append(M.batch_hull([a,prev]))
            prev=a
    return add(*paths)
def vent_body(style):
    cuts=[]
    for i in range(-5,6):
        a=zrect(3.0,35,1.4,H/2-4,H/2+1,0,0)
        if style=='B':a=a.rotate((0,0,-25))
        cuts.append(a.translate((fan+i*5.45,29.5,0)))
    for i in range(-3,4):
        for k in [-1,1]:
            x=k*W/2
            cuts.append(xrect(34,3,1.4,x-4,x+4,28,i*5.6+sz*.5))
    return cuts
def corners():
    return [(s*(W/2-6.2),v*(H/2-6.2)) for s,v in itertools.product([-1,1],repeat=2)]
def build(style):
    body=cut(shell(W,H,0,REAR,.6,.35),
       yrect(W-2*SIDE,H-2*SIDE,R-SIDE,FACE,REAR+1),
       window(sx,sz),*[bore(POST_HOLE,-1,4,x,z) for x,z in posts],
       *vent_body(style),ctrl(opening('CTRL',SIDE)),ctrl(label('CTRL',SIDE)))
    lid=shell(W,H,REAR,REAR+BACK,.35,.6)
    for x,z in corners():
        lead=box(.8,.35,.8,np.sign(x)*(W/2-2.8),48.3,np.sign(z)*(H/2-2.8))
        boss=M.batch_hull([bore(9.3,61,REAR,x,z),lead])
        body=cut(body+boss,bore(2.5,REAR-12,REAR+1,x,z))
        lid=cut(lid,bore(3.4,REAR-1,REAR+BACK+1,x,z))
    lid=cut(lid,pdpos(opening('PD',BACK)),pdpos(label('PD IN',BACK)),
           *[yrect(3,32,1.4,REAR-1,REAR+BACK+1,fan+(6 if style=="B" else 0)+i*5.15,sz) for i in range(-4,5)])
    bezel=cut(shell(W-.2,H-.2,-TAPE-TRIM,-TAPE,.45,0),
             yrect(84.2,49.2,2.8,-3,1,sx,sz),*[bore(POST_COLLAR,-3,.5,x,z) for x,z in posts])
    return dict(Shell=body,Rear=lid,PD=pdpos(holder('PD')),CTRL=ctrl(holder('CTRL')),Trim=bezel)

def inspect(m,tag):
    assert m.status()==Error.NoError and len(m.decompose())==1,(tag,m.status(),len(m.decompose()))
    mesh=m.to_mesh()
    v=np.array(mesh.vert_properties[:,:3],dtype=np.float64)
    f=np.array(mesh.tri_verts,dtype=np.int32)
    p=v[f]
    vec=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    mag=np.linalg.norm(vec,axis=1)
    assert min(mag)>1e-8,(tag,min(mag))
    assert len(np.unique(v,axis=0))==len(v),tag
    edges=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
    e,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(n==2) and len(np.unique(edges,axis=0))==2*len(e),tag
    return v,f,vec/mag[:,None]
def save(path,m,tag):
    v,f,n=inspect(m,tag)
    buf=np.zeros(len(n),dtype=[('n','<3f'),('v','<9f'),('att','<u2')])
    buf['n']=n
    buf['v']=v[f].reshape((-1,9))
    with open(path,'wb') as file:
        file.write(b'SX150C  mm  /  design verification sample'.ljust(80,b' '))
        file.write(struct.pack('<I',len(n)))
        file.write(buf.tobytes())
    return v,f
def pack(name,items,layout):
    dims={}
    xml=['<?xml version="1.0" encoding="UTF-8"?>','<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>']
    build=['<build>']
    rect=[]
    for i,(key,a) in enumerate(items.items(),1):
        part=a.simplify(.0001)
        if key=='CTRL':part=part.rotate((0,0,-90))
        # 01B: both fit coupons sit on their flat inside faces, with the USB recess facing up.
        orient=-90 if key in ('Rear','PD','CTRL_wall','PD_wall') else 90
        part=part.rotate((orient,0,0))
        x0,y0,z0,x1,y1,z1=part.bounding_box()
        part=part.translate((-(x0+x1)/2,-(y0+y1)/2,-z0))
        path=OUT/'print'/name
        path.mkdir(parents=True,exist_ok=True)
        v,f=save(path/(key+'.stl'),part,name+'/'+key)
        w,d,z=np.ptp(v,axis=0)
        dims[key]=dict(mm=[round(float(t),3) for t in [w,d,z]],solid_cm3=round(a.volume()/1000,3),triangles=len(f))
        print(name,key,dims[key])
        x,y=layout[key]
        assert 3<x-w/2<x+w/2<253 and 3<y-d/2<y+d/2<253 and z<253
        for u,b,j,k in rect:assert abs(u-x)>(w+j)/2+3 or abs(b-y)>(k+d)/2+3
        rect.append((x,y,w,d))
        xml.append(f'<object id="{i}" type="model" name="{key}"><mesh><vertices>')
        xml.extend(f'<vertex x="{x0:.7f}" y="{y0:.7f}" z="{z0:.7f}"/>' for x0,y0,z0 in v)
        xml.append('</vertices><triangles>')
        xml.extend(f'<triangle v1="{k}" v2="{j}" v3="{l}"/>' for k,j,l in f)
        xml.append('</triangles></mesh></object>')
        build.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>')
    with zipfile.ZipFile(OUT/'print'/(name+'.3mf'),'w',compression=zipfile.ZIP_DEFLATED) as file:
        file.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        file.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        file.writestr('3D/3dmodel.model','\n'.join(xml+['</resources>']+build+['</build></model>']))
    return dims
def collision(items):
    tests=0
    envelope={
       'SX core':box(78,47.8,44,sx,24,sz),
       'SX lip':yrect(83,48,2.6,-2,0,sx,sz),
       'post +':bore(7.9,-7,14,*posts[0]),'post -':bore(7.9,-7,14,*posts[1])}
    for n,tf in [('CTRL',ctrl),('PD',pdpos)]:
        w,d,h,rec,L=USB[n]
        envelope[n+' board']=tf(box(w,d,h-1.65,0,d/2,(-h-1.65)/2))
        envelope[n+' plug']=tf(yrect(9.1,3.25,1.55,-1.7,6.8))
    items={**items,'ISO mounting space':box(26,18,10,0,66.5,-H/2+SIDE+5)}
    for (key,a),(other,b) in itertools.combinations({**items,**envelope}.items(),2):
        if key not in items and other not in items:continue
        err=(a^b).volume()
        assert err<1e-4,(key,other,err)
        tests+=1
    return tests
if __name__=='__main__':
    report={}
    for style,params in models.items():
        globals().update(params)
        items=build(style)
        report[style]={'zero_overlap_checks':collision(items)}
        folder=OUT/'source'/'assembly'/style
        folder.mkdir(exist_ok=True,parents=True)
        for key,part in items.items():save(folder/(key+'.stl'),part.simplify(.0001),key)
        report[style]['parts']=pack(style,items,dict(Shell=(66,83),Rear=(190,83),Trim=(66,172),CTRL=(165,161),PD=(212,161)))
    # Representative cutouts in their actual wall thickness. A 2.5 mm pilot sample.
    coupons={'SX_ring':cut(yrect(89,54,3,0,FACE),window(0,0)),
             'Posts':cut(yrect(36,18,2,0,FACE),*[bore(d,-2,4,x,0) for x,d in [(-9.5,8.0),(9.5,POST_HOLE)]]),
             'CTRL_wall':cut(yrect(36,23,2,-SIDE,0,z=2),opening('CTRL',SIDE),label('CTRL',SIDE)),
             'PD_wall':cut(yrect(34,23,2,-BACK,0,z=2),opening('PD',BACK),label('PD IN',BACK)),
             'CTRL':items['CTRL'],'PD':items['PD'],
             'Pilot':cut(yrect(10,10,2,0,12),bore(2.5,1,13,0,0))}
    report['00_fit']=pack('00_fit',coupons,dict(SX_ring=(91,110),Posts=(166,94),PD_wall=(165,122),CTRL_wall=(92,158),CTRL=(135,157),PD=(171,157),Pilot=(206,120)))
    (OUT/'source'/'params.json').write_text(json.dumps(dict(models=models,USB=USB,side=SIDE,face=FACE,rear=REAR,back=BACK,cy=CY),indent=2))
    (OUT/'test'/'geometry.json').write_text(json.dumps(report,indent=2))
