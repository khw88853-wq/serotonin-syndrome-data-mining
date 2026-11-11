"""Offline provenance/text/page audit and a credential-filtered submission archive."""
from pathlib import Path
import csv,datetime,hashlib,importlib.metadata,json,os,re,zipfile
from xml.etree import ElementTree as ET
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'report/submission_preserved_solar_20261111_01'
OLD=ROOT/'report/solar_pro4_20261104_01'
ANALYSIS=ROOT/'experiment/final_completion_20261111_01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,obj):
    with (OUT/name).open('x',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def wt(raw):return [x.text or '' for x in ET.fromstring(raw).iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t')]
def main():
    originals=json.loads((OUT/'protected_manifest_before.json').read_text(encoding='utf-8'))
    assert all((ROOT/n).is_file() and sha(ROOT/n)==h for n,h in originals.items())
    with zipfile.ZipFile(OLD/'final_report_solar_pro4_20261104.docx') as a,zipfile.ZipFile(OUT/'main_report_solar_preserved_english_figure.docx') as b:
        text=wt(a.read('word/document.xml'));newtext=wt(b.read('word/document.xml'))
        assert text==newtext
        changed=[n for n in a.namelist() if a.read(n)!=b.read(n)]
        assert set(changed)=={'word/document.xml','word/media/image3.png'}
        assert b.read('word/media/image3.png')==(ANALYSIS/'final_results/disease_evidence_counts_english.png').read_bytes()
    mainpdf=OUT/'main_report_solar_preserved_english_figure.pdf';supppdf=OUT/'supplementary_analysis_codex.pdf';combined=OUT/'submission_main_and_codex_supplement.pdf'
    main_reader=PdfReader(mainpdf);supp_reader=PdfReader(supppdf);full_reader=PdfReader(combined);old_reader=PdfReader(OLD/'final_report_solar_pro4_20261104.pdf')
    assert len(main_reader.pages)==16 and len(supp_reader.pages)==3 and len(full_reader.pages)==19
    assert [p.extract_text() for p in main_reader.pages]==[p.extract_text() for p in old_reader.pages]
    assert 'Codex-authored' in (supp_reader.pages[0].extract_text() or '')
    main_json=json.loads((OLD/'report_content.json').read_text(encoding='utf-8'))
    reference_texts=[b['text'] for b in main_json['pages'][-1]['blocks']]
    refs={int(re.match(r'\[(\d+)\]',x).group(1)) for x in reference_texts}
    cited={int(x) for x in re.findall(r'\[(\d+)\]',' '.join(text))}
    assert refs==cited==set(range(1,9))
    evidence_paths=['data/CTD_D020280_ixns_20261103222612.csv','data/CTD_D014147_ixns_20261103223143.csv','data/CTD_D003915_ixns_20261103223247.csv','data/CTD_D020230_chemicals_20261103232907.csv','data/referenceEntities.json','data/Participating Molecules [R-HSA-112311].tsv','data/pubchem_page_index_reference_20261104_a83f.csv','data/serotonin_syndrome_identifier_reference_20261104_a83f.csv','experiment/chemical_first_reactome_20261104_01','experiment/endpoint_first_20261104_01']
    assert all((ROOT/p).exists() for p in evidence_paths)
    saved_labels=[{'file':str((OLD/(n+'.txt')).relative_to(ROOT)),'exists':(OLD/(n+'.txt')).exists(),'sha256':sha(OLD/(n+'.txt'))} for n in ('S1','S2')]
    assert all(r['exists'] for r in saved_labels)
    import pymupdf
    review=OUT/'page_review';review.mkdir()
    doc=pymupdf.open(combined)
    for i in (7,15,16,17,18):doc[i].get_pixmap(matrix=pymupdf.Matrix(1.25,1.25)).save(review/('page_'+str(i+1).zfill(2)+'.png'))
    doc.close()
    versions={n:importlib.metadata.version(n) for n in ('matplotlib','pypdf','PyMuPDF','reportlab')}
    requirements='\n'.join(n+'=='+v for n,v in versions.items())+'\n'
    with (OUT/'requirements_submission.txt').open('x',encoding='utf-8') as f:f.write(requirements)
    audit={'audited_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'api_calls_this_submission_preparation':0,'original_file_count':len(originals),'all_original_file_hashes_unchanged':True,'main_docx_visible_text_sequence_exactly_preserved':True,'changed_main_docx_parts':changed,'original_main_references_preserved':True,'reference_ids':sorted(refs),'citation_ids':sorted(cited),'referenced_local_paths_exist':True,'original_label_snapshots':saved_labels,'new_web_source_verification_performed':False,'figure_counts':{'main':3,'supplement':0},'replacement_figure_values':[46,5,1],'pdf_pages':{'main':16,'supplement':3,'combined':19},'combined_within_20_pages':True,'docx_word_pagination_independently_verified':False,'word_validation_failure':'Word COM unavailable: HRESULT 0x80070520. PowerShell script execution policy was not modified. PDFs prepared with preservation fallback.','authorship':{'main_body':'Existing Solar Pro4 text, unchanged','main_figure_replacement':'Codex, using existing verified English PNG','supplement':'Codex, explicitly disclosed'},'remaining_limits':['No successful new STRING API result','Original Reactome pathway provenance not independently verified','Exact CTD export retrieval time and release missing','CTD inference overlap is not independent biological validation','DOCX should be checked in desktop Word for local pagination','No GitHub repository configured; no upload performed']}
    write('submission_audit.json',audit)
    readme='''# 제출 문서 안내

이번 준비 과정에서는 Solar Pro4 API를 호출하지 않았습니다. 기존 Solar Pro4 본문과 참고문헌은 그대로 보존하고 한국어 그래프만 같은 수치의 영어 그래프로 교체했습니다. 최신 CTD 결과는 Codex 작성 보충자료로 분리했습니다.

## 제출할 문서

- `submission_main_and_codex_supplement.pdf`: 합본 **19페이지**. 본문 16페이지 + 보충자료 3페이지이며, 20페이지 제한을 충족합니다. 이 합본 하나가 전체 보고서입니다.
- `submission_main_and_codex_supplement.docx`: 같은 구성의 편집 가능한 합본입니다. Word COM 로그온 세션 오류 때문에 이 환경에서 Word의 실제 DOCX 페이지 수는 독립 검증하지 못했습니다. PDF 페이지 수는 실제 파일로 확인했습니다.
- `main_report_solar_preserved_english_figure.docx/.pdf`: 그림만 교체한 본문 사본입니다.
- `supplementary_analysis_codex.docx/.pdf`: Codex 작성임을 명시한 보충자료입니다.

분리본은 확인용입니다. 합본과 분리본을 중복 보고서로 제출할 필요는 없습니다. 기존 원본은 `report/solar_pro4_20261104_01/`에 그대로 있습니다.

## 보존 및 근거

본문 DOCX의 모든 w:t 텍스트와 원래 참고문헌 8개를 원본과 대조했습니다. PDF의 본문 16페이지 텍스트도 원본과 동일합니다. 그림만 새 영어 PNG로 교체했고 값은 46/5/1로 같습니다. 기존 한국어 그림을 번역하던 원래 캡션도 사용자의 본문 보존 조건에 따라 유지했으며, 보충자료 S1이 이 점을 설명합니다.

새 CTD 파일의 직접 근거는 이 내보내기 자료에서 0개, 추론 유전자는 13,865개입니다. 약물별 109/9/15개가 추론 목록에 모두 포함됩니다. CTD 자료 재사용에 따른 겹침이므로 독립 검증, 위험 순위 또는 상승 독성으로 해석하지 않습니다. 원래 본문의 '당시 새 질환–유전자 자료 미확보' 서술은 역사적 분석 범위이며 보충자료가 최신 상태를 따로 설명합니다.

## 재현

프로젝트 최상위에서 `python -m pip install -r requirements.txt`로 패키지를 설치한 뒤 실행합니다.

```powershell
python experiment/final_completion_20261111_01/analyze.py --output-dir experiment/reproduce_submission_new
```

기존 출력 폴더는 덮어쓰지 않습니다. 새 이름을 사용하세요. 데이터·출처·해시와 두 번의 재현 실행 검증은 `experiment/final_completion_20261111_01/`에 있습니다. 이번 문서 준비 코드와 원래 16페이지 보고서의 생성 근거도 패키지에 포함했습니다.

## 남은 한계와 GitHub

- STRING 새 데이터와 Reactome 경로의 독립 출처 검증은 확보되지 않았습니다. 실제 수집하지 않은 분석은 추가하지 않았습니다.
- CTD 원본의 정확한 내보내기 URL·조회 시각·릴리스는 미기록입니다. 파일명 날짜를 조회일로 간주하지 않습니다.
- 원래 참고문헌의 로컬 근거와 저장된 DailyMed 자료는 확인했지만, 이번 작업에서 URL의 현재 접속 상태나 최신 의학 문헌을 새로 검증하지 않았습니다.
- DOCX는 제출 전 데스크톱 Word에서 열어 페이지가 넘치지 않는지 확인하는 것이 좋습니다. PDF는 실제 19페이지로 검증했습니다.
- 현재 Git 저장소 연결이 없으므로 업로드하지 않았습니다. 새 저장소를 만들거나 공개 설정을 변경하지 않았습니다.
- GitHub 준비 ZIP은 data/experiment/skill/report 폴더를 포함합니다. node_modules, 런타임·캐시·임시 파일, 비밀키 파일 및 불필요한 중복 재실행 폴더는 제외했습니다. 준비 ZIP에 포함된 README가 최신 제출 안내입니다. 기존 프로젝트 루트 README는 과거 작업 상태 기록으로 남겨 두었습니다.
'''
    with (OUT/'README_submission_ko.md').open('x',encoding='utf-8') as f:f.write(readme)
    # Prepare clean, explicit repository contents; never alter the existing tree.
    selected={}
    def add(p,archive_path=None):selected[archive_path or str(p.relative_to(ROOT)).replace('\\','/')]=p
    for p in (ROOT/'data').rglob('*'):
        if p.is_file():add(p)
    for folder in ('chemical_first_reactome_20261104_01','endpoint_first_20261104_01','final_completion_20261111_01'):
        for p in (ROOT/'experiment'/folder).rglob('*'):
            if p.is_file() and not set(p.relative_to(ROOT).parts)&{'__pycache__','matplotlib_cache','reexecution','reproduction','final_reproduction','results','runtime'} and p.suffix.lower()!='.zip':add(p)
    for p in (ROOT/'skill').rglob('*'):
        if p.is_file():add(p)
    for p in OUT.iterdir():
        if p.is_file():add(p)
    for name in ('final_report_solar_pro4_20261104.docx','final_report_solar_pro4_20261104.pdf','report_content.json','figure_manifest.json','final_validation.json','external_sources.json','S1.txt','S2.txt','01_evidence_audit_response.json','02_report_response.json','03_revision_response.json'):
        add(OLD/name)
    for name in ('prepare_preserved_submission_20261111.py','render_preserved_submission_20261111.py','render_preserved_submission_20261111.ps1','audit_preserved_submission_20261111.py'):add(ROOT/'report'/name)
    add(OUT/'README_submission_ko.md','README.md');add(OUT/'requirements_submission.txt','requirements.txt');add(ROOT/'.gitignore','.gitignore')
    key=os.environ.get('UPSTAGE_API_KEY','')
    manifest=[]
    for name,p in sorted(selected.items()):
        raw=p.read_bytes()
        if key and key.encode() in raw:raise ValueError('Known API key in package candidate; stopped without disclosure')
        if re.search(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|sk-[A-Za-z0-9_-]{24,}',raw):raise ValueError('Potential credential; stopped')
        if set(Path(name).parts)&{'node_modules','__pycache__','runtime','.git'}:raise ValueError('Excluded path in package')
        manifest.append({'archive_path':name,'source_path':str(p.relative_to(ROOT)),'bytes':len(raw),'sha256':sha(p)})
    with (OUT/'github_submission_manifest.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(manifest[0]));w.writeheader();w.writerows(manifest)
    archive=OUT/'github_submission_ready_20261111.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for name,p in selected.items():z.write(p,name)
        z.write(OUT/'github_submission_manifest.csv','report/submission_preserved_solar_20261111_01/github_submission_manifest.csv')
    with zipfile.ZipFile(archive) as z:assert z.testzip() is None
    write('package_validation.json',{'archive':archive.name,'sha256':sha(archive),'file_count':len(selected)+1,'bytes':archive.stat().st_size,'known_api_key_scan_passed':True,'original_files_unchanged':all(sha(ROOT/n)==h for n,h in originals.items()),'github_uploaded':False,'repo_connected':(ROOT/'.git').exists(),'combined_report_pages':19})
    print(json.dumps({'main_pages':16,'supplement_pages':3,'combined_pages':19,'docx_word_pagination_verified':False,'originals_unchanged':True,'zip_files':len(selected)+1,'zip':str(archive)},ensure_ascii=True))
if __name__=='__main__':main()
