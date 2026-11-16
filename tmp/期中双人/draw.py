from functools import lru_cache
from math import atan2, cos, sin, pi
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / 'figures'
INK='#172841'; SUB='#425872'; EDGE='#7086A1'; BORDER='#BACBDB'
TEAL='#006D70'; TEAL_BG='#E7F5F3'; BLUE='#214F87'; BLUE_BG='#EBF2FA'
NEUTRAL='#F2F5F8'; WARN='#8C4D13'; WARN_BG='#FFF2E4'; WHITE='#FFFFFF'
S=3

@lru_cache
def font(n,b=False):
    return ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',n*S,index=2 if b else 0)

class Canvas:
    def __init__(self,w,h):
        self.w,self.h=w,h
        self.img=Image.new('RGB',(w*S,h*S),WHITE)
        self.d=ImageDraw.Draw(self.img)
    def pt(self,xy):
        return tuple(round(t*S) for t in xy)
    def text(self,x,y,t,n=21,fill=INK,b=False,anchor='mm'):
        self.d.multiline_text(self.pt((x,y)),t,fill=fill,font=font(n,b),anchor=anchor,spacing=5*S,align='center')
    def line(self,pts,c=EDGE,w=1.7,dashed=False):
        if dashed:
            for (x,y),(u,v) in zip(pts,pts[1:]):
                l=((u-x)**2+(v-y)**2)**.5
                if l:
                    for i in range(0,int(l),12):
                        a=i/l; b=min(i+7,l)/l
                        self.line([(x+(u-x)*a,y+(v-y)*a),(x+(u-x)*b,y+(v-y)*b)],c,w)
            return
        self.d.line([self.pt(p) for p in pts],fill=c,width=round(w*S),joint='curve')
    def arrow(self,pts,c=BLUE,open=False,dash=False):
        self.line(pts,c,dashed=dash)
        x,y=pts[-1];u,v=pts[-2]; a=atan2(y-v,x-u)
        corners=[(x-10*cos(a-pi/6),y-10*sin(a-pi/6)),(x,y),(x-10*cos(a+pi/6),y-10*sin(a+pi/6))]
        if open:
            self.line(corners,c)
        else:
            self.poly(corners,c)
    def poly(self,p,fill,outline=None):
        self.d.polygon([self.pt(x) for x in p],fill=fill,outline=outline,width=2*S)
    def box(self,x,y,w,h,fill=WHITE,stroke=BORDER,r=8):
        self.d.rounded_rectangle(self.pt((x,y,x+w,y+h)),r*S,fill=fill,outline=stroke,width=2*S)
    def ellipse(self,x,y,w,h,fill=WHITE,stroke=BLUE):
        self.d.ellipse(self.pt((x,y,x+w,y+h)),fill=fill,outline=stroke,width=2*S)
    def label(self,x,y,t,n=17,c=SUB):
        tw=self.d.textlength(t,font=font(n))/S
        self.d.rectangle(self.pt((x-tw/2-5,y-12,x+tw/2+5,y+12)),fill=WHITE)
        self.text(x,y,t,n,c)
    def save(self,name):
        target=OUT / (name+'.png'); self.img.save(target,optimize=True); return target

def exchange():
    g=Canvas(1000,406)
    g.box(14,15,972,370,WHITE,BORDER,13)
    g.text(35,42,'Synapse Link 智能学习辅助平台',22,BLUE,True,'lm')
    for x,bg,c,title,owner,desc in [
        (38,BLUE_BG,BLUE,'课程资源与智能学习工作台','朱业鑫','课程与资料 · 学习现场\n问答与生成 · 实践与图谱'),
        (690,TEAL_BG,TEAL,'学习画像与个性化规划','于子强','证据判定 · 画像治理\n计划生成 · 步骤与版本')]:
        g.box(x,83,272,264,bg,c,10)
        g.text(x+136,128,title,21,c,True); g.text(x+136,167,owner,20,c)
        g.text(x+136,244,desc,22,INK)
    g.arrow([(310,152),(690,152)],BLUE);g.label(500,130,'UC25  授权资料与可定位证据',19)
    g.arrow([(310,213),(690,213)],BLUE);g.label(500,191,'UC27 → UC29  已保存活动',19)
    g.arrow([(690,274),(310,274)],TEAL);g.label(500,252,'UC22 → UC28  推荐入口',19)
    g.arrow([(690,331),(310,331)],TEAL);g.label(500,309,'UC20 → UC09 / UC12  有效画像',18)
    return g.save('boundary')

def actor(g,x,y,name,color=INK):
    g.ellipse(x-11,y-33,22,22,WHITE,color)
    g.line([(x,y-11),(x,y+14)],color,2)
    g.line([(x-19,y-3),(x+19,y-3)],color,2)
    g.line([(x-16,y+32),(x,y+14),(x+16,y+32)],color,2)
    g.text(x,y+56,name,17,color,True)

def usecase(name,title,left,right,nodes,links,deps=(),h=410):
    g=Canvas(1000,h)
    g.box(123,15,754,h-30,WHITE,BORDER,7)
    g.text(141,39,title,21,BLUE,True,'lm')
    def connect(i,xy):
        x,y=nodes[i][:2]; u,v=xy; dx=u-x; dy=v-y
        f=1/((dx/117)**2+(dy/32)**2)**.5
        return (x+dx*f,y+dy*f)
    for k,i in links:
        side,idx=k
        x=67 if side=='l' else 933
        y=(left if side=='l' else right)[idx][0]
        loc=(x+(20 if side=='l' else -20),y-3)
        g.line([loc,connect(i,loc)],EDGE)
    for a,b,label,off in deps:
        x=connect(a,nodes[b][:2]); y=connect(b,nodes[a][:2])
        g.arrow([x,y],TEAL,open=True,dash=True)
        g.label((x[0]+y[0])/2+off[0],(x[1]+y[1])/2+off[1],label,16,TEAL)
    for x,y,t,mode in nodes.values():
        c,bg=(TEAL,TEAL_BG) if mode else (BLUE,BLUE_BG)
        g.ellipse(x-117,y-32,234,64,bg,c)
        g.text(x,y,t,18,c,True)
    for x,actors in ((67,left),(933,right)):
        for y,title in actors:
            actor(g,x,y,title)
    return g.save(name)

def model(name,nodes,edges,logical=False,h=460,compositions=()):
    g=Canvas(1000,h)
    for (a,b,points,label,where,ends) in edges:
        g.line(points,EDGE,1.9)
        if label:
            g.label(*where,label,17,TEAL if logical else SUB)
        for x,y,t in ends:
            g.label(x,y,t,17,INK)
    for key,(x,y,title,fields,alt) in nodes.items():
        w,hh=282,115
        c,bg=(TEAL,TEAL_BG) if alt else (BLUE,BLUE_BG)
        g.box(x,y,w,hh,WHITE,c,7)
        g.d.rectangle(g.pt((x+3,y+3,x+w-3,y+39)),fill=bg)
        g.text(x+w/2,y+22,title,20,c,True)
        g.line([(x+1,y+40),(x+w-1,y+40)],c,1.2)
        for i,t in enumerate(fields):
            g.text(x+12,y+57+22*i,t,16,INK,False,'lm')
    for args in compositions:
        x,y,sign,*axis=args
        if axis:
            g.poly([(x,y),(x+sign*8,y+6),(x+sign*16,y),(x+sign*8,y-6)],INK)
        else:
            g.poly([(x,y),(x+6,y+sign*8),(x,y+sign*16),(x-6,y+sign*8)],INK)
    return g.save(name)

def seq(name,people,items):
    xs=[103,360,641,897] if len(people)==4 else [135,500,865]
    g=Canvas(1000,87+49*len(items))
    for i,(x,t) in enumerate(zip(xs,people)):
        c,bg=(TEAL,TEAL_BG) if i in (2,3) else (BLUE,BLUE_BG)
        g.line([(x,60),(x,g.h-13)],BORDER,1.5,True)
        g.box(x-92,9,184,52,bg,c,7); g.text(x,35,t,18,c,True)
    for i,item in enumerate(items):
        y=76+i*49
        if item[0]=='note':
            g.box(23,y+2,954,35,item[2],BORDER,5);g.text(37,y+19,item[1],18,INK,True,'lm')
            continue
        a,b,t,ret=item; x,u=xs[a],xs[b]; c=TEAL if ret else BLUE
        g.arrow([(x,y+35),(u,y+35)],c,open=ret,dash=ret)
        g.label((x+u)/2,y+17,t,17,c)
    return g.save(name)

def activity(name,lanes,steps,yes,no,end):
    # The main route runs left to right, and the guarded completion routes run below it.
    g=Canvas(1000,540)
    for x,w,t,bg,c in [(15,308,lanes[0],BLUE_BG,BLUE),(323,353,lanes[1],NEUTRAL,BLUE),(676,309,lanes[2],TEAL_BG,TEAL)]:
        g.box(x,13,w,512,WHITE,BORDER,5)
        g.d.rectangle(g.pt((x+3,16,x+w-3,56)),fill=bg);g.text(x+w/2,36,t,20,c,True)
    g.ellipse(19,112,18,18,INK,INK)
    coords=[(57,83,240,76),(360,83,280,76),(706,83,246,76)]
    g.arrow([(37,121),(57,121)])
    for i,((x,y,w,h),t) in enumerate(zip(coords,steps)):
        g.box(x,y,w,h,TEAL_BG if i==2 else BLUE_BG,TEAL if i==2 else BLUE,8)
        g.text(x+w/2,y+h/2,t,20,INK,True)
        if i:
            u,v,a,b=coords[i-1]
            g.arrow([(u+a,v+b/2),(x,y+h/2)])
    g.arrow([(829,159),(829,195)],TEAL)
    g.poly([(829,195),(864,227),(829,259),(794,227)],TEAL_BG,TEAL)
    g.text(829,227,'?',23,TEAL,True)
    g.arrow([(794,227),(500,227),(500,294)])
    g.label(642,217,yes[0],18,BLUE)
    g.arrow([(829,259),(829,294)],TEAL)
    g.label(884,275,no[0],18,TEAL)
    for x,w,t,c,bg in [(360,280,yes[1],BLUE,BLUE_BG),(706,246,no[1],WARN,WARN_BG)]:
        g.box(x,294,w,84,bg,c,7);g.text(x+w/2,336,t,19,c,True)
    g.arrow([(829,378),(829,467),(640,467)],TEAL)
    g.arrow([(500,378),(500,427)],BLUE)
    g.box(360,427,280,80,WHITE,BLUE);g.text(500,466,end,19,INK,True)
    g.arrow([(360,467),(195,467)],BLUE)
    g.ellipse(165,452,30,30,WHITE,INK);g.ellipse(171,458,18,18,INK,INK)
    return g.save(name)

def diagrams():
    r={'boundary':exchange()}
    r['uc_work']=usecase('uc_work','课程资源与智能学习工作台',[ (163,'学生')],[(239,'检索服务')],{
        'ask':(290,109,'UC09\n课程与局部问答',False),
        'gen':(290,239,'UC12\n生成学习资源',False),
        'graph':(290,369,'UC17\n构建课程图谱',False),
        'evidence':(710,239,'UC25\n获取课程证据',True)},
        [(('l',0),'ask'),(('l',0),'gen'),(('l',0),'graph'),(('r',0),'evidence')],
        [('ask','evidence','«include»',(0,-14)),('gen','evidence','«include»',(0,-13)),('graph','evidence','«include»',(0,16))],430)
    r['uc_agent']=usecase('uc_agent','智能体任务与资源生成',[(200,'学生')],[(338,'渲染服务')],{
        'run':(290,132,'UC10\n发起智能体任务',False),
        'approve':(710,132,'UC11\n审批与恢复',True),
        'gen':(290,338,'UC12\n生成学习资源',False),
        'deliver':(710,338,'UC26\n校验并保存制品',True)},
        [(('l',0),'run'),(('l',0),'gen'),(('r',0),'deliver')],
        [('approve','run','«extend»',(0,-15)),('gen','deliver','«include»',(0,-15))],402)
    r['uc_profile']=usecase('uc_profile','学习记录、画像与记忆治理',[(168,'学生')],[(288,'工作台')],{
        'query':(295,115,'UC19\n查看学习画像',False),
        'govern':(295,228,'UC20\n纠正画像与治理',False),
        'receive':(701,288,'UC29\n接收记录并更新画像',True)},
        [(('l',0),'query'),(('l',0),'govern'),(('r',0),'receive')],h=375)
    r['uc_plan']=usecase('uc_plan','个性化学习计划',[(175,'学生')],[(130,'大模型'),(310,'工作台')],{
        'plan':(288,130,'UC21\n生成学习计划',False),
        'track':(288,246,'UC22\n跟踪计划步骤并反馈',False),
        'revise':(288,362,'UC23\n修订与回滚计划',False),
        'evidence':(710,310,'UC25\n获取课程证据',True)},
        [(('l',0),'plan'),(('l',0),'track'),(('l',0),'revise'),
         (('r',0),'plan'),(('r',1),'evidence')],
        [('plan','evidence','«include»',(9,-15))],h=425)

    n=lambda x,y,t,f,alt=False:(x,y,t,f,alt)
    def horizontal(a,b,y,t,left,right):
        return (a,b,[(303,y),(697,y)],t,(500,y-18),[(327,y+17,left),(671,y+17,right)])
    # Consistent class and logical data compartments. Relationship IDs follow experiment 3.
    r['work_class']=model('work_class',{
        'resource':n(21,19,'D05 学习资源',['资源标识 · 当前修订','来源 · 处理状态']),
        'bind':n(697,19,'D10 工作台资源绑定',['角色 · 位置 · 可用状态','绑定资源并保留来源'],True),
        'work':n(697,207,'D09 工作台',['工作台标识 · 布局','保存学习现场'],True),
        'session':n(21,207,'D12 会话',['会话标识 · 标题','关联课程与可选工作台']),
        'message':n(21,395,'D13 消息',['消息标识 · 角色 · 内容','保留会话语境']),
        'panel':n(697,395,'D11 面板',['面板类型 · 显示状态','可关联学习资源'],True)
    },[
        horizontal('resource','bind',77,'R12  引用资源','1','0..*'),
        horizontal('session','work',264,'R17  可选关联现场','0..*','0..1'),
        ('bind','work',[(838,134),(838,207)],'R11',(785,172),[(868,149,'0..*'),(868,191,'1')]),
        ('session','message',[(162,322),(162,395)],'R18',(110,360),[(188,337,'1'),(192,379,'0..*')]),
        ('work','panel',[(838,322),(838,395)],'R13',(786,360),[(864,337,'1'),(868,379,'0..*')])
    ],h=531,compositions=[(838,207,-1),(162,322,1),(838,322,1)])
    r['agent_class']=model('agent_class',{
        'task':n(21,19,'D14 智能体任务',['任务标识 · 目标 · 状态','绑定会话及资料范围']),
        'proposal':n(697,19,'D15 动作提议',['动作标识 · 目标 · 指纹','确认写入范围'],True),
        'executed':n(21,207,'D17 执行记录',['步骤 · 结果 · 错误','记录产物和状态']),
        'decision':n(697,207,'D16 审批决定',['批准或拒绝 · 时间','记录决定者'],True),
    },[
        horizontal('task','proposal',77,'R21  拥有提议','1','0..*'),
        ('task','executed',[(162,134),(162,207)],'R24',(110,172),[(188,150,'1'),(192,190,'0..*')]),
        ('proposal','decision',[(838,134),(838,207)],'R22',(786,172),[(864,150,'1'),(868,190,'0..1')]),
        ('proposal','executed',[(697,109),(500,109),(500,245),(303,245)],'R25  对应获批写入',(512,173),[(670,127,'0..1'),(335,224,'0..1')])
    ],h=344,compositions=[(303,77,1,'x'),(162,134,1),(838,134,1)])
    r['plan_class']=model('plan_class',{
        'root':n(21,19,'D35 学习计划',['计划标识 · 目标','指向当前有效安排']),
        'version':n(697,19,'D36 计划版本',['版本标识 · 约束 · 依据','同族前驱 · 当前状态'],True),
        'basis':n(21,207,'D18 证据集合',['工作台提供的资料依据','授权范围 · 缺口']),
        'step':n(697,207,'D37 计划步骤',['步骤键 · 顺序 · 预计耗时','资源引用 · 完成条件'],True),
        'feedback':n(697,395,'D38 步骤反馈',['提交标识 · 时间 · 状态','固定原版本及原步骤'],True),
        'event':n(21,395,'D29 学习事件',['原事件标识 · 发生时间','来源 · 对象与实际结果']),
    },[
        horizontal('root','version',77,'R61  组合拥有版本','1','1..*'),
        ('version','basis',[(697,106),(530,106),(530,266),(303,266)],'R76  引用课程证据',(520,174),[(668,124,'0..*'),(333,246,'0..*')]),
        ('version','step',[(838,134),(838,207)],'R64',(785,172),[(865,150,'1'),(870,190,'1..*')]),
        ('step','feedback',[(838,322),(838,395)],'R66',(785,359),[(865,337,'1'),(870,380,'0..*')]),
        horizontal('event','feedback',454,'R46  记录学习事件','0..1','0..1')
    ],h=532,compositions=[(303,77,1,'x'),(838,134,1)])
    r['profile_class']=model('profile_class',{
        'event':n(21,19,'D29 学习事件',['事实标识 · 来源与版本','记录活动结果和发生时间']),
        'receipt':n(697,19,'D42 学习记录接收回执',['来源类型 · 原记录标识','区分接收与画像处理'],True),
        'evidence':n(21,207,'D30 学习者证据',['证据类型 · 来源 · 置信度','表达可核对的判断依据']),
        'entry':n(697,207,'D31 画像条目',['语义键 · 可信度 · 状态','表达候选或稳定判断'],True),
        'state':n(21,395,'D34 课程学习状态',['近期目标 · 困难 · 更新时间','汇总有效学习依据']),
        'memory':n(697,395,'D33 治理记录',['作用域 · 语义键 · 动作','约束画像或记忆的使用'],True)
    },[
        horizontal('event','receipt',77,'R77  接收已保存事实','1','0..1'),
        horizontal('evidence','entry',264,'R54  支持画像条目','0..*','0..*'),
        ('event','evidence',[(162,134),(162,207)],'R53',(110,172),[(195,148,'0..*'),(194,190,'0..*')]),
        ('evidence','state',[(162,322),(162,395)],'R55',(110,359),[(195,337,'0..*'),(194,379,'0..*')]),
        ('entry','memory',[(838,322),(838,395)],'R56',(787,359),[(870,337,'0..1'),(870,379,'0..*')])
    ],h=531)
    r['work_data']=model('work_data',{
        'course':n(21,19,'Workspace',['PK id','FK userId']),
        'work':n(697,19,'Workbench',['PK id','FK workspaceId'],True),
        'file':n(21,207,'FileSystemObject',['PK id · FK workspaceId','UQ workspaceId + path']),
        'binding':n(697,207,'WorkbenchResource',['PK id · FK workbenchId','FK fileObjectId · role'],True),
        'chunk':n(21,395,'KnowledgeChunk',['PK id · FK fileObjectId','UQ fileObjectId + chunkIndex']),
        'artifact':n(697,395,'StudioArtifact',['PK id · FK workspaceId','UQ workspaceId + artifactKey'],True)
    },[
        horizontal('course','work',77,'所属课程','1','0..*'),
        horizontal('file','binding',264,'所引资源','1','0..*'),
        horizontal('chunk','artifact',454,'来源引用（逻辑关联）','0..*','0..*'),
        ('course','file',[(162,134),(162,207)],'目录与资源',(93,172),[(191,149,'1'),(195,190,'0..*')]),
        ('work','binding',[(838,134),(838,207)],'现场绑定',(765,172),[(866,149,'1'),(872,190,'0..*')]),
        ('file','chunk',[(162,322),(162,395)],'可定位片段',(92,359),[(191,337,'1'),(194,379,'0..*')])
    ],True,h=531)
    r['profile_data']=model('profile_data',{
        'root':n(21,19,'D35 计划族',['PK 计划族标识','FK 课程 · 目标 · 作用域']),
        'version':n(697,19,'D36 计划版本',['PK 版本标识','FK 计划族 · 前驱版本可空'],True),
        'step':n(697,207,'D37 计划步骤',['PK 版本标识 + 步骤键','完成条件 · 资源引用'],True),
        'basis':n(21,207,'版本课程证据',['PK 版本标识 + 证据引用','记录采用时的定位及缺口']),
        'event':n(21,395,'D29 学习事件',['PK 事件标识','业务幂等键 · 课程 · 来源']),
        'feedback':n(697,395,'D38 步骤反馈',['PK 提交标识','FK 原版本标识 + 步骤键'],True)
    },[
        horizontal('root','version',77,'同族历史版本','1','1..*'),
        horizontal('event','feedback',454,'反馈交付为事实','0..1','0..1'),
        ('version','basis',[(697,104),(546,104),(546,187),(162,187),(162,207)],'采用的证据',(447,171),[(672,123,'1'),(193,198,'0..*')]),
        ('version','step',[(838,134),(838,207)],'版本内步骤',(756,172),[(866,149,'1'),(871,190,'1..*')]),
        ('step','feedback',[(838,322),(838,395)],'原步骤反馈',(755,359),[(866,337,'1'),(871,379,'0..*')])
    ],True,h=531)
    r['work_seq']=seq('work_seq',['学生','工作台子系统','受控执行能力'],[
        (0,1,'提交学习任务与资料范围',False),
        (1,0,'报告进展与待审批动作',True),
        (0,1,'批准或拒绝同一动作',False),
        ('note','可执行条件  [授权有效、动作一致且未执行]',TEAL_BG),
        (1,2,'执行已授权动作',False),
        (2,1,'返回实际执行结果',True),
        (1,0,'返回已核验产物或执行错误',True),
        ('note','其他条件  [拒绝、失效、动作变化或重复决定]',WARN_BG),
        (1,0,'返回原因或已有处理结果',True),
    ])
    r['shared_seq']=seq('shared_seq',['学生','工作台子系统','画像与规划子系统'],[
        (0,1,'提交所用题目版本与作答标识',False),
        (1,0,'返回原始结果及保存状态',True),
        (1,2,'交付已保存事实及原事件标识',False),
        (2,1,'返回接收状态与回执标识',True),
        ('note','查询画像  [已完成更新时显示新状态]',TEAL_BG),
        (0,2,'打开当前课程画像',False),
        (2,0,'显示判断、来源及有效更新时间',True),
        ('note','失败恢复  [已接收而画像更新失败，沿用原标识重算]',WARN_BG)
    ])
    r['plan_seq']=seq('plan_seq',['学生','画像与规划子系统','工作台子系统'],[
        (0,1,'提交目标、可用时间与限制',False),
        (1,2,'请求授权资料与课程先修关系',False),
        (2,1,'返回证据定位、关系状态及缺口',True),
        (1,0,'展示可解释候选计划',True),
        (0,1,'确认候选计划',False),
        (1,0,'返回有效版本与步骤入口',True),
        (0,1,'选择步骤推荐资源',False),
        (1,2,'传递课程、目标及返回位置',False),
        (2,0,'打开授权目标或返回失效原因',True)
    ])
    r['work_act']=activity('work_act',('学生','工作台','处理与交付'),
        ('提交资料及\n导入目标','核验并保存原件\n登记处理任务','提取正文并建立\n可定位索引'),
        ('[目标与修订仍有效]','按实际能力发布\n完整或降级索引'),
        ('[目标失效或处理失败]','停止结果发布\n保留原件或已有阶段'),
        '返回当前状态\n及后续操作')
    r['profile_act']=activity('profile_act',('学生','画像与规划','版本确认'),
        ('比较候选与当前\n安排并确认','复核计划族、当前版本\n引用及期间新增进度','判断可否原子切换\n有效执行版本'),
        ('[条件满足]','切换当前版本\n原版本反馈继续可查'),
        ('[条件变化或核验失败]','保留当前执行版本\n说明变化或请求再确认'),
        '返回实际生效版本\n及反馈回查入口')
    return r

if __name__=='__main__':
    diagrams()
