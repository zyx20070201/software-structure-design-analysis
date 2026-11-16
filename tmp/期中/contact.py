from PIL import Image,ImageDraw,ImageOps
from pathlib import Path
import sys
p=Path(sys.argv[1])
imgs=sorted(p.glob('page-*.png'),key=lambda f:int(f.stem.split('-')[1]))
for i in range(0,len(imgs),12):
 sheet=Image.new('RGB',(1120,1170),'#e7edf1'); draw=ImageDraw.Draw(sheet)
 for j,f in enumerate(imgs[i:i+12]):
  im=Image.open(f).convert('RGB'); im.thumbnail((262,362))
  x=(j%4)*280+9; y=(j//4)*390+7
  sheet.paste(im,(x,y)); draw.text((x+4,y+365),f.stem,fill='black')
 sheet.save(p/f'sheet-{i//12+1}.jpg',quality=85)
