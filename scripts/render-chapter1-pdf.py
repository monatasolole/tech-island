"""Render Chapter 1 Markdown and diagrams. Requires reportlab, pillow, pypdf,
and pymupdf (for PDF QA rendering). Run from any directory with this script.
No application source or original GLB is modified.
"""
from pathlib import Path
import re
import textwrap
import html
import json
from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted, Table, TableStyle, Image, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader
import fitz

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
ASSETS = DOCS / 'assets'
OUT = ROOT / 'output/pdf'
QA = ROOT / 'tmp/pdfs/chapter-1'
for directory in [ASSETS, OUT, QA]:
    directory.mkdir(parents=True, exist_ok=True)
FONTS = Path('/System/Library/Fonts/Supplemental')
for name, file in [('Body', 'Arial.ttf'), ('BodyBold', 'Arial Bold.ttf'), ('Code', 'Courier New.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='BodyBold', italic='Body', boldItalic='BodyBold')

def font(size, bold=False):
    return ImageFont.truetype(str(FONTS / ('Arial Bold.ttf' if bold else 'Arial.ttf')), size)

def diagrams():
    image = PILImage.new('RGB', (1600, 1180), '#f2f8f7')
    d = ImageDraw.Draw(image)
    d.text((65, 45), 'TECH ISLAND / APPLICATION ARCHITECTURE', font=font(35, True), fill='#173d39')
    boxes = {
        'root': (500, 130, 1100, 240, 'IslandExperience', 'Main React DOM root'),
        'ui': (50, 350, 470, 470, 'UI + Zustand', 'Pause / reset / pose state'),
        'scene': (585, 350, 1015, 470, 'SceneCanvas', 'Orthographic renderer + lights'),
        'labels': (1130, 350, 1550, 470, 'CharacterPopovers', 'Name + Walking / Static'),
        'camera': (80, 650, 460, 770, 'IslandCamera', 'Orbit + slow auto-rotation'),
        'map': (610, 650, 990, 770, 'IslandMap / Model', 'Map GLB asset'),
        'characters': (1120, 650, 1540, 770, 'PathCharacter x 2', 'Independent road exploration'),
        'assets': (555, 950, 1045, 1070, 'GLB + animation actions', 'useGLTF / useAnimations'),
        'roads': (1120, 950, 1540, 1070, 'Road graph', '24 junctions / 32 streets'),
    }
    for a,b in [('root','ui'),('root','scene'),('root','labels'),('scene','camera'),('scene','map'),('scene','characters'),('characters','roads'),('map','assets'),('characters','assets')]:
        a,b=boxes[a],boxes[b]
        start=((a[0]+a[2])//2,a[3]); end=((b[0]+b[2])//2,b[1])
        d.line([start,end], fill='#83aea5', width=5)
        d.polygon([(end[0]-8,end[1]-13),(end[0]+8,end[1]-13),end],fill='#328d7d')
    for x0,y0,x1,y1,title,subtitle in boxes.values():
        d.rounded_rectangle((x0,y0,x1,y1), radius=18, fill='white', outline='#328d7d', width=3)
        d.text(((x0+x1)//2,y0+27),title,font=font(27,True),fill='#173d39',anchor='mt')
        d.text(((x0+x1)//2,y0+72),subtitle,font=font(22),fill='#536d68',anchor='mt')
    image.save(ASSETS/'chapter1-architecture.png')

    source=(ROOT/'config/roads.ts').read_text()
    nodes={key:(float(x),float(z)) for key,x,z in re.findall(r'"([\w-]+)": point\(([-\d.]+), ([-\d.]+)\)',source)}
    edges=re.findall(r'\["([\w-]+)", "([\w-]+)"\]',source)
    image=PILImage.new('RGB',(1600,1720),'#f2f8f7');d=ImageDraw.Draw(image)
    d.text((65,45),'TECH ISLAND / ROAD NETWORK',font=font(36,True),fill='#173d39')
    d.text((65,105),'World X / Z coordinates - not camera orientation',font=font(25),fill='#536d68')
    def xy(key):
        x,z=nodes[key];return (int(800+x*80),int(1030+z*80))
    for a,b in edges:d.line([xy(a),xy(b)],fill='#328d7d',width=9)
    for key in nodes:
        x,y=xy(key)
        label=key.replace('outer-','O-').replace('inner-','I-').replace('park-','P-').upper()
        label={'WEST-JUNCTION':'I-W','EAST-JUNCTION':'I-E'}.get(label,label)
        d.ellipse((x-10,y-10,x+10,y+10),fill='#173d39',outline='white',width=3)
        offset=16 if label.endswith('-S') or label.endswith('-SE') or label.endswith('-SW') else -41
        w=d.textbbox((0,0),label,font=font(24,True))[2]
        d.rounded_rectangle((x-w//2-5,y+offset-1,x+w//2+5,y+offset+31),radius=5,fill='#f2f8f7')
        d.text((x,y+offset),label,font=font(24,True),fill='#173d39',anchor='mt')
    d.text((65,1540),'O = outer ring     I = inner ring     P = park ring',font=font(27,True),fill='#173d39')
    d.text((65,1590),'Boby starts at I-W. Duckey starts at I-E. Edges are bidirectional.',font=font(25),fill='#536d68')
    image.save(ASSETS/'chapter1-roads.png')

styles={
    'body': ParagraphStyle('body',fontName='Body',fontSize=10,leading=14.8,spaceAfter=10,textColor=colors.HexColor('#233f3b'),splitLongWords=True),
    'title': ParagraphStyle('title',fontName='BodyBold',fontSize=34,leading=40,spaceAfter=24,textColor=colors.HexColor('#173d39')),
    'h2': ParagraphStyle('h2',fontName='BodyBold',fontSize=21,leading=27,spaceAfter=18,textColor=colors.HexColor('#173d39'),keepWithNext=True),
    'h3': ParagraphStyle('h3',fontName='BodyBold',fontSize=12,leading=17,spaceBefore=10,spaceAfter=9,textColor=colors.HexColor('#328d7d'),keepWithNext=True),
    'cell': ParagraphStyle('cell',fontName='Body',fontSize=8.4,leading=11.8,textColor=colors.HexColor('#233f3b'),splitLongWords=True),
    'code': ParagraphStyle('code',fontName='Code',fontSize=7,leading=9.5,spaceBefore=8,spaceAfter=13,textColor=colors.HexColor('#173d39'),backColor=colors.HexColor('#f0f5f4'),borderPadding=7),
}

def inline(value):
    value=html.escape(value)
    return re.sub(r'`([^`]+)`',r'<font name="Code">\1</font>',value)

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#d7e7e2'));canvas.line(46,807,549,807)
    canvas.setFont('Body',8);canvas.setFillColor(colors.HexColor('#536d68'))
    canvas.drawString(46,818,'TECH ISLAND / CHAPTER 1 / v1.0')
    canvas.drawString(46,27,'11 December 2026 - source snapshot')
    canvas.drawRightString(549,27,str(doc.page))
    canvas.restoreState()

def render(language):
    source=DOCS/f'tech-island-chapter-1.{language}.md'
    lines=source.read_text().splitlines(); story=[]; i=0; appendix=False
    while i<len(lines):
        line=lines[i]
        if not line.strip():i+=1;continue
        if line.startswith('```'):
            i+=1; block=[]
            while i<len(lines) and not lines[i].startswith('```'):
                value=lines[i].expandtabs(2)
                block.extend(textwrap.wrap(value,width=110,replace_whitespace=False,drop_whitespace=False,subsequent_indent='      ') or [''])
                i+=1
            # Plain preformatted text, not XML: preserve JSX angle brackets.
            story.append(Preformatted('\n'.join(block),styles['code'])); i+=1;continue
        image=re.match(r'!\[(.*?)\]\((.*?)\)',line)
        if image:
            file=DOCS/image.group(2)
            with PILImage.open(file) as img: width,height=img.size
            w=490;h=w*height/width
            if h>605:w*=605/h;h=605
            story.append(KeepTogether([Image(str(file),width=w,height=h),Paragraph(inline(image.group(1)),styles['cell']),Spacer(1,12)]))
            i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                row=[value.strip() for value in lines[i].strip('|').split('|')]
                if not all(re.fullmatch(r'[-: ]+',cell) for cell in row):rows.append(row)
                i+=1
            count=len(rows[0]);widths={2:[168,329],3:[170,163.5,163.5]}.get(count,[497/count]*count)
            cells=[[Paragraph(inline(cell),styles['cell']) for cell in row] for row in rows]
            table=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#deede8')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f7faf9')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,0),0.7,colors.HexColor('#328d7d'))]))
            story.extend([table,Spacer(1,13)]);continue
        if line.startswith('# '):story.append(Paragraph(inline(line[2:]),styles['title']));i+=1;continue
        if line.startswith('## '):
            title=line[3:]
            if not title.startswith('Chapter 1'):story.append(PageBreak())
            if title.startswith('11.'):appendix=True
            story.append(Paragraph(inline(title),styles['h2']));i+=1;continue
        if line.startswith('### '):
            if appendix:story.append(PageBreak())
            story.append(Paragraph(inline(line[4:]),styles['h3']));i+=1;continue
        paragraph=[line];i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','```','|','![')):
            paragraph.append(lines[i]);i+=1
        story.append(Paragraph('<br/>'.join(inline(value) for value in paragraph),styles['body']))
    target=OUT/f'tech-island-chapter-1.{language}.pdf'
    document=SimpleDocTemplate(str(target),pagesize=A4,leftMargin=46,rightMargin=46,topMargin=52,bottomMargin=50,title=f'Tech Island - Chapter 1 ({language.upper()})',author='Tech Island',allowSplitting=True)
    document.build(story,onFirstPage=footer,onLaterPages=footer)
    reader=PdfReader(str(target))
    pdf=fitz.open(str(target)); thumbnails=[]; violations=[]
    for index,page in enumerate(pdf):
        page.get_pixmap(matrix=fitz.Matrix(0.85,0.85)).save(str(QA/f'{language}-{index+1:02}.png'))
        thumb=page.get_pixmap(matrix=fitz.Matrix(0.27,0.27))
        thumbnails.append(PILImage.frombytes('RGB',[thumb.width,thumb.height],thumb.samples))
        for block in page.get_text('dict')['blocks']:
            if 'lines' not in block:continue
            for row in block['lines']:
                for span in row['spans']:
                    x0,y0,x1,y1=span['bbox']
                    if x0<30 or x1>570 or y0<10 or y1>835:violations.append({'page':index+1,'text':span['text'][:80],'bbox':span['bbox']})
    cols=5;w=thumbnails[0].width;h=thumbnails[0].height
    sheet=PILImage.new('RGB',(cols*(w+8),((len(thumbnails)+cols-1)//cols)*(h+24)),'#c7d7d1')
    d=ImageDraw.Draw(sheet)
    for index,thumb in enumerate(thumbnails):
        x=(index%cols)*(w+8);y=(index//cols)*(h+24)
        sheet.paste(thumb,(x,y));d.text((x+4,y+h+2),f'{language} / {index+1}',fill='black')
    sheet.save(QA/f'{language}-contact.png')
    text='\n'.join(page.extract_text() or '' for page in reader.pages)
    assert 'Walking.004' in text and 'chooseNextRoad' in text and 'IslandCamera' in text
    assert not violations, violations
    print(json.dumps({'file':str(target),'pages':len(reader.pages),'characters':len(text),'out_of_bounds':len(violations)}))

if __name__=='__main__':
    diagrams()
    for language in ['id','en']:render(language)
