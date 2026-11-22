"""Render the same content blocks as a standard ctexart LaTeX document and compile it with XeLaTeX."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

from PIL import Image

from build import LABELS, split_steps

HERE = Path(__file__).resolve().parent
FIG = HERE / 'figures'

PREAMBLE = r"""\documentclass[UTF8,a4paper,zihao=-4,fontset=none]{ctexart}
\usepackage[a4paper,top=25mm,bottom=25mm,left=25mm,right=25mm]{geometry}
\usepackage{graphicx,array,longtable,booktabs,enumitem,caption,float}
\usepackage[section]{placeins}
\usepackage[hidelinks]{hyperref}

\setCJKmainfont{Noto Serif CJK SC}[BoldFont={Noto Serif CJK SC Bold}]
\setCJKsansfont{Noto Sans CJK SC}[BoldFont={Noto Sans CJK SC Bold}]
\setCJKfamilyfont{zhhei}{Noto Sans CJK SC}[BoldFont={Noto Sans CJK SC Bold}]
\newcommand{\heiti}{\CJKfamily{zhhei}}
\xeCJKDeclareCharClass{CJK}{"2460 -> "24FF, "2190 -> "21FF, "203B, "2264, "2265}

\ctexset{
  section       = {format=\raggedright\heiti\bfseries\zihao{3}, beforeskip=2ex plus .5ex, afterskip=1.2ex},
  subsection    = {format=\raggedright\heiti\bfseries\zihao{4}, beforeskip=1.6ex plus .4ex, afterskip=.8ex},
  subsubsection = {format=\raggedright\heiti\bfseries\zihao{-4}, beforeskip=1.2ex plus .3ex, afterskip=.6ex},
}
\captionsetup{font=small, labelsep=quad, skip=6pt}
\setcounter{tocdepth}{2}
\linespread{1.2}
\setlength{\parskip}{0pt}
% compact float placement: let text fill the space around figures instead of leaving gaps
\renewcommand{\topfraction}{.95}
\renewcommand{\bottomfraction}{.9}
\renewcommand{\textfraction}{.05}
\renewcommand{\floatpagefraction}{.85}
\setcounter{topnumber}{4}
\setcounter{bottomnumber}{4}
\setcounter{totalnumber}{6}
\setlength{\floatsep}{8pt plus 2pt minus 2pt}
\setlength{\textfloatsep}{10pt plus 2pt minus 2pt}
\setlength{\intextsep}{8pt plus 2pt minus 2pt}
\makeatletter
\setlength{\@fptop}{0pt}
\setlength{\@fpsep}{10pt plus 2pt}
\setlength{\@fpbot}{0pt plus 1fil}
\makeatother
\setlength{\emergencystretch}{2em}
\setlength{\LTpre}{.8ex}
\setlength{\LTpost}{1ex}
\renewcommand{\arraystretch}{1.15}
\newcolumntype{P}[1]{>{\raggedright\arraybackslash}p{#1}}
\newlength{\tablew}
\pagestyle{empty}
% \fitprep{width fraction}{height/width} runs before a section heading that is followed by a figure:
% it measures the space left on the page and sets \fignat -- the natural height, a shrunk height
% (no less than 70 %) when the heading and figure nearly fit, or the natural height on a new page.
% \fitfig{file}{width fraction}{caption}{label} then places the figure in reading order.
\newlength{\fignat}\newlength{\figavail}\newlength{\figfull}
\newif\iffigfloat
\makeatletter
\newcommand{\fitprep}[2]{%
  \par\penalty-100
  \setlength{\fignat}{#1\linewidth}\setlength{\fignat}{#2\fignat}%  natural height
  \setlength{\figfull}{#2\linewidth}%                                height at full text width
  \ifdim\figfull>.82\textheight \setlength{\figfull}{.82\textheight}\fi
  \ifdim\fignat>\figfull \setlength{\fignat}{\figfull}\fi
  \ifdim\pagegoal=\maxdimen \setlength{\figavail}{\textheight}%
  \else \setlength{\figavail}{\dimexpr\pagegoal-\pagetotal\relax}\fi
  \addtolength{\figavail}{-6\baselineskip}%
  \figfloatfalse
  \ifx\@deferlist\@empty\else \figfloattrue\fi%       keep figure order while one is waiting
  \iffigfloat \setlength{\fignat}{\figfull}%
  \else
    \ifdim\figavail<.7\fignat
      \setlength{\fignat}{\figfull}%
      \newpage
    \else
      \ifdim\figavail<\figfull \setlength{\fignat}{\figavail}\else \setlength{\fignat}{\figfull}\fi
    \fi
  \fi}
\makeatother
\newcommand{\fitfig}[4]{%
  \iffigfloat\begin{figure}[!tp]\else\begin{figure}[H]\fi
  \centering
  \includegraphics[width=\linewidth,height=\fignat,keepaspectratio]{#1}
  \caption{#3}\label{#4}
  \end{figure}}
\widowpenalty=10000
\clubpenalty=10000
"""

SPECIAL = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_',
           '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}', '^': r'\^{}'}


def esc(s):
    return ''.join(SPECIAL.get(ch, ch) for ch in s)


def tex(s, cell=False):
    """Plain content text -> LaTeX: references, **bold**, line breaks, escaping."""
    refs = []

    def keep(m):
        refs.append(m.group(1))
        return f'\x00{len(refs) - 1}\x01'
    s = re.sub(r'\{((?:fig|tab):[\w\-]+)\}', keep, s)
    s = esc(s)
    if cell:
        # allow line breaks inside long identifiers such as CourseKnowledgeConceptTag
        s = re.sub(r'(?<=[a-z])(?=[A-Z])', r'\\hspace{0pt}', s)
        s = re.sub(r'(?<=[,./])(?=\S)', r'\\hspace{0pt}', s)
    parts = s.split('**')
    s = ''.join(f'\\textbf{{{p}}}' if i % 2 else p for i, p in enumerate(parts))
    s = s.replace('\n', r'\newline ')

    def ref(m):
        key = refs[int(m.group(1))]
        name = '图' if key.startswith('fig:') else '表'
        return f'{name}~\\ref{{{key}}}'
    return re.sub(r'\x00(\d+)\x01', ref, s)


def strip_no(title):
    return re.sub(r'^\d+(?:\.\d+)*\s+', '', title)


class TexReport:
    def __init__(self, meta, figdir):
        self.meta = meta
        self.figdir = figdir
        self.out = []
        self.here = False   # dynamic-model chapter: figures stay exactly in reading order
        self.text_first = meta.get('text_first', False)
        self.dynamic_all = meta.get('dynamic_all', False)   # a report that is all dynamic model

    def w(self, s=''):
        self.out.append(s)

    def cover(self):
        m = self.meta
        self.w(r'\begin{titlepage}')
        self.w(r'\centering')
        self.w(r'\vspace*{38mm}')
        self.w(r'{\heiti\bfseries\zihao{1} 软件需求规格说明书\par}')
        self.w(r'\vspace{14mm}')
        self.w(r'{\heiti\zihao{3} Synapse Link 智能学习辅助平台\par}')
        self.w(r'\vspace{5mm}')
        self.w(r'{\heiti\zihao{3} ' + esc(m['scope']) + r'子系统\par}')
        self.w(r'\vspace{32mm}')
        self.w(r'{\zihao{4}\begin{tabular}{r@{\quad}l}')
        self.w(f"学\\qquad 生 & {esc(m['name'])}\\quad {m['id']}\\\\[1.5ex]")
        self.w(f"同组成员 & {esc(m['mate'][1])}\\quad {m['mate'][0]}\\\\")
        self.w(r'\end{tabular}\par}')
        self.w(r'\vfill')
        self.w(r'\begin{minipage}{.88\linewidth}')
        self.w(r'{\heiti\bfseries 子系统摘要}\par\vspace{1.5ex}')
        self.w(r'\setlength{\parindent}{2em}' + tex(m['summary']) + r'\par')
        self.w(r'\end{minipage}')
        self.w(r'\vspace*{18mm}')
        self.w(r'\end{titlepage}')
        self.w(r'\tableofcontents')
        self.w(r'\clearpage')

    def table(self, key, title, headers, rows, widths, emphasize=None, compact=False, size=None, **_):
        n = len(headers)
        total = sum(widths)
        cols = ''.join(f'P{{{w / total:.4f}\\tablew}}' for w in widths)
        font = r'\footnotesize' if size and size <= 9 else r'\small'
        head = ' & '.join(r'\textbf{' + esc(h) + '}' for h in headers) + r' \\'
        self.w(r'\begingroup' + font)
        self.w(r'\setlength{\tabcolsep}{4pt}')
        self.w(r'\setlength{\tablew}{\dimexpr\linewidth-' + str(2 * (n - 1)) + r'\tabcolsep\relax}')
        self.w(r'\begin{longtable}{@{}' + cols + '@{}}')
        self.w(r'\caption{' + esc(title) + r'}\label{tab:' + key + r'}\\')
        self.w(r'\toprule')
        self.w(head)
        self.w(r'\midrule')
        self.w(r'\endfirsthead')
        self.w(r'\multicolumn{' + str(n) + r'}{@{}l}{\small 续' + r'表~\thetable\quad ' + esc(title) + r'}\\')
        self.w(r'\toprule')
        self.w(head)
        self.w(r'\midrule')
        self.w(r'\endhead')
        self.w(r'\bottomrule')
        self.w(r'\endfoot')
        first = True
        for row in rows:
            if isinstance(row, tuple) and len(row) == 2 and row[0] == '__group__':
                if not first:
                    self.w(r'\midrule')
                self.w(r'\multicolumn{' + str(n) + r'}{@{}p{\linewidth}@{}}{\textbf{' + tex(row[1], True) + r'}}\\*')
                first = False
                continue
            cells = []
            for j, v in enumerate(row):
                v = str(v)
                if j == emphasize and '\n' in v:
                    h, rest = v.split('\n', 1)
                    v = '**' + h + '**　' + rest
                cells.append(tex(v, True))
            self.w(' & '.join(cells) + r' \\')
            first = False
        self.w(r'\end{longtable}')
        self.w(r'\endgroup')

    def figure(self, name, caption, max_h=None):
        src = FIG / f'{name}.png'
        shutil.copy(src, self.figdir / src.name)
        w, h = Image.open(src).size
        frac = min(1.0, (w / 3) / 900)
        height = r'.86\textheight' if not max_h else r'.80\textheight'
        if self.here:
            self.w(f'\\fitfig{{{self.figdir.name}/{src.name}}}{{{frac:.3f}}}{{{esc(caption)}}}{{fig:{name}}}')
            return
        self.w(r'\begin{figure}[!htbp]')
        self.w(r'\centering')
        self.w(f'\\includegraphics[width={frac:.3f}\\linewidth,height={height},keepaspectratio]{{{self.figdir.name}/{src.name}}}')
        self.w(r'\caption{' + esc(caption) + r'}\label{fig:' + name + '}')
        self.w(r'\end{figure}')

    def cases(self, cases, req):
        for code, f in cases.items():
            self.w(r'\subsubsection*{' + code + r'\quad ' + esc(f['name']) + '}')
            self.w(r'\begin{description}[style=sameline,leftmargin=5.6em,labelwidth=5em,labelsep=.6em,'
                   r'font=\heiti\bfseries,itemsep=.3ex,parsep=0pt,topsep=.5ex]')
            for label in LABELS:
                text = f[label]
                if label in ('正常事件流', '备选事件流', '异常事件流'):
                    text = '\n'.join(split_steps(text))
                self.w(r'\item[' + label + '] ' + tex(text))
            self.w(r'\item[对应需求] ' + esc('、'.join(req[code])))
            self.w(r'\end{description}')

    def build(self, blocks):
        m = self.meta
        self.w(PREAMBLE)
        title = m.get('doc_title', '软件需求规格说明书')
        self.w(r'\hypersetup{pdftitle={' + f"{m['id']} {m['name']} {title}" + r'},pdfauthor={' + m['name'] + '}}')
        self.w(r'\begin{document}')
        self.cover()
        # in the dynamic-model chapter the explanation precedes its diagram, so that text can fill
        # the end of a page before a diagram that needs the next one
        blocks = list(blocks)
        dynamic = False
        for i in range(len(blocks) - 1):
            if blocks[i][0] == 'h1':
                dynamic = self.dynamic_all or '动态建模' in blocks[i][1]
            if dynamic and self.text_first and blocks[i][0] == 'fig' and blocks[i + 1][0] == 'p':
                blocks[i], blocks[i + 1] = blocks[i + 1], blocks[i]
        def prep(name):
            w_, h_ = Image.open(FIG / f'{name}.png').size
            self.w(f'\\fitprep{{{min(1.0, w_ / 3 / 900):.3f}}}{{{h_ / w_:.4f}}}')
        prepared = None
        for i, b in enumerate(blocks):
            k = b[0]
            nxt = blocks[i + 1] if i + 1 < len(blocks) else None
            # a heading directly followed by its diagram is measured together with it
            if k in ('h2', 'h3') and self.here and nxt and nxt[0] == 'fig':
                prep(nxt[1])
                prepared = nxt[1]
            elif k == 'fig' and self.here and prepared != b[1]:
                prep(b[1])
            if k == 'h1':
                self.here = self.dynamic_all or '动态建模' in b[1]
                self.w(r'\section{' + esc(strip_no(b[1])) + '}')
            elif k == 'h2':
                self.w(r'\FloatBarrier')
                self.w(r'\subsection{' + esc(strip_no(b[1])) + '}')
            elif k == 'h3':
                if re.match(r'^\d+\.\d+\.\d+', b[1]):
                    self.w(r'\subsubsection{' + esc(strip_no(b[1])) + '}')
                else:
                    self.w(r'\subsubsection*{' + esc(b[1]) + '}')
            elif k == 'p':
                self.w(tex(b[1]) + '\n')
            elif k == 'c':
                self.w(r'\noindent ' + tex(b[1]) + '\n')
            elif k == 'small':
                self.w(r'{\small\noindent ' + tex(b[1]) + r'\par}' + '\n')
            elif k == 'tag':
                self.w(r'\noindent\textbf{' + esc(b[1]) + r'}\quad ' + tex(b[2]) + '\n')
            elif k == 'table':
                _, key, title, headers, rows, widths, *opt = b
                self.table(key, title, headers, rows, widths, **(opt[0] if opt else {}))
            elif k == 'fig':
                self.figure(b[1], b[2], *(b[3:] or []))
            elif k == 'cases':
                self.cases(b[1], b[2])
            else:
                raise ValueError(k)
        self.w(r'\end{document}')
        return '\n'.join(self.out) + '\n'


def compile_doc(mod, outdir, suffix='需规说明书', report=TexReport):
    meta, blocks = mod.build()
    stem = f"{meta['id']}_{meta['name']}_{suffix}"
    figdir = outdir / f'{stem}_figures'
    figdir.mkdir(parents=True, exist_ok=True)
    src = report(meta, figdir).build(blocks)
    texfile = outdir / f'{stem}.tex'
    texfile.write_text(src, encoding='utf-8')
    for _ in range(3):  # cross references and table of contents need several passes
        r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', texfile.name],
                           cwd=outdir, capture_output=True, text=True)
        if r.returncode:
            print(r.stdout[-3000:])
            raise SystemExit(f'xelatex failed for {texfile}')
    return texfile, outdir / f'{stem}.pdf'


if __name__ == '__main__':
    import content_work, content_profile
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'tex'
    outdir.mkdir(parents=True, exist_ok=True)
    for mod in (content_work, content_profile):
        print(*compile_doc(mod, outdir))
