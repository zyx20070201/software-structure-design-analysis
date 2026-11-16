from pathlib import Path
import re

from docx import Document
from docx.oxml.ns import qn

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FILES = sorted((ROOT / 'output/docx').glob('[0-9]*实验2.docx'))

PREAMBLE = r"""
\documentclass[UTF8,a4paper,zihao=-4,fontset=none]{ctexart}
\usepackage[a4paper,margin=25mm,footskip=12mm]{geometry}
\usepackage{graphicx}
\usepackage{array,longtable,booktabs,needspace}
\usepackage[hidelinks]{hyperref}

\IfFontExistsTF{Songti SC}{
  \setCJKmainfont[BoldFont={Songti SC Bold},Script=Default]{Songti SC}
}{
  \setCJKmainfont[BoldFont=FandolSong-Bold.otf]{FandolSong-Regular.otf}
}
\ctexset{
  section = {name={,}, format=\raggedright\bfseries\zihao{4},
             beforeskip=2.2ex, afterskip=1.1ex},
  subsection = {format=\raggedright\bfseries\zihao{-4},
                beforeskip=1.7ex, afterskip=.8ex},
  figurename = 图
}
\linespread{1.10}
\setlength{\emergencystretch}{1.5em}
\setlength{\parskip}{.25ex}
\setlength{\LTpre}{.8ex}
\setlength{\LTpost}{1.1ex}
\setlength{\tabcolsep}{6pt}
\renewcommand{\arraystretch}{1.19}
\newcolumntype{P}[1]{>{\raggedright\arraybackslash}p{#1}}
\widowpenalty=10000
\clubpenalty=10000
\raggedbottom
\pagestyle{plain}

\newcommand{\reportsection}[2]{%
  \phantomsection\pdfbookmark[0]{#1}{section-#2}\section*{#1}}
\newcommand{\reportsubsection}[2]{%
  \phantomsection\pdfbookmark[1]{#1}{subsection-#2}\subsection*{#1}}
\newcommand{\casefield}[2]{\par\noindent\textbf{#1}\quad #2\par}
\newcommand{\flowfield}[1]{\par\noindent\textbf{#1}\par\nobreak}
\newcommand{\flowstep}[2]{%
  \par\noindent\hangindent=2.4em\makebox[2.4em][l]{#1}#2\par}
\newcommand{\usecasefigure}[2]{%
  \par\addvspace{1ex}\noindent
  \begin{minipage}{\linewidth}
    \centering
    \includegraphics[width=.97\linewidth,height=.43\textheight,keepaspectratio]{#1}%
    \par\vspace{.7ex}
    {\small\refstepcounter{figure}\figurename~\thefigure\quad #2\par}
  \end{minipage}\par\addvspace{1.1ex}}
""".lstrip()

ESCAPES = {
    '\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '&': r'\&', '%': r'\%',
    '$': r'\$', '#': r'\#', '_': r'\_', '~': r'\textasciitilde{}',
    '^': r'\textasciicircum{}', '→': r'\ensuremath{\rightarrow}',
    '\n': r'\newline{}',
}
FIELD = re.compile(r'^(用例名称|用例简述|参与者|正常事件流|前置事件流|后置事件流|备选事件流|异常事件流)(?:\s+|$)(.*)')
STEP = re.compile(r'^(\d+\.|\d+[a-z]) (.+)$')
CAPTION = re.compile(r'^图(\d+)\s+(.+)$')

def escape(value):
    return ''.join(ESCAPES.get(c,c) for c in value)

def inline(p):
    body = []
    for run in p.runs:
        raw = run.text
        if not raw:
            continue
        text = escape(raw)
        if run.bold:
            core = raw.rstrip()
            body.append(r'\textbf{' + escape(core) + '}' + escape(raw[len(core):]))
        else:
            body.append(text)
    return ''.join(body)

def table(t):
    headers = [c.text for c in t.rows[0].cells]
    widths = {
        '功能域': [.20,.44,.36], '编号与行为者': [.25,.75],
        '编号与角色': [.25,.75], '编号': [.13,.61,.26],
        '工作台实验一来源': [.51,.49], '画像与规划实验一来源': [.50,.50],
        '两份报告中的用例': [.45,.55],
    }[headers[0]]
    assert len(headers) == len(widths)
    spec = '@{}' + ''.join(f'P{{{w:.2f}\\dimexpr\\linewidth-{2*(len(widths)-1)}\\tabcolsep\\relax}}' for w in widths) + '@{}'
    head = ' & '.join(r'\textbf{' + escape(value) + '}' for value in headers) + r' \\'
    rows = [
        ' & '.join(r'\newline{}'.join(inline(p) for p in cell.paragraphs) for cell in row.cells) + r' \\'
        for row in t.rows[1:]
    ]
    return '\n'.join([
        r'\begingroup\small',
        r'\begin{longtable}{' + spec + '}',
        r'\toprule', head, r'\midrule', r'\endfirsthead',
        r'\toprule', head, r'\midrule', r'\endhead',
        r'\bottomrule', r'\endfoot',
        *rows, r'\end{longtable}', r'\endgroup',
    ])

def generate(path):
    doc = Document(path)
    title, platform, subsystem, author = [escape(p.text.strip()) for p in doc.paragraphs[:4]]
    sections = []
    assets = HERE / (path.stem + '_figures')
    assets.mkdir(exist_ok=True)
    pending = None
    count = 0
    in_spec = False
    first_head = 0
    children = list(doc._element.body)[4:]
    for child in children:
        if child.tag == qn('w:tbl'):
            from docx.table import Table
            sections.append(table(Table(child, doc)))
            continue
        if child.tag != qn('w:p'):
            continue
        from docx.text.paragraph import Paragraph
        p = Paragraph(child, doc)
        blips = child.xpath('.//a:blip')
        if blips:
            assert len(blips) == 1 and pending is None
            rel = doc.part.rels[blips[0].get(qn('r:embed'))]
            suffix = Path(rel.target_ref).suffix
            count += 1
            pending = assets / f'fig-{count:02}{suffix}'
            pending.write_bytes(rel.target_part.blob)
            continue
        plain = p.text.strip()
        if not plain:
            continue
        if p.style.name == 'Caption':
            match = CAPTION.fullmatch(plain)
            assert match and pending and int(match[1]) == count, (plain, pending, count)
            sections.append(r'\usecasefigure{' + str(pending.relative_to(HERE)) + '}{' + escape(match[2]) + '}')
            pending = None
        elif p.style.name == 'Heading 1':
            first_head += 1
            in_spec = plain.startswith('四 ')
            if first_head in (4,5):
                sections.append(r'\Needspace{9\baselineskip}')
            number, heading = plain.split(maxsplit=1)
            sections.append(f'\\reportsection{{{escape(number)}\\enspace {escape(heading)}}}{{{first_head}}}')
        elif p.style.name == 'Heading 2':
            heading_number, heading_text = plain.split(maxsplit=1)
            if in_spec:
                sections.append(r'\Needspace{7\baselineskip}')
            sections.append(f'\\reportsubsection{{{heading_number}\\enspace {escape(heading_text)}}}{{{heading_number}}}')
        elif in_spec and (match := FIELD.fullmatch(plain)):
            label, value = match.groups()
            if value:
                sections.append(f'\\casefield{{{label}}}{{{escape(value)}}}')
            else:
                sections.append(f'\\flowfield{{{label}}}')
        elif in_spec and (match := STEP.fullmatch(plain)):
            sections.append(f'\\flowstep{{{match[1]}}}{{{escape(match[2])}}}')
        elif in_spec:
            sections.append(r'\par\noindent ' + inline(p) + r'\par')
        else:
            sections.append(inline(p))
    assert pending is None and count == len(doc.inline_shapes)
    (HERE / (path.stem+'.tex')).write_text(
        PREAMBLE
        + f'\n\\title{{{title}\\\\[.55ex]{{\\large {platform}\\\\ {subsystem}}}}}\n'
        + f'\\author{{{author}}}\n\\date{{}}\n'
        + f'\\hypersetup{{pdftitle={{{title} {subsystem}}},pdfauthor={{{author}}}}}\n'
        + '\\begin{document}\n\\maketitle\n\\thispagestyle{plain}\n\n'
        + '\n\n'.join(sections)
        + '\n\n\\end{document}\n'
    )

assert len(FILES) == 2, FILES
for file in FILES:
    generate(file)
