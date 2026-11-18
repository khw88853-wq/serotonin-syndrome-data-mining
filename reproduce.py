"""Reproduce the packaged analyses offline into a fresh experiment subfolder.

Uses the shipped reference inputs, including two processed STRING CSVs and the
earlier CTD validation JSON. It does not claim a raw-only bootstrap or a new
official Reactome verification. No API key or network connection is needed.
"""
from pathlib import Path
import argparse,collections,csv,hashlib,importlib.metadata,io,json,os,platform,subprocess,sys

ROOT=Path(__file__).resolve().parent
STAGES=[
 ('chemical_first','chemical_first_reactome_20261104_01'),
 ('endpoint_first','endpoint_first_20261104_01'),
 ('ctd_gene_comparison','final_completion_20261111_01'),
 ('string_network','string_network_20261116_01'),
 ('cross_database','cross_database_linking_20261116_01')]
INPUTS=[
 'data/CTD_D020280_ixns_20261103222612.csv','data/CTD_D014147_ixns_20261103223143.csv',
 'data/CTD_D003915_ixns_20261103223247.csv','data/CTD_D020230_chemicals_20261103232907.csv',
 'data/CTD_D020230_genes_20261110223909.csv','data/referenceEntities.json',
 'data/string_9606_score700_20261116_01/network_raw.tsv',
 'experiment/string_network_20261116_01/interactions.csv',
 'experiment/string_network_20261116_01/proteins.csv',
 'experiment/final_completion_20261111_01/final_results/validation.json']
MANIFEST_CSVS={'source_manifest.csv','input_manifest.csv'}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clean(s):
    # Do not publish local installation/user paths in generated audit summaries.
    for p,replacement in ((str(ROOT),'PROJECT_ROOT'),(str(Path.home()),'USER_HOME')):
        for variant in (p,p.replace('\\','/'),p.replace('\\','\\\\')):s=s.replace(variant,replacement)
    return s
def write(path,obj):
    with path.open('x',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        rd=csv.DictReader(f);return rd.fieldnames,list(rd)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=Path('experiment/reproduced_new'))
    args=parser.parse_args();out=(ROOT/args.output_dir).resolve() if not args.output_dir.is_absolute() else args.output_dir.resolve()
    if not out.is_relative_to(ROOT/'experiment') or out==ROOT/'experiment':raise ValueError('Use a new directory below experiment')
    if out.exists():raise FileExistsError('Output already exists. Choose another name; nothing overwritten.')
    missing=[n for n in INPUTS if not (ROOT/n).is_file()]
    for _,folder in STAGES:
        if not (ROOT/'experiment'/folder/'analyze.py').is_file():missing.append('experiment/'+folder+'/analyze.py')
    if missing:raise FileNotFoundError('Missing package inputs: '+str(missing))
    out.mkdir(parents=True)
    protected={str(p.relative_to(ROOT)):sha(p) for p in ROOT.rglob('*') if p.is_file() and out not in p.parents}
    guard=out/'_offline_guard';guard.mkdir()
    guard_code='''import sys,os,json,atexit
from pathlib import Path
_events=[]
_original=os.environ.get('REPRO_FORBID_ORIGINAL_ROOT')
_package=Path(os.environ['REPRO_PACKAGE_ROOT']).resolve()
def _guard(event,args):
    if event in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','http.client.connect','urllib.Request'):
        _events.append('blocked_network:'+event)
        raise RuntimeError('Offline reproduction: network operation blocked')
    if event=='open' and _original and args and isinstance(args[0],(str,bytes)):
        try:
            p=Path(os.fsdecode(args[0])).resolve()
            forbidden=p.is_relative_to(Path(_original).resolve()) and not p.is_relative_to(_package)
        except (ValueError,OSError):forbidden=False
        if forbidden:
            _events.append('blocked_original_project_read')
            raise RuntimeError('Prepared-folder-only test blocked access to the original project')
sys.addaudithook(_guard)
def _finish():
    with open(os.environ['REPRO_GUARD_MARKER'],'x',encoding='utf-8') as f:json.dump({'active':True,'blocked_events':_events},f)
atexit.register(_finish)
'''
    (guard/'sitecustomize.py').write_text(guard_code,encoding='utf-8')
    executions=[];csv_checks=[];png_checks=[]
    for stage,folder in STAGES:
        script=ROOT/'experiment'/folder/'analyze.py';target=out/stage
        # The unchanged legacy endpoint script intentionally restricts output to
        # a new child of its own experiment directory. Respect that restriction.
        if stage=='endpoint_first':target=ROOT/'experiment'/folder/('reproduced_'+out.name)
        if target.exists():raise FileExistsError('Stage output exists; choose a fresh output name.')
        env=os.environ.copy();env.update(PYTHONPATH=str(guard),PYTHONDONTWRITEBYTECODE='1',REPRO_PACKAGE_ROOT=str(ROOT),REPRO_GUARD_MARKER=str(guard/(stage+'.json')))
        # Credentials are not needed by any analysis and are not passed to children.
        for name in ('UPSTAGE_API_KEY','OPENAI_API_KEY','ANTHROPIC_API_KEY'):env.pop(name,None)
        command=[sys.executable,'-B',str(script),'--output-dir',str(target)]
        p=subprocess.run(command,cwd=ROOT,env=env,capture_output=True,timeout=180)
        stdout=clean(p.stdout.decode('utf-8',errors='replace'));stderr=clean(p.stderr.decode('utf-8',errors='replace'))
        (out/(stage+'_stdout.txt')).write_text(stdout,encoding='utf-8');(out/(stage+'_stderr.txt')).write_text(stderr,encoding='utf-8')
        marker=guard/(stage+'.json')
        evidence=json.loads(marker.read_text(encoding='utf-8')) if marker.exists() else {'active':False}
        executions.append({'stage':stage,'command':['python','-B','experiment/'+folder+'/analyze.py','--output-dir',str(target.relative_to(ROOT))],'exit_code':p.returncode,'guard':evidence,'stderr_summary':stderr[-5000:] if p.returncode else ''})
        print(json.dumps({'stage':stage,'exit_code':p.returncode,'guard':evidence}),flush=True)
        if p.returncode:continue
        reference=ROOT/'experiment'/folder
        if stage=='ctd_gene_comparison':reference=reference/'final_results'
        for generated in sorted(target.glob('*.csv')):
            original=reference/generated.name
            if not original.is_file() or generated.name in MANIFEST_CSVS:continue
            a,x=rows(original);b,y=rows(generated)
            csv_checks.append({'stage':stage,'file':generated.name,'reference_rows':len(x),'reproduced_rows':len(y),'same_headers':a==b,'same_ordered_content':a==b and x==y,'same_bytes':sha(original)==sha(generated)})
        from PIL import Image
        for generated in sorted(target.glob('*.png')):
            original=reference/generated.name
            if not original.is_file():continue
            with Image.open(generated) as image:image.verify()
            with Image.open(original) as a,Image.open(generated) as b:
                same_pixels=a.size==b.size and a.convert('RGBA').tobytes()==b.convert('RGBA').tobytes()
                png_checks.append({'stage':stage,'file':generated.name,'valid_png':True,'size':list(b.size),'same_pixels':same_pixels,'same_bytes':sha(original)==sha(generated),'difference_note':'Identical' if sha(original)==sha(generated) else 'PNG bytes differ; inspect pixel/metadata comparison; no biological explanation is implied.'})
    changed=[n for n,h in protected.items() if not (ROOT/n).is_file() or sha(ROOT/n)!=h]
    result={'analysis_runs':executions,'all_analyses_executed_successfully':all(x['exit_code']==0 for x in executions),
            'csv_comparisons':csv_checks,'all_compared_csv_content_equal':bool(csv_checks) and all(x['same_ordered_content'] for x in csv_checks),
            'png_comparisons':png_checks,'all_compared_png_bytes_equal':bool(png_checks) and all(x['same_bytes'] for x in png_checks),
            'all_compared_png_pixels_equal':bool(png_checks) and all(x['same_pixels'] for x in png_checks),
            'all_guard_hooks_active':all(x['guard'].get('active') for x in executions),'blocked_operations':[e for x in executions for e in x['guard'].get('blocked_events',[])],
            'prepared_reference_files_unchanged':not changed,'changed_files':changed,
            'python':platform.python_version(),'packages':{n:importlib.metadata.version(n) for n in ('matplotlib','numpy','Pillow')},
            'reproduction_mode':'Packaged-reference-assisted offline rerun; the shipped STRING CSVs and CTD validation JSON remain explicit dependencies.',
            'reactome_independently_revalidated':False,'raw_only_full_pipeline_claimed':False,
            'note':'Run timestamps, output paths and source-manifest hashes can differ. The commands never overwrite shipped reference results.'}
    write(out/'reproduction_validation.json',result)
    if not result['all_analyses_executed_successfully'] or not result['all_compared_csv_content_equal'] or changed or result['blocked_operations']:raise SystemExit('Reproduction checks failed; inspect the new validation JSON.')
    print(json.dumps({'completed':True,'csv_files':len(csv_checks),'png_files':len(png_checks),'all_csv_equal':result['all_compared_csv_content_equal'],'all_png_equal':result['all_compared_png_bytes_equal']}),flush=True)

if __name__=='__main__':main()
