"""LaTeX builder of the two design reports: extends the midterm builder with a design cover,
pseudocode (algorithm2e), display equations and interface listings."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '期中修订'))
import build_tex                                            # noqa: E402
from build_tex import TexReport, esc, tex      # noqa: E402

build_tex.FIG = HERE / 'figures'

build_tex.PREAMBLE = build_tex.PREAMBLE.replace(r'\pagestyle{empty}', r"""\pagestyle{empty}
\usepackage{amsmath,amssymb}
\usepackage[ruled,vlined,linesnumbered]{algorithm2e}
\usepackage{listings}
% ---- pseudocode in Chinese ----
\renewcommand{\algorithmcfname}{算法}
\SetAlgorithmName{算法}{算法}{算法目录}
\SetKwInput{KwData}{输入}\SetKwInput{KwResult}{输出}
\SetKwFor{ForEach}{对每个}{}{结束}
\SetKwFor{While}{当}{时循环}{结束}\SetKwFor{For}{循环}{}{结束}
\SetKwIF{If}{ElseIf}{Else}{若}{则}{否则若}{否则}{结束}
\SetKwRepeat{Repeat}{重复}{直到}
\SetKw{Return}{返回}\SetKw{Break}{跳出循环}\SetKw{Continue}{继续下一项}
\SetAlFnt{\small}\SetAlCapFnt{\small}\SetAlCapNameFnt{\small}
\SetAlgoCaptionSeparator{\quad}
\setlength{\algomargin}{1.6em}
\SetNlSty{textrm}{}{}
\newcommand{\id}[1]{\textit{#1}}
\newcommand{\fn}[1]{\textsf{#1}}
\newcommand{\cm}[1]{\hfill{\footnotesize$\triangleright$ #1}}
\DeclareMathOperator{\clamp}{clamp}
% ---- interface listings ----
\lstset{basicstyle=\ttfamily\footnotesize, columns=fullflexible, keepspaces=true, breaklines=true,
  frame=tb, framerule=.5pt, xleftmargin=.5em, xrightmargin=.5em, aboveskip=1ex, belowskip=1ex,
  captionpos=t, showstringspaces=false, extendedchars=true, escapeinside={(*}{*)}}
\renewcommand{\lstlistingname}{清单}""")


class DesignReport(TexReport):
    def cover(self):
        n = len(self.out)
        super().cover()
        for i in range(n, len(self.out)):
            self.out[i] = self.out[i].replace('软件需求规格说明书', '软件系统设计报告')

    def table(self, key, title, headers, rows, widths, compact=False, size=None, long=False, here=False, **_):
        """Short tables float; only long ones may break across pages (behind a float barrier, because
        longtable miscounts the page when floats are still pending)."""
        n, total = len(headers), sum(widths)
        small = bool(size and size <= 9)
        per_line = 50 if small else 45

        def width(v):
            v = re.sub(r'\\[a-zA-Z]+|[{}$*]', '', str(v))
            return sum(1 if ord(c) > 0x2000 else .52 for c in v)

        def lines(row):
            if row[0] == '__group__' and len(row) == 2:
                return 1.3
            return max(sum(max(1, -(-width(part) // max(1, per_line * w / total - .6))) for part in str(v).split('\n'))
                       for v, w in zip(row, widths)) + .12
        height = sum(lines(r) for r in rows) + 2.5
        if here:
            self.w(r'\FloatBarrier')
        elif long or height > (46 if small else 40):
            self.w(r'\FloatBarrier')
            super().table(key, title, headers, rows, widths, compact=compact, size=size)
            i = max(j for j, x in enumerate(self.out) if x == r'\begingroup' + (r'\footnotesize' if small else r'\small'))
            self.out.insert(i, r'\setlength{\LTpre}{1.8ex}'); i += 1
            old = ' & '.join(r'\textbf{' + esc(h) + '}' for h in headers) + r' \\'
            new = ' & '.join(r'\textbf{' + tex2(h, True) + '}' for h in headers) + r' \\'
            self.out[i:] = [new if x == old else x for x in self.out[i:]]
            return
        cols = ''.join(f'P{{{w / total:.4f}\\tablew}}' for w in widths)
        self.w(r'\begin{table}' + ('[H]' if here else '[!htbp]') + (r'\footnotesize' if small else r'\small'))
        self.w(r'\caption{' + esc(title) + r'}\label{tab:' + key + '}')
        self.w(r'\setlength{\tabcolsep}{4pt}\setlength{\tablew}{\dimexpr\linewidth-' + str(2 * (n - 1)) + r'\tabcolsep\relax}')
        self.w(r'\begin{tabular}{@{}' + cols + '@{}}')
        self.w(r'\toprule')
        self.w(' & '.join(r'\textbf{' + tex2(h, True) + '}' for h in headers) + r' \\')
        self.w(r'\midrule')
        for i, row in enumerate(rows):
            if row[0] == '__group__' and len(row) == 2:
                if i:
                    self.w(r'\midrule')
                self.w(r'\multicolumn{' + str(n) + r'}{@{}l@{}}{\textbf{' + tex2(row[1], True) + r'}}\\')
            else:
                self.w(' & '.join(tex2(v, True) for v in row) + r' \\')
        self.w(r'\bottomrule')
        self.w(r'\end{tabular}')
        self.w(r'\end{table}')

    def extra(self, b):
        k = b[0]
        if k == 'alg':
            _, key, title, body = b
            self.w(r'\begin{algorithm}[!htbp]')
            self.w(r'\caption{' + esc(title) + r'}\label{alg:' + key + '}')
            self.w(r'\DontPrintSemicolon')
            self.w(body.strip('\n'))
            self.w(r'\end{algorithm}')
        elif k == 'eq':
            label = r'\label{eq:' + b[2] + '}' if len(b) > 2 else ''
            env = 'equation' if label else 'equation*'
            self.w(r'\begin{' + env + '}' + label)
            self.w(b[1].strip('\n'))
            self.w(r'\end{' + env + '}')
        elif k == 'raw':
            self.w(b[1])
        elif k == 'code':
            _, key, title, body = b
            self.w(r'\begin{lstlisting}[float=!htbp,caption={' + esc(title) + '},label={lst:' + key + '}]')
            self.w(body.strip('\n'))
            self.w(r'\end{lstlisting}')
        elif k == 'ul':
            self.w(r'\begin{itemize}[leftmargin=2em,itemsep=.3ex,parsep=0pt,topsep=.6ex]')
            for x in b[1]:
                self.w(r'\item ' + tex(x))
            self.w(r'\end{itemize}')
        elif k == 'ol':
            self.w(r'\begin{enumerate}[leftmargin=2.2em,itemsep=.3ex,parsep=0pt,topsep=.6ex]')
            for x in b[1]:
                self.w(r'\item ' + tex(x))
            self.w(r'\end{enumerate}')
        else:
            return False
        return True

    def build(self, blocks):
        """Render the extra block kinds to placeholders the parent passes through unchanged."""
        out, store = [], {}
        for b in blocks:
            if b[0] in ('alg', 'eq', 'raw', 'code', 'ul', 'ol'):
                keep, self.out = self.out, []
                self.extra(b)
                text, self.out = '\n'.join(self.out), keep
                token = f'EXTRABLOCK{len(store)}X'
                store[token] = text
                out.append(('p', token))
            else:
                out.append(b)
        src = super().build(out)
        # floats may drift within a chapter; barriers stay at chapters and in front of long tables
        src = src.replace('\\FloatBarrier\n\\subsection', '\\subsection')
        src = src.replace('\\tableofcontents', r'{\small\linespread{1.08}\selectfont\tableofcontents}', 1)
        for n in INLINE_FIGS:
            src = re.sub(r'\\begin\{figure\}\[!htbp\](\n\\centering\n[^\n]*/' + n + r'\.png\})', r'\\begin{figure}[H]\1', src)
        for t, v in store.items():
            assert src.count(t) == 1, t
            src = src.replace(t, v)
        return src


INLINE_FIGS = ['w_components']
_tex = build_tex.tex


def tex2(s, cell=False):
    """Adds {alg:..}, {eq:..}, {lst:..} references and $math$ to the midterm text conversion."""
    hold = []

    def keep(v):
        hold.append(v)
        return f'\x02{len(hold) - 1}\x03'
    s = re.sub(r'\{(alg|eq|lst):([\w\-]+)\}', lambda m: keep(
        {'alg': '算法~\\ref{alg:%s}', 'eq': '式~(\\ref{eq:%s})', 'lst': '清单~\\ref{lst:%s}'}[m[1]] % m[2]), s)
    s = re.sub(r'\$([^$]+)\$', lambda m: keep('$' + m[1] + '$'), s)
    s = _tex(s.replace(' – ', '–'), cell)
    s = re.sub(r'(\\ref\{(?:fig|tab):[^}]+\})(?=[\u4e00-\u9fff])', r'\1\\ ', s)
    s = re.sub(r'\x02(\d+)\x03(?=[\u4e00-\u9fff])', lambda m: hold[int(m[1])] + ('\\ ' if '\\ref' in hold[int(m[1])] else ''), s)
    return re.sub(r'\x02(\d+)\x03', lambda m: hold[int(m[1])], s)


build_tex.tex = tex2
tex = tex2

def compile_doc(mod, outdir, suffix, report):
    """Run xelatex until the cross references settle (at most four passes)."""
    import subprocess
    meta, blocks = mod.build()
    stem = f"{meta['id']}_{meta['name']}_{suffix}"
    figdir = outdir / f'{stem}_figures'
    figdir.mkdir(parents=True, exist_ok=True)
    texfile = outdir / f'{stem}.tex'
    texfile.write_text(report(meta, figdir).build(blocks), encoding='utf-8')
    aux = [outdir / f'{stem}{e}' for e in ('.aux', '.toc', '.out')]

    def state():
        return [f.read_bytes() if f.exists() else b'' for f in aux]
    for _ in range(4):
        before = state()
        r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', texfile.name],
                           cwd=outdir, capture_output=True, text=True, errors='replace')
        if r.returncode:
            print(r.stdout[-3000:])
            raise SystemExit(f'xelatex failed for {texfile}')
        if state() == before:
            break
    return texfile, outdir / f'{stem}.pdf'


if __name__ == '__main__':
    import importlib
    outdir = HERE / 'tex'
    outdir.mkdir(exist_ok=True)
    for name in sys.argv[1:] or ['design_work', 'design_profile']:
        print(*compile_doc(importlib.import_module(name), outdir, '软件系统设计报告', DesignReport))
