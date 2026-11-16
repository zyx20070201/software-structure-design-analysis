from pathlib import Path
import re
for name in ['model.py','relations.py','draw.py','content.py','build.py']:
 p=Path('tmp/实验3')/name;s=p.read_text()
 s=re.sub(r'\bD(\d{2})\b',lambda m:f'D{int(m[1])-1:02}' if int(m[1])>=8 else m[0],s)
 if name=='build.py':
  s=s.replace('组合部件身份由其整体确定','组合部件具有唯一整体归属')
  s=s.replace('[3.4,4.0,4.9,4.1]','[4.3,3.8,4.4,3.9]')
 p.write_text(s)
