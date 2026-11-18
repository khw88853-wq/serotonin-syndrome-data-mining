"""Offline, provenance-aware CTD / Reactome / STRING linking. No network calls."""
import argparse,collections,csv,datetime,hashlib,io,json,os,platform,tempfile
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
GENES=['MAOA','ALDH2','SLC6A4','CYP2D6']
DRUGS={'Sertraline':('D020280','CTD_D020280_ixns_20261103222612.csv'),
       'Tramadol':('D014147','CTD_D014147_ixns_20261103223143.csv'),
       'Dextromethorphan':('D003915','CTD_D003915_ixns_20261103223247.csv')}
DISEASE='MESH:D020230'
PATHWAY='R-HSA-380615'
OUTPUTS=['gene_evidence_matrix.csv','relation_evidence.csv','network_edges.csv',
         'identifier_links.csv','gene_evidence_matrix.png','integrated_network.png',
         'reactome_verification_record.json','source_manifest.json','verification.json',
         'original_files_sha256.json','README.md','requirements.txt']
REL_FIELDS=['record_id','source_node','target_node','relation_type','database',
            'evidence_class','direct_evidence_value','ctd_inference_score',
            'string_combined_score','reference_count','references_as_recorded',
            'interaction_as_recorded','source_file','source_locator',
            'official_source_url','provenance_status','limitations','raw_source_record_json']

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,obj):
    with p.open('x',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def load(p,delimiter=','):
    rd=csv.DictReader(io.StringIO(p.read_text(encoding='utf-8-sig'),newline=''),delimiter=delimiter)
    rows=list(rd)
    if any(None in x or None in x.values() for x in rows):raise ValueError('Malformed table: '+str(p))
    return rows
def export(p,fields,rows):
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def plots(out,matrix,edges):
    with tempfile.TemporaryDirectory(prefix='cross_database_plot_') as cache:
        os.environ['MPLCONFIGDIR']=cache
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib.colors import ListedColormap,BoundaryNorm
        from matplotlib.patches import Patch,FancyArrowPatch,FancyBboxPatch
        from matplotlib.lines import Line2D
        with plt.rc_context({'font.family':'DejaVu Sans','font.size':11}):
            values=[];marks=[]
            for row in matrix:
                v=[1 if row[n+'_cg_evidence_rows'] else 0 for n in DRUGS]
                v += [0,2,3 if row['reactome_selected_pathway_member'] else 0,4]
                values.append(v);marks.append([['-','C','I','P*','S'][x] for x in v])
            colors=['#F1F2F3','#A8D4EB','#E4C1DD','#BBDDBE','#F3D59B']
            fig,ax=plt.subplots(figsize=(13,5.8))
            ax.imshow(values,cmap=ListedColormap(colors),norm=BoundaryNorm([-.5,.5,1.5,2.5,3.5,4.5],5),aspect='auto')
            ax.set_xticks(range(7),['Sertraline\nCTD C-G','Tramadol\nCTD C-G','Dextromethorphan\nCTD C-G','CTD G-D\ndirect','CTD G-D\ninferred','Reactome\nselected pathway','STRING\nobserved network'])
            ax.set_yticks(range(4),GENES)
            for i,row in enumerate(marks):
                for j,text in enumerate(row):ax.text(j,i,text,ha='center',va='center',fontsize=16,weight='bold',color='#183242')
            ax.set_title('Evidence availability across databases: four selected genes',fontsize=17,pad=20)
            ax.set_xticks([x-.5 for x in range(8)],minor=True);ax.set_yticks([x-.5 for x in range(5)],minor=True)
            ax.grid(which='minor',color='white',linewidth=2);ax.tick_params(which='minor',bottom=False,left=False)
            handles=[Patch(facecolor=colors[i],label=s) for i,s in enumerate(['- Not observed in selected records','C Curated chemical-gene record','I Inferred gene-disease record','P* Pathway participation (prior web verification)','S STRING functional association'])]
            fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.07),ncol=2,fontsize=9,frameon=False)
            fig.text(.5,.015,'P*: official pages verified in the prior conversation; no local response snapshot. Colors are evidence categories, not strength or risk.',ha='center',fontsize=8.5)
            fig.subplots_adjust(left=.12,right=.98,bottom=.31,top=.84)
            fig.savefig(out/'gene_evidence_matrix.png',dpi=300,metadata={'Software':'Matplotlib'});plt.close(fig)
            # Positions are illustrative; edges are undirected evidence links, not causal arrows.
            pos={'Sertraline':(-4.9,2.2),'Tramadol':(-4.9,0),'Dextromethorphan':(-4.9,-2.2),
                 'CYP2D6':(-.8,2.15),'MAOA':(0,0),'SLC6A4':(-.9,-2.15),'ALDH2':(1.8,-2.15),
                 DISEASE:(4.8,2.45),PATHWAY:(4.8,-2.15)}
            styles={'chemical_gene':('#0072B2','solid',2.0),
                    'chemical_disease':('#00856A',(0,(7,3)),2.1),
                    'inferred_gene_disease':('#AD5294',(0,(1,2)),2.0),
                    'pathway_participation':('#337A3D',(0,(5,2,2,2)),2.1),
                    'string_functional_association':('#3E3E3E','dashdot',2.7)}
            fig,ax=plt.subplots(figsize=(15,10))
            for e in edges:
                a,b,kind=e['source_node'],e['target_node'],e['relation_type'];color,style,width=styles[kind]
                rad=0
                if kind=='chemical_disease':rad=-.35
                elif kind=='chemical_gene':rad=.13 if a=='Sertraline' and b in ('MAOA','SLC6A4') else -.12
                elif kind=='inferred_gene_disease':rad=.12
                elif kind=='pathway_participation':rad=-.12 if a=='MAOA' else .1
                ax.add_patch(FancyArrowPatch(pos[a],pos[b],arrowstyle='-',connectionstyle='arc3,rad='+str(rad),shrinkA=31,shrinkB=31,linewidth=width,linestyle=style,color=color,zorder=1))
                if kind=='string_functional_association':
                    x=(pos[a][0]+pos[b][0])/2;y=(pos[a][1]+pos[b][1])/2
                    if 'ALDH2' in (a,b):x+=.13
                    if 'CYP2D6' in (a,b):x+=.12
                    if 'SLC6A4' in (a,b):x-=.18
                    ax.text(x,y,'STRING\n'+e['string_combined_score'],ha='center',va='center',fontsize=8.5,zorder=5,bbox={'boxstyle':'round,pad=.25','facecolor':'white','edgecolor':'#AEB9C1'})
            for gene in GENES:
                x,y=pos[gene];ax.scatter([x],[y],s=4100,facecolor='#245B78',edgecolor='#183A4F',zorder=3)
                ax.text(x,y,gene,ha='center',va='center',color='white',weight='bold',fontsize=12,zorder=4)
            for drug in DRUGS:
                x,y=pos[drug];ax.add_patch(FancyBboxPatch((x-1.2,y-.32),2.4,.64,boxstyle='round,pad=.08',facecolor='#E7F1F8',edgecolor='#0072B2',linewidth=1.5,zorder=3))
                ax.text(x,y,drug,ha='center',va='center',fontsize=10.5,zorder=4)
            for node,label,color in [(DISEASE,'Serotonin syndrome\nMESH:D020230','#F4DBB7'),(PATHWAY,'Reactome pathway P*\nR-HSA-380615\nSerotonin clearance','#D6E9D7')]:
                x,y=pos[node];ax.add_patch(FancyBboxPatch((x-1.3,y-.48),2.6,.96,boxstyle='round,pad=.1',facecolor=color,edgecolor='#56616A',linewidth=1.3,zorder=3))
                ax.text(x,y,label,ha='center',va='center',fontsize=10,zorder=4)
            ax.set_xlim(-6.6,6.5);ax.set_ylim(-3.25,4.7);ax.axis('off')
            fig.suptitle('CTD - Reactome - STRING: evidence-linked network',fontsize=19,weight='bold',y=.96)
            fig.text(.5,.915,'3 drugs | 4 selected genes/proteins | 1 disease | 1 pathway | 18 relation-type-specific links',ha='center',fontsize=11)
            labels={'chemical_gene':'CTD curated chemical-gene (not necessarily binding)',
                    'chemical_disease':'CTD direct chemical-disease: marker/mechanism',
                    'inferred_gene_disease':'CTD inferred gene-disease (no direct evidence in export)',
                    'pathway_participation':'Reactome pathway participation P*',
                    'string_functional_association':'STRING functional association (combined score shown)'}
            legend=[Line2D([0],[0],color=styles[k][0],linestyle=styles[k][1],lw=styles[k][2],label=labels[k]) for k in styles]
            fig.legend(handles=legend,loc='lower center',bbox_to_anchor=(.5,.055),ncol=2,fontsize=9,frameon=False)
            fig.text(.5,.012,'Undirected evidence links, not causal arrows. P*: prior official-web verification without a local response snapshot.\nSelected records only; not independent validation or proof of synergistic toxicity. CTD and STRING scores are never added.',ha='center',fontsize=8.5,linespacing=1.5)
            fig.subplots_adjust(left=.02,right=.98,bottom=.22,top=.88)
            fig.savefig(out/'integrated_network.png',dpi=300,metadata={'Software':'Matplotlib'});plt.close(fig)
        return matplotlib.__version__

def run(out):
    out=out.resolve()
    if ROOT/'experiment' not in out.parents:raise ValueError('Output must be below experiment')
    if any((out/n).exists() for n in OUTPUTS):raise FileExistsError('Existing result; choose a new output folder')
    inputs=[ROOT/'data'/f for _,f in DRUGS.values()]
    inputs += [ROOT/'data/CTD_D020230_chemicals_20261103232907.csv',ROOT/'data/CTD_D020230_genes_20261110223909.csv',ROOT/'data/referenceEntities.json',ROOT/'data/string_9606_score700_20261116_01/network_raw.tsv',ROOT/'experiment/string_network_20261116_01/interactions.csv',ROOT/'experiment/string_network_20261116_01/proteins.csv',ROOT/'experiment/final_completion_20261111_01/final_results/validation.json']
    before={str(p.relative_to(ROOT)):sha(p) for p in inputs}
    protected={str(p.relative_to(ROOT)):sha(p) for folder in ('data','experiment','skill','report') for p in (ROOT/folder).rglob('*') if p.is_file() and out not in p.parents}
    evidence=[];cg={};gene_ids={};counts={}
    def add(a,b,kind,db,cls,source,locator,raw,**extra):
        row={k:'' for k in REL_FIELDS}
        row.update(record_id='E'+str(len(evidence)+1).zfill(4),source_node=a,target_node=b,relation_type=kind,database=db,evidence_class=cls,source_file=str(source.relative_to(ROOT)),source_locator=locator,provenance_status='local_file_record',raw_source_record_json=json.dumps(raw,ensure_ascii=False,separators=(',',':')))
        row.update(extra);evidence.append(row)
    for drug,(cid,filename) in DRUGS.items():
        source=ROOT/'data'/filename;rows=load(source)
        selected=[x for x in rows if x['Chemical ID']==cid and x['Organisms']=='Homo sapiens']
        cg[drug]=collections.Counter(x['Gene Symbol'] for x in selected);counts[drug]=len(cg[drug])
        for line,x in enumerate(rows,2):
            if x['Chemical ID']==cid and x['Organisms']=='Homo sapiens' and x['Gene Symbol'] in GENES:
                g=x['Gene Symbol'];gene_ids[g]=x['Gene ID']
                add(drug,g,'chemical_gene','CTD','curated_chemical_gene_record',source,'CSV line '+str(line),x,references_as_recorded=x['References'],interaction_as_recorded=x['Interaction'],official_source_url='https://ctdbase.org/',limitations='Not necessarily direct binding; preserve interaction wording and actions. Exact export URL/release not recorded.')
    if counts!={'Sertraline':109,'Tramadol':9,'Dextromethorphan':15}:raise ValueError('Chemical First baseline mismatch')
    previous=json.loads(inputs[-1].read_text(encoding='utf-8'))
    if {x['drug']:x['chemical_first_unique_genes'] for x in previous['chemical_first']}!=counts:raise ValueError('Existing CTD results differ')
    source=ROOT/'data/CTD_D020230_chemicals_20261103232907.csv';disease_rows=load(source)
    cd={}
    for drug,(cid,_) in DRUGS.items():
        selected=[(n,x) for n,x in enumerate(disease_rows,2) if x['Chemical ID']==cid and x['Disease ID']==DISEASE and x['Chemical Name']==drug]
        if len(selected)!=1:raise ValueError('Ambiguous chemical-disease match')
        n,x=selected[0];cd[drug]=x
        if x['Direct Evidence']!='marker/mechanism':raise ValueError('Unexpected direct chemical-disease category')
        add(drug,DISEASE,'chemical_disease','CTD','direct_chemical_disease_category',source,'CSV line '+str(n),x,direct_evidence_value=x['Direct Evidence'],reference_count=x['Reference Count'],official_source_url='https://ctdbase.org/',limitations='Direct Evidence applies to chemical-disease, not gene-disease or drug combinations. Reference Count is not PMID.')
    source=ROOT/'data/CTD_D020230_genes_20261110223909.csv';gd={}
    for n,x in enumerate(load(source),2):
        if x['Disease ID']==DISEASE and x['Gene Symbol'] in GENES:
            g=x['Gene Symbol']
            if g in gd or x['Direct Evidence'] or not x['Inference Network'] or not x['Inference Score']:raise ValueError('Unexpected gene-disease evidence')
            if g in gene_ids and gene_ids[g]!=x['Gene ID']:raise ValueError('Gene ID mismatch')
            gene_ids[g]=x['Gene ID'];gd[g]=x;Decimal(x['Inference Score'])
            add(DISEASE,g,'inferred_gene_disease','CTD','inferred_gene_disease',source,'CSV line '+str(n),x,ctd_inference_score=x['Inference Score'],reference_count=x['Reference Count'],official_source_url='https://ctdbase.org/',limitations='Direct Evidence blank. Endpoint export has no organism column. Inference may reuse chemical-gene/chemical-disease records; not independent validation.')
    if set(gd)!=set(GENES):raise ValueError('Missing endpoint candidates')
    source=ROOT/'data/referenceEntities.json';entities=json.loads(source.read_text(encoding='utf-8-sig'));uniprot={};indexes={}
    for index,x in enumerate(entities):
        if x.get('moleculeType')=='Protein' and x.get('databaseName')=='UniProt':
            name=x['name'][0] if isinstance(x['name'],list) else x['name']
            uniprot[name]=x['identifier'];indexes[name]=index
    if uniprot!={'MAOA':'P21397','ALDH2':'P05091','SLC6A4':'P31645'}:raise ValueError('Reactome local reference set changed')
    # These facts were actually verified on official pages in the prior conversation.
    # This is a provenance record of that verification, NOT a fabricated API snapshot.
    web={'pathway_id':PATHWAY,'pathway_name':'Serotonin clearance from the synaptic cleft','species':'Homo sapiens','prior_verification_date':'2026-11-16','verification_basis':'Official Reactome web pages inspected in the preceding conversation; no web/API calls in this script','local_official_response_snapshot_available':False,'local_json_contains_pathway_id':PATHWAY in (source.read_text(encoding='utf-8-sig')),'database_release':None,'pathway_revision':None,'pathway_url':'https://reactome.org/content/detail/R-HSA-380615','proteins':[
        {'gene':'MAOA','uniprot':'P21397','protein_url':'https://reactome.org/content/detail/R-HSA-141183','reaction_url':'https://reactome.org/content/detail/R-HSA-141186','membership':'via R-HSA-380612 Metabolism of serotonin and MAOA:FAD catalyst complex R-HSA-141332'},
        {'gene':'ALDH2','uniprot':'P05091','protein_url':'https://reactome.org/content/detail/R-HSA-71718','reaction_url':'https://reactome.org/content/detail/R-HSA-380608','membership':'via R-HSA-380612 Metabolism of serotonin and ALDH2 tetramer R-HSA-71721'},
        {'gene':'SLC6A4','uniprot':'P31645','protein_url':'https://reactome.org/content/detail/R-HSA-444015','reaction_url':'https://reactome.org/content/detail/R-HSA-444008','membership':'catalyst of the transport reaction directly listed within R-HSA-380615'}]}
    for x in web['proteins']:
        g=x['gene'];add(g,PATHWAY,'pathway_participation','Reactome','pathway_participation_prior_official_web_verification',source,'JSON array index '+str(indexes[g]),entities[indexes[g]],official_source_url=web['pathway_url']+' | '+x['reaction_url']+' | '+x['protein_url'],provenance_status='prior_conversation_official_web_verification_plus_local_protein_record_no_snapshot',limitations='Local JSON alone has no pathway ID. Full official-page/API snapshot, database release, and pathway revision unavailable. This script does not independently re-verify the web pages.')
    string_path=ROOT/'experiment/string_network_20261116_01/interactions.csv';string_rows=load(string_path)
    raw_string=load(ROOT/'data/string_9606_score700_20261116_01/network_raw.tsv','\t')
    proteins=load(ROOT/'experiment/string_network_20261116_01/proteins.csv');mapping={x['gene_symbol']:x['string_id'] for x in proteins}
    if len(proteins)!=4 or set(mapping)!=set(GENES) or len(string_rows)!=3:raise ValueError('Unexpected STRING inputs')
    expected={frozenset(('SLC6A4','MAOA')):Decimal('.938'),frozenset(('ALDH2','MAOA')):Decimal('.969'),frozenset(('MAOA','CYP2D6')):Decimal('.961')}
    pairs={}
    for n,x in enumerate(string_rows,2):
        a,b=x['preferredName_A'],x['preferredName_B'];pair=frozenset((a,b))
        if x['ncbiTaxonId']!='9606' or pair in pairs:raise ValueError('STRING species or duplicate mismatch')
        if x['stringId_A']!=mapping[a] or x['stringId_B']!=mapping[b]:raise ValueError('STRING ID mismatch')
        if not any(all(x[k]==raw[k] for k in raw) for raw in raw_string):raise ValueError('STRING analysis row differs from raw TSV')
        pairs[pair]=Decimal(x['score'])
        add(a,b,'string_functional_association','STRING','functional_association',string_path,'CSV line '+str(n),x,string_combined_score=x['score'],official_source_url='https://string-db.org/api/tsv/network',provenance_status='user_supplied_official_API_TSV_and_locally_verified_derivative',limitations='Combined score is separate from CTD Inference Score; no measured binding or disease/combination-toxicity proof. Original STRING release and exact retrieval time unrecorded.')
    if pairs!=expected:raise ValueError('STRING reported pair/score mismatch')
    degrees=collections.Counter()
    for pair in pairs:degrees.update(pair)
    matrix=[]
    for g in GENES:
        row={'gene_symbol':g,'ctd_gene_id':gene_ids[g],'uniprot_from_local_reactome':uniprot.get(g,''),'string_id':mapping[g],'identifier_link_method':'exact representative gene symbol; human CTD chemical-gene/STRING; endpoint organism not supplied'}
        for drug in DRUGS:row[drug+'_cg_evidence_rows']=cg[drug][g]
        row.update(ctd_gd_direct_evidence=gd[g]['Direct Evidence'],ctd_gd_class='inferred',ctd_inference_score=gd[g]['Inference Score'],endpoint_species_status='not_in_export',reactome_selected_pathway_member=g in uniprot,reactome_verification_status='prior_official_web_no_local_snapshot' if g in uniprot else 'not_observed_in_selected_reference_set',string_observed_degree=degrees[g])
        matrix.append(row)
    groups=collections.OrderedDict()
    for e in evidence:groups.setdefault((e['source_node'],e['target_node'],e['relation_type']),[]).append(e)
    edges=[]
    for (a,b,kind),records in groups.items():
        for column in ('ctd_inference_score','string_combined_score'):
            vals={x[column] for x in records if x[column]}
            if len(vals)>1:raise ValueError('Cannot aggregate different scores')
        edges.append({'source_node':a,'target_node':b,'relation_type':kind,'evidence_class':records[0]['evidence_class'],'evidence_record_count':len(records),'record_ids':'|'.join(x['record_id'] for x in records),'ctd_inference_score':records[0]['ctd_inference_score'],'string_combined_score':records[0]['string_combined_score'],'display_direction':'undirected evidence link, not causal arrow'})
    expected_counts={'chemical_gene':5,'chemical_disease':3,'inferred_gene_disease':4,'pathway_participation':3,'string_functional_association':3}
    if dict(collections.Counter(x['relation_type'] for x in edges))!=expected_counts:raise ValueError('Unexpected relation count')
    out.mkdir(parents=True,exist_ok=True)
    dump(out/'original_files_sha256.json',protected)
    export(out/'gene_evidence_matrix.csv',list(matrix[0]),matrix)
    export(out/'relation_evidence.csv',REL_FIELDS,evidence)
    export(out/'network_edges.csv',list(edges[0]),edges)
    export(out/'identifier_links.csv',['gene_symbol','ctd_gene_id','uniprot_from_local_reactome','string_id','identifier_link_method'],[{k:x[k] for k in ('gene_symbol','ctd_gene_id','uniprot_from_local_reactome','string_id','identifier_link_method')} for x in matrix])
    dump(out/'reactome_verification_record.json',web)
    manifest={'local_run_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'network_or_API_calls':0,'inputs':[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':before[str(p.relative_to(ROOT))]} for p in inputs],'ctd_original_release_and_retrieval_time':'not independently recorded','reactome':'prior official-web verification recorded separately; no local official response snapshot','string':'user downloaded official API TSV; validated against local processed CSV; version/retrieval time not supplied','score_rule':'CTD Inference Score and STRING combined score are separate columns and never summed','source_locator_rule':'CSV/TSV line numbers count header as line 1; JSON index is zero-based'}
    dump(out/'source_manifest.json',manifest)
    mpl=plots(out,matrix,edges)
    readme='''# CTD・Reactome・STRING 교차 데이터베이스 연결

## 범위와 실제 결과

세 약물, 네 후보 유전자/단백질, 세로토닌 증후군, Reactome R-HSA-380615를 대상으로 한 제한된 근거 연결이다. 전체 CTD/Reactome/STRING 데이터베이스의 완전한 네트워크가 아니다. 그림에는 9개 노드와 관계 유형별로 묶은 18개 연결이 있다: CTD 약물–유전자 5, 약물–질환 3, 추론 질환–유전자 4, Reactome 경로 참여 3, STRING 연관성 3. 여러 CTD 원본 행을 하나의 선으로 묶었지만 relation_evidence.csv에는 각 행의 근거를 보존했다.

Chemical First는 약물별 Chemical ID 정확 일치 및 Organisms = Homo sapiens 정확 일치로 필터링했다. 고유 유전자 수 109/9/15를 기존 검증 결과와 대조했다. 네 후보 중 Sertraline에는 CYP2D6/MAOA/SLC6A4, Tramadol과 Dextromethorphan에는 CYP2D6만 있다. ALDH2는 이 세 약물의 선택된 사람 상호작용 자료에 없다.

Endpoint First는 MESH:D020230에서 출발한다. 세 약물의 chemical–disease Direct Evidence는 모두 marker/mechanism이고 Reference Count는 6/3/1이다. 이는 약물–질환 관계의 직접 근거 분류이며 유전자–질환이나 병용 독성의 직접 증거가 아니다. 네 유전자의 gene–disease Direct Evidence는 모두 공란이고 추론 점수만 있다: CYP2D6 83.12, SLC6A4 59.73, MAOA 57.34, ALDH2 7.04. Endpoint 원본에는 종 컬럼이 없다.

STRING 연결은 원본 TSV와 interactions.csv/proteins.csv를 대조했다: SLC6A4–MAOA 0.938, ALDH2–MAOA 0.969, MAOA–CYP2D6 0.961. 인간 종 ID와 단백질 ID도 일치한다. 다른 연결을 추가하지 않았다. STRING 근거 채널은 relation_evidence.csv의 raw_source_record_json에 원문대로 보존했다.

## 직접 근거와 추론의 구분

- C: CTD의 문헌 기반 약물–유전자 기록. 대사, 발현, 결합, 변이 반응 등이 섞여 있으므로 모두 직접 결합으로 분류하지 않는다.
- Direct C-D: CTD chemical–disease 자료의 marker/mechanism. direct는 이 관계 유형에만 적용한다.
- I: CTD inferred gene–disease. 직접 질환 유전자로 취급하지 않는다.
- P*: Reactome 경로 참여. 아래 출처 한계를 동반한다.
- S: STRING 기능적 연관성. 직접 물리적 결합이나 질환 인과관계로 바꾸지 않는다.

근거 매트릭스의 색은 종류를 나타내며 강도나 위험 순위가 아니다. 대시(-)는 선택된 기록에서 확인되지 않았다는 뜻이며 전 세계적 부재를 뜻하지 않는다. CTD 추론 점수와 STRING 점수는 다른 열로 유지하며 합산하지 않는다. 전체 데이터베이스에 대한 중심성, 통계 검정 또는 경로 풍부도 분석은 수행하지 않았다.

## Reactome 출처와 검증 한계

로컬 referenceEntities.json은 MAOA(P21397), ALDH2(P05091), SLC6A4(P31645)를 포함하지만 경로 ID가 없다. 앞선 대화(2026-11-16)에서 공식 Reactome 웹페이지를 실제 열어 R-HSA-380615의 이름, 사람 종, 세 단백질의 하위 반응/복합체를 통한 참여를 확인했다. 이번 실행은 그 검증 사실을 reactome_verification_record.json에 기록한 것이며, 원본 HTTP/API 응답을 새로 수집한 것이 아니다. 별도 로컬 공식 페이지 스냅샷·Reactome 릴리스·경로 개정 버전은 없다. P* 표시는 이 출처 차이를 드러낸다.

공식 경로: https://reactome.org/content/detail/R-HSA-380615

- MAOA: 반응 R-HSA-141186, 단백질 R-HSA-141183, MAOA:FAD 복합체. 하위 R-HSA-380612를 통해 참여.
- ALDH2: 반응 R-HSA-380608, 단백질 R-HSA-71718, ALDH2 사량체. 하위 R-HSA-380612를 통해 참여.
- SLC6A4: 반응 R-HSA-444008, 단백질 R-HSA-444015. 세로토닌 수송 반응에 참여.

이 확인은 기존 JSON의 원래 다운로드 경로나 정확한 릴리스를 소급 증명하지 않는다. CYP2D6가 이 작은 Reactome 집합에 없다는 사실을 모든 Reactome 경로에서 없다는 뜻으로 확대하지 않는다.

## 식별자 연결과 해석

Gene Symbol 대표 이름을 정확히 대조하고 CTD Gene ID, 로컬 Reactome UniProt ID, STRING ID를 별도로 저장했다. 공식 식별자 변환 API를 새로 실행하지 않았으며 단백질 아이소폼의 완전한 동등성을 입증하지 않았다. CYP2D6의 UniProt ID는 현재 사용한 로컬 Reactome 파일에 없으므로 빈칸이다.

Chemical First+Reactome+STRING의 엄격한 공통 후보는 MAOA/SLC6A4이다. CTD의 질환–유전자 추론까지 포함하면 ALDH2도 세 데이터베이스 연결에 포함된다. CYP2D6는 세 약물을 연결하지만 선택된 Reactome 경로 집합에는 없다. 동일 CTD 기록이나 다른 데이터베이스 근거가 재사용될 수 있으므로 세 데이터베이스의 존재를 세 번의 독립 검증으로 주장하지 않는다. 혼합 독성·상승효과·질환 인과관계·위험 순위는 입증되지 않았다.

## 실행 방법

프로젝트 최상위에서 실행한다. 출력은 기존 파일이 없는 새로운 하위 폴더여야 한다.

```powershell
python -m pip install -r experiment/cross_database_linking_20261116_01/requirements.txt
python -B experiment/cross_database_linking_20261116_01/analyze.py --output-dir experiment/cross_database_reproduce_new
```

인터넷·API·비밀키가 필요 없다. 입력과 기존 프로젝트 파일의 SHA-256을 확인한다. 출력이 이미 있으면 덮어쓰지 않고 중단한다. Python 및 matplotlib 버전은 verification.json에 기록한다. 그림 위치는 설명용 고정 배치이고 모든 선은 인과 방향이 없는 근거 연결이다. 노드 배치, 선 굵기 또는 점수에서 병용 독성을 추정하지 않는다.

## 파일

gene_evidence_matrix.csv/png: 유전자별 근거 연결표와 범주형 그림.
relation_evidence.csv: 원본 행별 관계, 서로 다른 점수 열, 출처와 한계, 원본 행 JSON.
network_edges.csv: 그림의 18개 관계 및 원본 근거 행 ID.
identifier_links.csv: 식별자 연결과 연결 방식.
integrated_network.png: 통합 근거 네트워크.
reactome_verification_record.json: 이전 공식 웹 검증의 사실 기록(원본 응답 아님).
source_manifest.json: 입력 파일·SHA-256·출처 상태.
verification.json / original_files_sha256.json: 실제 검증 및 기존 파일 보존 기록.
analyze.py / README.md / requirements.txt: 코드, 설명, 의존성.

이번 작업에서는 API 호출, GitHub 업로드, 최종 보고서 작성·수정을 하지 않았다.
'''
    with (out/'README.md').open('x',encoding='utf-8') as f:f.write(readme)
    with (out/'requirements.txt').open('x',encoding='utf-8') as f:f.write('matplotlib=='+mpl+'\n')
    changed=[n for n,h in protected.items() if not (ROOT/n).is_file() or sha(ROOT/n)!=h]
    if changed:raise RuntimeError('Protected input changed: '+str(changed))
    strict=set().union(*(set(cg[d]) for d in DRUGS)) & set(uniprot) & set(mapping)
    broad=set(gd)&set(uniprot)&set(mapping)
    verification={'passed':True,'python':platform.python_version(),'matplotlib':mpl,'gene_count':4,'drug_count':3,'disease_count':1,'pathway_count':1,'node_count':9,'aggregated_edge_count':len(edges),'edge_counts_by_type':expected_counts,'evidence_record_count':len(evidence),'evidence_records_by_type':dict(collections.Counter(x['relation_type'] for x in evidence)),'chemical_first_counts':counts,'strict_chemical_first_reactome_string_common_genes':sorted(strict),'including_ctd_inferred_endpoint_common_genes':sorted(broad),'all_four_endpoint_genes_inferred_only':True,'endpoint_species_not_provided':True,'ctd_and_string_scores_separate_not_added':True,'string_tsv_and_processed_records_match':True,'reactome_local_official_response_snapshot':False,'reactome_membership_basis':'prior conversation official-web verification plus local protein reference records; not independently re-fetched','network_api_calls':0,'protected_file_count':len(protected),'all_protected_files_unchanged':True,'input_hashes_unchanged':all(sha(ROOT/n)==h for n,h in before.items()),'analysis_code_sha256':sha(Path(__file__).resolve()),'output_sha256':{p.name:sha(p) for p in out.iterdir() if p.is_file() and p.name!='verification.json'}}
    dump(out/'verification.json',verification)
    print(json.dumps({'output_directory':str(out),'passed':True,'evidence_records':len(evidence),'edges':len(edges),'edge_counts':expected_counts,'strict_common_genes':sorted(strict),'all_originals_unchanged':len(protected)},ensure_ascii=True),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parent)
    run(p.parse_args().output_dir)
