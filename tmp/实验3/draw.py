from pathlib import Path
import json,html,math
P=Path('tmp/实验3/diagrams');C={x['id']:x for x in json.loads(Path('tmp/实验3/classes.json').read_text())};R={x['id']:x for x in json.loads(Path('tmp/实验3/relations.json').read_text())}
class SVG:
 def __init__(self,h=800):
  self.h=h;self.nodes={};self.a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="-35 0 1070 {h}"><rect width="100%" height="100%" fill="white"/><defs><marker id="open" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto"><path d="M1 1 L10 6 L1 11" fill="none" stroke="#151a20" stroke-width="1.5"/></marker><marker id="triangle" markerWidth="16" markerHeight="16" refX="15" refY="8" orient="auto"><path d="M1 1 L15 8 L1 15 Z" fill="white" stroke="#151a20" stroke-width="1.5"/></marker></defs><g font-family="Heiti SC,Arial" fill="#151a20">']
 def text(self,x,y,s,size=20,anchor='middle',bold=False,bg=False,underline=False):
  width=sum(size*(.56 if ord(z)<128 else 1) for z in s)+12
  if bg:self.a.append(f'<rect x="{x-width/2}" y="{y-size+2}" width="{width}" height="{size+5}" fill="white"/>')
  self.a.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}"'+(' font-weight="bold"' if bold else '')+(' text-decoration="underline"' if underline else '')+f'>{html.escape(s)}</text>')
 def line(self,pts,dash=False,mark=None):
  self.a.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+'" fill="none" stroke="#151a20" stroke-width="1.8"'+(' stroke-dasharray="8 5"' if dash else '')+(f' marker-end="url(#{mark})"' if mark else '')+'/>')
 def node(self,id,col,row,slots=None,name=None):
  x=30+590*col;y=45+250*row;w=350;hh=150;self.nodes[id]=(x,y,w,hh)
  c=C[id] if id in C else None
  self.a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" fill="white" stroke="#151a20" stroke-width="1.8"/>')
  if slots is not None:
   self.text(x+w/2,y+32,name,21,underline=True);self.line([(x,y+45),(x+w,y+45)])
   for i,s in enumerate(slots):self.text(x+13,y+74+i*26,s,20,'start')
  else:
   st={'entity':'entity','abstract':'entity · abstract','valueObject':'valueObject','domainService':'domainService'}[c['kind']]
   self.text(x+w/2,y+22,'«'+st+'»',17);self.text(x+w/2,y+48,id+' '+c['name'],22,bold=True)
   self.line([(x,y+60),(x+w,y+60)]);self.line([(x,y+116),(x+w,y+116)])
   for i,t in enumerate(c['attrs']):self.text(x+13,y+84+i*24,t,19,'start')
   if not c['attrs']:self.text(x+13,y+87,'无独立业务状态',19,'start')
   self.text(x+13,y+139,c['ops'],18,'start')
 def port(self,id,port):
  x,y,w,h=self.nodes[id];side=port[0];v=float(port[1:]) if len(port)>1 else .5
  return {'L':(x,y+h*v),'R':(x+w,y+h*v),'T':(x+w*v,y),'B':(x+w*v,y+h)}[side]
 def mult(self,pt,side,m):
  if not m:return
  x,y=pt
  dx,dy={'L':(-13,-9),'R':(13,-9),'T':(13,-13),'B':(13,26)}[side]
  self.text(x+dx,y+dy,m,19,anchor='end' if side=='L' else 'start',bg=False)
 def edge(self,rid,pa='R',pb='L',via=None,label=None,pos=None,showmult=True):
  r=R[rid];a=self.port(r['a'],pa);b=self.port(r['b'],pb)
  if via is None and pa[0]=='B' and pb[0]=='T' and a[0]!=b[0]:via=[(a[0],(a[1]+b[1])/2),(b[0],(a[1]+b[1])/2)]
  pts=[a]+(via or [])+[b]
  self.line(pts,mark='triangle' if r['kind']=='generalization' else None)
  if r['kind']=='composition':
   nx,ny=pts[1];dx=nx-a[0];dy=ny-a[1];length=math.hypot(dx,dy);ux,uy=dx/length,dy/length;vx,vy=-uy,ux
   z=[a,(a[0]+ux*10+vx*6,a[1]+uy*10+vy*6),(a[0]+ux*20,a[1]+uy*20),(a[0]+ux*10-vx*6,a[1]+uy*10-vy*6)]
   self.a.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in z)+'" fill="#151a20"/>')
  if showmult and r['kind']!='generalization':self.mult(a,pa[0],r['am']);self.mult(b,pb[0],r['bm'])
  if pos is None:
   p1,p2=pts[len(pts)//2-1:len(pts)//2+1];pos=((p1[0]+p2[0])/2,(p1[1]+p2[1])/2-(35 if abs(p1[1]-p2[1])<5 else 14))
  self.text(*pos,rid+' '+(label or r['name']),18,bg=True)
 def save(self,n):
  (P/(n+'.svg')).write_text(''.join(self.a)+'</g></svg>')
def view(name,rows):
 s=SVG(250*len(rows)+10)
 for j,row in enumerate(rows):
  for i,id in enumerate(row):
   if id:s.node(id,i,j)
 return s
# 1 resource identity; inheritance routes go into the abstract parent.
s=view('01',[['D01','D02'],['D04','D03'],['D05','D06']])
s.edge('R01');s.edge('R02','B','T',pos=(795,245));s.edge('R03','R.32','L.32',pos=(500,310))
s.edge('R04','R.80','L.80',pos=(500,417));s.edge('R05','T.6','B.25',via=[(240,490),(707.5,490)],pos=(475,486));s.edge('R06')
s.text(500,735,'泛化集：{disjoint, complete}；资源节点为抽象类',19);s.save('01_resources')
# 2 revision extraction
s=view('02',[['D05','D06'],['D07','D08'],['V01',None]])
s.edge('R06');s.edge('R07','B.25','T',via=[(707.5,235),(205,235)],pos=(410,231));s.edge('R08','B.75','T',pos=(915,245));s.edge('R09','B','R',via=[(795,620)],pos=(590,606));s.text(500,735,'处理失败或取消不删除原资料；片段引用固定内容修订',19);s.save('02_processing')
# 3 workbench
s=view('03',[['D02','D09'],['D10','D11'],['D05','V06']])
s.edge('R10');s.edge('R11','B.25','T',via=[(707.5,235),(205,235)],pos=(400,231));s.edge('R13','B.75','T',pos=(915,245));s.edge('R12','B','T',pos=(205,495));s.edge('R15','B.75','T',pos=(915,495));s.edge('R14','B.25','R.25',via=[(707.5,495),(500,495),(500,582.5)],pos=(500,524));s.save('03_workbench')
# 4 conversation
s=view('04',[['D02','D09'],['D12','D13'],['D14','V02']])
s.edge('R10');s.edge('R16','B','T',pos=(205,245));s.edge('R17','B','T.75',via=[(795,230),(292.5,230)],pos=(535,226));s.edge('R18');s.edge('R19','B','T',pos=(205,495));s.edge('R20');s.save('04_conversation')
# 5 task authorization
s=view('05',[['D14','D15'],['D17','D16'],['D18','V02'],['V04','V01']])
s.edge('R21');s.edge('R24','B','T',pos=(205,245));s.edge('R22','B','T',pos=(795,245));s.edge('R25','L.70','R.25',via=[(505,150),(505,332.5)],pos=(505,272));s.edge('R26','L.5','L.5',via=[(8,120),(8,620)],pos=(140,480));s.edge('R28');s.edge('R27','B','T',pos=(205,745));s.edge('R29');s.text(795,483,'决定作出者：用户（R23）',18);s.save('05_agent')
# 6 artifacts
s=view('06',[['D02','D19'],['D05','D20'],['D18','V03']])
s.edge('R30');s.edge('R31','B.35','T.35',pos=(690,245));s.edge('R36','B.85','T.85',pos=(900,270));s.edge('R32','L.75','T',via=[(520,157.5),(520,235),(205,235)],pos=(390,231));s.edge('R33','B.25','T',via=[(707.5,480),(205,480)],pos=(430,476));s.edge('R34','B.75','T',pos=(915,495));s.text(500,735,'R35：同制品内前版0..1／派生版0..*，且无环',19);s.save('06_artifacts')
# 7 practice; full feedback union explained in text/table.
s=view('07',[['D20','D21'],['D25','D22'],['D41','D23'],['D29','D24']])
s.edge('R37');s.edge('R39','B','T',pos=(205,245));s.edge('R38','B','T',pos=(795,245));s.edge('R40','L.5','L.5',via=[(8,120),(8,620)],pos=(160,520));s.edge('R41');s.edge('R42','B','T',pos=(795,745));s.edge('R44','L','R',pos=(500,835));s.edge('R45','B','T',via=[(205,480),(430,480),(430,730),(205,730)],pos=(335,714));s.text(500,985,'练习反馈R43与步骤反馈R46同样指向学习事件，见关系表',18);s.save('07_practice')
# 8 graph relations with separate from/to edges
s=view('08',[['D02','D26'],['D28','D27'],['V01','D06']])
s.edge('R47');s.edge('R48','B.30','T.30',pos=(690,245));s.edge('R49','B.85','T.85',pos=(900,270));s.edge('R50','L.75','T',via=[(520,157.5),(520,235),(205,235)],pos=(400,231));s.edge('R51','B','T',pos=(205,495));s.edge('R52','R.75','T',via=[(500,407.5),(500,480),(795,480)],pos=(645,476));s.save('08_graph')
# 9 learner evidence and governance
s=view('09',[['D29','D30'],['D31','D34'],['D33','D32']])
s.edge('R53');s.edge('R54','B.25','T',via=[(707.5,235),(205,235)],pos=(400,231));s.edge('R55','B.75','T',pos=(915,245));s.edge('R56','T','B',pos=(205,495));s.edge('R57');s.text(500,735,'R56与R57活目标互斥；删除后仍凭语义键保留必要治理控制',18);s.save('09_profile')
# 10 plans
s=view('10',[['D35','D36'],['D37','V05'],['D38','D29'],['D05','D26']])
s.edge('R61','R.3','L.3',pos=(500,55));s.edge('R62','R.80','L.80',pos=(500,178));s.edge('R64','B.25','T',via=[(707.5,235),(205,235)],pos=(400,231));s.edge('R65','B.75','T',pos=(915,245));s.edge('R66','B','T',pos=(205,495));s.edge('R46',label='步骤反馈');s.edge('R67','L.5','L.5',via=[(8,370),(8,870)],pos=(145,754));s.edge('R68','R.80','T',via=[(570,415),(570,730),(795,730)],pos=(635,726));s.text(500,985,'R63：同计划内前版0..1／后继版0..*；回滚仅切换有效版本',18);s.save('10_plans')
# 11 maintenance distinct from external actor.
s=view('11',[['D39',None],['D40','V07']]);s.edge('R69');s.text(790,100,'服务能力描述部署可用性',21);s.text(790,140,'不等同于外部服务行为者',21);s.text(500,490,'快照引用对象键、版本与指纹；不拥有在线业务对象',20);s.save('11_operations')
# 12 business service dependencies, entity proxies are explicit classes.
s=SVG(1130)
pairs=[('S01','D18','获取限定范围证据'),('S02','D14','协调受控行动'),('S03','D20','生成、校验与保存'),('S04','D30','提取与归并有效证据'),('S05','D36','生成、修订或回滚')]
# tighter row pitch than standard boxes
for j,(a,b,label) in enumerate(pairs):
 for col,id in enumerate([a,b]):
  # use a temporary row translation so standard node draw remains consistent
  before=len(s.a);s.node(id,col,0);x,y,w,h=s.nodes[id];dy=220*j;s.a[before:]=['<g transform="translate(0 '+str(dy)+')">']+s.a[before:]+['</g>'];s.nodes[id]=(x,y+dy,w,h)
 start=s.port(a,'R');end=s.port(b,'L');s.line([start,end],True,'open');s.text(500,start[1]-15,label,18,bg=True)
s.text(500,1120,'虚线箭头是使用依赖，无多重性；仅展示每项服务的代表性目标类',18);s.save('12_services')
# 13 snapshot pending approval
s=SVG(1010)
objects=[('u',0,0,'u1:用户',['用户标识 = U1','账户状态 = 有效']),('w',1,0,'ws1:课程空间',['空间标识 = W1','课程 = 数据结构']),('c',0,1,'cs1:课程会话',['会话标识 = C1','归属课程 = W1']),('t',1,1,'t1:智能体任务',['任务标识 = T1','状态 = 等待审批']),('p',0,2,'p1:动作提议',['动作标识 = P1','内容指纹 = H1','目标 = 保存练习']),('scope',1,2,'scope1:资料范围',['课程标识 = W1','允许集 = {F1}']),('ev',0,3,'ev1:证据集合',['集合标识 = E1','结果状态 = 有依据']),('item',1,3,'item1:证据条目',['支持片段 = BFS定义','有效性 = 有效'])]
for id,col,row,name,slots in objects:s.node(id,col,row,slots,name)
def objlink(s,a,pa,b,pb,label,via=None,pos=None):
 p=s.port(a,pa);q=s.port(b,pb);s.line([p]+(via or [])+[q]);s.text(*(pos or ((p[0]+q[0])/2,(p[1]+q[1])/2-15)),label,18,bg=True)
objlink(s,'u','R','w','L','拥有课程');objlink(s,'w','B','c','T','拥有课程会话',[(795,235),(205,235)],(450,231));objlink(s,'c','R','t','L','承载任务');objlink(s,'t','B.25','p','T','拥有提议',[(707.5,480),(205,480)],(430,476));objlink(s,'t','B.75','scope','T','固定范围',pos=(915,495));objlink(s,'t','R','ev','L','使用证据',[(990,370),(990,730),(8,730),(8,870)],(510,726));objlink(s,'ev','R','item','L','包含条目');s.text(500,990,'此刻尚无审批决定、对应写入执行和正式制品对象',19);s.save('13_object_approval')
# 14 snapshot rollback; explicit history link and surviving feedback.
s=SVG(1010)
objects=[('plan',0,0,'plan1:学习计划',['计划标识 = PL1','目标 = 图遍历复习']),('v1',1,0,'pv1:计划版本',['版本号 = 1','结构内容 = 原安排']),('v2',0,1,'pv2:计划版本',['版本号 = 2','结构内容 = 修订安排']),('step',1,1,'s2:计划步骤',['步骤键 = PV2-S2','目标 = 完成BFS练习']),('f',0,2,'fb1:步骤反馈',['反馈标识 = FB1','状态 = 已完成']),('event',1,2,'le1:学习事件',['幂等键 = FB1','事件类型 = 步骤反馈']),('evidence',0,3,'e1:学习者证据',['证据类型 = 任务表现','置信度 = 有限支持']),('state',1,3,'st1:课程学习状态',['近期关注 = 图遍历','状态时点 = 反馈后'])]
for id,col,row,name,slots in objects:s.node(id,col,row,slots,name)
objlink(s,'plan','R.3','v1','L.3','拥有版本',pos=(500,75));objlink(s,'plan','R.8','v1','L.8','当前有效版本',pos=(500,178));objlink(s,'plan','B','v2','T','拥有版本',pos=(205,245));objlink(s,'v2','R.25','v1','B.4','前版',[(500,332.5),(500,235),(760,235)],(510,231));objlink(s,'v2','R.80','step','L.80','包含步骤',pos=(500,427));objlink(s,'step','B','f','T','步骤反馈',[(795,480),(205,480)],(500,476));objlink(s,'f','R','event','L','记录事件');objlink(s,'event','B','evidence','T','提供事实依据',[(795,730),(205,730)],(500,726));objlink(s,'evidence','R','state','L','形成近期状态');s.text(500,990,'回滚后pv1生效；pv2、s2、fb1和le1仍保留，未把完成状态套给pv1',18);s.save('14_object_rollback')
print('diagrams',len(list(P.glob('*.svg'))))
