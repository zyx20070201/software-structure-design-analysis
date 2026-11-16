import json,re,sys
from pathlib import Path
from docx import Document
from pypdf import PdfReader
from zipfile import ZipFile
from lxml import etree

base=Path(__file__).resolve().parent
root=base.parents[1]
output=root/'output/docx/2412411001_朱业鑫_需规说明书.docx'
doc=Document(output)
meta=json.loads((base/'expected-pages.json').read_text())
toc=json.loads((base/'actual-pages.json').read_text())
texts=[x.text for x in doc.paragraphs]
headings={p.text for p in doc.paragraphs if p.style.name.startswith('Heading')}
flat=' '.join(texts+[c.text for t in doc.tables for r in t.rows for c in r.cells])
domain=json.loads((root/'课程作业整理/实验3_领域模型.json').read_text())
cases=json.loads((root/'课程作业整理/实验2_用例模型.json').read_text())
for c in cases:
 assert '用例名称  '+c['id']+' '+c['name'] in headings,c
for key in ('classes','relations','invariants'):
 for c in domain[key]:
  assert c['id'] in flat,c
labels=['用例简述','参与者','标准事件流','前置事件流','后置事件流','备用事件流','异常事件流']
for i,line in enumerate(texts):
 if line.startswith('用例名称  UC'):
  assert [v.split('  ',1)[0] for v in texts[i+1:i+8]]==labels,line
assert '业务规则与关系' not in flat
assert not re.search(r'不等于|不代表|不意味着|不表示|并非|不是|而非',flat)
assert len(doc.inline_shapes)==40
assert '课堂展示' not in flat
with ZipFile(output) as z:
 assert z.testzip() is None
 x=etree.fromstring(z.read('word/document.xml'))
 ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
 assert len(x.xpath('//w:hyperlink[@w:anchor]',namespaces=ns))==6
 assert len(x.xpath('//w:fldSimple[starts-with(@w:instr,"PAGEREF")]',namespaces=ns))==6
 assert len(x.xpath('//w:bookmarkStart[starts-with(@w:name,"chapter_")]',namespaces=ns))==6

def norm(s):return re.sub(r'\s+','',s)
if len(sys.argv)>1:
 pdf=PdfReader(sys.argv[1])
 assert len(pdf.pages)==meta['pages'],(len(pdf.pages),meta['pages'])
 for n,title in meta['marks']:
  assert norm(title) in norm(pdf.pages[n-1].extract_text())[:260],(n,title)
 for k,n in meta['toc'].items():
  assert toc[k]==n,(k,toc[k],n)
 destinations={a.get_object()['/Dest'][0].idnum for a in pdf.pages[1]['/Annots']}
 assert destinations=={pdf.pages[n-1].indirect_reference.idnum for n in toc.values()},destinations
 print('Verified pagination and six TOC destinations')
print('Verified chapter coverage, all UC01–UC27 and domain identifiers, 40 figures, and package integrity')
