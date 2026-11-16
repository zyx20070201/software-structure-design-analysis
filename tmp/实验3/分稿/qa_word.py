from pathlib import Path
from pypdf import PdfReader
from PIL import Image,ImageDraw
import re
from math import ceil
base=Path(__file__).resolve().parent
for sub in ['Word-工作台','Word-画像']:
    directory=base/sub
    file=next(directory.glob('*.pdf'),None)
    if file is None:
        continue
    print(sub)
    pdf=PdfReader(file)
    for i,p in enumerate(pdf.pages,1):
        lines=[s.strip() for s in p.extract_text().splitlines() if s.strip()]
        print(i,len(lines),len(''.join(lines)),' | '.join((lines[:2] + lines[-2:]) if len(lines)>4 else lines))
    for start in range(1,len(pdf.pages)+1,9):
        items=[directory/f'page-{i:0{len(str(len(pdf.pages)))}d}.png' for i in range(start,min(start+9,len(pdf.pages)+1))]
        if not all(f.exists() for f in items):
            continue
        sheet=Image.new('RGB',(1170,550*ceil(len(items)/3)),'#dddddd')
        draw=ImageDraw.Draw(sheet)
        for j, item in enumerate(items):
            with Image.open(item) as im:
                im.thumbnail((372,522))
                x,y=(j%3)*390,(j//3)*550
                sheet.paste(im,(x+9,y+23))
                draw.text((x+11,y+6),item.stem,fill='black')
        sheet.save(directory/f'contact-{start}.jpg',quality=89)
