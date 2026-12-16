"""Build A1 projects and check them locally with Bambu Studio on Windows."""
from pathlib import Path
import json,os,subprocess,sys,zipfile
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
for key in sys.argv[1:] or ['00_fit','A','B']:
    if key not in {'00_fit','A','B'}:
        sys.exit('Expected 00_fit, A or B.')
    path=folder/key
    path.mkdir(exist_ok=True)
    target=root/'A1'
    target.mkdir(exist_ok=True)
    native=target/(key+'.3mf')
    options=[str(studio/'bambu-studio.exe'),'--load-settings',str(folder/'machine.json')+';'+str(folder/'process.json'),'--load-filaments',str(folder/'filament.json'),'--arrange','0','--orient','0']
    subprocess.run(options+['--export-3mf',str(native),str(root/'print'/(key+'.3mf'))],cwd=path,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
    with zipfile.ZipFile(native) as z:
        assert not any('gcode' in n for n in z.namelist())
        cfg=json.loads(z.read('Metadata/project_settings.config'))
        assert cfg['printer_model']=='Bambu Lab A1' and cfg['wall_loops']=='4' and cfg['filament_type']==['PETG']
    p=subprocess.run([options[0],'--slice','0','--arrange','0','--orient','0','--export-3mf',key+'.3mf',str(native)],cwd=path,creationflags=subprocess.CREATE_NO_WINDOW)
    r=path/'result.json'
    print(key,p.returncode,r.read_text('utf-8')[:1800] if r.exists() else 'No report')
    if p.returncode:sys.exit(p.returncode)
    rep=json.loads(r.read_text())
    assert not rep['sliced_plates'][0]['warning_message']
    (root/'test'/('A1_'+key+'.json')).write_text(json.dumps(rep,indent=2))
