from pathlib import Path
from docx import Document
from pypdf import PdfReader
from collections import Counter
import json,re,hashlib
root=Path('/Users/zhuyexin/Desktop/软件结构设计分析');m=json.loads((root/'课程作业整理/实验3_领域模型.json').read_text());ids={c['id'] for c in m['classes']};rs={r['id'] for r in m['relations']};ivs={i['id'] for i in m['invariants']}
assert len(ids)==53 and len(rs)==73 and len(ivs)==16
assert {f'D{i:02}' for i in range(1,42)}<=ids
assert all(r['a'] in ids and r['b'] in ids for r in m['relations'])
assert {t['id'] for t in m['useCaseTrace']}=={f'UC{i:02}' for i in range(1,28)}
assert all(set(t['classes'])<=ids for t in m['useCaseTrace'])
doc=Document(root/'output/docx/Synapse-Link_实验3_静态领域建模分析.docx');txt='\n'.join(p.text for p in doc.paragraphs)+'\n'+'\n'.join(c.text for t in doc.tables for r in t.rows for c in r.cells)
for token in re.findall(r'(?<![A-Za-z0-9])(?:D|V|S|R|I)\d{2}(?![A-Za-z0-9])',txt):assert token in ids|rs|ivs,token
assert len(doc.inline_shapes)==14
pdf=PdfReader(root/'tmp/实验3/render-delivery/Synapse-Link_实验3_静态领域建模分析.pdf');assert len(pdf.pages)==37
previous=root/'tmp/实验3/render-checked';current=root/'tmp/实验3/render-delivery'
changed=[]
for i in range(1,38):
 f=f'page-{i}.png'
 if hashlib.sha256((previous/f).read_bytes()).digest()!=hashlib.sha256((current/f).read_bytes()).digest():changed.append(i)
print('Final page changes',changed)
print('Verified',len(ids),'types',len(rs),'relations',len(ivs),'invariants, 27 usecases, 14 figures, 37 pages')
print('Word file bytes',(root/'output/docx/Synapse-Link_实验3_静态领域建模分析.docx').stat().st_size)
notes=root/'课程作业整理/项目与课程要求梳理.md';s=notes.read_text();s=s.replace('实验三及期中期末报告尚未生成。','实验三完整系统静态领域建模已生成，位置为output/docx/Synapse-Link_实验3_静态领域建模分析.docx，共37页，包含53个类型、73条关系、16条跨类约束和14张图，逐项覆盖27个用例；领域模型源数据保存为课程作业整理/实验3_领域模型.json。期中期末报告尚未生成。');notes.write_text(s)
