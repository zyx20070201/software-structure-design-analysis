import json, sys, re
from pathlib import Path
from pypdf import PdfReader
base=Path(__file__).parent
meta=json.loads((base/'expected-pages.json').read_text())
pdf=PdfReader(sys.argv[1])
def n(t):return re.sub(r'\s+','',t)
pages=[n(p.extract_text()) for p in pdf.pages]
map_={}
print('pages',len(pages))
for k,title in meta['marks']:
 found=[i+1 for i,p in enumerate(pages) if n(title) in p[:245]]
 if len(found)!=1 or found[0]!=k:
  print(k,found,title)
 if found: map_[k]=found[0]
print('short pages',[(i+1,len(x),x[:145]) for i,x in enumerate(pages) if len(x)<87])
print('prefixes',[(i+1,x[:70]) for i,x in enumerate(pages) if i+1 not in map_.values() and i>0])
print('toc',{k:map_.get(v) for k,v in meta['toc'].items()})
if '--write' in sys.argv:
 (base/'actual-pages.json').write_text(json.dumps({k:map_.get(v,v) for k,v in meta['toc'].items()}))
