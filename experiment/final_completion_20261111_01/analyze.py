"""Offline, deterministic comparison. No API calls; never overwrite outputs."""
import argparse, collections, csv, hashlib, io, json, os, platform
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DRUGS = {'Sertraline': ('D020280', 'CTD_D020280_ixns_20261103222612.csv'),
         'Tramadol': ('D014147', 'CTD_D014147_ixns_20261103223143.csv'),
         'Dextromethorphan': ('D003915', 'CTD_D003915_ixns_20261103223247.csv')}
ENDPOINT = 'CTD_D020230_genes_20261110223909.csv'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load(p):
    raw = p.read_bytes()
    text = raw.decode('utf-8-sig')
    reader = csv.DictReader(io.StringIO(text, newline=''))
    rows = list(reader)
    if not reader.fieldnames or any(None in row or None in row.values() for row in rows):
        raise ValueError('Malformed or ragged CSV: ' + str(p))
    return reader.fieldnames, rows

def write_csv(out, name, fields, rows):
    with (out / name).open('x', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)

def run(out):
    out = out.resolve()
    if ROOT / 'experiment' not in out.parents:
        raise ValueError('Output must be a fresh subdirectory of experiment')
    out.mkdir(parents=True, exist_ok=False)
    os.environ['MPLCONFIGDIR'] = str(out / 'matplotlib_cache')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11, 'savefig.dpi':200})
    paths = [ROOT/'data'/ENDPOINT, ROOT/'data'/'CTD_D020230_chemicals_20261103232907.csv', ROOT/'data'/'referenceEntities.json']
    paths += [ROOT/'data'/v[1] for v in DRUGS.values()]
    before = {str(p.relative_to(ROOT)): sha(p) for p in paths}
    fields, ep = load(paths[0])
    required = {'Gene Symbol','Gene ID','Disease Name','Disease ID','Direct Evidence','Inference Network','Inference Score','Reference Count'}
    if not required.issubset(fields): raise ValueError('Missing endpoint columns')
    if not ep or any(r['Disease ID'] != 'MESH:D020230' or r['Disease Name'] != 'Serotonin Syndrome' for r in ep):
        raise ValueError('Wrong or missing disease records')
    normalized = []
    for row in ep:
        if not row['Gene Symbol'] or not row['Gene ID']: raise ValueError('Missing gene identifier')
        score = row['Inference Score'].strip()
        if score: float(score)
        direct = row['Direct Evidence'].strip()
        inferred = bool(score or row['Inference Network'].strip())
        kind = 'direct_and_inferred' if direct and inferred else 'direct' if direct else 'inferred' if inferred else 'no_direct_evidence_unresolved'
        normalized.append({**row, 'evidence_class':kind, 'direct_gene_disease_evidence':bool(direct),
                           'species_status':'not_provided_in_export', 'source_file':str(paths[0].relative_to(ROOT))})
    write_csv(out, 'endpoint_gene_evidence.csv', fields+['evidence_class','direct_gene_disease_evidence','species_status','source_file'], normalized)
    gene_ids = collections.defaultdict(set)
    for r in normalized: gene_ids[r['Gene Symbol']].add(r['Gene ID'])
    endpoint = set(gene_ids)
    direct = {r['Gene Symbol'] for r in normalized if r['direct_gene_disease_evidence']}
    inferred = {r['Gene Symbol'] for r in normalized if 'inferred' in r['evidence_class']}
    write_csv(out,'endpoint_unique_genes.csv',['Gene Symbol','Gene IDs','evidence_class'],
              [{'Gene Symbol':g,'Gene IDs':'|'.join(sorted(gene_ids[g])), 'evidence_class':'direct_and_inferred' if g in direct and g in inferred else 'direct' if g in direct else 'inferred' if g in inferred else 'unresolved'} for g in sorted(endpoint)])
    proteins = json.loads(paths[2].read_text(encoding='utf-8-sig'))
    reactome = set()
    for r in proteins:
        if r.get('moleculeType')=='Protein' and r.get('databaseName')=='UniProt':
            name=r.get('name',[]);reactome.add(name[0] if isinstance(name,list) else name)
    sets={}; drug_rows=[]; comparisons=[]; overlap_rows=[]
    for drug,(cid,filename) in DRUGS.items():
        _,rows=load(ROOT/'data'/filename)
        selected=[r for r in rows if r['Chemical ID']==cid and r['Organisms']=='Homo sapiens']
        genes={r['Gene Symbol'] for r in selected if r['Gene Symbol']};sets[drug]=genes
        for g in sorted(genes): drug_rows.append({'drug':drug,'chemical_id':cid,'gene_symbol':g,'endpoint_inferred':g in inferred,'endpoint_direct':g in direct,'reactome_reference':g in reactome})
        common=genes&endpoint
        comparisons.append({'drug':drug,'chemical_id':cid,'chemical_first_evidence_rows':len(selected),'chemical_first_unique_genes':len(genes),'endpoint_unique_genes':len(endpoint),'endpoint_overlap':len(common),'direct_overlap':len(genes&direct),'inferred_overlap':len(genes&inferred),'chemical_first_only':len(genes-endpoint),'endpoint_only':len(endpoint-genes),'reactome_reference_overlap':len(genes&reactome)})
        for g in sorted(common): overlap_rows.append({'drug':drug,'chemical_id':cid,'gene_symbol':g,'endpoint_evidence':'direct_and_inferred' if g in direct and g in inferred else 'direct' if g in direct else 'inferred','independent_validation':False,'species_note':'Chemical First exact human; endpoint export has no organism column'})
    write_csv(out,'drug_genes.csv',list(drug_rows[0]),drug_rows)
    write_csv(out,'chemical_endpoint_comparison.csv',list(comparisons[0]),comparisons)
    write_csv(out,'chemical_endpoint_shared_genes.csv',['drug','chemical_id','gene_symbol','endpoint_evidence','independent_validation','species_note'],overlap_rows)
    shared=[];names=list(sets)
    for i,a in enumerate(names):
        for b in names[i+1:]:
            for g in sorted(sets[a]&sets[b]): shared.append({'comparison':a+' & '+b,'gene_symbol':g,'endpoint_inferred':g in inferred,'endpoint_direct':g in direct})
    all3=set.intersection(*sets.values())
    for g in sorted(all3):shared.append({'comparison':'All three drugs','gene_symbol':g,'endpoint_inferred':g in inferred,'endpoint_direct':g in direct})
    write_csv(out,'drug_shared_genes.csv',list(shared[0]),shared)
    _,disease=load(paths[1]);categories=collections.Counter()
    for r in disease:
        if r['Disease ID']!='MESH:D020230':raise ValueError('Unexpected chemical disease ID')
        terms=set(r['Direct Evidence'].split('|'))
        categories['both' if terms=={'marker/mechanism','therapeutic'} else 'marker/mechanism only' if terms=={'marker/mechanism'} else 'therapeutic only' if terms=={'therapeutic'} else 'other']+=1
    write_csv(out,'chemical_disease_categories.csv',['category','chemical_count'],[{'category':k,'chemical_count':v} for k,v in sorted(categories.items())])
    def savebars(filename, labels, values, title, ylabel, color='#2878A8'):
        labels=[label.replace(' / ','\n/\n') for label in labels]
        fig,ax=plt.subplots(figsize=(10,5));bars=ax.bar(labels,values,color=color)
        ax.set_title(title);ax.set_ylabel(ylabel);ax.set_ylim(0,max(values or [1])*1.18+1)
        ax.bar_label(bars,padding=4);ax.spines[['top','right']].set_visible(False)
        fig.text(.5,.01,'Descriptive counts only; not evidence of causality, synergy, or clinical risk.',ha='center',fontsize=8)
        fig.tight_layout(rect=(0,.035,1,1));fig.savefig(out/filename,metadata={'Software':'Matplotlib'});plt.close(fig)
    savebars('chemical_first_gene_counts.png',names,[len(sets[n]) for n in names],'Chemical First: unique human gene symbols','Unique gene symbols')
    savebars('endpoint_overlap_counts.png',names,[len(sets[n]&endpoint) for n in names],'Overlap with CTD disease-gene export','Shared gene symbols')
    savebars('endpoint_evidence_counts.png',['Direct evidence','Inferred evidence'],[len(direct),len(inferred)],'Serotonin syndrome: CTD gene evidence','Unique gene symbols')
    savebars('disease_evidence_counts_english.png',['Marker/mechanism only','Therapeutic only','Both'],[categories['marker/mechanism only'],categories['therapeutic only'],categories['both']],'Serotonin syndrome: chemical-disease evidence','Unique chemicals')
    savebars('common_gene_counts.png',[names[0]+' / '+names[1],names[0]+' / '+names[2],names[1]+' / '+names[2],'All three'],[len(sets[names[0]]&sets[names[1]]),len(sets[names[0]]&sets[names[2]]),len(sets[names[1]]&sets[names[2]]),len(all3)],'Chemical First: shared human gene symbols','Shared gene symbols')
    expected={'Sertraline':109,'Tramadol':9,'Dextromethorphan':15}
    if {n:len(s) for n,s in sets.items()}!=expected or all3!={'CYP2D6'}:raise ValueError('Chemical First baseline mismatch')
    old=ROOT/'experiment'/'chemical_first_reactome_20261104_01'/'drug_genes.csv'
    old_fields,old_rows=load(old)
    # Compare baseline using the actual export column names when available.
    old_gene_col=next((c for c in old_fields if c.lower().replace(' ','_') in ('gene_symbol','gene')),None)
    old_drug_col=next((c for c in old_fields if c.lower().replace(' ','_') in ('drug','drug_name','chemical_name')),None)
    baseline_match=None
    if old_gene_col and old_drug_col:
        old_sets={n:{r[old_gene_col] for r in old_rows if r[old_drug_col].lower()==n.lower()} for n in names}
        baseline_match=old_sets==sets
        if not baseline_match:raise ValueError('Existing Chemical First gene lists differ')
    after={str(p.relative_to(ROOT)):sha(p) for p in paths}
    if before!=after:raise ValueError('Input mutation detected')
    manifest=[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha(p),'source_database':'Reactome (user-supplied provenance)' if p.suffix=='.json' else 'CTD','source_url':'https://reactome.org/ContentService/data/participants/R-HSA-380615/referenceEntities' if p.suffix=='.json' else 'https://ctdbase.org/','url_status':'user_record_only_not_verified' if p.suffix=='.json' else 'database_home_only_exact_download_url_not_recorded','download_date':'not_independently_recorded; filename timestamp is not verification'} for p in paths]
    write_csv(out,'input_manifest.csv',list(manifest[0]),manifest)
    summary={'disease':'Serotonin Syndrome','disease_id':'MESH:D020230','endpoint_rows':len(ep),'endpoint_unique_gene_symbols':len(endpoint),'endpoint_unique_gene_ids':len({r['Gene ID'] for r in ep}),'direct_gene_symbols':len(direct),'inferred_gene_symbols':len(inferred),'evidence_classes':dict(collections.Counter(r['evidence_class'] for r in normalized)),'missing_values':{c:sum(not r[c].strip() for r in ep) for c in fields},'exact_duplicate_rows':len(ep)-len({tuple(r[c] for c in fields) for r in ep}),'symbol_to_multiple_ids':{g:sorted(v) for g,v in gene_ids.items() if len(v)>1},'chemical_first':comparisons,'all_three_genes':sorted(all3),'reactome_reference_genes':sorted(reactome),'reactome_pathway_provenance':'download URL record only; no pathway ID in original JSON','chemical_disease_categories':dict(categories),'endpoint_species':'No organism column; not independently human-filterable','inference_circularity':'CTD inferred disease-gene associations can reuse the same chemical-gene and chemical-disease sources; overlap is not independent validation','input_hashes_unchanged':before==after,'existing_chemical_first_lists_match':baseline_match,'python':platform.python_version(),'matplotlib':matplotlib.__version__}
    (out/'validation.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    return summary

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output-dir',required=True,type=Path)
    args=parser.parse_args();print(json.dumps(run(args.output_dir),indent=2,ensure_ascii=True))
