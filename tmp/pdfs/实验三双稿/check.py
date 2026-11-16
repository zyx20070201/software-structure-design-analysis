import re
import sys
import unicodedata
from pathlib import Path
from pypdf import PdfReader
from PIL import Image,ImageDraw

for path in map(Path, sys.argv[1:]):
    reader = PdfReader(path)
    page_text = [unicodedata.normalize('NFKC',p.extract_text() or '') for p in reader.pages]
    all_text = ''.join(page_text).replace(' ','').replace('\n','')
    assert '参考资料' not in all_text and '(续)' not in all_text
    results = {
        '领域类字典':'七领域类字典',
        '类间关系':'八类间结构关系',
        '用例追踪':'十与实验二用例逐项匹配',
    }
    print(path.name, len(reader.pages),'pages')
    for label,heading in results.items():
        print(label,[i for i,p in enumerate(page_text,1) if heading in re.sub(r'\s','',p)])
    for i,p in enumerate(page_text,1):
        print(i,' | '.join(p.strip().splitlines()[:2]),len(p))
    assert 'UC28' in all_text and 'UC29' in all_text
    prefix = path.parent/path.stem/'page'
    pages=sorted(prefix.parent.glob('page-*.png'))
    if not pages:
        continue
    assert len(pages)==len(reader.pages)
    for start in range(0,len(pages),6):
        part=pages[start:start+6]
        sheet=Image.new('RGB',(1380,650*((len(part)+2)//3)), '#e2e2e2')
        draw=ImageDraw.Draw(sheet)
        for j, file in enumerate(part):
            with Image.open(file) as img:
                img.thumbnail((440,622))
                x,y=(j%3)*460+10,(j//3)*650+21
                sheet.paste(img,(x,y))
                draw.text((x,y-15),file.stem,fill='black')
        sheet.save(prefix.parent/f'review-{start//6+1}.jpg',quality=90)
