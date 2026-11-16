from pathlib import Path
from collections import Counter
import re
import subprocess
import sys
from PIL import Image, ImageDraw, ImageOps
from pypdf import PdfReader
import pdfplumber
from docx import Document

base = Path(__file__).resolve().parent
root = base.parents[2]
binary = Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/bin/override/pdftoppm'
for pdf in sorted(base.glob('*.pdf')):
    r = PdfReader(pdf)
    original = Document(root/'output/docx'/pdf.with_suffix('.docx').name)
    pages = list(r.pages)
    labels = '用例名称 用例简述 参与者 正常事件流 前置事件流 后置事件流 备选事件流 异常事件流'.split()
    with pdfplumber.open(pdf) as opened:
        texts = [page.extract_text(x_tolerance=2) for page in opened.pages]
        for page, page_text in zip(opened.pages,texts):
            assert page_text and len(page_text.strip())>65, (pdf,page.page_number)
            assert (round(page.width), round(page.height)) == (595,842)
        text = re.sub(r'\s', '', ''.join(texts))
        # Body and table text remain verbatim apart from line breaks and typographic spacing.
        norm = lambda s: re.sub(r'\s', '', s).replace('−','-')
        plain = lambda s: s.strip() and '→' not in s and '«' not in s
        missing = []
        for q in original.paragraphs:
            if plain(q.text) and not q.style.name.startswith(('Caption','Heading')):
                if norm(q.text) not in text:
                    missing.append(q.text)
        print(pdf.name, len(pages), 'pages', len(r.outline),'top-level bookmarks', 'text exceptions:', len(missing))
        for item in missing[:15]:
            print('   ',item)
        for i,t in enumerate(texts,1):
            lines=t.splitlines()
            print(i,len(lines),len(opened.pages[i-1].images),lines[0][:65],lines[-2][:65])
        assert sum(len(p.images) for p in opened.pages) == len(original.inline_shapes)
        assert len(r.outline) == 10  # five bookmarks and their corresponding child lists
        expected = sum(p.text.startswith('用例简述') for p in original.paragraphs)
        for label in labels:
            assert sum(len(re.findall(r'^'+label, t, re.M)) for t in texts) >= expected
    if '--render' not in sys.argv:
        continue
    output=base/(pdf.stem+'-preview')
    output.mkdir(exist_ok=True)
    subprocess.run([str(binary),'-r','116','-png',str(pdf),str(output/'page')],check=True)
    items=sorted(output.glob('page-*.png'),key=lambda f:int(f.stem.split('-')[-1]))
    assert len(items)==len(pages)
    for start in range(0,len(items),6):
        canvas=Image.new('RGB',(1272,1200),'#e6e8eb')
        for i, path in enumerate(items[start:start+6]):
            im=ImageOps.contain(Image.open(path).convert('RGB'),(402,568))
            x=10+i%3*424
            y=21+i//3*600
            canvas.paste(im,(x,y))
            ImageDraw.Draw(canvas).text((x,y-17),path.stem,fill='black')
        canvas.save(output/f'contact-{1+start//6}.jpg',quality=91)
