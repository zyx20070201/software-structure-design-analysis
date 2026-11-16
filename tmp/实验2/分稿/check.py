from pathlib import Path
import re
from PIL import Image, ImageOps, ImageDraw
import pdfplumber
for part in ('工作台-交付', '画像-交付'):
    d=Path('tmp/实验2/分稿')/part
    with pdfplumber.open(next(d.glob('*.pdf'))) as pdf:
        print(part, len(pdf.pages))
        for i,page in enumerate(pdf.pages,1):
            text=page.extract_text()
            rows=text.splitlines()
            print(i,len(rows),' | '.join(rows[:2]),' … ',' | '.join(rows[-3:-1]))
    items=sorted(d.glob('page-*.png'),key=lambda x:int(x.stem.split('-')[-1]))
    for start in range(0,len(items),6):
        panel=Image.new('RGB',(1200,1120),'#e2e4e6')
        for i,item in enumerate(items[start:start+6]):
            im=ImageOps.contain(Image.open(item).convert('RGB'),(384,534))
            x=8+i%3*400
            y=20+i//3*560
            panel.paste(im,(x+(384-im.width)//2,y))
            ImageDraw.Draw(panel).text((x+10,y-16),item.stem,fill='black')
        panel.save(d/f'contact-{start//6+1}.jpg',quality=89)
