import re
from docx import Document
from model import ROOT, WORK_GROUPS, PROFILE_GROUPS, CASES, HERE
from pypdf import PdfReader
for name, groups, pictures, folder in [
 ('2412411001_朱业鑫_实验2', WORK_GROUPS, 9, '工作台-交付'),
 ('2428403041_于子强_实验2', PROFILE_GROUPS, 3, '画像-交付'),
]:
    d=Document(ROOT/'output/docx'/f'{name}.docx')
    expected={f'UC{n:02}' for _, nums, _ in groups for n in nums}
    actual=[p.text.split()[1] for p in d.paragraphs if re.match(r'4\.\d+\s+UC\d\d',p.text)]
    directory=[row.cells[0].text for t in d.tables if t.rows[0].cells[0].text=='编号' for row in t.rows[1:]]
    assert set(actual)==set(directory)==expected and len(expected)==len(directory)==len(actual)
    assert len(d.inline_shapes)==pictures
    text=' '.join(q.text for q in d.paragraphs)+' '+' '.join(c.text for t in d.tables for r in t.rows for c in r.cells)
    assert set(re.findall(r'UC\d{2}',text)) <= set(CASES)
    assert sum(p.text == '主成功流程' for p in d.paragraphs) == len(expected) - (pictures==9)
    directory = HERE / folder
    if (directory / f'{name}.pdf').exists():
        pdf=PdfReader(directory/f'{name}.pdf')
        print(name, len(expected), 'use cases;',pictures,'diagrams;',len(pdf.pages),'pages')
        assert len(list(directory.glob('page-*.png')))==len(pdf.pages)
        assert all(len(p.extract_text().strip())>20 for p in pdf.pages)
