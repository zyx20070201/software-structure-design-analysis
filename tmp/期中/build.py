from pathlib import Path
from collections import Counter
import re, json, sys
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image
from content import *
from style_revision import revise

root=Path(__file__).resolve().parents[2]
tmp=Path(__file__).resolve().parent
sys.path.append(str(root/'tmp/实验3'))
# The previous experiment has the same content.py basename.
import importlib.util
spec=importlib.util.spec_from_file_location('static_views',root/'tmp/实验3/content.py')
views_module=importlib.util.module_from_spec(spec); spec.loader.exec_module(views_module)
views=views_module.views

cases=json.loads((root/'课程作业整理/实验2_用例模型.json').read_text())
domain=json.loads((root/'课程作业整理/实验3_领域模型.json').read_text())
classes, relations, inv, trace=[domain[k] for k in ('classes','relations','invariants','useCaseTrace')]
C={x['id']:x for x in classes}; U={x['id']:x for x in cases}
assert (len(U),len(C),len(relations),len(inv),len(trace))==(27,53,73,16,27)
assert set(U)=={x['id'] for x in trace}
assert set(U)=={u for a in REQ for u in a[2].split()}

d=Document()
sec=d.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
sec.top_margin=Cm(2.03); sec.bottom_margin=Cm(1.9)
sec.left_margin=Cm(2.1); sec.right_margin=Cm(2.1)
sec.header_distance=Cm(.82); sec.footer_distance=Cm(.78)
sec.different_first_page_header_footer=True
for grid in sec._sectPr.findall(qn('w:docGrid')):
    sec._sectPr.remove(grid)
WIDTH=16.8
BLACK='000000'; INK='25354A'; TEAL='205C68'; MUTED='496078'; GRID='CFD8E0'
LATIN='Arial'; BODY='Songti SC'; HEAD='Heiti SC'

def elm(tag, **attrs):
    x=OxmlElement('w:'+tag)
    for k,v in attrs.items():x.set(qn('w:'+k),str(v))
    return x
def font(o, east, size=None, bold=False, color=BLACK):
    o.font.name=LATIN; o.font.bold=bold; o.font.color.rgb=RGBColor.from_string(color)
    o.font.italic=False
    if size is not None:o.font.size=Pt(size)
    rpr=(o._element if hasattr(o,'_element') else o.element).get_or_add_rPr()
    rf=rpr.get_or_add_rFonts()
    rf.attrib.clear()
    for k in ('ascii','hAnsi','cs'):rf.set(qn('w:'+k),LATIN)
    rf.set(qn('w:eastAsia'),east)
    for tag in ('color',):
        node=rpr.find(qn('w:'+tag))
        if node is not None:
            for attr in list(node.attrib):
                if 'theme' in attr.lower():del node.attrib[attr]
def sty(name,east,size,line,after=0,before=0,bold=False,keep=False,color=BLACK):
    s=d.styles[name] if name in d.styles else d.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
    font(s,east,size,bold,color)
    a=s.paragraph_format
    a.line_spacing=Pt(line); a.space_after=Pt(after); a.space_before=Pt(before)
    a.keep_with_next=keep; a.widow_control=True
    a.first_line_indent=Pt(0)
    for b in s.element.xpath('.//w:pBdr'):b.getparent().remove(b)
    return s
for args in [
 ('Normal',BODY,11,17,6,0),
 ('Title',HEAD,29,37,10,0,True,True),
 ('Subtitle',HEAD,16,23,8,0,False,True),
 ('Heading 1',HEAD,21,30,11,0,True,True),
 ('Heading 2',HEAD,14,21,7,7,True,True),
 ('Heading 3',HEAD,11,17,4,4,True,True),
 ('Report Compact',BODY,10.5,15,3,0),
 ('Report Caption',HEAD,10,15,7,2,False,False),
 ('Report Small',BODY,10,15,5,0,False,False,MUTED),
 ('Report Table',BODY,9.7,14,0,0),
 ('Report Table Head',HEAD,9.5,14,0,0,True,False,INK),
 ('Report Header',HEAD,9,13,0,0,False,False,BLACK),
 ('Report Footer',HEAD,9,13,0,0,False,False,MUTED),
 ('Report Navigation',HEAD,10,16,2,0,False,False,MUTED),
]:
    sty(*args)
d.styles['Normal'].paragraph_format.first_line_indent=Pt(22)

def p(t='',style=None,*,center=False,keep=False):
    q=d.add_paragraph(revise(t),style)
    if center:q.alignment=WD_ALIGN_PARAGRAPH.CENTER
    if keep:q.paragraph_format.keep_with_next=True
    q._p.get_or_add_pPr().append(elm('snapToGrid',val=0))
    return q
def h(t,l=2):
    return p(t,'Heading '+str(l))
def note(t):return p(t,'Report Small')
def lead(a,b,compact=False):
    q=p('', 'Report Compact' if compact else 'Normal')
    q.paragraph_format.first_line_indent=Pt(0)
    font(q.add_run(a+'  '),HEAD,bold=True)
    q.add_run(revise(b))
    return q
def table(headers,rows,widths):
    assert abs(sum(widths)-WIDTH)<.01, widths
    t=d.add_table(rows=1,cols=len(headers)); t.autofit=False
    tPr=t._tbl.tblPr
    b=elm('tblBorders')
    for tag in ('top','left','bottom','right','insideH','insideV'):
        b.append(elm(tag,val='single',sz=5,color=GRID))
    tPr.append(b)
    m=elm('tblCellMar')
    for tag,w in [('top',64),('left',105),('bottom',64),('right',105)]:
        m.append(elm(tag,w=w,type='dxa'))
    tPr.append(m)
    for c,w in zip(t.columns,widths):c.width=Cm(w)
    for i,fields in enumerate([headers,*rows]):
        rr=t.rows[0] if not i else t.add_row()
        props=rr._tr.get_or_add_trPr()
        props.append(elm('cantSplit'))
        if not i:props.append(elm('tblHeader'))
        for cell,val,w in zip(rr.cells,fields,widths,strict=True):
            cell.width=Cm(w)
            cell._tc.get_or_add_tcPr().append(elm('shd',fill='E7EEF2' if i==0 else 'F6F8FA' if i%2==0 else 'FFFFFF'))
            q=cell.paragraphs[0]; q.style='Report Table Head' if i==0 else 'Report Table'; q.add_run(revise(str(val)))
            q._p.get_or_add_pPr().append(elm('snapToGrid',val=0))
    d.add_paragraph().paragraph_format.line_spacing=Pt(4)
    d.paragraphs[-1].paragraph_format.space_after=Pt(0)
    return t
def fig(path,label,width=WIDTH,max_h=18.0):
    path=Path(path)
    with Image.open(path) as im: width=min(width,max_h*im.width/im.height)
    q=p('','Report Caption',center=True,keep=True)
    q.paragraph_format.line_spacing=1.0; q.paragraph_format.space_before=Pt(0); q.paragraph_format.space_after=Pt(0)
    shape=q.add_run().add_picture(str(path),width=Cm(width))
    shape._inline.docPr.set('descr',label)
    p(label,'Report Caption',center=True)

page_no=1
toc={}
marks=[]
def page(title, level=2, tag=None, kicker=None):
    global page_no
    page_no+=1
    # A page-break-before keeps the preceding table and the new title independent.
    if kicker:
        q=p(kicker,'Report Navigation',keep=True)
        q.paragraph_format.page_break_before=True
        h(title,level)
    else:
        q=h(title,level); q.paragraph_format.page_break_before=True
    marks.append((page_no,title))
    if tag:
        toc[tag]=page_no
        q._p.insert(1,elm('bookmarkStart',id=len(toc),name='chapter_'+tag))
        q._p.append(elm('bookmarkEnd',id=len(toc)))

header=sec.header.paragraphs[0]
header.style='Report Header'
header.paragraph_format.tab_stops.add_tab_stop(Cm(WIDTH),WD_TAB_ALIGNMENT.RIGHT)
header.add_run('Synapse Link\t软件需求规格说明书')
header._p.get_or_add_pPr().append(elm('pBdr'))
header._p.pPr[-1].append(elm('bottom',val='single',sz=5,space=5,color=GRID))
footer=sec.footer.paragraphs[0]; footer.style='Report Footer'; footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
footer.add_run('第 ')
footer._p.append(elm('fldSimple',instr='PAGE'))
footer.add_run(' 页')

# Cover
q=p('软件系统分析与设计课程实践','Subtitle',center=True)
q.paragraph_format.space_before=Pt(126)
q=p('软件需求规格说明书','Title',center=True)
q.paragraph_format.space_before=Pt(30)
p('Synapse Link 智能学习辅助平台','Subtitle',center=True)
q=p('基于大模型的个性化资源生成与学习多智能体系统开发','Report Compact',center=True)
q.paragraph_format.space_after=Pt(70)
for line in ['学　　号　　2412411001','姓　　名　　朱业鑫','承担范围　　单人组 · 完整系统','编制日期　　2026 年 11 月 13 日']:
    q=p(line,'Report Compact',center=True)
    q.paragraph_format.space_after=Pt(12)
page('文档导读',1)
p('Synapse Link 面向大学生的个人课程学习。系统以课程空间组织长期资料和学习数据，以工作台承载一次学习任务。学生可以从限定资料获得可核查的回答，授权智能体保存生成资源，再将练习和计划执行反馈用于更新学习状态。')
p('文档承接前三次实验的全系统范围，保留 UC01–UC27、D01–D41、V01–V07、S01–S05、R01–R73 和 I01–I16。FR、NFR、DR、SD、AD、AT 分别标识功能需求、非功能需求、数据规则、系统顺序、活动和验收场景。')
T=toc
toc_rows=[
 ('1','需求概述','课程与现场边界、功能规格、生成类型、非功能指标','one'),
 ('2','需求建模','行为者、用例分解、用例图、27 项规约','two'),
 ('3','领域静态建模','类图、对象图、类及关系字典、不变量','three'),
 ('4','数据建模','持久化取舍、逻辑 E-R 模型、数据字典、实现核对','four'),
 ('5','系统动态建模','系统顺序图、活动图、状态、追踪及验收','five'),
 ('','参考资料','课程要求、前三次作业、项目文档及源码','refs')
]
page_map_path=tmp/'actual-pages.json'
page_map=json.loads(page_map_path.read_text()) if page_map_path.exists() else {}
nav=table(['章','内容','定位','页'],[(n,title,desc,str(page_map.get(key,'…'))) for n,title,desc,key in toc_rows],[1.15,4.15,10.05,1.45])
for row,(_,_,_,tag) in zip(nav.rows[1:],toc_rows):
    page_p=row.cells[3].paragraphs[0]
    field=elm('fldSimple',instr='PAGEREF chapter_'+tag)
    for run in page_p.runs:field.append(run._r)
    page_p._p.append(field)
    q=row.cells[1].paragraphs[0]
    link=elm('hyperlink',anchor='chapter_'+tag)
    for run in q.runs:link.append(run._r)
    q._p.append(link)
h('证据和规格的使用')
p('功能要求以实验一需求报告为底稿 [2]，用例与静态模型承接实验二、三 [3][4]。技术文档和介绍 PPT 用于核对业务流程与可见行为 [5][6]，可运行包用于核对当前数据和状态承载 [8]。源代码对照集中列于 4.7，性能阈值及验收场景是本说明书提出的验收条件。')
p('以“根据讲义完成图遍历复习”为贯穿案例。课程资料先经解析形成可定位证据，再进入问答或生成任务。学生批准保存练习，实际作答产生学习事件，计划据此调整，历史反馈在版本回滚后继续可查。')

page('1 需求概述',1,'one')
h('1.1 范围与使用情境')
p('系统服务于课程资料整理、现场学习、课程问答、个性化生成及后续规划。学生在同一课程中可能为章节复习、代码实验和课程项目建立多个工作台。Workspace（课程空间）是资料、会话、图谱、画像、计划和制品的长期归属及访问边界。Workbench（工作台）引用该课程资料，保存一次任务所需的面板、布局、绑定和编辑内容。')
p('学生通过界面直接操作，或委托智能体协调检索、资源理解、生成与文件操作。外部模型、检索、媒体、渲染、代码执行和网络能力提供候选结果，系统负责校验和呈现业务结果。维护人员负责能力与备份。课程实践的承担范围为完整系统，产品范围限于个人辅助学习，练习反馈用于学习诊断，学校教务、正式成绩和教师授课管理均在项目范围外。')
h('1.2 账户 资料与现场')
for item in REQ[:6]:
    id,name,uc,t,src=item; lead(id+' '+name,t)
note('依据 [2] 2.1–3.2、[5] 1.2 与 5.1–5.4、[6] 第5–10页。FR 与用例的完整对应见 5.6。')

page('1.3 智能体 生成与学习实践')
for id,name,uc,t,src in REQ[6:11]:lead(id+' '+name,t)
h('生成类型与验收条件',3)
table(['类型','主要参数','应交付的内容'],TYPES,[2.65,4.2,9.95])
note('依据 [2] 第4章、[5] 4.2、4.9 与 5.5、[6] 第11–18页。')

page('1.4 知识治理 学习规划与运行维护')
for id,name,uc,t,src in REQ[11:]:lead(id+' '+name,t)
h('1.5 跨模块协作')
p('问答、图谱构建、资源生成与学习规划共用授权范围内的资料证据。学生反馈经事件、学习者证据、近期状态和画像逐层归并。已保存制品应回到课程空间，并可在工作台继续使用。计划在学生确认后生效，后续反馈仍归属于发生时的计划版本。')
note('依据 [2] 第5–7章、[5] 4.4–4.6、[6] 第19–23页。')

page('1.6 非功能需求')
p('性能指标沿用实验一的单用户学习场景。常规操作、长任务受理、外部处理结束分别计量。外部总耗时受资料规模与服务条件影响，验收按阶段观察并保留错误和恢复信息。')
table(['编号','质量属性','规格及验证口径'],NFR,[1.85,3.1,11.85])
p('系统应能清楚呈现处理对象、状态和已保存结果。若同一操作同时涉及业务数据、资源文件和外部索引，任何尚未完成的环节应可识别，恢复后可核对业务引用。')
note('依据 [2] 第6章。相关验收场景见 AT01–AT08。')

page('2 需求建模',1,'two')
h('2.1 系统边界与行为者')
p('用例描述行为者经系统边界实现的目标。课程空间、工作台、学习智能体、存储、索引队列和画像归并属于系统内部。支持服务按实际业务分支参与。')
table(['行为者','参与目标'],ROLES,[4.15,12.65])
h('2.2 用例分解')
table(['功能域','用例','职责'],[
 ('课程资源','UC01–UC06','账户、课程、资料、解析和媒体处理'),('学习现场','UC07–UC09','工作台、面板协作、保存、问答'),
 ('智能体与生成','UC10–UC13','任务、审批、生成和管理'),('学习实践','UC14–UC16','练习、卡片与代码实验'),
 ('知识治理','UC17–UC20','图谱、概念、画像与记忆'),('学习规划','UC21–UC23','生成、执行、修订与回滚'),
 ('运行维护','UC24','能力、配置、备份和恢复'),('公共行为','UC25–UC27','证据获取、校验保存及反馈记录')
],[3.4,3.55,9.85])

page('2.3 全系统用例总览')
fig(root/'tmp/实验2/diagrams/01_overview.png','图 2-1  全系统主要用例 [3]',width=16.5)
p('全系统总览显示学生的代表性业务目标及维护人员的职责。两处学生是同一角色的重复表示。图 2-2 至图 2-10 展开完整用例与外部支持角色，规约的编号为对应关系的检索入口。')
h('用例关系约定',3)
p('系统边界用矩形表示，用例用椭圆表示。无箭头实线表示行为者关联。«include» 从调用方指向公共行为，«extend» 从扩展方指向基础用例，扩展点 EP1 位于 UC10 的写入授权检查。两者分别表达必要复用与条件插入。')
fig_titles=[
 ('02_resources','课程空间与资源'),('03_workbench','学习现场与问答'),
 ('04_agent','智能体与资源生成'),('05_practice','学习实践与反馈'),
 ('06_knowledge','知识组织与治理'),('07_planning','学习规划与运行维护'),
 ('08_evidence','获取限定课程证据'),('09_approval','写入审批与校验保存'),
 ('10_feedback','记录学习反馈')
]
for pos in range(0,len(fig_titles),2):
    pair=fig_titles[pos:pos+2]
    page(f'2.4.{pos//2+1} '+('及'.join(t for _,t in pair)),kicker='需求建模 · 用例分视图')
    for j,(file,name) in enumerate(pair,pos+2):
        fig(root/'tmp/实验2/diagrams'/f'{file}.png',f'图 2-{j}  {name}用例图 [3]',width=14.6,max_h=9.7 if len(pair)>1 else 12)
    if len(pair)==1:
        table(['关系','适用场景'],[
          ('UC09、UC12、UC17、UC21 → UC25','在各自主流程内必需尝试获取范围内证据，可返回空证据及缺口。'),
          ('UC12 → UC26','正式发布前执行类型、结构、来源和保存检查。'),
          ('UC14、UC15、UC16、UC22 → UC27','形成应保存的实际反馈后执行记录及去重。'),
          ('UC11 → UC10（extend）','EP1 尚无针对本次具体写入的有效授权时进入审批。纯读取可直接执行。')
        ],[7,9.8])

def clean(t):
    # Keep the previous report's case semantics and remove list-internal semicolons.
    return re.sub(r'[；;]+','。',t)
# Each branch is classified by its business result, with mixed branches split.
branch={
 1:((1,),(0,)), 2:((0,1,2),(3,)),3:((0,),(1,2)),4:((),(0,1)),
 5:((1,),(0,2)),6:((2,),(0,1)),7:((2,),(0,1)),8:((2,),(0,1)),
 9:((0,1),(2,)),10:((0,1),(2,)),11:((0,1),(2,)),12:((0,1),(2,)),
 13:((),(0,1)),14:((0,2),(1,)),15:((1,),()),16:((),(0,1)),
 17:((0,),(1,2)),18:((0,),(1,2)),19:((0,1),(2,)),20:((0,),(1,2)),
 21:((1,2),(0,)),22:((0,1),()),23:((0,1),(2,)),
 24:((0,1),(2,3)),25:((1,2),(0,)),26:((1,),(0,2)),27:((1,),(0,2))
}
extras={
 4:('学生取消删除时，系统保留原资源。','下载失败时，系统提示重试。'),
 13:('学生请求重新生成时，系统转入 UC12 并保留原件。','渲染失败或超时时，系统保留已保存的结构化内容，并提供独立的导出重试入口。'),
 15:('答案或来源有误时，学生可进入 UC13 编辑内容或标记问题，系统将本轮标记为待核查。系统收到同一反馈时返回已有记录。','保存失败时提示学生重试。'),
 16:('学生可取消尚可终止的任务。查询或重试同一次运行时，系统复用已保存的执行结果与证据。',''),
 22:('系统收到相同提交标识时返回既有反馈。','网络中断时，系统提示按原反馈标识重试。')
}
def case(x):
    num=int(x['id'][2:])
    h('用例名称  '+x['id']+' '+x['name'],3)
    lead('用例简述',clean(x['goal']),True)
    lead('参与者',clean(x['actors'].rstrip('。')+'。'),True)
    lead('标准事件流',' '.join(f'{j}. {clean(s)}' for j,s in enumerate(x['steps'],1)),True)
    inputs=x['inputs'].rstrip('。').replace('；','。如适用，还需提供')
    lead('前置事件流',clean(x['pre']+' '+x['trigger']+' 本次处理所需信息包括'+inputs+'。'),True)
    lead('后置事件流',clean(x['success']),True)
    alternate,exception=branch[num]
    extra_alt,extra_exc=extras.get(num,('',''))
    def sequence(indices,extra):
        items=[re.sub(r'^\d+[a-z]\s+','',x['alts'][i]) for i in indices]
        if extra:items.append(extra)
        return ' '.join(f'{j}. {clean(t)}' for j,t in enumerate(items,1))
    lead('备用事件流',sequence(alternate,extra_alt) or '—',True)
    lead('异常事件流',' '.join(filter(None,[sequence(exception,extra_exc),clean(x['failure'])])),True)
for start in range(0,27,2):
    bundle=cases[start:start+2]
    title='2.5 用例规约 '+('–'.join(x['id'] for x in bundle))
    page(title)
    if not start:
        p('规约通用前置 C1 要求已登录且具备对象权限。C2 固定课程与资料范围，C3 区分长任务状态。G1 保护已保存数据，G2 保证同次反馈去重。恢复时重新校验授权。','Report Compact')
    for x in bundle:case(x)

page('3 领域静态建模',1,'three')
h('3.1 领域对象识别')
p('模型承接实验三，含 40 个具体实体、1 个抽象实体、7 个值对象和 5 个领域服务。实体具有稳定身份，值对象按内容比较，领域服务描述跨对象协调职责。类图分领域展示同一模型，共 73 条结构关系和 16 条跨类约束。')
table(['关系表示','解释'],[
 ('实线及两端数字','普通关联。标在某端的 0..1、1、0..*、1..* 分别表示最多一项、恰一项、任意多项及至少一项。'),
 ('实心菱形','组合。菱形端为整体，例如工作台与绑定。工作台引用的课程共享资料由普通关联表示。'),
 ('空心三角','泛化，指向父类。文件和文件夹继承资源节点的身份及位置语义。'),
 ('虚线箭头','使用依赖，指向所使用的类型。S01–S05 使用实体和值对象履行业务职责。'),
 ('下划线实例名','对象快照中的实例及属性槽，连线表示该时刻已存在的链接。')
],[4.1,12.7])
h('3.2 核心身份和生命周期')
p('同名资料可能发生内容变化，证据定位应保留修订及来源。工作台引用课程资料，删除面板只改变现场。行动提议、审批决定与执行记录分别保存准备做什么、谁允许以及实际发生什么。制品版本与文件载体分别保存内容与交付状态。')
p('课程图谱的概念和先修关系属于课程知识。学习事件、学习者证据和画像条目反映学生的事实及推断。计划版本与步骤反馈分开保存，回滚安排时保留历史反馈和学习事件。')

for i,(title,file,ucs,rels,a,b) in enumerate(views,1):
    page(f'3.3.{i} '+title.replace('、',' ').replace('，',' '),kicker=f'领域静态建模 · 类图 {i:02d}')
    fig(root/'tmp/实验3/diagrams'/f'{file}.png',f'图 3-{i}  {title}类图 [4]',max_h=17.2)
    note(f'{ucs}｜{rels}')
    p(clean(a)); p(clean(b))

page('3.4 跨对象业务服务')
fig(root/'tmp/实验3/diagrams/12_services.png','图 3-12  领域服务及其代表性使用依赖 [4]',max_h=17.25)
p('S01 获取限定证据，S02 协调行动与审批，S03 生成、校验及保存制品，S04 归并学习证据及状态，S05 治理计划版本。图中每项服务显示代表性的依赖。用例与领域类的完整对应见 5.6。')

page('3.5 等待审批的对象快照')
fig(root/'tmp/实验3/diagrams/13_object_approval.png','图 3-13  等待保存练习时的局部对象图 [4]',max_h=16.0)
p('在说明性快照中，课程 ws1 属于 u1。会话 cs1 承载任务 t1，范围只允许讲义 F1，证据集合 ev1 支撑动作提议 p1。提议的内容指纹为 H1。此时尚无审批决定和写入结果，符合 R22、R25 的 0..1。拒绝时 p1 对应制品不会生成。')

page('3.6 计划回滚后的对象快照')
fig(root/'tmp/实验3/diagrams/14_object_rollback.png','图 3-14  回滚后仍可追溯的计划与反馈 [4]',max_h=16.0)
p('在说明性快照中，plan1 拥有 pv1 和 pv2。回滚使有效版本重新指向 pv1。pv2 的步骤 s2 曾收到反馈 fb1，对应事件 le1 和证据 e1。原链接保留，fb1 仍属于 pv2。单次完成可支持近期判断，稳定画像仍须按证据及治理规则形成。')

for i in (0,10,20,30,40):
    group=classes[i:i+10] if i<40 else classes[i:]
    page('3.7 领域类字典 '+group[0]['id']+' 至 '+group[-1]['id'])
    if i==0:note('D 为实体，V 为值对象，S 为业务服务。D03 是抽象资源节点。末行方法名表示分析职责。')
    table(['类型与关键属性','业务职责及规则'],[
      (f"{x['id']} {x['name']}\n"+'、'.join(v.replace(': ',' / ') for v in x['attrs']),clean(x['detail']+' '+x['rule'])+chr(10)+x['ops'])
      for x in group
    ],[5.25,11.55])
for i in range(0,len(relations),15):
    batch=relations[i:i+15]
    page('3.8 结构关系 '+batch[0]['id']+' 至 '+batch[-1]['id'])
    if i==0:note('组合的整体为 A 端，泛化的父类为 B 端。多重性只对相对端计数，泛化无多重性。')
    table(['编号','A 端','B 端','关系语义'],[
       (x['id']+'\n'+{'association':'关联','composition':'组合','generalization':'泛化'}[x['kind']],
        x['a']+' '+C[x['a']]['name']+('\n'+x['am'] if x['am'] else ''),
        x['b']+' '+C[x['b']]['name']+('\n'+x['bm'] if x['bm'] else ''),
        x['name']+'。'+clean(x['rule'])) for x in batch
    ],[1.3,3.45,3.45,8.6])
for i in (0,8):
    page('3.9 跨类约束 '+inv[i]['id']+' 至 '+inv[i+7]['id'])
    table(['编号与主题','不变量','关系依据'],[
     (x['id']+'\n'+x['name'],clean(x['rule']),x['refs']) for x in inv[i:i+8]
    ],[3.15,10.75,2.9])
    if not i:p('跨类约束同时作用于多个对象。例如，普通关联可以说明绑定指向哪个资源，课程归属一致、修订仍有效和审批指纹匹配需要进一步校验。')
    else:p('版本、治理与备份约束进一步进入第 4 章的数据模型。第 5 章用活动分支展示这些条件在运行中的检查时机。')

page('4 数据建模',1,'four')
h('4.1 持久化范围与转换规则')
p('数据模型从第 3 章有持久性要求的实体类提取。凡重新登录、任务恢复、历史回查、进度核验或备份所需的事实均需保存。工作台面板和绑定需要恢复，审批决定及执行结果需要审计，事实反馈需要保留原对象及版本。业务服务、外部客户端和临时推理草稿不形成业务关系实体。')
table(['领域结构','逻辑模型中的表达'],[
 ('稳定身份的实体','使用独立标识；关系的必选与可选由外键空值规则或等价校验表达。'),
 ('带属性的多对多关联','抽取资源绑定、概念来源绑定等关联实体；用组合唯一键防重复。'),
 ('资源节点泛化','同一资源节点关系以 nodeType 区分文件与文件夹。父目录自关联，同课程且无环。'),
 ('值对象及从属历史','布局、来源定位、约束与步骤作为拥有者的结构化值保存；可由版本键和局部键定位。'),
 ('检查点及文件载体','审批等子记录保存于检查点或关联存储；上传与渲染文件保留可检查引用。'),
 ('派生检索及快照','知识片段和词法索引来自原资料。向量索引可重建。备份清单须核对数据库与文件。'),
 ('运维元数据','D39 的配置与诊断进入运行配置或日志。D40、V07 以快照和清单表示，当前 Prisma 未定义独立快照表。')
],[4.55,12.25])
h('模型与实现对应')
p('逻辑 E-R 图用实体框、端点基数与键表达。PK 为主键，FK 为外键，UQ 为唯一键，K 为逻辑键，问号表示可空。实线表示可核对到独立关系的关联，虚线表示嵌入值、业务键或版本族的逻辑关联。各图省略部分重复课程外键，完整归属约束见数据字典与 DR01。')
p('当前可运行包的 Prisma datasource 为 SQLite [8]。已有数据库实验使用 SQL Server 裁剪模型 [7]，其实体识别和关系分析用于交叉核对。图 4-1 至图 4-4 的实现定位以可运行包的 schema 和服务代码为准。')

for i,(title,file,summary,rows) in enumerate(DATA,2):
    page(f'4.{i} '+title.replace('、',' '),kicker='数据建模 · 逻辑 E-R 与数据字典')
    fig(tmp/'figs'/f'{file}.png',f'图 4-{i-1}  {title}逻辑 E-R 图',max_h=9.0)
    p(summary,'Report Compact')
    table(['领域实体或值','已有承载位置','主键、关系与约束'],rows,[3.95,4.6,8.25])

page('4.6 数据一致性')
table(['规则','对应不变量','持久化要求'],[(k+' '+name,ivs,rule) for k,name,ivs,rule in RULES],[3.75,2.45,10.6])
h('主数据与可重建数据',3)
p('恢复边界包括课程业务数据、原始上传、生成结构及需要保留的文件。派生词法或向量索引可根据正确资料重建。核验失败时保留原有效状态及错误记录。资源名称、目录和导出路径均可能变化，长期追踪使用业务身份和版本。')

page('4.7 现有实现与验收边界')
p('下表列出规格与当前可运行包之间直接影响验收的差异。源码核对能确认字段和代码路径，运行时可用性、异常恢复和并发效果以验收记录为准。')
table(['需求与主题','可复核位置 [8]','源码可见行为与待验收边界'],GAPS,[3.6,5.05,8.15])

page('5 系统动态建模',1,'five')
h('5.1 分析视点与主场景')
p('系统顺序图采用黑盒边界，记录学生发出的业务事件及系统可观察的响应。实线箭头表示请求，虚线箭头表示返回。alt 表示互斥分支，opt 表示可选段，方括号为进入条件。图中的消息名称是分析层业务事件，可由页面、异步查询或流式更新实现。')
p('活动图按责任泳道显示跨对象处理。实心圆为开始，靶形圆为结束，圆角框为活动，带名称菱形为判定，无名称菱形为合并，连线上方括号为守卫条件。泳道描述责任，可对应系统内部多个服务。')
table(['主场景阶段','主要用例','观察到的结果'],[
 ('资料进入','UC03 UC05 UC07','资源 F1 保存于课程，索引显示可用性；工作台绑定 F1。'),
 ('证据进入学习','UC09 UC25','问答限定 F1，引用可回查讲义页段。'),
 ('批准并交付','UC10 UC11 UC12 UC26','待审批提议 p1 保存，批准后返回实际练习版本 Q1。'),
 ('练习反馈','UC14 UC27','Q1 的提交 attempt1 形成学习事件 E1，证据保留原版本及来源。'),
 ('规划与复盘','UC21 UC22 UC23','确认计划 V1；调整为 V2，历史反馈可追溯，回滚仍保留其记录。')
],[3.3,4.45,9.05])
p('案例使用说明性对象标识，与 3.5 的待审批快照和 3.6 的回滚快照相互参照。后续活动、状态和验收说明补充典型失败路径，包括权限失效、外部服务不可用、重复提交和版本冲突。')

for id,title,file,ucs,a,refs,b in DYNAMICS:
    page(f'5.2.{int(id[-2:])} '+title,kicker=f'系统动态建模 · {id} · {ucs}')
    fig(tmp/'figs'/f'{file}.png',f'图 5-{int(id[-2:])}  {id} {title}系统顺序图',width=16.8,max_h=17.7)
    p(a)
    p(b)
    note('关联领域类和约束  '+refs)
for i,(id,title,file,ucs,description) in enumerate(ACTIVITIES,8):
    page(f'5.3.{i-7} '+title,kicker=f'系统动态建模 · {id} · {ucs}')
    fig(tmp/'figs'/f'{file}.png',f'图 5-{i}  {id} {title}活动图',width=16.8,max_h=17.9)
    p(description)

page('5.4 关键业务状态与转换')
p('状态以下列业务术语描述。任务结果、制品状态和计划版本具有各自的状态，某一外部步骤成功只更新它实际完成的部分。')
table(['对象','起始与典型转换','守卫条件及失败结果'],[
 ('D07 资料处理任务','待处理 → 处理中 → 可用／部分可用／失败。排队或处理中可请求取消。','发布前检查目标资源、修订与权限。词法可用且向量失败时标部分可用。重试重新绑定仍有效目标，取消保留原件。'),
 ('D14 智能体任务','执行中 → 等待审批 → 执行中 → 已完成／部分完成／失败。执行中也可取消。','授权对象不符则保留待决或失效，拒绝后结束该动作。达预算停止循环，交付取实际核验结果。'),
 ('D15／D16 动作授权','待决定 → 已批准／已拒绝／已失效。批准后可进入已执行或执行失败。','用户、课程、动作、目标、指纹必须一致。动作变化生成新提议；已处理决定重发返回既有结果。'),
 ('D20 制品版本','候选 → 校验 → 已保存或发布失败。已保存内容可待渲染 → 可导出／导出失败。','候选失败可修复重试。结构保存与外部文件生成分别反馈；渲染失败可保留可读结构。'),
 ('D36／D37 计划及步骤','草案 → 有效 → 已被替换；同族历史版本可重新生效。步骤可进行中、受阻、完成或跳过。','确认前草案不替换计划，切换需目标版本有效且当前状态匹配。历史反馈仍属原步骤。')
],[3.5,6.35,6.95])
h('5.5 并发 重试与部分结果',3)
p('审批以动作键、练习与步骤反馈以提交键、版本切换以当前有效版本作为重复或冲突检查条件。重试复用同一业务键。若外部失败发生在正式保存之后，应明确列出已保存结果、待补环节及后续可重试入口。')

dyn_map={
'UC01':'AT01','UC02':'AT01','UC03':'SD01 AD01 AT01','UC04':'AD01 AT01 AT02','UC05':'SD01 AD01 AT02','UC06':'AD01 AT02',
'UC07':'AT01','UC08':'AT01','UC09':'SD02 AT02','UC10':'SD03 AD02 AT03','UC11':'SD03 AD02 AT03','UC12':'SD04 AD03 AT04',
'UC13':'SD04 AD03 AT04','UC14':'SD05 AD04 AT05','UC15':'AD04 AT05','UC16':'AD04 AT05','UC17':'SD02¹ AT06','UC18':'AT06',
'UC19':'AD04 AT05','UC20':'AD04 AT05','UC21':'SD06 AD05 AT06','UC22':'SD06 AD04 AD05 AT06','UC23':'SD06 SD07 AD05 AT06',
'UC24':'AT07','UC25':'SD02 SD04 SD06 AT02','UC26':'SD04 AD03 AT04','UC27':'SD05 SD06 AD04 AT05'
}
for start in (0,14):
    block=trace[start:14 if start==0 else 27]
    page('5.6 需求到验收的追踪 '+block[0]['id']+' 至 '+block[-1]['id'])
    if not start:p('矩阵从功能要求经用例定位核心领域类与动态场景。未单画顺序图的支持用例可依其规约、相关活动或验收场景核查。领域编号保留实验三对应关系。','Report Compact')
    table(['用例','功能需求','核心领域类型 [4]','动态／验收定位'],[
      (x['id']+'\n'+U[x['id']]['name'],' '.join(a[0] for a in REQ if x['id'] in a[2].split()),' '.join(x['classes']),dyn_map[x['id']])
      for x in block
    ],[4.95,3.15,4.65,4.05])
    if start:note('¹ UC17 复用 UC25 的限定证据语义，SD02 取问答场景。图谱业务与验收以 UC17、UC18 及 AT06 为准。')
for i in (0,4):
    page('5.7 验收场景 '+ACCEPT[i][0]+' 至 '+ACCEPT[i+3][0])
    if not i:p('验收以可观察输入、结果和持久化副作用为准。下列用例给出执行条件及判定口径，用于后续测试。','Report Compact')
    table(['场景／需求','输入与操作','通过条件'],[
      (k+'\n'+ids,steps,outcome) for k,ids,steps,outcome in ACCEPT[i:i+4]
    ],[3.7,6.05,7.05])
    if i:
        p('验收材料应保留请求标识、适用版本、可复核结果和异常原因。性能测试保存环境与样本，恢复测试保留文件及引用清单，涉及数据隔离时使用独立测试账户。')

page('参考资料',1,'refs')
refs=[
('[1] 课程资料','《期中要求》第一部分。 《软件系统分析与设计课程实践要求》第2、8页。 《第一周：确定分组及选题》。'),
('[2] 前序需求','《Synapse-Link 实验1 需求分析》，第1–7章。'),
('[3] 前序用例','《Synapse-Link 实验2 用例建模分析》，UC01–UC27 及图1–10。并参照同版用例模型整理文件。'),
('[4] 前序领域模型','《Synapse-Link 实验3 静态领域建模分析》，类图、对象图及类、关系、约束和追踪表。并参照同版领域模型整理文件。'),
('[5] 项目技术文档','Synapse Link 项目组，《Synapse-Link 技术文档》，2026年7月，第1、3、4、5、6、7章。'),
('[6] 项目介绍 PPT','Synapse Link 项目组，《介绍PPT》，第5–10页的空间与资源、第11–18页的生成与智能体、第19–23页的画像与计划。'),
('[7] 数据建模参考','《数据库设计文档 大学生智能学习辅助平台 提交版》，第4–6章，核心实体、ER 关系及关系转换。'),
('[8] 当前项目源码','Synapse-Link-runnable-package，核对下列后端入口及数据结构。路径相对于可运行包。')
]
for a,b in refs:lead(a,b,True)
table(['核对内容','文件及入口'],[
 ('实体、键和存储类型','backend/prisma/schema.prisma；backend/src/controllers/workspaceController.ts'),
 ('资料、索引与媒体','backend/src/services/knowledgeIndexQueueService.ts、knowledgeIndexingService.ts、videoAnalysisService.ts'),
 ('上下文、审批与恢复','backend/src/services/workspaceAgentV2/contextControl.ts、runtime.ts、stateStore.ts'),
 ('生成、评阅与保存','backend/src/routes/studio.ts、backend/src/services/aiStudioService.ts 及 studio/ 下的 studioV2Service.ts、artifactRepository.ts、renderJobService.ts'),
 ('事件、画像与控制','backend/src/services/learningEventCollectionService.ts、learnerStateService.ts、learnerStateGovernanceService.ts'),
 ('计划约束与版本','backend/src/services/planning/kgConstraintProviderService.ts、planGovernanceService.ts；backend/src/services/learningMemoryService.ts；backend/src/routes/learning.ts')
],[4.4,12.4])

d.core_properties.title='软件需求规格说明书'
d.core_properties.subject='Synapse Link 智能学习辅助平台'
d.core_properties.author='朱业鑫'
d.core_properties.keywords='软件需求规格说明书, Synapse Link, 期中大作业'
out=root/'output/docx/2412411001_朱业鑫_需规说明书.docx'
d.save(out)
(tmp/'expected-pages.json').write_text(json.dumps({'toc':toc,'marks':marks,'pages':page_no},ensure_ascii=False,indent=2))
print(out)
print(f'{page_no} planned pages, {len(d.tables)} tables, {len(d.inline_shapes)} figures')
