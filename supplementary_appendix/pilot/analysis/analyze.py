#!/usr/bin/env python3
"""Nominal agreement for the preliminary expert evaluation. Python 3.9+, standard library only."""
import argparse, csv, json, re, hashlib, zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
C = ('D1','D2','D3','D4','D5','S1','S2')
PAIRS = {f'{i:02d}': (p,e) for i,(p,e) in enumerate([('P0281','EPS-05'),('P0207','EPS-06'),('P0332','EPS-02'),('P0145','EPS-01'),('P0211','EPS-04'),('P0240','EPS-07'),('P0486','EPS-08'),('P0337','EPS-02'),('P0259','EPS-03'),('P0361','EPS-02')],1)}
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
RATING_FIELDS = ['Evaluator', 'Pair', 'SensY ID', 'Target', 'Structure', 'Screening', *C, *(c+' codes' for c in C[:4])]
RECON_FIELDS = ['Pair', 'Reconciled structure', 'Reconciled screening']

def read_csv(path, required):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or not set(required).issubset(reader.fieldnames):
            raise ValueError(f'{path.name}: missing required columns')
        rows = list(reader)
        if any(None in r or any(r[k] is None for k in required) for r in rows):
            raise ValueError(f'{path.name}: malformed row')
        return rows

def read_coded_directory(path):
    raw = read_csv(path/'coded_ratings.csv', RATING_FIELDS)
    rec = read_csv(path/'reconciled_labels.csv', RECON_FIELDS)
    ids = sorted({clean(r['Evaluator']) for r in raw})
    return {'Participants': [{'Evaluator': e, 'Status': 'RETURNED'} for e in ids],
            'Ratings': raw, 'Reconciliation': rec}

def input_hashes(path):
    files = [path/'coded_ratings.csv', path/'reconciled_labels.csv'] if path.is_dir() else [path]
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}

def read_xlsx(path):
    with zipfile.ZipFile(path) as z:
        w=ET.fromstring(z.read('xl/workbook.xml')); rel=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        refs={r.attrib['Id']:r.attrib['Target'] for r in rel}
        strings=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            strings=[''.join(t.text or '' for t in s.findall('.//s:t',NS)) for s in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si',NS)]
        out={}
        for sh in w.findall('s:sheets/s:sheet',NS):
            target=refs[sh.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']]; target=target.lstrip('/') if target.startswith('/') else 'xl/'+target
            rows=[]
            for row in ET.fromstring(z.read(target)).findall('s:sheetData/s:row',NS):
                d={}
                for c in row.findall('s:c',NS):
                    col=re.match(r'[A-Z]+',c.attrib['r']).group(); v=c.find('s:v',NS); val=v.text if v is not None else ''
                    if c.get('t')=='s' and val!='': val=strings[int(val)]
                    elif c.get('t')=='inlineStr': val=''.join(t.text or '' for t in c.findall('.//s:t',NS))
                    d[col]=val or ''
                rows.append(d)
            if rows:
                h=rows[0]; out[sh.get('name')]=[{name:r.get(col,'') for col,name in h.items() if name} for r in rows[1:] if any(r.values())]
        return out

def clean(x): return str(x or '').strip().upper()
def pair_id(x): return str(x).strip().zfill(2)
def agreement(row):
    n=len(row); return sum(v*(v-1) for v in Counter(row).values())/(n*(n-1)) if n>=2 else None

def mean(xs): return sum(xs)/len(xs) if xs else None

def fleiss(rows):
    if not rows or len(rows[0])<2: return None,None
    n=len(rows[0]); assert all(len(r)==n for r in rows)
    po=mean([agreement(r) for r in rows]); counts=Counter(x for r in rows for x in r); total=n*len(rows)
    pe=sum((v/total)**2 for v in counts.values())
    return ((po-pe)/(1-pe) if pe<1-1e-12 else None),po

def alpha(rows):
    # Coincidence-weighted observed disagreement; singleton units excluded.
    rows=[r for r in rows if len(r)>=2]; n=sum(map(len,rows))
    if n<2:return None
    marg=Counter(x for r in rows for x in r)
    do=sum(len(r)*(1-agreement(r)) for r in rows)/n
    de=(n*n-sum(v*v for v in marg.values()))/(n*(n-1))
    return 1-do/de if de>1e-12 else None

def self_test():
    for fn in (lambda r:fleiss(r)[0],alpha):
        assert abs(fn([['Y','Y'],['N','N']])-1)<1e-12
        assert fn([['Y','Y'],['Y','Y']]) is None
        assert fn([]) is None
    assert abs(fleiss([['Y','N'],['Y','N']])[0]+1)<1e-12
    assert abs(alpha([['Y','N'],['Y','N']])+.5)<1e-12
    assert abs(alpha([['Y','Y'],['N','N','N'],['Y']])-1)<1e-12
    assert agreement(['Y','Y','N'])==1/3
    # Published-style 10 units, 14 raters, 5 categories, canonical example.
    counts=[[0,0,0,0,14],[0,2,6,4,2],[0,0,3,5,6],[0,3,9,2,0],[2,2,8,1,1],[7,7,0,0,0],[3,2,6,3,0],[2,5,3,2,2],[6,5,2,1,0],[0,2,2,3,7]]
    rows=[[str(j) for j,n in enumerate(r) for _ in range(n)] for r in counts]
    assert abs(fleiss(rows)[0]-.20993)<.0001
    print('PASS: perfect, disagreement, constant, empty, missing, canonical Fleiss example')

def write_csv(path, rows, fields):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)

def run(path,out,export_private=False):
    coded_input=path.is_dir()
    if coded_input and export_private: raise ValueError("Private exports require the original workbook")
    sheets=read_coded_directory(path) if coded_input else read_xlsx(path); participants=sheets['Participants']; raw=sheets['Ratings']; rec=sheets['Reconciliation']; errors=[]; warnings=[]
    ids=[clean(r['Evaluator']) for r in participants]; active=[]
    if len(set(ids))!=len(ids) or any(not re.fullmatch(r'E[0-9]+', e) for e in ids): raise ValueError('Evaluator IDs must be unique coded IDs (e.g. E01)')
    for r in participants:
        status=clean(r['Status']); eid=clean(r['Evaluator'])
        if status not in ('','PENDING','RETURNED','WITHDRAWN','NOT PARTICIPATING'): errors.append(f'{eid}: invalid status {status}')
        if status=='RETURNED': active.append(eid)
    data={}
    for r in raw:
        eid=clean(r['Evaluator']); p=pair_id(r['Pair']); key=(eid,p)
        if eid not in ids or p not in PAIRS or key in data: errors.append(f'Invalid/duplicate key {key}');continue
        if (r['SensY ID'],r['Target'])!=PAIRS[p]: errors.append(f'{key}: changed fixed mapping')
        data[key]=r
        if eid not in active:
            if any(clean(r.get(c)) for c in C): warnings.append(f'{key}: ratings outside RETURNED panel ignored; check status')
            continue
        for c in C:
            v=clean(r.get(c)); allowed={'','SKIP','Y','N','U'}|({'NA'} if c in ('D3','D4') else set())
            if v not in allowed: errors.append(f'{key} {c}: invalid rating {v}')
            if not coded_input and v in ('N','U','NA') and not str(r.get('Evidence','')).strip(): warnings.append(f'{key} {c}: evidence field blank')
        for c in C[:4]:
            v=clean(r.get(c+' codes')); tokens=re.split(r'[,;/\s]+',v) if v else []
            if any(t not in ('P','L','A') for t in tokens): errors.append(f'{key} {c}: invalid reason code {v}')
            if v and clean(r.get(c))!='N': warnings.append(f'{key} {c}: code without N')
        for field,allowed in [('Structure',{'','S','M','U','SKIP'}),('Screening',{'','T','A','M','U','SKIP'})]:
            if clean(r.get(field)) not in allowed:errors.append(f'{key}: invalid {field}')
    for e in active:
        for p in PAIRS:
            if (e,p) not in data: errors.append(f'Missing row {(e,p)}')
    recon={}
    for r in rec:
        p=pair_id(r['Pair']); s=clean(r.get('Reconciled structure')); t=clean(r.get('Reconciled screening'))
        if p not in PAIRS or p in recon: errors.append(f'Invalid reconciliation pair {p}');continue
        if s not in ('','S','M','U') or t not in ('','T','A','M','U'):errors.append(f'{p}: invalid reconciliation')
        if not coded_input and (s or t) and not str(r.get('Rationale','')).strip(): warnings.append(f'{p}: reconciliation rationale blank')
        recon[p]=(s,t)
    if errors: raise ValueError('\n'.join(errors))
    if not active: raise ValueError('No returned evaluators: no empirical analysis can be run.')
    out.mkdir(parents=True,exist_ok=False)
    def ratings(p,c):return [clean(data[(e,p)].get(c)) for e in active if clean(data[(e,p)].get(c)) not in ('','SKIP')]
    def summarize(ps,c):
        rows=[ratings(p,c) for p in ps]; complete=[r for r in rows if len(active)>=2 and len(r)==len(active)]; k,po=fleiss(complete); vals=Counter(x for r in rows for x in r); n=sum(vals.values()); avail=[agreement(r) for r in rows if len(r)>=2]; skip=sum(clean(data[(e,p)].get(c))=='SKIP' for p in ps for e in active)
        return dict(criterion=c,pairs=len(ps),panel=len(active),rated=n,blank=len(ps)*len(active)-n-skip,skipped=skip,Y=vals['Y'],N=vals['N'],U=vals['U'],NA=vals['NA'],complete_pairs=len(complete),available_pairs_2plus=len(avail),fleiss_kappa=k,observed_complete=po,observed_available=mean(avail),krippendorff_alpha=alpha(rows),alpha_status=('defined' if alpha(rows) is not None else ('insufficient comparable ratings' if not avail else 'no category variation')),kappa_status='defined' if k is not None else ('insufficient complete panel' if not complete else 'no category variation'))
    main=[summarize(list(PAIRS),c) for c in C]; fields=list(main[0]);write_csv(out/'agreement.csv',main,fields)
    groups=[]
    for eps in sorted({e for _,e in PAIRS.values()}): groups.append(('proposed EPS',eps,[p for p,(_,e) in PAIRS.items() if e==eps]))
    for s in ('S','M','U','unreconciled'):groups.append(('reconciled structure',s,[p for p in PAIRS if (recon.get(p,('',''))[0] or 'unreconciled')==s]))
    groups.append(('secondary','confirmed sole target',[p for p in PAIRS if recon.get(p,('',''))[1]=='T']))
    group_rows=[]
    for typ,label,ps in groups:
        if not ps:continue
        for c in C:
            row=summarize(ps,c); row.pop('fleiss_kappa');row.pop('krippendorff_alpha');row.pop('kappa_status');row.pop('alpha_status');group_rows.append(dict(group_type=typ,group=label,**row))
    write_csv(out/'descriptive_groups.csv',group_rows,['group_type','group']+[f for f in fields if f not in ('fleiss_kappa','krippendorff_alpha','kappa_status','alpha_status')])
    per=[]
    for p in PAIRS:
        for c in C:
            r=ratings(p,c);cnt=Counter(r);per.append(dict(pair=p,target=PAIRS[p][1],criterion=c,rated=len(r),Y=cnt['Y'],N=cnt['N'],U=cnt['U'],NA=cnt['NA'],observed=agreement(r)))
    write_csv(out/'pair_disagreement.csv',per,list(per[0]))
    screen=[]
    for p in PAIRS:
        for field in ('Screening','Structure'):
            v=[clean(data[(e,p)].get(field)) for e in active]; r=[x for x in v if x not in ('','SKIP')]; cnt=Counter(r)
            screen.append(dict(pair=p,field=field,**{x:cnt[x] for x in ('T','A','M','S','U')},blank=v.count(''),skipped=v.count('SKIP'),observed=agreement(r)))
    write_csv(out/'screening_structure.csv',screen,list(screen[0]))
    diagnostic=[]
    for c in C[:4]:
        cnt=Counter(t for e in active for p in PAIRS for t in set(re.split(r'[,;/\s]+',clean(data[(e,p)].get(c+' codes')))) if t and clean(data[(e,p)].get(c))=='N')
        diagnostic.append(dict(criterion=c,**{t:cnt[t] for t in ('P','L','A')}))
    write_csv(out/'diagnostic_codes.csv',diagnostic,['criterion','P','L','A'])
    # Coded ratings are sufficient to reproduce the quantitative analysis.
    # They contain no free text or identity keys; release still requires approval.
    coded=[]
    for e in active:
        for p,(sensy_id,target) in PAIRS.items():
            row=data[(e,p)]
            coded.append(dict(Evaluator=e,Pair=p,**{'SensY ID':sensy_id,'Target':target},
                              **{f:clean(row.get(f)) for f in RATING_FIELDS[4:]}))
    write_csv(out/'coded_ratings.csv',coded,RATING_FIELDS)
    write_csv(out/'reconciled_labels.csv',[{'Pair':p,'Reconciled structure':recon.get(p,('',''))[0],
               'Reconciled screening':recon.get(p,('',''))[1]} for p in PAIRS],RECON_FIELDS)
    # Explicit opt-in; keep all free-text exports access-controlled.
    if export_private:
        write_csv(out/'private_ratings.csv',[data[(e,p)] for e in active for p in PAIRS],list(raw[0]))
        write_csv(out/'private_feedback.csv',[r for r in participants if clean(r['Evaluator']) in active],list(participants[0]))
    ks=[r['fleiss_kappa'] for r in main[:5] if r['fleiss_kappa'] is not None]
    summary=dict(input_sha256=input_hashes(path),returned_evaluators=len(active),planned_pairs=10,actual_rated_pairs=sum(any(ratings(p,c) for c in C) for p in PAIRS),ratings=sum(r['rated'] for r in main),expected_ratings=len(active)*10*7,defined_D1_D5_range=[min(ks),max(ks)] if ks else None,undefined_D1_D5=[r['criterion'] for r in main[:5] if r['fleiss_kappa'] is None],warnings=warnings)
    (out/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(summary,indent=2,ensure_ascii=False))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',nargs='?',type=Path,help='Completed XLSX workbook or directory containing coded_ratings.csv and reconciled_labels.csv')
    ap.add_argument('--out',type=Path,default=Path('results'),help='New output directory (must not exist)')
    ap.add_argument('--self-test',action='store_true')
    ap.add_argument('--export-private',action='store_true',help='Opt-in to private free-text exports from XLSX; never publish these automatically')
    a=ap.parse_args()
    if a.self_test:self_test()
    if a.input:run(a.input,a.out,export_private=a.export_private)
    elif not a.self_test:ap.error('Provide an input workbook/directory or --self-test')
