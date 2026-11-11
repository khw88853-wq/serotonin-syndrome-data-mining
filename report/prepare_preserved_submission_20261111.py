"""Preserve Solar prose, replace one figure, add explicitly Codex-authored supplement.
No network requests, no API calls, and no replacement of pre-existing files.
"""
from pathlib import Path
import collections,csv,datetime,hashlib,json,re,sys,zipfile,copy,struct
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parent.parent
OLD=ROOT/'report'/'solar_pro4_20261104_01'
OUT=ROOT/'report'/'submission_preserved_solar_20261111_01'
ANALYSIS=ROOT/'experiment'/'final_completion_20261111_01'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,obj):
    with (OUT/name).open('x',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def texts(xml):return [t.text or '' for t in ET.fromstring(xml).iter('{'+W+'}t')]
def paragraph(text,size=22,bold=False,page_break=False):
    return '<w:p><w:pPr>'+('<w:pageBreakBefore/>' if page_break else '')+'<w:spacing w:after="100" w:line="260" w:lineRule="auto"/><w:widowControl/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="'+str(size)+'"/>'+('<w:b/>' if bold else '')+'</w:rPr><w:t xml:space="preserve">'+escape(text)+'</w:t></w:r></w:p>'
def table(headers,rows):
    n=len(headers);width=9746//n
    xml='<w:tbl><w:tblPr><w:tblW w:w="9746" w:type="dxa"/><w:tblBorders>'+''.join('<w:'+edge+' w:val="single" w:sz="4" w:color="BBC8D4"/>' for edge in ('top','left','bottom','right','insideH','insideV'))+'</w:tblBorders></w:tblPr><w:tblGrid>'+''.join('<w:gridCol w:w="'+str(width)+'"/>' for _ in headers)+'</w:tblGrid>'
    for i,row in enumerate([headers]+rows):
        assert len(row)==n
        xml+='<w:tr><w:trPr><w:cantSplit/>'+('<w:tblHeader/>' if i==0 else '')+'</w:trPr>'
        for cell in row:xml+='<w:tc><w:tcPr><w:tcW w:w="'+str(width)+'" w:type="dxa"/>'+('<w:shd w:fill="E8EEF4"/>' if i==0 else '')+'</w:tcPr>'+paragraph(str(cell),18,i==0)+'</w:tc>'
        xml+='</w:tr>'
    return xml+'</w:tbl>'
def blocks_xml(pages):
    result=[]
    for i,page in enumerate(pages):
        result.append(paragraph(page['heading'],27,True,i>0))
        for b in page['blocks']:
            if b['type']=='table':result.append(paragraph(b['caption'],19,True));result.append(table(b['headers'],b['rows']));result.append(paragraph(b['source'],16))
            else:result.append(paragraph(b['text'],22))
    return ''.join(result)

def main():
    OUT.mkdir(exist_ok=False)
    protected={str(p.relative_to(ROOT)):sha(p) for d in ('data','experiment','skill','report') for p in (ROOT/d).rglob('*') if p.is_file() and OUT not in p.parents}
    write('protected_manifest_before.json',protected)
    raw=ROOT/'data'/'CTD_D020230_genes_20261110223909.csv'
    with raw.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==13865 and len({r['Gene Symbol'] for r in rows})==13865
    assert all(r['Disease ID']=='MESH:D020230' and not r['Direct Evidence'].strip() and r['Inference Score'].strip() and r['Inference Network'].strip() for r in rows)
    validation=json.loads((ANALYSIS/'final_results'/'validation.json').read_text(encoding='utf-8'))
    assert validation['direct_gene_symbols']==0 and validation['inferred_gene_symbols']==13865
    olddoc=OLD/'final_report_solar_pro4_20261104.docx'
    english=ANALYSIS/'final_results'/'disease_evidence_counts_english.png'
    main_doc=OUT/'main_report_solar_preserved_english_figure.docx'
    with zipfile.ZipFile(olddoc) as z:
        original_xml=z.read('word/document.xml');xml=original_xml.decode('utf-8');old_image=z.read('word/media/image3.png')
        rels=z.read('word/_rels/document.xml.rels')
        assert b'Id="rId9"' in rels and b'Target="media/image3.png"' in rels
        png=english.read_bytes();pw,ph=struct.unpack('>II',png[16:24]);drawings=0
        def replace_drawing(m):
            nonlocal drawings
            block=m.group(0)
            if 'r:embed="rId9"' not in block:return block
            drawings+=1
            def size_change(tag):
                s=tag.group(0);cx=re.search(r'\bcx="(\d+)"',s)
                if cx:s=re.sub(r'\bcy="\d+"','cy="'+str(round(int(cx.group(1))*ph/pw))+'"',s)
                return s
            return re.sub(r'<(?:wp:extent|a:ext)\b[^>]*>',size_change,block)
        xml=re.sub(r'<w:drawing\b[^>]*>.*?</w:drawing>',replace_drawing,xml,flags=re.S)
        assert drawings==1
        assert texts(original_xml)==texts(xml.encode('utf-8'))
        with zipfile.ZipFile(main_doc,'x',compression=zipfile.ZIP_DEFLATED) as new:
            for item in z.infolist():
                content=png if item.filename=='word/media/image3.png' else xml.encode('utf-8') if item.filename=='word/document.xml' else z.read(item.filename)
                new.writestr(item,content)
    assert json.loads((ANALYSIS/'final_reproduction_validation.json').read_text(encoding='utf-8'))['all_csv_png_json_identical']
    pages=[
      {'heading':'Supplementary Analysis — Codex-authored (S1)','blocks':[
       {'type':'paragraph','text':'Authorship and scope. This supplementary document was written by Codex on 11 November 2026. It was not written, revised, or reviewed by Solar Pro4. The accompanying 16-page main report retains Solar Pro4’s original body text, numerical statements, captions and references. Codex replaced only the Korean-language Figure 3 with an already generated English figure showing the same 46/5/1 chemical counts. No Solar Pro4 API call was made for this submission preparation.'},
       {'type':'paragraph','text':'Reading the two documents together. Statements in the main report about unavailable local gene–disease exports describe its original analysis scope. A CTD disease–gene export is now available and is assessed here separately. Original wording that translates the Korean labels in Figure 3 is retained verbatim; it refers to the former image. The English replacement changes presentation, not the underlying chemical–disease classification.'},
       {'type':'table','caption':'Table S1. Validation of the newly supplied CTD disease–gene export','headers':['Check','Observed result'],'rows':[['Disease','Serotonin Syndrome; MESH:D020230'],['Data rows / unique symbols / unique gene IDs','13,865 / 13,865 / 13,865'],['Rows with nonblank Direct Evidence','0'],['Rows with Inference Score and Inference Network','13,865'],['Exact duplicate rows; missing symbols or gene IDs','0; 0'],['Species / organism column','Not present']],'source':'Source: data/CTD_D020230_genes_20261110223909.csv; experiment/final_completion_20261111_01/final_results/validation.json.'},
       {'type':'paragraph','text':'The Direct Evidence field is blank in every row. All records have inference networks and numeric inference scores and are therefore classified as inferred candidates. Absence of direct evidence is verified for this export only, not for every CTD release or possible query. Inference Score is not a disease probability, effect size, or combination-toxicity risk. Without an organism column, this endpoint list cannot independently be described as human-filtered.'}]},
      {'heading':'Supplementary Analysis — comparative results (S2)','blocks':[
       {'type':'paragraph','text':'Chemical First selections retain exact Chemical IDs D020280, D014147 and D003915 and exact Organisms = Homo sapiens. Gene symbols were compared literally, without alias harmonization. Endpoint First starts from the disease identifier MESH:D020230 and uses the newly supplied inferred disease–gene list. These are different relationship types and were not combined into a list of directly established disease genes.'},
       {'type':'table','caption':'Table S2. Unique gene-symbol counts and descriptive intersections','headers':['Drug','Chemical First','Endpoint inferred overlap','Direct overlap','Chemical First only'],'rows':[[r['drug'],str(r['chemical_first_unique_genes']),str(r['inferred_overlap']),str(r['direct_overlap']),str(r['chemical_first_only'])] for r in validation['chemical_first']],'source':'Source: experiment/final_completion_20261111_01/final_results/chemical_endpoint_comparison.csv; CTD source exports listed in input_manifest.csv.'},
       {'type':'paragraph','text':'All 109 sertraline, 9 tramadol and 15 dextromethorphan Chemical First symbols occur in the 13,865-symbol inferred endpoint set. Their union contains 126 unique symbols. This complete containment must not be interpreted as independent biological validation or disease specificity: CTD disease–gene inference can reuse the same chemical–gene and chemical–disease evidence. No enrichment test, causal analysis, clinical risk ranking or co-administration experiment was performed.'},
       {'type':'table','caption':'Table S3. Existing Chemical First intersections retained unchanged','headers':['Comparison','Shared symbols'],'rows':[['Sertraline / Tramadol','CASP3, CYP2D6'],['Sertraline / Dextromethorphan','CYP2C19, CYP2D6, CYP3A4, KCNH2, TNF'],['Tramadol / Dextromethorphan','CYP2D6'],['All three drugs','CYP2D6']],'source':'Source: experiment/final_completion_20261111_01/final_results/drug_shared_genes.csv.'},
       {'type':'paragraph','text':'The existing Reactome reference set remains MAOA, ALDH2 and SLC6A4. Sertraline overlaps MAOA and SLC6A4; the other two drugs have no overlap under the selected filters. These are reference-pathway proteins, not direct serotonin-syndrome genes. A missing annotation or thresholded network edge cannot establish biological absence.'}]},
      {'heading':'Supplementary Analysis — provenance and limits (S3)','blocks':[
       {'type':'paragraph','text':'Data provenance. The CTD disease–gene CSV was supplied by the user. Its exact original export URL, retrieval time and CTD release were not independently recorded; a timestamp in its filename is not proof of download time. The file SHA-256 is '+sha(raw)+'. Full input hashes and source-status notes are in experiment/final_completion_20261111_01/final_results/input_manifest.csv and source_records.json in its parent folder.'},
       {'type':'paragraph','text':'Reproduction. The offline analysis was actually executed twice with Python 3.14.7 and matplotlib 3.11.2, with identical CSV, PNG and validation-JSON bytes in that environment. The original source files remained unchanged. From the project root, install requirements.txt, then run: python experiment/final_completion_20261111_01/analyze.py --output-dir experiment/reproduce_submission_new. The output directory must not already exist. Repeated execution demonstrates computational reproducibility, not independent biological replication.'},
       {'type':'paragraph','text':'Unavailable external evidence. New Reactome and STRING API requests failed; no new database version, STRING mapping, high-confidence edge, or directly disease-annotated pathway was obtained. Later OpenCode/Solar Pro4 connection attempts did not yield a successful report revision. No further connection retry was made for this submission. The original Reactome JSON lacks a pathway ID. https://reactome.org/ContentService/data/participants/R-HSA-380615/referenceEntities remains a user-provided download-path record, not independently verified provenance for that original file.'},
       {'type':'paragraph','text':'Scientific limits. Gene counts, reference counts and overlaps do not establish causation, synergistic toxicity, psychiatric diagnosis or individual patient risk. Reference Count is a count, not a PMID. Psychiatric adverse-reaction and individual-variation discussion remains limited to the original report’s historical DailyMed label sources; no patient, genotype, exposure, dose or clinical outcome measurements were added. The inferred endpoint set is broad, species-unspecified in this export, and potentially dependent on the same CTD evidence used by Chemical First.'},
       {'type':'paragraph','text':'Supplementary references and audit trail. [S1] User-provided CTD disease–gene export: data/CTD_D020230_genes_20261110223909.csv; database homepage https://ctdbase.org/ (not the exact export URL). [S2] New offline code, CSVs, English PNGs, validation and reproduction records: experiment/final_completion_20261111_01/. [S3] Original Solar-authored report and source evidence: report/solar_pro4_20261104_01/; its eight original references remain unchanged. [S4] This submission’s figure-change, text-preservation, source-file and page-count audit files accompany the documents. These local artifacts are source records, not fabricated external publications.'}]}]
    write('supplementary_content_codex.json',{'author':'Codex','solar_authorship':False,'pages':pages})
    supp_body=blocks_xml(pages)
    ns='xmlns:w="'+W+'" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    section='<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080" w:header="360" w:footer="360"/></w:sectPr>'
    document='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document '+ns+'><w:body>'+supp_body+section+'</w:body></w:document>'
    with zipfile.ZipFile(OUT/'supplementary_analysis_codex.docx','x',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>')
        z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr('word/document.xml',document)
        z.writestr('word/_rels/document.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdFooter" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/></Relationships>')
        z.writestr('word/footer1.xml','<w:ftr xmlns:w="'+W+'"><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:fldSimple w:instr="PAGE"/></w:p></w:ftr>')
    # Append plain, explicitly formatted supplementary XML without touching main text or relations.
    combined=xml
    assert len(re.findall(r'<w:sectPr\b',combined))==1
    first_supp=supp_body.replace('<w:pPr>','<w:pPr><w:pageBreakBefore/>',1)
    combined=re.sub(r'(?=<w:sectPr\b)',lambda m:first_supp,combined,count=1)
    with zipfile.ZipFile(main_doc) as z,zipfile.ZipFile(OUT/'submission_main_and_codex_supplement.docx','x',compression=zipfile.ZIP_DEFLATED) as new:
        for item in z.infolist():new.writestr(item,combined.encode('utf-8') if item.filename=='word/document.xml' else z.read(item.filename))
    assert texts(combined.encode())[:len(texts(original_xml))]==texts(original_xml)
    for p in OUT.glob('*.docx'):
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None
            for n in z.namelist():
                if n.endswith(('.xml','.rels')):ET.fromstring(z.read(n))
    write('figure_change_record.json',{'original_docx':str(olddoc.relative_to(ROOT)),'original_media':'word/media/image3.png','old_embedded_image_sha256':hashlib.sha256(old_image).hexdigest(),'replacement_png':str(english.relative_to(ROOT)),'replacement_sha256':sha(english),'same_chemical_counts':[46,5,1],'all_original_w_t_text_preserved':True,'other_docx_parts_preserved_except_drawing_geometry':True,'authorship':'Main prose: existing Solar Pro4; figure replacement and supplementary prose: Codex'})
    write('pre_render_validation.json',{'original_file_count':len(protected),'all_original_files_unchanged':all(sha(ROOT/n)==h for n,h in protected.items()),'main_body_text_exactly_preserved':True,'supplement_authorship_explicit':True,'planned_main_pages':16,'planned_supplement_pages':3,'planned_combined_pages':19,'api_calls':0})
    print(json.dumps({'output_directory':str(OUT),'docx_files':[p.name for p in OUT.glob('*.docx')],'body_text_preserved':True},ensure_ascii=True))

if __name__=='__main__':main()
