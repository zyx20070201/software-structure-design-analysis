"""Build the two midterm SRS documents (python-docx).

Content modules return a list of blocks; this file only knows how to render them.
Figure/table numbers are assigned in a first pass, so text can refer to {fig:key} / {tab:key}.
"""
from pathlib import Path
import re
import sys

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIG = HERE / 'figures'

HEAD = 'Heiti SC'
BODY = 'Songti SC'
LATIN = 'Arial'
NAVY = '193553'; TEXT = '253345'; MUTED = '4A6179'; TEAL = '006D70'
WIDTH = 16.8


def ox(tag, **attrs):
    node = OxmlElement('w:' + tag)
    for k, v in attrs.items():
        node.set(qn('w:' + k), str(v))
    return node


def font(item, east=BODY, size=None, color=TEXT, bold=False):
    item.font.name = LATIN
    item.font.color.rgb = RGBColor.from_string(color)
    item.font.bold = bold
    if size is not None:
        item.font.size = Pt(size)
    rfonts = item._element.get_or_add_rPr().get_or_add_rFonts()
    rfonts.attrib.clear()
    for tag in ('ascii', 'hAnsi', 'cs'):
        rfonts.set(qn('w:' + tag), LATIN)
    rfonts.set(qn('w:eastAsia'), east)


# ---------------------------------------------------------------------------
# use case specifications are taken over from the submitted draft
# ---------------------------------------------------------------------------
LABELS = ['用例简述', '参与者', '前置事件流', '正常事件流', '备选事件流', '异常事件流', '后置事件流']


def read_cases(path):
    d = Document(path)
    cases = {}
    cur = None
    for p in d.paragraphs:
        t = p.text.strip()
        if p.style.name == 'Heading 3' and re.match(r'^UC\d\d', t):
            code, name = t.split('　', 1)
            cur = cases[code] = {'name': name}
        elif cur is not None and p.style.name == 'Case Detail':
            label, body = t.split('　', 1)
            cur[label] = body
        elif p.style.name == 'Heading 1' and cur is not None:
            cur = None
    return cases


def split_steps(text):
    """Put numbered steps (1. / 1a / 3b) and trailing guarantees on their own lines."""
    parts = re.split(r'\s+(?=\d+[a-z]?[\.\s])', text.strip())
    out = []
    for part in parts:
        # a trailing guarantee sentence after the last step is separated by a space
        m = re.match(r'^(\d+[a-z]?[\.\s].*?。)\s+(\S.*)$', part)
        if m and not re.match(r'^\d', m.group(2)):
            out += [m.group(1), m.group(2)]
        else:
            out.append(part)
    return [p.strip() for p in out if p.strip()]


# ---------------------------------------------------------------------------
class Report:
    def __init__(self, meta):
        self.meta = meta
        self.d = Document()
        sec = self.sec = self.d.sections[0]
        sec.page_width = Cm(21); sec.page_height = Cm(29.7)
        sec.left_margin = Cm(2.1); sec.right_margin = Cm(2.1)
        sec.top_margin = Cm(2.15); sec.bottom_margin = Cm(1.9)
        sec.header_distance = Cm(.95); sec.footer_distance = Cm(.86)
        sec.different_first_page_header_footer = True
        for grid in sec._sectPr.findall(qn('w:docGrid')):
            sec._sectPr.remove(grid)
        self.fig_no = 0
        self.tab_no = 0
        self.bm = 0
        self.refs = {}
        self.styles()
        self.margins()
        props = self.d.core_properties
        props.author = meta['name']
        props.title = f"{meta['id']}_{meta['name']}_需规说明书"

    # ---------------------------------------------------------------- styles
    def styles(self):
        for label, east, size, line, after, before, bold, color in [
            ('Normal', BODY, 10.5, 17, 6, 0, False, TEXT),
            ('Title', HEAD, 30, 40, 9, 0, True, NAVY),
            ('Heading 1', HEAD, 20, 30, 12, 0, True, NAVY),
            ('Heading 2', HEAD, 14, 21, 6, 10, True, NAVY),
            ('Heading 3', HEAD, 11.5, 18, 5, 8, True, TEAL),
            ('Compact', BODY, 10.5, 16, 4, 0, False, TEXT),
            ('Case Detail', BODY, 10, 14.5, 2, 0, False, TEXT),
            ('Table Body', BODY, 9.5, 14, 0, 0, False, TEXT),
            ('Table Header', HEAD, 9.5, 14, 0, 0, True, NAVY),
            ('Figure Label', HEAD, 10, 15, 9, 4, False, MUTED),
            ('Small', HEAD, 9.5, 14, 5, 0, False, MUTED),
            ('Running', HEAD, 8.5, 12, 0, 0, False, MUTED),
            ('TOC 1', HEAD, 11, 20, 3, 4, True, NAVY),
            ('TOC 2', BODY, 10.5, 17, 1, 0, False, TEXT),
        ]:
            styles = self.d.styles
            st = styles[label] if label in styles else styles.add_style(label, WD_STYLE_TYPE.PARAGRAPH)
            font(st, east, size, color, bold)
            pf = st.paragraph_format
            pf.line_spacing = Pt(line); pf.space_before = Pt(before); pf.space_after = Pt(after)
            pf.widow_control = True
            pf.keep_with_next = label.startswith('Heading') or label == 'Title'
            pf.first_line_indent = Pt(21 if label == 'Normal' else 0)
            if label == 'TOC 2':
                pf.left_indent = Cm(.8)
            if label.startswith('TOC'):
                pf.tab_stops.add_tab_stop(Cm(WIDTH), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        for h in ['Heading 1', 'Heading 2', 'Heading 3']:
            self.d.styles[h].next_paragraph_style = self.d.styles['Normal']
            # outline levels so that Word's TOC and navigation pane pick them up
            ppr = self.d.styles[h].element.get_or_add_pPr()
            for old in ppr.findall(qn('w:outlineLvl')):
                ppr.remove(old)
            ppr.append(ox('outlineLvl', val=int(h[-1]) - 1))

    def margins(self):
        head = self.sec.header.paragraphs[0]
        head.style = 'Running'
        head.paragraph_format.tab_stops.add_tab_stop(Cm(WIDTH), WD_TAB_ALIGNMENT.RIGHT)
        head.add_run('Synapse Link  /  软件需求规格说明书\t' + self.meta['scope'] + '子系统')
        foot = self.sec.footer.paragraphs[0]
        foot.style = 'Running'
        foot.paragraph_format.tab_stops.add_tab_stop(Cm(WIDTH), WD_TAB_ALIGNMENT.RIGHT)
        foot.add_run(self.meta['id'] + '  ' + self.meta['name'] + '\t')
        foot._p.append(ox('fldSimple', instr='PAGE'))

    # ---------------------------------------------------------------- helpers
    def resolve(self, s):
        def sub(m):
            key = m.group(1)
            if key not in self.refs:
                raise KeyError(f'unknown reference {key}')
            return self.refs[key]
        return re.sub(r'\{((?:fig|tab):[\w\-]+)\}', sub, s)

    def p(self, s='', style=None, keep=False):
        s = self.resolve(s)
        p = self.d.add_paragraph(style=style)
        self.rich(p, s)
        if keep:
            p.paragraph_format.keep_with_next = True
        return p

    def rich(self, p, s, size=None):
        """**bold** spans and \\n line breaks inside one paragraph."""
        lines = s.split('\n')
        for i, line in enumerate(lines):
            if i:
                p.add_run().add_break()
            for j, part in enumerate(re.split(r'\*\*', line)):
                if not part:
                    continue
                r = p.add_run(part)
                if j % 2:
                    font(r, HEAD, size, NAVY, True)
                elif size:
                    r.font.size = Pt(size)

    def heading(self, text, level, new_page=False):
        p = self.d.add_paragraph(style=f'Heading {level}')
        p.paragraph_format.page_break_before = new_page
        self.bm += 1
        name = f'_Toc{self.bm:04d}'
        p._p.append(ox('bookmarkStart', id=self.bm, name=name))
        p.add_run(text)
        p._p.append(ox('bookmarkEnd', id=self.bm))
        if level <= 2:
            self.toc_entries.append((level, text, name))
        return p

    def tag(self, label, text, style='Compact', keep=False):
        text = self.resolve(text)
        p = self.d.add_paragraph(style=style)
        if keep:
            p.paragraph_format.keep_with_next = True
        font(p.add_run(label + '　'), HEAD, None, NAVY, True)
        self.rich(p, text)
        return p

    def table(self, key, title, headers, rows, widths, emphasize=None, compact=False, group_fill='E9EFF6', size=None):
        number = self.refs[f'tab:{key}']
        cap = self.p(f'{number}　{title}', 'Small', True)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        assert abs(sum(widths) - WIDTH) < .05, (title, sum(widths))
        t = self.d.add_table(rows=1, cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        tp = t._tbl.tblPr
        borders = ox('tblBorders')
        for k in ('top', 'bottom', 'insideH'):
            borders.append(ox(k, val='single', sz='6', color='D3DEE9'))
        for k in ('left', 'right', 'insideV'):
            borders.append(ox(k, val='nil'))
        tp.append(borders)
        margin = ox('tblCellMar')
        for loc, v in [('top', 45 if compact else 60), ('bottom', 45 if compact else 60), ('left', 80), ('right', 80)]:
            margin.append(ox(loc, w=v, type='dxa'))
        tp.append(margin)
        for col, cm in zip(t.columns, widths):
            col.width = Cm(cm)
        body_i = 0
        for i, data in enumerate([headers, *rows]):
            row = t.add_row() if i else t.rows[0]
            trp = row._tr.get_or_add_trPr()
            trp.append(ox('cantSplit'))
            if i == 0:
                trp.append(ox('tblHeader'))
            if isinstance(data, tuple) and len(data) == 2 and data[0] == '__group__':
                cell = row.cells[0].merge(row.cells[-1])
                cell._tc.get_or_add_tcPr().append(ox('shd', fill=group_fill))
                para = cell.paragraphs[0]
                para.style = 'Table Body'
                para.paragraph_format.keep_with_next = True
                self.rich(para, '**' + data[1] + '**', size)
                continue
            body_i += 1 if i else 0
            for j, (cell, w, value) in enumerate(zip(row.cells, widths, data, strict=True)):
                cell.width = Cm(w)
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                fill = 'DCE7F2' if i == 0 else ('F4F7FB' if body_i % 2 == 0 else 'FFFFFF')
                cell._tc.get_or_add_tcPr().append(ox('shd', fill=fill))
                para = cell.paragraphs[0]
                para.style = 'Table Header' if i == 0 else 'Table Body'
                value = self.resolve(str(value))
                if i > 0 and j == emphasize and '\n' in value:
                    head, rest = value.split('\n', 1)
                    self.rich(para, '**' + head + '**' + '　' + rest, size)
                else:
                    self.rich(para, value, size)
                if i == 0:
                    para.paragraph_format.keep_with_next = True
        gap = self.d.add_paragraph(style='Small')
        gap.paragraph_format.line_spacing = Pt(4)
        gap.paragraph_format.space_after = Pt(2)

    def figure(self, name, caption, max_h=22.5):
        number = self.refs[f'fig:{name}']
        path = FIG / f'{name}.png'
        w, h = Image.open(path).size
        lw = w / 3
        width = min(WIDTH * lw / 900, WIDTH, max_h * w / h)
        q = self.d.add_paragraph(style='Compact')
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.keep_with_next = True
        q.paragraph_format.space_before = Pt(4)
        q.paragraph_format.space_after = Pt(0)
        q.paragraph_format.line_spacing = 1.0
        pic = q.add_run().add_picture(str(path), width=Cm(width))
        pic._inline.docPr.set('descr', caption)
        c = self.p(f'{number}　{caption}', 'Figure Label')
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER

    def cases(self, cases, req_by_case):
        for code, f in cases.items():
            h = self.heading(f'{code}　{f["name"]}', 3)
            for label in LABELS:
                text = f[label]
                if label in ('正常事件流', '备选事件流', '异常事件流'):
                    text = '\n'.join(split_steps(text))
                self.tag(label, text, 'Case Detail', keep=True)
            self.tag('对应需求', '、'.join(req_by_case[code]), 'Case Detail')

    # ---------------------------------------------------------------- front matter
    def cover(self):
        m = self.meta
        self.p('软件系统分析与设计  /  课程期中作业', 'Small').paragraph_format.space_before = Pt(70)
        self.p('软件需求规格说明书', 'Title')
        p = self.d.add_paragraph(style='Heading 2')
        r = p.add_run('Synapse Link 智能学习辅助平台')
        font(r, HEAD, 18, NAVY, True)
        p = self.d.add_paragraph(style='Heading 2')
        p.add_run(m['scope'] + '子系统')
        p.paragraph_format.space_after = Pt(44)
        self.tag('学生', f"{m['name']}　{m['id']}")
        self.tag('同组成员', f"{m['mate'][1]}　{m['mate'][0]}")
        self.tag('编制日期', m['date'])
        s = self.d.add_paragraph(style='Heading 2')
        s.add_run('子系统摘要')
        s.paragraph_format.space_before = Pt(52)
        self.p(m['summary'])

    def toc(self):
        p = self.d.add_paragraph(style='Heading 1')
        p.paragraph_format.page_break_before = True
        p.add_run('目录')
        # a real TOC field; the cached result lists every chapter with PAGEREF fields
        first = self.d.add_paragraph(style='TOC 1')
        self.toc_anchor = first
        self.toc_entries = []

    def fill_toc(self):
        anchor = self.toc_anchor
        paras = []
        for level, text, name in self.toc_entries:
            p = OxmlElement('w:p')
            ppr = ox('pPr'); ppr.append(ox('pStyle', val=f'TOC{level}'))
            p.append(ppr)
            link = ox('hyperlink', anchor=name, history='1')
            r = ox('r'); t = ox('t'); t.text = text; t.set(qn('xml:space'), 'preserve')
            r.append(t); link.append(r)
            r2 = ox('r'); r2.append(ox('tab')); link.append(r2)
            for kind, extra in (('begin', None), ('instr', f' PAGEREF {name} \\h '), ('separate', None), ('text', '—'), ('end', None)):
                rr = ox('r')
                if kind == 'instr':
                    it = ox('instrText'); it.text = extra; it.set(qn('xml:space'), 'preserve'); rr.append(it)
                elif kind == 'text':
                    tt = ox('t'); tt.text = extra; rr.append(tt)
                else:
                    rr.append(ox('fldChar', fldCharType=kind))
                link.append(rr)
            p.append(link)
            paras.append(p)
        # wrap in TOC field
        begin = OxmlElement('w:r'); begin.append(ox('fldChar', fldCharType='begin'))
        instr = OxmlElement('w:r'); it = ox('instrText'); it.text = ' TOC \\o "1-2" \\h \\z \\u '
        it.set(qn('xml:space'), 'preserve'); instr.append(it)
        sep = OxmlElement('w:r'); sep.append(ox('fldChar', fldCharType='separate'))
        end = OxmlElement('w:r'); end.append(ox('fldChar', fldCharType='end'))
        paras[0].insert(1, sep); paras[0].insert(1, instr); paras[0].insert(1, begin)
        paras[-1].append(end)
        for p in paras:
            anchor._p.addprevious(p)
        anchor._p.getparent().remove(anchor._p)
        # ask Word to refresh fields (page numbers) when the file is opened
        settings = self.d.settings.element
        settings.append(ox('updateFields', val='true'))

    # ---------------------------------------------------------------- driver
    def build(self, blocks, out):
        # pass 1: numbering
        for b in blocks:
            if b[0] == 'fig':
                self.fig_no += 1
                self.refs[f'fig:{b[1]}'] = f'图 {self.fig_no}'
            elif b[0] == 'table':
                self.tab_no += 1
                self.refs[f'tab:{b[1]}'] = f'表 {self.tab_no}'
        self.cover()
        self.toc()
        for i, b in enumerate(blocks):
            kind = b[0]
            nxt = blocks[i + 1][0] if i + 1 < len(blocks) else None
            if kind == 'p' and nxt == 'fig':
                self.p(b[1], 'Normal', keep=True)
                continue
            if kind == 'h1':
                self.heading(b[1], 1, new_page=True)
            elif kind == 'h2':
                self.heading(b[1], 2, new_page=len(b) > 2 and b[2])
            elif kind == 'h3':
                self.heading(b[1], 3)
            elif kind == 'p':
                self.p(b[1], 'Normal')
            elif kind == 'c':
                self.p(b[1], 'Compact')
            elif kind == 'small':
                self.p(b[1], 'Small')
            elif kind == 'tag':
                self.tag(b[1], b[2])
            elif kind == 'table':
                _, key, title, headers, rows, widths, *opt = b
                self.table(key, title, headers, rows, widths, **(opt[0] if opt else {}))
            elif kind == 'fig':
                self.figure(b[1], b[2], *(b[3:] or []))
            elif kind == 'cases':
                self.cases(b[1], b[2])
            elif kind == 'break':
                self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            else:
                raise ValueError(kind)
        self.fill_toc()
        out.parent.mkdir(parents=True, exist_ok=True)
        self.d.save(out)
        return out


if __name__ == '__main__':
    import content_work, content_profile
    which = sys.argv[1:] or ['work', 'profile']
    for key in which:
        mod = content_work if key == 'work' else content_profile
        meta, blocks = mod.build()
        r = Report(meta)
        out = HERE / 'out' / f"{meta['id']}_{meta['name']}_需规说明书.docx"
        print(r.build(blocks, out))
