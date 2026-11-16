from pathlib import Path
import json,re
from docx import Document
from docx.oxml.ns import qn
from pypdf import PdfReader
from zipfile import ZipFile
from write import HERE, ROOT, CHAPTERS, PEOPLE, Report

toc=json.loads((HERE/'pages.json').read_text())
for key,(sid,name,scope) in PEOPLE.items():
    report=Report(key)
    fname=f'{sid}_{name}_需规说明书'
    byname=HERE/'drafts'/f'{fname}.docx'
    d=Document(byname)
    with ZipFile(byname) as z:
        assert z.testzip() is None
    assert d.core_properties.author==name
    assert len(d.inline_shapes)==9
    assert all(p._inline.docPr.get('descr') for p in d.inline_shapes)
    paragraphs=[x.text for x in d.paragraphs]
    body_cases={re.match(r'^UC[0-9]{2}',p)[0] for p in paragraphs if re.match(r'^UC[0-9]{2}',p)}
    assert body_cases==set(report.cases)
    for case in report.cases:
        assert sum(case==p.split('　')[0] for p in paragraphs)==1
    for label in ['用例简述','参与者','前置事件流','正常事件流','备选事件流','异常事件流','后置事件流','追溯']:
        assert sum(p.startswith(label+'　') for p in paragraphs)==len(body_cases)
    assert '单人组' not in ''.join(paragraphs)
    bookmarks={elt.get(qn('w:name')) for elt in d._element.xpath('.//w:bookmarkStart')}
    links={elt.get(qn('w:anchor')) for elt in d._element.xpath('.//w:hyperlink')}
    assert bookmarks==links=={f'chapter{i}' for i in range(1,8)}
    r=PdfReader(HERE/'render'/key/f'{fname}.pdf')
    docpages=[p.extract_text() for p in r.pages]
    for title,j in toc[key].items():
        normalized=lambda line: re.sub(r'\s+','',line)
        assert normalized(title) in [normalized(line) for line in docpages[j-1].splitlines()], (title,j)
        expected=normalized(title)
        assert any(re.fullmatch(re.escape(expected)+r'\.+%s'%j,normalized(line)) for line in docpages[1].splitlines()),(expected,j)
    assert all('软件需求规格说明书' in page and '\ufffd' not in page for page in docpages),key
    assert len(docpages)==(25 if key=='work' else 18)
    print(f'{name}: {len(docpages)} 页，{len(body_cases)} 项用例，{len(d.inline_shapes)} 幅图，目录与实际页码一致')
