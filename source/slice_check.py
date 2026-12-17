"""Build A1 projects and check them locally with Bambu Studio on Windows."""
from pathlib import Path
import json,os,subprocess,sys,zipfile,shutil
from xml.etree import ElementTree as ET
root=Path(__file__).resolve().parents[1]
studio=Path(os.environ.get('BAMBU_STUDIO_DIR', Path(os.environ.get('ProgramFiles', ''))/'Bambu Studio'))
if not (studio/'bambu-studio.exe').is_file():
    sys.exit('Set BAMBU_STUDIO_DIR to the Bambu Studio installation directory.')
folder=root/'.build'/'slicing'
profile=studio/'resources'/'profiles'/'BBL'
folder.mkdir(parents=True,exist_ok=True)
def settings(kind,name):
    p=list((profile/kind).rglob(name+'.json'))[0]
    d=json.loads(p.read_text('utf-8-sig'))
    base=settings(kind,d['inherits']) if d.get('inherits') else {}
    for part in d.get('include',[]):
        n=settings(kind,part)
        base.update({k:v for k,v in n.items() if k.endswith('gcode')})
    base.update(d)
    for k in ['inherits','include']:base.pop(k,None)
    return base
for t,n,k in [('machine','Bambu Lab A1 0.4 nozzle','printer_settings_id'),('process','0.20mm Standard @BBL A1','print_settings_id'),('filament','Generic PETG @BBL A1','filament_settings_id')]:
    data=settings(t,n)
    data[k]=[n] if t=='filament' else n
    if t=='process':data.update(wall_loops='4',sparse_infill_density='20%',enable_support='0',curr_bed_type='Textured PEI Plate',brim_type='no_brim')
    (folder/(t+'.json')).write_text(json.dumps(data),encoding='utf-8')
walls={'CTRL_wall','PD_wall'}
def apply_01b(raw,native):
    """Only the two USB coupons need a solid floor. Keep the other five objects at defaults."""
    meta='Metadata/model_settings.config'
    with zipfile.ZipFile(raw) as src,zipfile.ZipFile(native,'w',zipfile.ZIP_DEFLATED) as dst:
        tree=ET.fromstring(src.read(meta))
        changed=[]
        for obj in tree.findall('object'):
            name=obj.find("metadata[@key='name']").get('value')
            if name in walls:
                obj.insert(1,ET.Element('metadata',key='bottom_shell_layers',value='8'))
                changed.append(name)
        assert len(changed)==2 and set(changed)==walls
        ET.indent(tree)
        for file in src.namelist():
            dst.writestr(file,ET.tostring(tree,encoding='utf-8',xml_declaration=True)
                         if file==meta else src.read(file))

def check_01b(sliced):
    """Check actual toolpaths, since metadata alone does not confirm object overrides."""
    with zipfile.ZipFile(sliced) as z:
        model=ET.fromstring(z.read('Metadata/model_settings.config'))
        names={o.get('id'):o.find("metadata[@key='name']").get('value')
               for o in model.findall('object')}
        assert len(names)==7
        overrides={names[o.get('id')]:m.get('value') for o in model.findall('object')
                   for m in o.findall("metadata[@key='bottom_shell_layers']")}
        assert overrides=={name:'8' for name in walls},overrides
        ids={m.find("metadata[@key='identify_id']").get('value'):
             names[m.find("metadata[@key='object_id']").get('value')]
             for m in model.findall('.//model_instance')}
        gcode=z.read('Metadata/plate_1.gcode').decode('utf8')
    features={k:set() for k in walls}
    name=None
    for line in gcode.splitlines():
        if line.startswith('; start printing object, unique label id: '):
            name=ids.get(line.split(': ')[1])
        elif line.startswith('; stop printing object'):
            name=None
        elif name in walls and line.startswith('; FEATURE: '):
            features[name].add(line.removeprefix('; FEATURE: '))
    for name,paths in features.items():
        assert {'Top surface','Bottom surface','Internal solid infill'} <= paths,(name,paths)
        assert not paths & {'Bridge','Overhang wall','Floating vertical shell','Sparse infill'},(name,paths)

def build(key,material=None):
    fit=key=='00_fit'
    tag=key if not material else key+'_'+material
    path=folder/tag
    path.mkdir(exist_ok=True)
    native=root/'A1'/(key+'.3mf')
    filament=folder/'filament.json'
    profile_name='Generic PETG @BBL A1'
    if material:
        profile_name='Bambu '+material+' Basic @BBL A1'
        data=settings('filament',profile_name)
        data['filament_settings_id']=[profile_name]
        filament=path/'filament.json'
        filament.write_text(json.dumps(data),encoding='utf-8')
        native=root/'A1_materials'/(material+'_Basic')/('SX150C_'+material+'_Basic_'+key+'.3mf')
    native.parent.mkdir(parents=True,exist_ok=True)
    opts=['--arrange','0','--orient','0']
    def run(*args):
        subprocess.run([str(studio/'bambu-studio.exe'),*opts,*args],cwd=path,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
    raw=path/'raw.3mf'
    project=path/'project.3mf'
    run('--load-settings',str(folder/'machine.json')+';'+str(folder/'process.json'),'--load-filaments',filament,
        '--export-3mf',raw,root/'print'/(key+'.3mf'))
    if fit:apply_01b(raw,project)
    else:shutil.copyfile(raw,project)
    with zipfile.ZipFile(project) as z:
        assert not any('gcode' in n for n in z.namelist())
        cfg=json.loads(z.read('Metadata/project_settings.config'))
        assert cfg['printer_model']=='Bambu Lab A1' and cfg['wall_loops']=='4' and cfg['filament_settings_id']==[profile_name]
        if fit:assert cfg['bottom_shell_layers']=='3' and cfg['top_shell_layers']=='5' and cfg['enable_support']=='0'
    sliced=path/(key+'.3mf')
    run('--slice','0','--export-3mf',sliced,project)
    r=path/'result.json'
    rep=json.loads(r.read_text('utf-8'))
    assert rep['return_code']==0 and len(rep['sliced_plates'])==1
    plate=rep['sliced_plates'][0]
    assert not plate['warning_message']
    if fit:check_01b(sliced)
    shutil.copyfile(project,native)
    print(tag,round(plate['total_predication']/60,2),'min',round(plate['filaments'][0]['total_used_g'],3),'g')
    (root/'test'/('A1_'+tag+'.json')).write_text(json.dumps(rep,indent=2))

for key in sys.argv[1:] or ['00_fit','A','B']:
    if key not in {'00_fit','A','B'}:
        sys.exit('Expected 00_fit, A or B.')
    build(key)
    if key=='00_fit':
        for material in ['PLA','PETG']:build(key,material)
