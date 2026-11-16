from pathlib import Path
import sys,json,re
from PIL import Image, ImageOps, ImageDraw
from pypdf import PdfReader
from write import CHAPTERS, PEOPLE

HERE=Path(__file__).resolve().parent
def norm(t):
    return re.sub(r'\s+','',t)

qa={}
for key in PEOPLE:
    folder=HERE/'render'/key
    pdf=next(folder.glob('*.pdf'))
    r=PdfReader(pdf)
    n=len(r.pages)
    qa[key]={}
    print(key,n)
    for i,p in enumerate(r.pages,1):
        raw=p.extract_text()
        lines=[l.strip() for l in raw.splitlines() if l.strip()]
        if i>=2:
            useful=[l for l in lines if '  /  软件需求规格说明书' not in l and not re.match(r'^24\d{8}\s+',l) and not l.isdigit()]
        else:
            useful=lines
        body=''.join(useful)
        image=Image.open(folder/f'page-{i}.png').convert('L')
        w,h=image.size
        image=image.crop((int(.08*w),int(.07*h),int(.92*w),int(.94*h)))
        gray=image.point(lambda x:0 if x>185 else 255)
        bounds=gray.getbbox()
        print(i, len(body), round((bounds[3]-bounds[1])/image.height,2) if bounds else '-',repr(' / '.join(useful[:2])[:105]),'…',repr(useful[-1][-54:] if useful else ''))
        for c in CHAPTERS:
            if i>=3 and any(norm(line)==norm(c) for line in useful):
                qa[key][c]=i
    for k in range(0,n,6):
        sheet=Image.new('RGB',(1200,1140),'#e3e9ef')
        dr=ImageDraw.Draw(sheet)
        for j in range(k,min(k+6,n)):
            pic=Image.open(folder/f'page-{j+1}.png').convert('RGB')
            pic.thumbnail((379,535),Image.Resampling.LANCZOS)
            x=10+((j-k)%3)*400
            y=22+((j-k)//3)*569
            sheet.paste(pic,(x,y))
            dr.text((x+2,y-15),f'{key} / {j+1}',fill='black')
        sheet.save(folder/f'contact-{k//6+1}.jpg',quality=88)
    assert len(qa[key])==len(CHAPTERS),qa[key]
if '--write' in sys.argv:
    (HERE/'pages.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
