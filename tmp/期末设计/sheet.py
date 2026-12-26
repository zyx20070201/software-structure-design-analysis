"""Contact sheet for checking figures: python sheet.py out.png name1 name2 ..."""
import sys
from PIL import Image
ims=[Image.open(f'figures/{n}.png').convert('L') for n in sys.argv[2:]]
W=1500
ims=[i.resize((W,int(i.height*W/i.width)),Image.LANCZOS) if i.width>=2600 else i.resize((int(i.width*W/2700),int(i.height*W/2700)),Image.LANCZOS) for i in ims]
H=sum(i.height+20 for i in ims)
o=Image.new('L',(W,H),200); y=0
for i in ims: o.paste(i,(0,y)); y+=i.height+20
o.save(sys.argv[1])
