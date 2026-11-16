from pathlib import Path
from collections import Counter
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import json
ROOT=Path('/Users/zhuyexin/Desktop/软件结构设计分析');TMP=ROOT/'tmp/实验2';cases=json.loads((TMP/'cases.json').read_text());C={x['id']:x for x in cases}
d=Document();sec=d.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.top_margin=Cm(2.1);sec.bottom_margin=Cm(2);sec.left_margin=Cm(2.3);sec.right_margin=Cm(2.3);sec.footer_distance=Cm(.9)
for x in list(sec._sectPr.findall(qn('w:docGrid'))):sec._sectPr.remove(x)
for st in d.styles:
 if st.type==1:
  for n in list(st.element.xpath('.//w:pBdr')):n.getparent().remove(n)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','Caption']:
 st=d.styles[name];st.font.name='Songti SC';st.font.size=Pt(11);st.font.color.rgb=RGBColor(0,0,0);st.font.italic=False
 st.paragraph_format.line_spacing=Pt(18);st.paragraph_format.space_after=Pt(4);st.paragraph_format.widow_control=True
for name,size in [('Title',18),('Subtitle',14),('Heading 1',15),('Heading 2',13),('Heading 3',11)]:
 st=d.styles[name];st.font.size=Pt(size);st.font.bold=True;st.paragraph_format.keep_with_next=True;st.paragraph_format.space_before=Pt(8);st.paragraph_format.space_after=Pt(6)
d.styles['Normal'].paragraph_format.first_line_indent=Pt(22)
def p(text='',style=None,indent=True,size=None,bold=False):
 q=d.add_paragraph(text,style);q.paragraph_format.first_line_indent=Pt(22 if indent and style is None else 0)
 if style is None:q.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
 if size:
  for r in q.runs:r.font.size=Pt(size)
 if bold:
  for r in q.runs:r.bold=True
 return q
def h(t,level=1):return p(t,'Heading '+str(level),False)
def label(title,text):
 q=p('',indent=False);q.add_run(title+'  ').bold=True;q.add_run(text);return q
def page():d.add_page_break()
def table(headers,rows,widths):
 t=d.add_table(rows=1,cols=len(headers));t.autofit=False
 for c,w in zip(t.columns,widths):c.width=Cm(w)
 for i,v in enumerate(headers):t.rows[0].cells[i].text=v
 for row in rows:
  cells=t.add_row().cells
  for i,v in enumerate(row):cells[i].text=str(v)
 for rowi,row in enumerate(t.rows):
  for i,c in enumerate(row.cells):
   c.width=Cm(widths[i]);tcpr=c._tc.get_or_add_tcPr()
   borders=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
   tcpr.append(borders)
   mar=OxmlElement('w:tcMar')
   for edge,val in [('top','65'),('bottom','65'),('left','85'),('right','85')]:
    e=OxmlElement('w:'+edge);e.set(qn('w:w'),val);e.set(qn('w:type'),'dxa');mar.append(e)
   tcpr.append(mar)
   va=OxmlElement('w:vAlign');va.set(qn('w:val'),'center');tcpr.append(va)
   sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E8ECF0' if rowi==0 else ('F7F8F9' if rowi%2==0 else 'FFFFFF'));tcpr.append(sh)
   for q in c.paragraphs:
    q.paragraph_format.first_line_indent=Pt(0);q.paragraph_format.line_spacing=Pt(15);q.paragraph_format.space_after=Pt(0)
    for r in q.runs:r.font.size=Pt(10.5);r.bold=rowi==0
  # Keep a table row intact.
  trpr=row._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
 rep=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(rep)
 return t
def fig(file,caption,width=15.0):
 q=p('',indent=False);q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.space_after=Pt(2);q.paragraph_format.line_spacing=1.0;q.add_run().add_picture(str(TMP/'diagrams'/file),width=Cm(width))
 q.paragraph_format.keep_with_next=True
 q=p(caption,'Caption',False);q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.space_after=Pt(7)
 for r in q.runs:r.font.size=Pt(10)

p('实验二 用例建模分析','Title',False).alignment=WD_ALIGN_PARAGRAPH.CENTER
p('Synapse Link 智能学习辅助平台','Subtitle',False).alignment=WD_ALIGN_PARAGRAPH.CENTER
p('项目选题：基于大模型的个性化资源生成与学习多智能体系统开发',indent=False)
p('承担范围：完整系统',indent=False)
h('一 建模范围与系统分解')
p('本报告承接实验一的完整系统需求，以大学生个人课程学习为业务场景，将资料进入、现场学习、智能体受控行动、学习资源生成、学习反馈与计划调整分解为可核查的用户目标。模型共定义27个用例，其中UC01为常规账户用例，其余26个给出详细规约。需求模型描述应有业务行为，不以某一页面、接口或当前部署服务是否在线代替需求边界。')
p('系统边界为Synapse Link应用及其内部业务处理。Workspace是课程资源、会话和学习数据的长期归属边界；Workbench是引用课程资源的一次任务现场。两者是系统内部业务概念。大模型、检索增强、音视频分析、渲染导出、代码执行和网络资源服务在边界外提供支持。')
h('1.1 自上而下的分解层次',2)
p('第一层为完整平台。第二层按业务职责划分为课程资源、学习现场、智能体与生成、学习实践、知识治理、学习规划和运行维护七个功能域。第三层将各功能域分解为学生或维护人员可以辨认的具体目标；第四层提取多个目标中必需且可复用的证据获取、生成结果校验保存与学习反馈记录。功能域是分析组织方式，不表示必须部署为独立服务。')
table(['功能域','第三层目标范围','用例编号'],[
('课程资源','账户、课程空间、资料导入与组织、解析索引、音视频理解','UC01至UC06'),('学习现场','工作台管理、现场学习与保存、课程及现场问答','UC07至UC09'),('智能体与生成','连续任务、写入审批、资源生成与产物管理','UC10至UC13'),('学习实践','练习、卡片复习、代码实验','UC14至UC16'),('知识治理','图谱构建、概念探索、画像查看、记忆治理','UC17至UC20'),('学习规划','计划生成、执行反馈、修订回滚','UC21至UC23'),('运行维护','能力检查、配置与备份恢复','UC24'),('公共包含行为','课程证据、生成结果校验保存、学习反馈','UC25至UC27')],[2.4,10.2,3.8])
page();h('二 行为者与边界划分')
p('行为者表示与系统交互的外部角色，而非团队成员数量。一名项目负责人可以兼任学生与维护人员，两者的业务权限和目标仍须区分。外部服务均为支持行为者，不独立发起学生的学习目标。')
table(['编号与行为者','职责及交互范围'],[
('A1 学生','主要行为者。管理本人课程、资料与学习现场，提出问答和行动目标，确认审批，使用学习资源并治理画像和计划。'),('A2 维护人员','主要行为者。承担部署能力检查、配置及数据备份恢复职责，仅对应UC24，不据此开放学生对部署配置的访问权。'),('A3 大模型服务','支持行为者。提供回答、内容生成、图谱候选、计划建议等推理结果；有需要时参与评阅、摘要和计划解释。'),('A4 检索增强服务','支持行为者。提供向量索引、检索或重排序等外部能力；系统内部仍负责范围过滤、词法检索、证据定位与降级说明。'),('A5 音视频分析服务','支持行为者。提供转写、关键帧或媒体内容分析；系统负责业务任务状态、结果保留与定位。'),('A6 渲染导出服务','支持行为者。按产物类型提供课件或其他制品的外部渲染；简单文本预览与下载不必调用该服务。'),('A7 代码执行服务','支持行为者。在受限环境编译、运行或测试学生代码，返回实际输出、错误和超时。'),('A8 网络资源服务','支持行为者。提供网络候选内容或网页正文；是否进入课程资料库仍由学生授权决定。')],[3.9,12.5])
h('2.1 不单列为外部行为者的对象',2)
p('主控智能体、检索智能体、生成器和画像服务属于系统内部协作能力；数据库、文件树、知识片段、工作台与任务队列属于内部对象或机制。它们不因技术上有独立名称就成为用例图中的外部行为者。浏览器与前端界面是交互通道，教师、教务人员和独立评委未在实验一中提出业务目标，因此本次不扩展为系统角色。')
h('2.2 外部服务与运行维护的关联',2)
p('图中仅绘制学习业务的直接支持关联。UC24按被检查或配置的目标与A3至A7等能力服务交互；相应范围在其规约中说明。检索增强服务对证据获取的关联集中绘于图8，避免各分视图重复展开同一公共行为。')
page();h('三 用例目录')
p('编号在分视图、关系说明、详细规约和需求追踪中保持一致。目录中的“公共”表示被包含的子功能，并不要求学生单独发起。用例图是同一模型的不同投影，不表示若干互不相干的系统。')
for start,end in [(0,14),(14,27)]:
 if start:page();h('3.1 用例目录续',2)
 table(['编号','用例名称','所属功能域','形式'],[(x['id'],x['name'],x['module'],'简述' if x['id']=='UC01' else '公共详细规约' if int(x['id'][2:])>=25 else '详细规约') for x in cases[start:end]],[1.6,6.1,5.6,3.1])
 if not start:p('常规账户用例UC01给出简述；复杂业务均描述触发、数据输入、前置条件、主流程、替代或异常流程、成功后置条件和最小保证。',size=10.5)
page();h('四 用例关系与建模约定')
h('4.1 图符和关系语义',2)
table(['表示','含义与本模型的使用方式'],[
('人形符号','边界外的行为者，包括用户角色与外部能力服务。'),('椭圆与系统矩形','椭圆为用例，矩形为Synapse Link系统边界。用例位于边界内，行为者位于边界外。'),('无箭头实线','行为者与用例的通信关联，不表示步骤先后或数据流方向。'),('虚线开口箭头 include','箭头从包含用例指向被包含用例。每次执行到相应步骤都要履行被复用的行为，但该行为允许返回无结果或失败。'),('虚线开口箭头 extend','箭头从扩展用例指向基础用例。仅当扩展条件满足时，在明确扩展点插入该行为。')],[4.6,11.8])
p('本模型未设置缺乏稳定替代语义的行为者继承或用例泛化。资料先导入再问答、图谱辅助计划等先后或数据依赖，不能直接画成include。登录和权限检查作为通用前置条件与约束表达，避免每个业务用例重复包含“登录”。')
h('4.2 包含关系清单',2)
table(['包含方','被包含方','必须履行的复用行为'],[
('UC09 UC12 UC17 UC21','UC25','按本次授权范围尝试获取证据，并返回结果、缺口或降级信息。'),('UC12','UC26','对候选生成内容进行结构与来源校验，保存并返回真实资源引用。'),('UC14 UC15 UC16 UC22','UC27','在形成应保存的实际反馈后执行记录流程，避免同次提交重复计数。')],[5.1,2.7,8.6])
h('4.3 审批扩展关系',2)
p('UC11审批智能体写入动作以extend关系指向UC10执行智能体学习任务。基础用例的扩展点EP1是主流程第3步“即将执行有副作用动作时的授权检查”；扩展条件为该具体写入、覆盖、导入或正式生成保存动作尚无有效授权。纯读取任务不触发扩展；条件一旦成立，则写入必须等待有效决定。')
p('UC11返回批准执行结果后，UC10才能继续根据观察决定下一步；拒绝时不执行该动作。学生在AI Studio对已展示参数直接点击生成，可构成UC12该次保存授权，但不等于对智能体未来增加的动作永久授权。')
page();h('五 用例图')
p('图1为全系统代表性目标总览，两处同名学生是同一角色的重复表示，以减少跨图连线。图2至图7列出各功能域完整业务用例及主要直接关联，图8至图10集中表达公共包含与审批扩展关系。完整用例集合取各分视图的并集；总览不替代目录及详细规约。')
fig('01_overview.png','图1 全系统主要用户目标总览',16)
p('用例图中的关联均为无箭头实线。读取、反馈记录等复用用例在后续关系视图中单列；分图中的垂直排布只是为了阅读，不代表业务执行顺序。',size=10.5)
for title,first,second in [
 ('5.1 课程资源与学习现场','02_resources','03_workbench'),
 ('5.2 智能体资源生成与学习实践','04_agent','05_practice'),
 ('5.3 知识治理与学习规划','06_knowledge','07_planning'),
 ('5.4 包含与扩展关系','08_evidence','09_approval')]:
 page();h(title,2)
 captions={'02_resources':'图2 课程空间与资源用例图','03_workbench':'图3 学习现场与问答用例图','04_agent':'图4 智能体与学习资源用例图','05_practice':'图5 学习实践与反馈用例图','06_knowledge':'图6 知识组织与学习治理用例图','07_planning':'图7 学习规划与运行维护用例图','08_evidence':'图8 获取限定范围课程证据的包含关系','09_approval':'图9 审批扩展与生成结果保存关系'}
 fig(first+'.png',captions[first],14.5);fig(second+'.png',captions[second],14.5)
page();h('5.5 学习反馈包含关系与公共规约',2)
fig('10_feedback.png','图10 记录学习反馈的包含关系',15)
h('5.6 通用前置条件与最小保证',2)
label('C1 访问边界','用户已登录，对目标课程、资源、会话或工作台拥有相应访问权；涉及写入时，还须拥有相应修改权限。恢复中断任务时重新校验。')
label('C2 范围与授权','调用过程固定账户、课程和允许使用的资料范围；用户显式范围优先于自动扩展。待审批动作在决定前不得执行。')
label('C3 错误与状态','长任务返回可查询状态，错误说明阶段与可重试范围；成功、失败、部分可用、等待审批和取消不得混淆。')
label('G1 数据最小保证','外部能力失败不破坏已保存数据；不能在失败或取消时承诺不存在的文件、评分或学习结果。')
label('G2 反馈最小保证','同次反馈的重试不得重复累计。明确停用或删除的信息不再作为有效个性化依据，冻结与停用分别处理。')
p('以下规约在写明C1时使用上述定义；C2、C3、G1与G2按适用范围共同约束所有业务流程。替代流程编号对应主流程进入位置；失败可以以明确的部分完成状态结束，不要求把已发生的真实学习事实回滚为未发生。',size=10.5)
# UC01 is intentionally brief; all nontrivial use cases have full specifications.
page();h('六 用例规约')
x=C['UC01'];h('6.1 '+x['id']+' '+x['name'],2)
for k,t in [('目标','goal'),('行为者','actors'),('触发','trigger'),('前置条件','pre')]:label(k,x[t])
label('基本过程','；'.join(a.rstrip('。；') for a in x['steps'])+'。')
label('异常与保证','；'.join(a.rstrip('。；') for a in x['alts'])+'。'+x['failure'])
label('结束状态',x['success']);label('业务边界',x['rules']);label('需求来源',x['source'])
h('6.2 详细规约阅读约定',2)
p('UC02至UC27按一例一页组织，便于在后续领域建模、顺序图和验收设计中直接引用。各规约中“系统”指完整应用；外部服务返回候选结果或执行反馈，系统仍承担权限、任务状态和数据一致性责任。主流程描述一次成功或有效返回的交互路径，菜单中的可选管理动作在替代分支中说明。')
p('优先级方面，课程资源、学习现场、问答、智能体受控执行、资源生成及学习反馈为核心功能；知识治理与学习规划构成个性化闭环；UC24提供运行支撑。用例的重要性不改变其授权要求，外部能力暂时不可用时也必须履行最小保证。')
for n,x in enumerate(cases[1:],2):
 page();h(f'6.{n+1} '+x['id']+' '+x['name'],2)
 label('目标',x['goal']);label('行为者',x['actors']);label('触发',x['trigger']);label('前置条件',x['pre']);label('输入',x['inputs'])
 p('主成功流程',indent=False,bold=True)
 for j,step in enumerate(x['steps'],1):p(f'{j}．{step}',indent=False)
 p('替代与异常流程',indent=False,bold=True)
 for a in x['alts']:p(a,indent=False)
 label('成功后置条件',x['success']);label('最小保证',x['failure']);label('业务规则',x['rules']);label('用例关系',x['relations']);label('需求来源',x['source'])
page();h('七 资源生成类型的具体约束')
p('UC12使用同一生成、校验和保存主流程。以下七类输出是该用例的参数化变体，不额外画成七个必须同时执行的用例。每次只履行本次选定类型的约束；交互评阅、代码运行和后续导出分别由UC14、UC16和UC13完成。')
table(['生成类型','输入与内容要求','可检查结果'],[
('学习笔记','指定资料、目标主题与详细程度；组织概念、解释、重点和来源。','层级清楚，来源可定位；资料未支持的补充说明可辨认。'),('思维导图','指定中心主题与来源范围；组织分支及节点关系。','节点、层级及关系可展示，主题没有脱离指定范围。'),('练习题','明确题型、数量、难度与知识范围；提供题目、答案和解析。','数量题型符合确认参数，客观题答案与选项一致，缺失字段不能发布。'),('记忆卡片','指定知识范围与复习目标；分别提供问题面、答案面、解释和来源。','支持逐张翻面及后续反馈，问题与答案相互对应。'),('代码实验','明确语言与目标；提供题意、代码、输入输出、用例与验收标准。','代码区域可编辑；运行由UC16请求沙箱，不在主业务进程执行。'),('演示课件','指定教学主题、资料与讲解要求；组织页面、标题、要点和来源。','可按页预览；导出支持格式，渲染失败与内容保存状态分开。'),('交互式讲解','指定概念或算法；提供解释、状态变化与交互操作。','能按步骤或交互观察过程，展示与解释一致，执行环境受限。')],[2.6,7.4,6.4])
h('7.1 共用失败处理',2)
p('参数冲突在生成前指出；证据不足不得虚构教材结论；结构校验失败不得以“生成完成”掩盖。若结构化内容已保存而外部渲染或导出失败，保留内容及可重试环节，不重复覆盖原文件。用户的显式目标和治理后的有效画像优先于历史推断。')
page();h('八 需求追踪与一致性检查')
p('实验一未逐条赋予需求编号，因此本报告采用原章节号作为来源定位。下表是需求主题与用例的追踪，不改变实验一原文。公共用例列入多个主题是行为复用，不表示重复开发。')
table(['实验一来源','需求主题','对应用例'],[
('2.1','账户、课程空间与隔离','UC01 UC02；所有业务受C1约束'),('2.2','导入、目录组织、来源和索引状态','UC03 UC04 UC05 UC25'),('2.3','文档与音视频理解、部分结果保留','UC05 UC06'),('3.1','工作台、面板、编辑保存与范围','UC07 UC08 UC09'),('3.2','课程问答、历史追问和证据引用','UC09 UC25'),('4.1及4.2','任务持续执行、审批与恢复','UC10 UC11'),('4.3及4.4','多形态生成、校验、版本和导出','UC12 UC13 UC26；类型约束见第七章'),('4.3及5.2','练习、卡片与代码结果回流','UC14 UC15 UC16 UC27'),('5.1','知识图谱、概念来源与标签','UC17 UC18 UC25'),('5.2','画像、证据、记忆与治理','UC19 UC20 UC27'),('5.3','规划、进度、修订与回滚','UC21 UC22 UC23 UC25 UC27'),('6.1至6.4','性能、安全、可靠性与可维护性','C1至C3、G1至G2；UC24；各用例异常及保证'),('第七章','跨模块学习闭环','UC03 UC05 UC07 UC09 UC10 UC12 UC14 UC21 UC22 UC23')],[2.3,6.7,7.4])
h('8.1 非功能要求的承接',2)
p('常规操作的响应目标、长任务受理与状态查询要求沿用实验一，不另画成“性能”“安全”等椭圆。权限、范围、幂等、超时、取消和部分结果保护已落实到通用约束及各用例分支。维护用例描述支撑目标，不代表学生拥有部署管理权限。')
page();h('九 跨用例场景核查')
h('9.1 基于课程讲义完成图遍历复习',2)
p('学生通过UC02进入数据结构课程，经UC03导入讲义，再通过UC05查看解析和索引状态。资料未就绪时，问答和生成必须说明证据缺口。学生经UC07建立图遍历复习工作台，通过UC08阅读并保存笔记。UC09可以基于UC25返回的来源片段解释DFS与BFS的区别。')
p('学生向UC10提出“根据这份讲义生成练习并保存到当前课程”的目标。任务按实际需要读取和分析资料，不要求调用所有内部专业能力。到EP1发现该写入尚未获得有效授权时，UC11插入审批。学生批准后，执行流程转交UC12，使用UC25获得限定范围证据，并由UC26检查和保存练习；交付以真实资源引用为准。')
p('学生通过UC14作答，UC27记录实际反馈。UC19展示有来源的近期状态，UC20允许学生纠正不准确判断。学生请求生成计划时，UC21综合资料、图谱和有效状态形成可解释路线；UC22记录执行进度，新的时间约束或反馈可促使学生经UC23修订计划。后续步骤之间存在业务衔接，不因此一律建立include关系。')
h('9.2 必须覆盖的反向场景',2)
label('拒绝审批','UC11拒绝后，未获批准的文件或练习不得写入；UC10说明取消结果，不能报告已生成。')
label('证据不足','UC25返回缺口；UC09说明依据限制，UC12不伪装基于完整讲义生成，UC21标记资料缺口。')
label('外部服务失效','媒体、检索、模型、渲染或沙箱失败时，各用例返回对应阶段状态；原始资料和已保存学习内容继续受保护。')
label('重复反馈','UC14、UC15、UC16或UC22重发同次提交，UC27返回原记录；新一轮真实学习尝试才形成新事件。')
label('计划回滚','UC23改变有效计划版本，但不抹除已经发生的作答或学习反馈，也不将旧步骤完成状态无条件套用给新任务。')
h('参考资料',2)
p('［1］Synapse Link 实验一需求分析文字描述．完整系统需求稿。',indent=False,size=10.5)
p('［2］软件系统分析与设计课程实践要求；实验2要求．课程材料。',indent=False,size=10.5)
p('［3］Synapse-Link 技术文档．2026年7月．第1章、第3章、第4章、第5章。',indent=False,size=10.5)
p('［4］Synapse Link 介绍PPT；Synapse-Link-runnable-package 项目源码与运行说明。',indent=False,size=10.5)
# Direct installed fonts prevent missing CJK glyphs in the renderer.
for q in d.paragraphs:
 pp=q._p.get_or_add_pPr();snap=OxmlElement('w:snapToGrid');snap.set(qn('w:val'),'0');pp.append(snap)
 heading=q.style.name in ['Title','Subtitle','Heading 1','Heading 2','Heading 3']
 for r in q.runs:
  face='Heiti SC' if heading else 'Songti SC';r.font.name=face;r.font.color.rgb=RGBColor(0,0,0);r.font.italic=False
  rf=r._element.get_or_add_rPr().get_or_add_rFonts()
  for k in list(rf.attrib):del rf.attrib[k]
  for a in ['ascii','hAnsi','eastAsia','cs']:rf.set(qn('w:'+a),face)
for t in d.tables:
 for row in t.rows:
  for cell in row.cells:
   for q in cell.paragraphs:
    q._p.get_or_add_pPr().append(E:=OxmlElement('w:snapToGrid'));E.set(qn('w:val'),'0')
    for r in q.runs:
     r.font.name='Songti SC';r.font.color.rgb=RGBColor(0,0,0)
     rf=r._element.get_or_add_rPr().get_or_add_rFonts()
     for a in ['ascii','hAnsi','eastAsia','cs']:rf.set(qn('w:'+a),'Songti SC')
f=sec.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER;f.paragraph_format.first_line_indent=Pt(0)
f.add_run('第 ');fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');f._p.append(fld);f.add_run(' 页')
for r in f.runs:
 r.font.name='Songti SC';r.font.size=Pt(10);r._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'Songti SC')
d.core_properties.title='实验二 用例建模分析';d.core_properties.subject='Synapse Link 完整系统';d.core_properties.author=''
out=ROOT/'output/docx/Synapse-Link_实验2_用例建模分析.docx';d.save(out)
print(out);print('paragraphs',len(d.paragraphs),'tables',len(d.tables),'figures',len(d.inline_shapes))
