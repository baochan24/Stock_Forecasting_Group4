"""Export the authored coursework Markdown to Word and print-ready HTML/PDF."""
import argparse,hashlib,json,re,subprocess,os
from pathlib import Path
from datetime import datetime,timezone
import markdown
from lxml import html,etree
from docx import Document
from docx.shared import Inches,Pt,Cm,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'reports/00_Coursework_Main_Report.md'
AUDIT=ROOT/'logs/audit/tv6_report_20261128'

def bookmark_name(value):return 'sec_'+re.sub(r'[^A-Za-z0-9_]','_',value)[:35]

def inline(par,node,bold=False,italic=False,code=False):
    def text(value):
        if value:
            r=par.add_run(value);r.bold=bold;r.italic=italic
            if code:r.font.name='Consolas';r.font.size=Pt(10)
    text(node.text)
    for child in node:
        if not isinstance(child.tag,str):continue
        if child.tag=='br':par.add_run().add_break()
        elif child.tag=='a' and child.get('href','').startswith(('http://','https://','#')):
            link=OxmlElement('w:hyperlink')
            if child.get('href').startswith('#'):link.set(qn('w:anchor'),bookmark_name(child.get('href')[1:]))
            else:
                relationship=par.part.relate_to(child.get('href'),'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
                link.set(qn('r:id'),relationship)
            run=OxmlElement('w:r');props=OxmlElement('w:rPr');color=OxmlElement('w:color');color.set(qn('w:val'),'1E5B91');props.append(color);run.append(props)
            txt=OxmlElement('w:t');txt.text=child.text_content();run.append(txt);link.append(run);par._p.append(link)
        else:inline(par,child,bold or child.tag in ('strong','b'),italic or child.tag in ('em','i'),code or child.tag=='code')
        text(child.tail)


def word_report(tree,path):
    doc=Document();section=doc.sections[0]
    section.page_height=Cm(29.7);section.page_width=Cm(21)
    section.top_margin=Cm(2);section.bottom_margin=Cm(2);section.left_margin=Cm(2.3);section.right_margin=Cm(2)
    normal=doc.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(13)
    normal.paragraph_format.line_spacing=1.3;normal.paragraph_format.space_after=Pt(7)
    normal.paragraph_format.widow_control=True
    for name,size in [('Title',22),('Heading 1',17),('Heading 2',14),('Heading 3',13)]:
        st=doc.styles[name];st.font.name='Times New Roman';st.font.size=Pt(size);st.font.color.rgb=RGBColor.from_string('173B63')
        st.paragraph_format.keep_with_next=True
    header=section.header.paragraphs[0];header.text='NHÓM 4  |  AAPL STOCK FORECASTING';header.style='Caption'
    footer=section.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run('Nhóm 4 · Coursework  |  Trang ')
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    on_cover=True;bookmark_id=0
    for element in tree:
        if not isinstance(element.tag,str):continue
        tag=element.tag
        if tag=='hr':
            if on_cover:on_cover=False
            continue
        if tag in ('h1','h2','h3','h4'):
            if on_cover:
                p=doc.add_paragraph(style='Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before=Pt(25);inline(p,element)
            else:
                level={'h1':1,'h2':1,'h3':2,'h4':3}[tag]
                p=doc.add_paragraph(style=f'Heading {level}');inline(p,element)
                if level==1:p.paragraph_format.page_break_before=True
                if element.get('id'):
                    bookmark_id+=1;start=OxmlElement('w:bookmarkStart');start.set(qn('w:id'),str(bookmark_id));start.set(qn('w:name'),bookmark_name(element.get('id')))
                    end=OxmlElement('w:bookmarkEnd');end.set(qn('w:id'),str(bookmark_id));p._p.append(start);p._p.append(end)
        elif tag=='p':
            images=element.findall('.//img')
            if images:
                for image in images:
                    p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
                    p.add_run().add_picture(str(SOURCE.parent/image.get('src')),width=Cm(16.1))
                    cap=doc.add_paragraph(image.get('alt',''),style='Caption');cap.alignment=WD_ALIGN_PARAGRAPH.CENTER
            else:
                p=doc.add_paragraph();inline(p,element)
                p.alignment=WD_ALIGN_PARAGRAPH.CENTER if on_cover else WD_ALIGN_PARAGRAPH.JUSTIFY
        elif tag in ('ol','ul'):
            for li in element.findall('li'):
                p=doc.add_paragraph(style='List Number' if tag=='ol' else 'List Bullet');inline(p,li)
        elif tag=='pre':
            p=doc.add_paragraph();p.paragraph_format.space_before=Pt(5);p.paragraph_format.space_after=Pt(10)
            p.paragraph_format.keep_together=True
            run=p.add_run(element.text_content().strip());run.font.name='Consolas';run.font.size=Pt(10)
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'F0F4F9');p._p.get_or_add_pPr().append(shade)
        elif tag=='table':
            rows=element.findall('.//tr');cols=max(len(r) for r in rows)
            table=doc.add_table(rows=0,cols=cols);table.style='Table Grid'
            for index,row in enumerate(rows):
                cells=table.add_row().cells
                for cell,node in zip(cells,row):
                    p=cell.paragraphs[0];inline(p,node,bold=index==0)
                    for run in p.runs:run.font.size=Pt(9.5)
                    p.paragraph_format.line_spacing=1.1;p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(4)
                    if index==0:
                        shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E6EEF8');cell._tc.get_or_add_tcPr().append(shade)
                props=table.rows[-1]._tr.get_or_add_trPr();avoid=OxmlElement('w:cantSplit');props.append(avoid)
                if index==0:
                    repeat=OxmlElement('w:tblHeader');props.append(repeat)
            doc.add_paragraph().paragraph_format.space_after=Pt(2)
    doc.core_properties.title='Dự báo giá cổ phiếu AAPL bằng mạng LSTM'
    doc.core_properties.author='Nhóm 4';doc.core_properties.subject='Coursework: LSTM, CNN, persistence, AAPL'
    doc.save(path)


def main(pdf=False):
    AUDIT.mkdir(parents=True,exist_ok=True)
    source=SOURCE.read_text(encoding='utf-8')
    if re.search(r'<!-- BEGIN:AUTO:\w+ -->\s*<!-- END:AUTO:',source):raise ValueError('Build report assets/tables first')
    content=markdown.markdown(source,extensions=['tables','fenced_code','toc'])
    tree=html.fragment_fromstring(content,create_parent='main')
    headings=[h for h in tree.findall('h2') if re.match(r'^\d+\.',h.text_content())]
    toc=next((h.getnext() for h in tree.findall('h2') if h.text_content()=='Mục lục'),None)
    if toc is not None and toc.tag=='ol':
        for item,heading in zip(toc.findall('li'),headings):
            label=item.text_content();item.clear();link=etree.SubElement(item,'a',href='#'+heading.get('id'));link.text=label
    word_path=SOURCE.with_suffix('.docx');word_report(tree,word_path)
    for image in tree.findall('.//img'):
        p=image.getparent();caption=image.get('alt','');figure=etree.Element('figure');p.addprevious(figure)
        figure.append(image);cap=etree.SubElement(figure,'figcaption');cap.text=caption
        if not p.text and not len(p):p.getparent().remove(p)
    body=html.tostring(tree,encoding='unicode')
    style='''@page{size:A4;margin:20mm 20mm 20mm 23mm}*{box-sizing:border-box}body{font:13pt/1.4 "Times New Roman",serif;color:#182333;margin:0}h1,h2,h3{color:#173b63;line-height:1.25}h1{text-align:center;font-size:24pt;margin:30pt 0}h2{font-size:17pt;break-before:page;margin:0 0 16pt}h3{font-size:14pt;margin-top:18pt;break-after:avoid}p{text-align:justify;margin:0 0 9pt;orphans:3;widows:3}main>p:first-of-type{text-align:center}table{border-collapse:collapse;width:100%;font-size:9.5pt;line-height:1.25;margin:12pt 0;table-layout:auto}th,td{border:1px solid #becbdc;padding:6pt;overflow-wrap:anywhere}th{background:#e6eef8;text-align:left}thead{display:table-header-group}tr{break-inside:avoid}figure{margin:14pt 0;break-inside:avoid}figure img{display:block;width:100%;max-height:190mm;object-fit:contain}figcaption{font-size:10pt;text-align:center;font-style:italic;margin:5pt 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f0f4f9;padding:9pt;font:10pt/1.45 Consolas,"Cambria Math",monospace;break-inside:avoid}code{font:10pt Consolas,monospace;overflow-wrap:anywhere}a{color:#1e5b91;text-decoration:none;overflow-wrap:anywhere}li{margin:0 0 6pt}hr{border:0;break-after:page}'''
    html_path=SOURCE.with_suffix('.html')
    style+='@page{@bottom-center{content:"Nhóm 4 · Trang " counter(page);font-family:"Times New Roman";font-size:9pt;color:#64748b}}'
    html_path.write_text('<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Báo cáo coursework AAPL — Nhóm 4</title><style>'+style+'</style></head><body>'+body+'</body></html>',encoding='utf-8')
    outputs=[word_path,html_path]
    if pdf:
        browser=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
        if not browser.is_file():raise FileNotFoundError('Chrome is required for PDF export')
        pdf_path=SOURCE.with_suffix('.pdf');profile=ROOT/'.venv'/('tv6_report_browser_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
        args=[str(browser),'--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--allow-file-access-from-files','--no-pdf-header-footer','--user-data-dir='+str(profile),'--print-to-pdf='+str(pdf_path),html_path.as_uri()]
        result=subprocess.run(args,capture_output=True,text=True,timeout=120,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        (AUDIT/'pdf_export.log').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
        if result.returncode!=0 or not pdf_path.exists():raise RuntimeError('PDF export failed; inspect log')
        outputs.append(pdf_path)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    receipt=dict(passed=True,source=SOURCE.relative_to(ROOT).as_posix(),source_sha256=sha(SOURCE),
        outputs={p.relative_to(ROOT).as_posix():dict(sha256=sha(p),bytes=p.stat().st_size) for p in outputs})
    (AUDIT/'export.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps(receipt))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--pdf',action='store_true');main(parser.parse_args().pdf)
