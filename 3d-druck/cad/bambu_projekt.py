# Erzeugt Bambu-Studio-Projektdateien (.3mf mit Einstellungen) fuer den P2S, Stand 15.12.2026
# Vorher: git clone --depth 1 --filter=blob:none --sparse https://github.com/bambulab/BambuStudio /home/claude/bbl/bs
#   git sparse-checkout set --no-cone '/resources/profiles/BBL/**' '/resources/calib/pressure_advance/*.3mf'
# STL-Dateien nach /home/claude/out (Kappe und Sensor aus dem Repo 3d-druck/stl, Abdeckung aus kabelabdeckung.py)
import json,glob,os
B='/home/claude/bbl/bs/resources/profiles/BBL'
IDX={}
for f in glob.glob(B+'/*/*.json'):
    d=json.load(open(f)); IDX[(f.split('/')[-2],d['name'])]=d
META={'type','name','inherits','from','setting_id','instantiation','description','include','compatible_printers','compatible_prints'}
def flat(kind,name):
    d=IDX[(kind,name)]; r={}
    if d.get('inherits'): r.update(flat(kind,d['inherits']))
    for i in d.get('include',[]): r.update(flat(kind,i))
    r.update({k:v for k,v in d.items() if k not in META})
    return r
import sys,json,zipfile,re,os,numpy as np,trimesh
BS='/home/claude/bbl/bs/'
T=json.loads(zipfile.ZipFile(BS+'resources/calib/pressure_advance/auto_pa_line_single_all.3mf').read('Metadata/project_settings.config'))
VER='02.07.01.02'
PROC,MACH='0.20mm Standard @BBL P2S','Bambu Lab P2S 0.4 nozzle'
p0,m0=flat('process',PROC),flat('machine',MACH)
h2=set(flat('process','0.20mm Standard @BBL H2S'))|set(flat('machine','Bambu Lab H2S 0.4 nozzle'))|set(flat('filament','Bambu PLA Basic @BBL H2S'))
O='/home/claude/out/'

def settings(fils,colors,over):
    n=len(fils); F=[flat('filament',f) for f in fils]
    for k in over: assert k in p0 or k in T,k
    c={}
    for k,v in T.items():               # reine Programm-Standardwerte, die kein Profil setzt
        if k in p0 or k in m0 or k in F[0] or k in h2: continue
        if isinstance(v,list) and len(v)==12: v=[v[0]]*n
        c[k]=v
    c.update(p0); c.update(m0)
    for k in F[0]:
        if k in('compatible_printers_condition','compatible_prints_condition','filament_id'): continue
        vals=[f[k] if isinstance(f[k],list) else [f[k]] for f in F]
        c[k]=[x for v in vals for x in v]
    for k in('compatible_printers_condition','compatible_prints_condition'): c.pop(k,None)
    var=F[0]['filament_extruder_variant']
    c.update({'version':VER,'from':'project','name':'project_settings',
      'print_settings_id':PROC,'printer_settings_id':MACH,'filament_settings_id':fils,
      'filament_ids':[f['filament_id'] for f in F],
      'filament_self_index':[str(i+1) for i in range(n) for _ in var],
      'print_compatible_printers':[MACH],'filament_colour':colors,'filament_multi_colour':colors,
      'filament_colour_type':['1']*n,'default_filament_colour':['']*n,
      'filament_map':['1']*n,'filament_volume_map':['0']*n,'filament_nozzle_map':['0']*n,
      'flush_volumes_vector':['140']*(2*n),
      'flush_volumes_matrix':['0'] if n==1 else ['0','670','190','0'],
      'nozzle_volume_type':['Standard'],'curr_bed_type':'Textured PEI Plate','brim_type':'auto_brim',
      'wipe_tower_x':['165'],'wipe_tower_y':['190'],
      'different_settings_to_system':[';'.join(sorted(over))]+['']*(n+1),'inherits_group':['']*(n+2)})
    for k in('extruder_ams_count','extruder_full_stats','extruder_nozzle_stats','start_end_points','nozzle_type'):
        if k not in m0: c.pop(k,None)
    if 'pre_start_fan_time' in c: c['pre_start_fan_time']=[c['pre_start_fan_time'][0]]*n
    c.update(over)
    return dict(sorted(c.items()))

NS='xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
H='<?xml version="1.0" encoding="UTF-8"?>\n'
def mesh_xml(i,oi,m,c):
    v=m.vertices-c
    return (f'  <object id="{i}" p:UUID="{oi:04x}{i:04x}-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <mesh>\n    <vertices>\n'
      +''.join('     <vertex x="%.6g" y="%.6g" z="%.6g"/>\n'%tuple(a) for a in v)+'    </vertices>\n    <triangles>\n'
      +''.join('     <triangle v1="%d" v2="%d" v3="%d"/>\n'%tuple(a) for a in m.faces)+'    </triangles>\n   </mesh>\n  </object>\n')

def projekt(out,title,platten,cfg):
    """platten: (Plattenname, Reihenfolge 'by layer'/'by object', Objekte)
       Objekte: (Name, [(Teilname, stl, Filament)], (x,y) auf der Platte, {Objekt-Einstellungen})"""
    n=len(platten); cols=int(np.ceil(np.sqrt(n))); S=256*1.2      # Plattenraster wie PartPlate.cpp
    cfg['wipe_tower_x']=['165']*n; cfg['wipe_tower_y']=['190']*n
    objs=[(o[0],o[1],(o[2][0]+(i%cols)*S,o[2][1]-(i//cols)*S),o[3],i) for i,pl in enumerate(platten) for o in pl[2]]
    files={};res='';items='';ms='';inst=['']*n;asm='';rels='';nid=sum(len(o[1]) for o in objs)+1; pid=1
    for oi,(name,parts,(x,y),over,pi) in enumerate(objs,1):
        for k in over: assert k in cfg,k
        ov=''.join(f'    <metadata key="{k}" value="{v}"/>\n' for k,v in over.items())
        ms_=[trimesh.load(O+s) for _,s,*_ in parts]
        b=np.array([[m.bounds[0] for m in ms_],[m.bounds[1] for m in ms_]]); lo,hi=b[0].min(0),b[1].max(0)
        c=(lo+hi)/2; hz=(hi-lo)[2]/2; path=f'3D/Objects/object_{oi}.model'
        body=comps=pp=''; fc=sum(len(m.faces) for m in ms_); oid=nid; nid+=1
        for (pn,s,f,*sub),m in zip(parts,ms_):
            typ=sub[0] if sub else 'normal_part'
            body+=mesh_xml(pid,oi,m,c)
            comps+=f'    <component p:path="/{path}" objectid="{pid}" p:UUID="{oi:04x}{pid:04x}-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
            pp+=(f'    <part id="{pid}" subtype="{typ}">\n      <metadata key="name" value="{pn}"/>\n'
                 f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{f}"/>\n'
                 f'      <mesh_stat face_count="{len(m.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n')
            pid+=1
        files[path]=H+f'<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n{body} </resources>\n <build/>\n</model>\n'
        res+=f'  <object id="{oid}" p:UUID="{oi:08x}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <components>\n{comps}   </components>\n  </object>\n'
        tr=f'1 0 0 0 1 0 0 0 1 {x:.6g} {y:.6g} {hz:.6g}'
        items+=f'  <item objectid="{oid}" p:UUID="{oid:08x}-b1ec-4553-aec9-835e5b724bb4" transform="{tr}" printable="1"/>\n'
        ms+=f'  <object id="{oid}">\n    <metadata key="name" value="{name}"/>\n    <metadata key="extruder" value="{parts[0][2]}"/>\n{ov}    <metadata face_count="{fc}"/>\n{pp}  </object>\n'
        inst[pi]+=f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{100+oi}"/>\n    </model_instance>\n'
        asm+=f'   <assemble_item object_id="{oid}" instance_id="0" transform="{tr}" offset="0 0 0" />\n'
        rels+=f' <Relationship Target="/{path}" Id="rel-{oi}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
    R='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
    md=lambda k,v:f' <metadata name="{k}">{v}</metadata>\n'
    files['3D/3dmodel.model']=H+f'<model unit="millimeter" xml:lang="en-US" {NS}>\n'+md('Application','BambuStudio-'+VER)+md('BambuStudio:3mfVersion','1')+md('CreationDate','2026-12-15')+md('ModificationDate','2026-12-15')+md('Title',title)+f' <resources>\n{res} </resources>\n <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n{items} </build>\n</model>\n'
    files['3D/_rels/3dmodel.model.rels']=H+R+rels+'</Relationships>'
    files['_rels/.rels']=H+R+' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>'
    files['[Content_Types].xml']=H+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>'
    files['Metadata/project_settings.config']=json.dumps(cfg,indent=4,ensure_ascii=False)
    plates=''.join(f'  <plate>\n    <metadata key="plater_id" value="{i}"/>\n    <metadata key="plater_name" value="{pl[0]}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="print_sequence" value="{pl[1]}"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n{inst[i-1]}  </plate>\n' for i,pl in enumerate(platten,1))
    files['Metadata/model_settings.config']=H+f'<config>\n{ms}{plates}  <assemble>\n{asm}  </assemble>\n</config>\n'
    files['Metadata/slice_info.config']=H+f'<config>\n  <header>\n    <header_item key="X-BBL-Client-Type" value="slicer"/>\n    <header_item key="X-BBL-Client-Version" value="{VER}"/>\n  </header>\n</config>\n'
    order=['[Content_Types].xml']+[k for k in files if k!='[Content_Types].xml']
    with zipfile.ZipFile(O+out,'w',zipfile.ZIP_DEFLATED) as z:
        for k in order: z.writestr(k,files[k])
    print(out,os.path.getsize(O+out),len(cfg))

MAT={'ASA':'Generic ASA @BBL P2S','PETG':'Generic PETG @BBL P2S'}
STAB={'wall_loops':'4','sparse_infill_density':'60%'}; SW=['#000000','#FFFFFF']
KAPPE=[('Koerper schwarz','motor_kappe_v04_koerper.stl',1),('Zeichen weiss','motor_kappe_v04_zeichen.stl',2)]
# Kappe: Decke innen (Ø 36, Sichtloch in der Mitte) braucht Stuetzen, sonst Meldung 'fliegender Traeger' (17.12.2026).
# Baumstuetzen (auto) trugen die Decke nicht ganz und setzten sich an Rillen und Zaehne. Darum normale Stuetzen (snug, manuell)
# nur dort, wo das Stuetzvolumen liegt: Zylinder Ø 34,6 von 13,0 bis 14,4 mm ueber der Platte.
e=trimesh.creation.cylinder(radius=17.3,height=1.4,sections=96); e.apply_translation([0,0,5.9+13.7]); e.export(O+'kappe_stuetzzone.stl')
KAPPE.append(('Stuetzzone innen','kappe_stuetzzone.stl',1,'support_enforcer'))
ST={'enable_support':'1','support_on_build_plate_only':'1'}
STK={**ST,'support_type':'normal(manual)','support_style':'snug'}
for mat,fil in MAT.items():
    # Nach Objekt: Abstand zwischen den Teilen mind. 72 mm, Hoehe unter 32,5 mm (Fuehrungsstange P2S), Reihenfolge = Objektliste.
    # Bei mehreren Objekten laesst Bambu Studio dabei den Reinigungsturm weg (Print.cpp), zweifarbig geht trotzdem.
    projekt(f'Heizungsknopf_alle_Teile_{mat}_v3.3mf','Heizungsknopf alle Teile',[
      ('1 Objekt fuer Objekt','by object',[
         ('1 Magnethuelse',[('Magnethuelse','motor_v04b_magnethuelse.stl',1)],(125,190),{}),
         ('2 Kappe v0.4',KAPPE,(55,60),STK),
         ('3 Kabelabdeckung v0.2',[('Kabelabdeckung','kabelabdeckung_v02.stl',1)],(195,60),{'brim_type':'outer_only'})]),
      ('2 Sensorhalter','by layer',[('Sensorhalter',[('Sensorhalter','motor_v04b_sensorhalter.stl',1)],(128,128),ST)]),
     ],settings([fil,fil],SW,STAB))
    # Nur die Kappe, nach Layer, darum mit Reinigungsturm -> saubere Zahlen
    projekt(f'Kappe_mit_Zahlen_{mat}_v3.3mf','Kappe mit Zahlen',[('Kappe mit Zahlen','by layer',[('Kappe v0.4',KAPPE,(118,118),STK)])],settings([fil,fil],SW,STAB))
