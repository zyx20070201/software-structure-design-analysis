from pathlib import Path
from collections import Counter
import re
from docx import Document
from PIL import Image, ImageDraw, ImageOps
from pypdf import PdfReader
import sys

folder = Path(__file__).resolve().parent
labels = ['用例名称','用例简述','参与者','正常事件流','前置事件流','后置事件流','备选事件流','异常事件流']
for file in sorted(folder.glob('[0-9]*实验2.docx')):
    work = '朱业鑫' in file.name
    d = Document(file)
    texts = [p.text for p in d.paragraphs]
    assert not any(x in '\n'.join(texts) for x in ('用例目录续','生成资源约束','非功能要求落点','参考资料','见第六章'))
    assert sum(t.rows[0].cells[0].text == '编号' for t in d.tables) == 1
    for t in d.tables:
        key = t.rows[0].cells[0].text
        if key.endswith('实验一来源'):
            assert all(re.match(r'^[一-龥]',r.cells[0].text) for r in t.rows[1:])
        if key == '两份报告中的用例':
            for r in t.rows[1:]:
                assert r.cells[0].text.count('→') == 1
                assert all(re.match(r'\s+\S', s) for s in re.split(r'UC\d{2}',r.cells[0].text)[1:])
    cases = re.findall(r'^4\.\d+\s+(UC\d\d)', '\n'.join(texts), re.M)
    for p in re.split(r'^4\.\d+\s+UC\d\d[^\n]*\n', '\n'.join(texts), flags=re.M)[1:]:
        assert [line.split('  ',1)[0] for line in p.splitlines() if line.split('  ',1)[0] in labels] == labels
    assert len(cases) == (23 if work else 7)
    assert len(d.inline_shapes) == (9 if work else 3)
    if len(sys.argv)==1:
        continue
    out = folder / ('工作台-final' if work else '画像-final')
    pdf = PdfReader(out / file.with_suffix('.pdf').name)
    pngs = sorted(out.glob('page-*.png'),key=lambda f: int(f.stem.split('-')[-1]))
    assert len(pdf.pages) == len(pngs)
    assert all(len(page.extract_text().strip()) > 20 for page in pdf.pages)
    for start in range(0,len(pngs),6):
        panel = Image.new('RGB',(1200,1112),'#e2e4e6')
        for i,png in enumerate(pngs[start:start+6]):
            image = ImageOps.contain(Image.open(png).convert('RGB'),(384,525))
            x = 8+(i%3)*400
            y = 20+(i//3)*552
            panel.paste(image,(x+(384-image.width)//2,y))
            ImageDraw.Draw(panel).text((x+8,y-16),png.stem,fill='black')
        panel.save(out/f'contact-{start//6+1}.jpg',quality=89)
    print(file.name, len(cases), 'cases', len(pdf.pages), 'pages')
