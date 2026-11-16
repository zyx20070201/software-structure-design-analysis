from dataclasses import dataclass
from pathlib import Path
import re

from PIL import Image
from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path.cwd()
TEX_DIR = ROOT / 'output/latex'
DOCX_DIR = ROOT / 'output/docx'
STEMS = ['2412411001_朱业鑫_实验3', '2428403041_于子强_实验3']
SECTION = re.compile(r'^([一二三四五六七八九十]+)\s+(.+)$')
SUBSECTION = re.compile(r'^(\d+\.\d+)\s+(.+)$')
CAPTION = re.compile(r'^图(\d+)\s+(.+)$')
LATEX_ESCAPE = {
    '\\': r'\textbackslash{}', '{': r'\{', '}': r'\}',
    '#': r'\#', '$': r'\$', '%': r'\%', '&': r'\&',
    '_': r'\_', '^': r'\textasciicircum{}', '~': r'\textasciitilde{}',
    '／': '/', '｜': '；',
}
PREAMBLE = r'''\documentclass[UTF8,a4paper,zihao=-4,fontset=none]{ctexart}
\usepackage[a4paper,top=23mm,bottom=22mm,left=25mm,right=25mm,footskip=11mm]{geometry}
\usepackage{graphicx,array,longtable,booktabs,needspace}
\usepackage[hidelinks]{hyperref}

\IfFontExistsTF{Songti SC}{
  \setCJKmainfont[BoldFont={Songti SC Bold},Script=Default]{Songti SC}
}{
  \setCJKmainfont[BoldFont=FandolSong-Bold.otf]{FandolSong-Regular.otf}
}

\ctexset{
  section = {format=\raggedright\bfseries\zihao{4},
             beforeskip=2ex, afterskip=1ex},
  subsection = {format=\raggedright\bfseries\zihao{-4},
                beforeskip=1.4ex, afterskip=.65ex},
  figurename = 图
}
\linespread{1.08}
\setlength{\emergencystretch}{1.25em}
\setlength{\parskip}{.15ex}
\setlength{\LTpre}{.55ex}
\setlength{\LTpost}{.75ex}
\setlength{\LTleft}{0pt}
\setlength{\LTright}{0pt plus 1fil}
\setlength{\tabcolsep}{5pt}
\renewcommand{\arraystretch}{1.12}
\newlength{\tableusablewidth}
\newcolumntype{P}[1]{>{\raggedright\arraybackslash}p{#1}}
\widowpenalty=10000
\clubpenalty=10000
\raggedbottom
\pagestyle{plain}

\newcommand{\reportsection}[2]{%
  \Needspace{6\baselineskip}\phantomsection
  \pdfbookmark[0]{#1}{section-#2}\section*{#1}}
\newcommand{\reportsubsection}[2]{%
  \phantomsection\pdfbookmark[1]{#1}{subsection-#2}\subsection*{#1}}
\newcommand{\domainfigure}[2]{%
  \par\addvspace{.4ex}%
  \noindent\begin{minipage}{\linewidth}\centering
    \includegraphics[width=\linewidth,height=.54\textheight,keepaspectratio]{#1}\par
    \vspace{.65ex}%
    \small\refstepcounter{figure}\figurename~\thefigure\quad #2\par
  \end{minipage}\par\addvspace{.65ex}}
'''
WIDTHS = {
    '功能域': (.20,.48,.32), '表示': (.28,.72),
    '业务过程': (.24,.76), '领域服务': (.27,.57,.16),
    '类与关键属性': (.235,.53,.235), '类编号与名称': (.28,.72),
    '编号': (.095,.185,.185,.535), '编号与主题': (.185,.595,.22),
    '用例': (.235,.235,.32,.21), '分析对象': (.23,.77),
}
LONG_TABLES = {'类与关键属性','类编号与名称','编号','编号与主题','用例','分析对象'}
JOINED_TABLES = LONG_TABLES - {'类编号与名称','分析对象'}

@dataclass
class Figure:
    image_name: str
    caption: str

def escape(text):
    text = re.sub(r'(\w)\s*[:：]\s*(?=[\u3400-\u9fff])', r'\1：', text)
    return ''.join(LATEX_ESCAPE.get(c,c) for c in text)

def cell(text, code_column=False):
    parts = [escape(line) for line in text.splitlines()]
    if code_column:
        parts = [
            re.sub(r'[a-zA-Z][a-zA-Z0-9./=]{10,}', split_identifier, line)
            for line in parts
        ]
    return r'\newline '.join(parts)

def split_identifier(match):
    token = match.group()
    return re.sub(r'(?<=[a-z])(?=[A-Z])|(?<=[./=])(?=[A-Za-z])',
                  lambda _:r'\allowbreak{}', token)

def table_tex(headers, rows):
    compact = headers[0] in LONG_TABLES
    n = len(headers)
    fmt = '@{}' + ''.join(
        rf'P{{{w:.3f}\tableusablewidth}}'
        for w in WIDTHS[headers[0]]
    ) + '@{}'
    end_row = r' \\'
    header = ' & '.join(r'\textbf{' + escape(s) + '}' for s in headers) + end_row
    body = [r'\begingroup\small']
    if compact:
        body.extend([r'\setlength{\tabcolsep}{4.5pt}',r'\renewcommand{\arraystretch}{1.04}'])
    body.extend([
        rf'\setlength{{\tableusablewidth}}{{\dimexpr\linewidth-{2*(n-1)}\tabcolsep\relax}}',
        rf'\begin{{longtable}}{{{fmt}}}',
        r'\toprule',header,r'\midrule',r'\endfirsthead',
        r'\toprule',header,r'\midrule',r'\endhead',
        r'\bottomrule',r'\endfoot',
    ])
    for idx, row in enumerate(rows):
        cells = [cell(t, code_column=headers[0]=='类与关键属性' and i==2) for i,t in enumerate(row)]
        if compact and headers[0]=='类与关键属性':
            name, sep, descriptions = cells[0].partition(r'\newline ')
            cells[0] = r'\textbf{' + name + '}' + sep + descriptions
        if compact and headers[0]=='编号':
            cells[0] = cells[0].replace(r'\newline ',r'\enspace ')
            for i in (1,2):
                cells[i] = cells[i].replace(r'\newline ',r'\hspace{.35em}\allowbreak{}')
        body.append(' & '.join(cells) + end_row + ('[2pt]' if compact and idx < len(rows)-1 else ''))
    body.extend([r'\end{longtable}',r'\endgroup',''])
    return '\n'.join(body)

def read_document(stem):
    doc = Document(DOCX_DIR/f'{stem}.docx')
    assets = TEX_DIR/f'{stem}_figures'
    assets.mkdir(exist_ok=True)
    blocks = []
    figures = 0
    pending_image = None
    for item in doc._body._element:
        if item.tag == qn('w:p'):
            para = Paragraph(item, doc)
            value = para.text.strip()
            if value == '参考资料':
                break
            if value.endswith('（续）'):
                continue
            images = item.xpath('.//a:blip')
            if images:
                assert len(images) == 1 and pending_image is None
                figures += 1
                part = doc.part.related_parts[images[0].get(qn('r:embed'))]
                name = f'figure-{figures:02d}{Path(str(part.partname)).suffix}'
                (assets/name).write_bytes(part.blob)
                pending_image = f'{assets.name}/{name}'
                continue
            if not value:
                continue
            if para.style.name == 'Caption':
                match = CAPTION.fullmatch(value)
                assert match and int(match[1]) == figures and pending_image
                blocks.append(Figure(pending_image, match[2]))
                pending_image = None
            else:
                blocks.append((para.style.name, value))
        if item.tag == qn('w:tbl'):
            table = Table(item, doc)
            heads = tuple(c.text for c in table.rows[0].cells)
            rows = [tuple(c.text for c in row.cells) for row in table.rows[1:]]
            if heads[0] in JOINED_TABLES and blocks and isinstance(blocks[-1],dict) and blocks[-1]['heads']==heads:
                blocks[-1]['rows'].extend(rows)
            else:
                blocks.append({'heads': heads, 'rows': rows})
    assert figures == len(doc.inline_shapes) and pending_image is None
    return blocks

def body_tex(blocks):
    output = []
    section_index = 0
    for i, block in enumerate(blocks):
        if isinstance(block, dict):
            output.append(table_tex(block['heads'],block['rows']))
        elif isinstance(block, Figure):
            output.append(rf'\domainfigure{{{block.image_name}}}{{{escape(block.caption)}}}')
        else:
            style, value = block
            coming = blocks[i+1:i+3]
            figure = next((item for item in coming if isinstance(item,Figure)),None)
            if style.startswith('Heading') and figure and (
                isinstance(coming[0],Figure) or coming[0][0]=='Heading 2'
            ):
                with Image.open(TEX_DIR / figure.image_name) as im:
                    height = min(.54, im.height / im.width * 160/252)
                lines = 7 if style=='Heading 1' and not isinstance(coming[0],Figure) else 4
                output.append(rf'\Needspace{{\dimexpr {height:.3f}\textheight+{lines}\baselineskip\relax}}')
            if style == 'Heading 1':
                section_index += 1
                number,title = SECTION.fullmatch(value).groups()
                output.append(rf'\reportsection{{{number}\enspace {escape(title)}}}{{{section_index}}}')
            elif style == 'Heading 2':
                match = SUBSECTION.fullmatch(value)
                if match:
                    number,title = match.groups()
                    output.append(rf'\reportsubsection{{{number}\enspace {escape(title)}}}{{{number}}}')
                else:
                    output.append(rf'\reportsubsection{{{escape(value)}}}{{{section_index}-extra}}')
            elif value.startswith(('用例及关系','关联多重性')):
                title,content = value.split('  ',1)
                output.append(rf'\noindent\textbf{{{title}}}\quad {escape(content)}')
            else:
                output.append(escape(value))
    assert section_index == 11
    return '\n\n'.join(output)

for stem in STEMS:
    title, platform, subsystem, author, *body = read_document(stem)
    txt = PREAMBLE + rf'''
\title{{{title[1]}\\[.55ex]{{\large {platform[1]}\\ {subsystem[1]}}}}}
\author{{{author[1]}}}
\date{{}}
\hypersetup{{pdftitle={{{title[1]} {subsystem[1]}}},pdfauthor={{{author[1]}}}}}
\begin{{document}}
\maketitle
''' + '\n' + body_tex(body) + '\n\n' + r'\end{document}' + '\n'
    (TEX_DIR/f'{stem}.tex').write_text(txt)
