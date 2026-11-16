import json,html,math
from pathlib import Path
P=Path('tmp/实验2/diagrams'); C={x['id']:x for x in json.loads(Path('tmp/实验2/cases.json').read_text())}
def esc(s):return html.escape(s)
class SVG:
 def __init__(self,w=1200,h=820):
  self.w=w;self.h=h;self.a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="white"/><defs><marker id="open" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto"><path d="M1 1 L10 6 L1 11" fill="none" stroke="#20252b" stroke-width="1.6"/></marker></defs><g font-family="Heiti SC,Arial" fill="#151a20">']
 def text(self,x,y,t,size=24,anchor='middle',bold=False):
  if t.startswith('«'):self.a.append(f'<rect x="{x-68}" y="{y-size}" width="136" height="{size+7}" fill="white"/>')
  self.a.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}"'+(' font-weight="bold"' if bold else '')+f'>{esc(t)}</text>')
 def line(self,points,dash=False,arrow=False):
  self.a.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+'" fill="none" stroke="#20252b" stroke-width="2"'+(' stroke-dasharray="9 6"' if dash else '')+(' marker-end="url(#open)"' if arrow else '')+'/>')
 def bound(self,title,x=230,y=65,w=740,h=690):
  self.a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#20252b" stroke-width="2"/>');self.text(x+18,y+32,title,24,'start',True)
 def actor(self,x,y,label):
  self.a.append(f'<circle cx="{x}" cy="{y-40}" r="13" fill="white" stroke="#20252b" stroke-width="2"/>');self.line([(x,y-27),(x,y+13)]);self.line([(x-23,y-12),(x+23,y-12)]);self.line([(x,y+13),(x-22,y+40)]);self.line([(x,y+13),(x+22,y+40)])
  for j,t in enumerate(label.split('|')):self.text(x,y+70+j*28,t,24)
 def uc(self,id,x,y,rx=235,ry=39):
  self.a.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="white" stroke="#20252b" stroke-width="2"/>');self.text(x,y-8,id,20);self.text(x,y+21,C[id]['name'],24)
 def save(self,name): (P/f'{name}.svg').write_text(''.join(self.a)+'</g></svg>')
# Each association view is a projection of the same system boundary.
groups=[
 ('02_resources','课程空间与课程资源',['UC01','UC02','UC03','UC04','UC05','UC06'],[("网络资源|服务",['UC03'],125),("大模型|服务",['UC06'],310),("检索增强|服务",['UC05'],495),("音视频分析|服务",['UC06'],680)]),
 ('03_workbench','学习现场与问答',['UC07','UC08','UC09'],[("大模型|服务",['UC09'],590)]),
 ('04_agent','智能体与学习资源',['UC10','UC11','UC12','UC13'],[("大模型|服务",['UC10','UC12'],270),("渲染导出|服务",['UC13'],590)]),
 ('05_practice','学习实践与反馈',['UC14','UC15','UC16'],[("大模型|服务",['UC14'],205),("代码执行|服务",['UC16'],590)]),
 ('06_knowledge','知识组织与学习治理',['UC17','UC18','UC19','UC20'],[("大模型|服务",['UC17'],190)]),
 ('07_planning','学习规划与运行维护',['UC21','UC22','UC23','UC24'],[("大模型|服务",['UC21','UC23'],280)])]
for name,title,ids,services in groups:
 s=SVG();s.bound('Synapse Link  '+title);ys=[145+i*(560/(len(ids)-1)) for i in range(len(ids))]
 s.actor(90,380,'学生'); pos=dict(zip(ids,ys))
 for id,y in zip(ids,ys):
  if id!='UC24':s.line([(113,368),(365,y)])
 for label,uses,ay in services:
  s.actor(1110,ay,label)
  for id in uses:s.line([(845,pos[id]),(1087,ay-12)])
 if 'UC24' in ids:
  s.actor(90,670,'维护人员');s.line([(113,658),(365,pos['UC24'])])
 for id,y in zip(ids,ys):s.uc(id,605,y,240,39)
 s.save(name)
# Overall diagram is deliberately limited to representative goals.
s=SVG(1200,940);s.bound('Synapse Link  全系统主要用户目标',220,50,760,820)
s.actor(75,430,'学生');s.actor(1110,430,'学生');s.actor(1110,790,'维护人员')
left=['UC02','UC07','UC10','UC14','UC17','UC21'];right=['UC03','UC09','UC12','UC16','UC20','UC24']
for row in range(6):
 y=160+row*123
 # Route association outside the left of each column; this overview omits associations to right-column representatives.
 s.line([(98,418),(255,y)])
 s.uc(left[row],420,y,165,44);s.uc(right[row],790,y,165,44)
 if row==5:s.line([(955,y),(1087,778)])
 else:s.line([(955,y),(1087,418)])
s.text(600,910,'两处学生表示同一角色；完整用例集合见分视图及目录',22)
s.save('01_overview')
# Include relationships: no actor associations here to keep dependency direction explicit.
s=SVG(1200,820);s.bound('Synapse Link  课程证据复用关系',70,45,950,710)
left=['UC09','UC12','UC17','UC21'];ys=[175,335,495,655]
for id,y in zip(left,ys):
 s.uc(id,310,y,200,42)
 dx=-500;dy=y-415;scale=1/math.sqrt((dx/180)**2+(dy/46)**2);end=(810+dx*scale,415+dy*scale)
 s.line([(510,y),end],True,True)
 s.text(585,y+(12 if y<415 else -15),'«include»',22)
s.uc('UC25',810,415,180,46);s.actor(1110,427,'检索增强|服务');s.line([(990,415),(1087,415)]);s.save('08_evidence')
s=SVG(1200,740);s.bound('Synapse Link  审批扩展与生成结果保存',70,45,1060,630)
s.uc('UC10',335,215,220,48);s.uc('UC11',865,215,220,48)
s.line([(645,215),(555,215)],True,True);s.text(600,180,'«extend»',23)
s.text(600,305,'条件  即将写入且该具体动作尚无有效授权',23);s.text(600,345,'扩展点 EP1  UC10主流程第3步的写入前检查',22)
s.uc('UC12',335,520,220,48);s.uc('UC26',865,520,220,48)
s.line([(555,520),(645,520)],True,True);s.text(600,485,'«include»',23)
s.save('09_approval')
s=SVG(1200,820);s.bound('Synapse Link  学习反馈复用关系',70,45,1060,710)
for id,y in zip(['UC14','UC15','UC16','UC22'],[175,335,495,655]):
 s.uc(id,340,y,215,42);dx=-520;dy=y-415;scale=1/math.sqrt((dx/190)**2+(dy/46)**2);end=(860+dx*scale,415+dy*scale)
 s.line([(555,y),end],True,True);s.text(654,y+(12 if y<415 else -15),'«include»',22)
s.uc('UC27',860,415,190,46);s.save('10_feedback')
print('SVG diagrams',len(list(P.glob('*.svg'))))
