from pypdf import PdfReader
from pathlib import Path
r=PdfReader('tmp/实验3/render-final/Synapse-Link_实验3_静态领域建模分析.pdf')
print('page count',len(r.pages))
for i,p in enumerate(r.pages,1):
 s=p.extract_text() or '';lines=s.splitlines();print(i,len(s),'/'.join(lines[:2]),'END', '/'.join(lines[-3:]))
