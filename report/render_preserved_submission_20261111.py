"""Offline PDF rendering without changing PowerShell execution policy."""
from pathlib import Path
import importlib.util,json,hashlib,re,sys,traceback
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'report/submission_preserved_solar_20261111_01'
NAMES=['main_report_solar_preserved_english_figure','supplementary_analysis_codex','submission_main_and_codex_supplement']
def write(name,obj):
    with (OUT/name).open('x',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def main():
    if any((OUT/(n+'.pdf')).exists() for n in NAMES):raise RuntimeError('Refusing PDF overwrite')
    renderer=''
    if importlib.util.find_spec('win32com'):
        import win32com.client
        word=None;records=[]
        try:
            word=win32com.client.DispatchEx('Word.Application');word.Visible=False;word.DisplayAlerts=0;word.AutomationSecurity=3
            for name in NAMES:
                doc=None
                try:
                    doc=word.Documents.Open(str(OUT/(name+'.docx')),ReadOnly=True,AddToRecentFiles=False)
                    doc.Repaginate();pages=doc.ComputeStatistics(2);doc.ExportAsFixedFormat(str(OUT/(name+'.pdf')),17)
                    records.append({'document':name,'pages':pages,'renderer':'Microsoft Word Python COM','word_version':word.Version})
                finally:
                    if doc is not None:doc.Close(False)
            write('python_word_render_records.json',records);renderer='Microsoft Word Python COM'
        except Exception as e:
            write('python_word_render_error.json',{'error_type':type(e).__name__,'message':str(e)})
            if any((OUT/(n+'.pdf')).exists() for n in NAMES):raise
        finally:
            if word is not None:word.Quit()
    if not renderer:
        import fitz
        from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
        from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_LEFT
        from reportlab.lib.pagesizes import A4
        from xml.sax.saxutils import escape
        original=ROOT/'report/solar_pro4_20261104_01/final_report_solar_pro4_20261104.pdf'
        doc=fitz.open(original);page=doc[7]
        images=page.get_images(full=True)
        if len(images)!=1:raise ValueError('Expected exactly one page-8 figure')
        xref=images[0][0];rects=page.get_image_rects(xref)
        if len(rects)!=1:raise ValueError('Ambiguous original image placement')
        rect=rects[0]
        page.delete_image(xref)
        english=ROOT/'experiment/final_completion_20261111_01/final_results/disease_evidence_counts_english.png'
        page.insert_image(rect,filename=str(english),keep_proportion=True)
        main_pdf=OUT/(NAMES[0]+'.pdf');doc.save(main_pdf,garbage=4,deflate=True);doc.close()
        before=fitz.open(original);after=fitz.open(main_pdf)
        assert len(before)==len(after)==16
        assert [p.get_text() for p in before]==[p.get_text() for p in after]
        before.close();after.close()
        content=json.loads((OUT/'supplementary_content_codex.json').read_text(encoding='utf-8'))
        styles=getSampleStyleSheet()
        styles.add(ParagraphStyle(name='SupplementBody',fontName='Helvetica',fontSize=10,leading=13.2,spaceAfter=10))
        styles.add(ParagraphStyle(name='SupplementTitle',fontName='Helvetica-Bold',fontSize=15,leading=18,spaceAfter=15))
        styles.add(ParagraphStyle(name='SupplementCell',fontName='Helvetica',fontSize=8.5,leading=10.5,spaceAfter=0))
        styles.add(ParagraphStyle(name='SupplementSource',fontName='Helvetica',fontSize=8,leading=10,spaceAfter=12))
        story=[]
        for i,p in enumerate(content['pages']):
            if i:story.append(PageBreak())
            story.append(Paragraph(escape(p['heading']),styles['SupplementTitle']))
            for b in p['blocks']:
                if b['type']=='table':
                    story.append(Paragraph(escape(b['caption']),styles['SupplementSource']))
                    rows=[[Paragraph(escape(str(c)),styles['SupplementCell']) for c in row] for row in [b['headers']]+b['rows']]
                    widths=[(A4[0]-108)/len(b['headers'])]*len(b['headers'])
                    t=Table(rows,colWidths=widths,repeatRows=1,hAlign='LEFT')
                    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E8EEF4')),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#BBC8D4')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
                    story.append(t);story.append(Spacer(1,6));story.append(Paragraph(escape(b['source']),styles['SupplementSource']))
                else:story.append(Paragraph(escape(b['text']),styles['SupplementBody']))
        def footer(canvas,document):
            canvas.saveState();canvas.setFont('Helvetica',9);canvas.drawCentredString(A4[0]/2,28,'S'+str(document.page));canvas.restoreState()
        SimpleDocTemplate(str(OUT/(NAMES[1]+'.pdf')),pagesize=A4,rightMargin=54,leftMargin=54,topMargin=54,bottomMargin=45,title='Supplementary Analysis — Codex-authored',author='Codex').build(story,onFirstPage=footer,onLaterPages=footer)
        from pypdf import PdfReader,PdfWriter
        writer=PdfWriter()
        for name in NAMES[:2]:
            for p in PdfReader(OUT/(name+'.pdf')).pages:writer.add_page(p)
        writer.add_metadata({'/Title':'Preserved Solar Pro4 Main Report with Codex-authored Supplement','/Author':'Solar Pro4 (original main prose); Codex (figure replacement and supplement)'})
        with (OUT/(NAMES[2]+'.pdf')).open('xb') as f:writer.write(f)
        renderer='PyMuPDF original-PDF figure replacement; ReportLab supplement; pypdf concatenation'
    from pypdf import PdfReader
    counts={name:len(PdfReader(OUT/(name+'.pdf')).pages) for name in NAMES}
    write('pdf_render_validation.json',{'renderer':renderer,'pdf_pages':counts,'combined_within_20_pages':counts[NAMES[2]]<=20,'docx_rendered_in_word':renderer=='Microsoft Word Python COM','note':'When fallback is used, DOCX body XML is validated but Word-specific pagination is not independently rendered.'})
    if counts[NAMES[2]]>20:raise ValueError('Combined report exceeds 20 pages')
    print(json.dumps({'renderer':renderer,'pages':counts,'within_20':counts[NAMES[2]]<=20},ensure_ascii=True))
if __name__=='__main__':main()
