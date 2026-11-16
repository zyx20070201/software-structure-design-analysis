from pathlib import Path
from collections import OrderedDict
import json
import re

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from spec import *
from draw import OUT as FIGURES

HEAD='Heiti SC'
BODY='Songti SC'
LATIN='Arial'
NAVY='193553'
TEXT='253345'
MUTED='4A6179'
TEAL='006D70'
WIDTH=16.8
LABELS={'用例名称','用例简述','参与者','正常事件流','前置事件流','后置事件流','备选事件流','异常事件流'}
CHAPTERS=[
'1  需求概述',
'2  用例建模与规约',
'3  领域静态建模',
'4  持久化数据建模',
'5  系统动态建模',
'6  验收与需求追踪',
'参考资料',
]

def ox(tag,**attrs):
    node=OxmlElement('w:'+tag)
    for k,v in attrs.items():
        node.set(qn('w:'+k),str(v))
    return node

def font(item, east=BODY, size=None, color=TEXT, bold=False):
    item.font.name=LATIN
    item.font.color.rgb=RGBColor.from_string(color)
    item.font.bold=bold
    if size is not None:
        item.font.size=Pt(size)
    rfonts=item._element.get_or_add_rPr().get_or_add_rFonts()
    rfonts.attrib.clear()
    for tag in ('ascii','hAnsi','cs'):
        rfonts.set(qn('w:'+tag),LATIN)
    rfonts.set(qn('w:eastAsia'),east)

def clean(s):
    return s.replace('；','。').strip()

class Report:
    def __init__(self,key):
        self.key=key
        self.work=key=='work'
        self.student,self.name,self.scope=PEOPLE[key]
        self.prefix='W' if self.work else 'P'
        self.other=PEOPLE['profile' if self.work else 'work']
        self.d=Document()
        self.sec=self.d.sections[0]
        self.sec.page_width=Cm(21); self.sec.page_height=Cm(29.7)
        self.sec.left_margin=Cm(2.1); self.sec.right_margin=Cm(2.1)
        self.sec.top_margin=Cm(2.15); self.sec.bottom_margin=Cm(1.9)
        self.sec.header_distance=Cm(0.95); self.sec.footer_distance=Cm(.86)
        self.sec.different_first_page_header_footer=True
        for grid in self.sec._sectPr.findall(qn('w:docGrid')):
            self.sec._sectPr.remove(grid)
        self.fig_no=0
        self.tables=0
        self.init_styles()
        self.init_margins()
        given=ROOT/'output/docx'/f'{self.student}_{self.name}_实验2.docx'
        self.cases,self.actors,self.catalog=read_cases(given)
        self.fr=WORK_FR if self.work else PROFILE_FR
        self.fr_by_case={}
        for number,_,ids,_,_ in self.fr:
            for x in ids.split():
                self.fr_by_case.setdefault('UC'+x,[]).append(self.code('FR',number))
        assert set(self.cases)==set(self.catalog)==set(self.fr_by_case), (key,set(self.cases)^set(self.fr_by_case))

    def code(self,family,no):
        return f'{self.prefix}-{family}{no:02}'

    def init_styles(self):
        for label,east,size,line,after,before,bold,color in [
            ('Normal',BODY,11,17,6,0,False,TEXT),
            ('Title',HEAD,31,41,9,0,True,NAVY),
            ('Heading 1',HEAD,21,30,12,0,True,NAVY),
            ('Heading 2',HEAD,14,21,6,9,True,NAVY),
            ('Heading 3',HEAD,11.5,18,5,6,True,TEAL),
            ('Compact',BODY,10.5,15.5,5,0,False,TEXT),
            ('Case Detail',BODY,10,13.7,1.8,0,False,TEXT),
            ('Table Body',BODY,10,14.5,0,0,False,TEXT),
            ('Table Header',HEAD,9.7,14.5,0,0,True,NAVY),
            ('Figure Label',HEAD,10,15,8,4,False,MUTED),
            ('Small',HEAD,9.5,14,5,0,False,MUTED),
            ('Running',HEAD,8.5,12,0,0,False,MUTED),
            ('Contents Row',HEAD,11,19,7,0,False,NAVY),
        ]:
            styles=self.d.styles
            st=styles[label] if label in styles else styles.add_style(label,WD_STYLE_TYPE.PARAGRAPH)
            font(st,east,size,color,bold)
            pf=st.paragraph_format
            pf.line_spacing=Pt(line); pf.space_before=Pt(before); pf.space_after=Pt(after)
            pf.widow_control=True
            pf.keep_with_next=label.startswith('Heading') or label=='Title'
            pf.first_line_indent=Pt(22 if label=='Normal' else 0)
            for border in st.element.xpath('.//w:pBdr'):
                border.getparent().remove(border)
        for heading in ['Heading 1','Heading 2','Heading 3']:
            self.d.styles[heading].next_paragraph_style=self.d.styles['Normal']

    def init_margins(self):
        head=self.sec.header.paragraphs[0]
        head.style='Running'
        head.paragraph_format.tab_stops.add_tab_stop(Cm(WIDTH),WD_TAB_ALIGNMENT.RIGHT)
        head.add_run('Synapse Link  /  软件需求规格说明书\t'+self.scope)
        foot=self.sec.footer.paragraphs[0]
        foot.style='Running'
        foot.paragraph_format.tab_stops.add_tab_stop(Cm(WIDTH),WD_TAB_ALIGNMENT.RIGHT)
        foot.add_run(self.student+'  '+self.name+'\t')
        foot._p.append(ox('fldSimple',instr='PAGE'))

    def p(self,s='',style=None,keep=False):
        p=self.d.add_paragraph(clean(s),style)
        if keep:
            p.paragraph_format.keep_with_next=True
        return p

    def h(self,s,level=2,new=False):
        p=self.p(s,f'Heading {level}')
        p.paragraph_format.page_break_before=new
        return p

    def tag(self,label,s,style='Compact',keep=False):
        p=self.p('',style,keep)
        font(p.add_run(label+'　'),HEAD,color=NAVY,bold=True)
        p.add_run(clean(s))
        return p

    def chapter(self,n):
        h=self.h(CHAPTERS[n-1],1,True)
        h._p.insert(1,ox('bookmarkStart',id=n,name=f'chapter{n}'))
        h._p.append(ox('bookmarkEnd',id=n))

    def table(self,title,headers,rows,w,emphasize=None,compact=False):
        self.tables+=1
        self.p(f'表 {self.tables}　{title}','Small',True)
        assert abs(sum(w)-WIDTH)<.02
        t=self.d.add_table(rows=1,cols=len(headers))
        t.alignment=WD_TABLE_ALIGNMENT.CENTER
        t.autofit=False
        borders=ox('tblBorders')
        for k in ('top','bottom','insideH'):
            borders.append(ox(k,val='single',sz='6',color='DCE6EF'))
        for k in ('left','right','insideV'):
            borders.append(ox(k,val='nil'))
        tp=t._tbl.tblPr
        tp.append(borders)
        margin=ox('tblCellMar')
        for loc,v in [('top',40 if compact else 65),('bottom',40 if compact else 65),('left',86),('right',86)]:
            margin.append(ox(loc,w=v,type='dxa'))
        tp.append(margin)
        for col,cm in zip(t.columns,w):
            col.width=Cm(cm)
        for i,data in enumerate([headers,*rows]):
            row=t.add_row() if i else t.rows[0]
            trp=row._tr.get_or_add_trPr()
            trp.append(ox('cantSplit'))
            if i==0:
                trp.append(ox('tblHeader'))
            for j,(cell,width,value) in enumerate(zip(row.cells,w,data,strict=True)):
                cell.width=Cm(width)
                cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                cell._tc.get_or_add_tcPr().append(ox('shd',fill='E5EEF7' if i==0 else 'F3F7FB' if i%2==0 else 'FFFFFF'))
                p=cell.paragraphs[0]
                p.style='Table Header' if i==0 else 'Table Body'
                value=clean(str(value))
                if i>0 and j==emphasize:
                    title,rest=value.split('\n',1)
                    font(p.add_run(title),HEAD,10,NAVY,True)
                    p.add_run('　'+rest)
                else:
                    p.add_run(value)
                if compact:
                    p.paragraph_format.line_spacing=Pt(13)
                if i==0:
                    p.paragraph_format.keep_with_next=True
        gap=self.p('','Small')
        gap.paragraph_format.line_spacing=Pt(3)
        gap.paragraph_format.space_after=Pt(1)

    def figure(self,filename,caption,width=WIDTH,description=None):
        self.fig_no+=1
        q=self.p('','Compact',True)
        q.alignment=WD_ALIGN_PARAGRAPH.CENTER
        pf=q.paragraph_format
        pf.space_before=Pt(0); pf.space_after=Pt(0); pf.line_spacing=1.0
        picture=q.add_run().add_picture(str(FIGURES/(filename+'.png')),width=Cm(width))
        picture._inline.docPr.set('descr',description or caption)
        q=self.p(f'图 {self.fig_no}　{caption}','Figure Label')
        q.alignment=WD_ALIGN_PARAGRAPH.CENTER

    def cover(self):
        self.p('软件系统分析与设计  /  课程期中作业','Small').paragraph_format.space_before=Pt(58)
        self.p('软件需求规格说明书','Title')
        p=self.p('Synapse Link 智能学习辅助平台','Heading 2')
        font(p.runs[0],HEAD,18,NAVY,True)
        self.p(self.scope+'子系统','Heading 2').paragraph_format.space_after=Pt(41)
        self.tag('学生',self.name+'　'+self.student)
        self.tag('同组成员',self.other[1]+'　'+self.other[0])
        self.tag('编制日期','2026 年 11 月 15 日')
        self.h('子系统摘要').paragraph_format.space_before=Pt(48)
        self.p(
            '本子系统组织课程资料与学习现场，向学生交付有依据的问答、经授权的智能体任务和可复用的学习制品。练习、卡片复习和代码实验形成可追溯记录，供画像侧接收；学生也可从计划返回课程资源继续学习。'
            if self.work else
            '本子系统接收学习事实并判定证据，维护学生可查验、可纠正的画像与记忆。规划依据课程资料、先修关系、有效画像和明确约束提出分步安排；计划修订或回滚保留当时的执行记录。'
        )

    def contents(self,pages):
        self.h('目录',1,True)
        for i,t in enumerate(CHAPTERS,1):
            p=self.p('','Contents Row')
            p.paragraph_format.tab_stops.add_tab_stop(Cm(WIDTH),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
            link=ox('hyperlink',anchor=f'chapter{i}',history='1')
            run=ox('r'); tx=ox('t'); tx.text=t
            run.append(tx); link.append(run); p._p.append(link)
            p.add_run('\t'+str(pages.get(t,'—')))
        self.h('阅读线索').paragraph_format.space_before=Pt(24)
        self.p('以数据结构课程的“广度优先遍历复习”为贯穿场景。第 1 章定义两侧分工和信息交付，第 2 章给出各自的可操作目标。第 3、4 章区分领域责任与数据持久化，第 5、6 章将正常路径、失败恢复和验收结果对应起来。')
        self.p('UC、D、V、S、R、I 沿用实验二、三的编号。W 表示工作台侧规格，P 表示画像与规划侧规格。FR、NFR、AT 分别标识功能需求、质量要求和验收场景。','Small')

    def requirements(self):
        self.chapter(1)
        self.h('1.1  使用情境与责任边界')
        if self.work:
            self.p('学生在课程空间内整理讲义和代码，在工作台中保存一次复习或实验的资料范围、面板布局和进度。例如，学生导入数据结构讲义，限定资料提问，核对回答的原文位置，随后生成并完成广度优先遍历练习。工作台负责保存练习版本及实际结果，课程资料与该次学习现场可供后续复习。')
            self.p('朱业鑫负责课程空间、资料加工、工作台、问答、智能体、资源生成、学习实践、课程图谱和相关运行维护。于子强负责学习证据、画像与记忆、学习计划及其执行反馈。平台服务于个人学习，教务管理、正式成绩及教师授课管理在本项目范围之外。')
        else:
            self.p('学生完成广度优先遍历练习后，希望知道某次失误能否说明自己需要补习，以及有限复习时间应如何安排。系统须把实际作答、推断与学生确认的结论逐层关联，展示队列是遍历的前置概念，并使学生可从计划回到原讲义和练习。')
            self.p('于子强负责记录接收、证据判定、画像与记忆治理、计划生成、步骤反馈及版本管理。朱业鑫负责工作台内的资料、课程图谱与原始学习活动。规划侧消费已保存事实及授权课程证据；课程资源可用性和原始实践结果由工作台维护。')
        self.figure('boundary','平台分工与核心协作路径',width=16.2)
        self.table('跨子系统交接约定',['协作','来源与目标','传递数据','接收及失败处理'],HANDOFF,[2.0,3.15,5.75,5.9])

        self.h('1.2  功能需求',new=True)
        rows=[]
        for no,name,ids,source,text in self.fr:
            ucs='、'.join('UC'+x for x in ids.split())
            rows.append((self.code('FR',no),name+'\n'+text,ucs+'\n实验一 '+source))
        self.table('子系统功能需求',['编号','系统行为及约束','用例和来源'],rows,[2.18,11.25,3.37],emphasize=1,compact=True)
        if self.work:
            self.h('1.3  各类制品的交付约束')
            self.table('生成参数与可用判据',['类型','确认参数','交付检查'],old.TYPES,[2.8,5.1,8.9])
        self.h('1.4  非功能与质量要求' if self.work else '1.3  非功能与质量要求')
        self.table('质量要求及验证口径',['编号','质量属性','应满足的条件'],[
            (f'{self.prefix}-{i}',title,content) for i,title,content in NFR[self.key]
        ],[2.5,2.8,11.5],compact=True)
        self.p('常规操作分项计时。测试记录包括设备、网络、数据量和测试样本；长任务记录请求到达至受理或明确拒绝的用时。阈值为验收目标。','Small')

    def use_cases(self):
        self.chapter(2)
        self.h('2.1  功能分解与行为者')
        if self.work:
            group=uc.WORK_GROUPS
            self.p('按学生业务目标分解功能。学生负责学习操作并决定有副作用的写入，维护人员管理运行能力。智能体及资料范围由系统管理；大模型、检索、媒体、渲染、执行和网络服务按对应目标参与。')
        else:
            group=uc.PROFILE_GROUPS
            self.p('学生查看和控制画像、确认所需安排并反馈进度。工作台对于本子系统是事实来源与课程证据提供者。规划侧内部提交的步骤反馈复用 UC29 接收过程。')
        self.table('功能域与用例覆盖',['功能域','系统责任','用例'],[(n,g,'、'.join(f'UC{i:02}' for i in u)) for n,u,g in group],[4.25,6.7,5.85])
        self.table('参与者与交互范围',['参与者','交互范围'],self.actors,[5.15,11.65])
        self.h('2.2  用例关系',new=True)
        self.p('椭圆表示用例，矩形表示建模边界，实线表示参与关系。包含箭头指向复用行为，扩展箭头指向基础行为。通用前置条件 C1 要求已登录且对当前课程及目标具备对应权限。')
        if self.work:
            self.figure('uc_work','问答、生成和图谱复用课程证据')
            self.figure('uc_agent','写入审批扩展与生成校验')
            self.tag('证据复用','UC09、UC12 和 UC17 在需要取证的正常路径调用 UC25，允许返回空证据和缺口。规划 UC21 也复用同一能力。')
            self.tag('受控写入','UC11 在 UC10 的写入前检查点 EP1、缺少针对具体动作的有效授权时触发。UC12 的 UC26 校验负责确认结构与来源及正式保存结果。')
            self.tag('事实保存','UC14、UC15、UC16 在获得实际结果后分别包含 UC27。事实保存后经业务记录交付 UC29，处理延迟不影响原事实回查。UC28 接收规划入口，学生可返回原步骤。')
        else:
            self.figure('uc_profile','学习记录接收、画像查询与治理')
            self.figure('uc_plan','计划管理与课程证据复用')
            self.tag('证据复用','UC21 包含 UC25 获取工作台课程证据。先修关系及资料失效状态随授权结果回传。')
            self.tag('事件和入口','UC22 保存反馈后交付 UC29。打开推荐目标时按需调用工作台 UC28，访问成功或失败均可回到原步骤。')
        self.h('2.3  用例规约',new=True)
        self.p('规约按实验二 [3] 的用例编号组织，说明触发、正常交互、完成状态、备选路径与失败保证。跨子系统标识及来源语义见表 1。','Compact')
        for k,(name,fields) in self.cases.items():
            self.h(k+'　'+name,3)
            for label in ('用例简述','参与者','前置事件流','正常事件流','备选事件流','异常事件流','后置事件流'):
                self.tag(label,' '.join(fields[label]),'Case Detail',keep=True)
            self.tag('追溯','、'.join(self.fr_by_case[k]),'Case Detail')
    
    def static(self):
        self.chapter(3)
        self.h('3.1  从业务过程识别对象')
        self.p('从用例的输入、业务决定和后置状态提取对象，沿用实验三 [4] 的类别与关系编号。具有稳定标识及生命周期的对象建为实体；来源定位、范围和约束等按值比较；需要协调多个对象的行为由领域服务承担。图中“1”“0..1”“0..*”标记关联多重性，黑色菱形位于组合的整体端。')
        self.table('领域分组、对象及结构关系',['分组','类型编号','关系编号','责任与生命周期'],WORK_DOMAIN if self.work else PROFILE_DOMAIN,[2.7,4.9,3.0,6.2])
        self.tag('模型解释','课程资料所有权归课程空间。跨子系统只携带业务身份、访问范围与必要状态，各侧对自己持有的数据负责。', 'Compact')
        self.h('3.2  关键结构与约束')
        if self.work:
            self.figure('work_class','工作台、资源、面板及会话类图')
            self.p('图中资源绑定由工作台组合拥有，经 R12 引用恰好一个学习资源。面板也归工作台管理。会话可选关联工作台，消息从属于会话；清除面板或工作台与删除共享资料是独立操作。')
            self.figure('agent_class','任务、审批与实际执行类图')
            self.p('R21、R22 和 R24 刻画任务的提议、审批决定和执行记录。R25 允许提议尚未执行，也允许纯读取记录没有写入提议。批准须匹配当时显示的目标及指纹，底层重试不得产生第二次业务写入。')
            inv=['I01','I02','I03','I04','I05','I06','I07','I08','I13','I14','I16','I17','I18']
            self.tag('实例状态','课程 ws1 的工作台 wb1 引用讲义 f1。会话 c1 的任务 t1 为写入练习生成提议 a1，固定目标和指纹 h1。待审批时 a1 无决定和执行结果；批准后用原动作标识生成制品并核对可打开。学生的作答保留使用的制品版本和原事件标识。')
        else:
            self.figure('profile_class','事实、接收回执、证据与治理类图')
            self.p('每个回执指向一个原学习事件，事件尚未接收时可以没有回执。依据关系允许多条事实支持证据，也允许显式输入独立成为证据。治理规则始终约束证据归并及新一轮个性化读取。')
            self.figure('plan_class','计划族、确认版本与步骤反馈类图')
            self.p('计划族组合拥有正式版本，版本至少包含一个步骤。有效版本指向同族，步骤反馈固定在产生时的版本内。计划版本引用当时选用的课程证据与定位缺口，资源打开时重新验权。')
            inv=['I01','I06','I07','I08','I09','I10','I11','I12','I14','I15','I17','I18']
            self.tag('实例状态','事件 e1 记录第一次遍历作答，回执 r1 可以是“已接收、待更新”。状态在证据校验后仅提示近期困难。计划 p1 的版本 v2 调整为先复习队列，反馈 f2 指向 v2 的步骤 s1。回滚至 v1 后，f2 仍按 v2 和 s1 可查。')
        self.h('3.3  领域不变量')
        rows=[]
        for i in inv:
            title,rule,refs=domain.INVARIANTS[i]
            rule=domain.SCOPED_INVARIANT_RULES.get(self.key,{}).get(i,rule)
            refs=domain.SCOPED_INVARIANT_REFS.get(self.key,{}).get(i,refs)
            rows.append((i,title,rule))
        self.table('领域模型一致性规则',['编号','规则','可检查条件'],rows,[1.6,3.5,11.7])

    def data(self):
        self.chapter(4)
        self.h('4.1  持久化对象与键')
        if self.work:
            self.p('从需要跨会话查询或恢复的实体提取数据模型，并与现有项目的数据结构 [6] 对照。课程、资源、工作台、绑定、片段与制品是持久化核心。任务范围、来源定位和审批检查点可嵌入拥有者记录。领域关系负责解释业务语义，数据约束进一步明确键与保存边界。')
            self.figure('work_data','课程、资源绑定及制品数据模型')
        else:
            self.p('事实、回执、学习证据、治理控制和已确认计划须可回查。现有项目数据结构见 [6]。计划族、步骤和回执按逻辑实体分析；字段映射可通过表、JSON 或事件结构实现。后续实现必须维持版本边界、来源和幂等语义。')
            self.figure('profile_data','计划版本、来源和步骤反馈逻辑数据模型')
        self.p('PK 为主键，FK 为外键或逻辑实体引用，UQ 为唯一键。图中基数从关联另一端读取。可空值表示对象尚未发生、目标可选或当前引用无法解析；各情形由业务状态区分。','Small')
        self.h('4.2  保存边界与并发恢复')
        if self.work:
            self.tag('原件、修订与索引','原件保存后可先供阅读。后台发布前核对修订仍有效及资源未删除，旧片段仅作历史来源定位。由同课验权和修订核查保证目录移动或重索引期间的检索范围。')
            self.tag('审批与副作用','检查点登记原动作、决定和指纹。重放先根据动作键检查已有结果，再核验授权及目标；成功后以同一动作键提交结果。并发重试、跨存储恢复及原子确认属于验收要求。')
            self.tag('制品和事实','结构与来源通过校验后提交正式版本，渲染可独立重试。练习等活动先保存带原标识的事实，再交付画像侧；交付失败依据原事件重试。')
            self.tag('实现核查','资源归档、派生版本保留、备份切换及审批并发去重须按规格验证。Prisma 中会话元数据与制品扩展字段可承载相关状态。')
        else:
            self.tag('事实、回执和画像投影','先核验并接收既有事实，再计算证据及状态。投影失败保存待重试状态与原来源，维护最近有效画像。证据生成及接收去重使用原业务身份。')
            self.tag('治理控制','同一语义目标的有效治理依据账户、课程和作用域取得。用户纠正或冻结优先于自动归并；停用或删除从每次个性化读取中排除。')
            self.tag('版本切换与冲突','以学生比较时的有效版本为前提，在确认时核对当前版本、目标同族、引用和新增进度，原子切换有效安排。结构变化形成新版本，同一事务中的状态变化失败须保全当前版本。')
            self.tag('实现核查','LearningPlan 的前驱与状态字段支撑版本查询。回执只在逻辑模型定义；同族约束、状态切换并发处理和回执恢复行为须按规格验证。')

        self.h('4.3  数据字典与实现映射',new=True)
        self.table('持久化数据及其约束',['数据域','分析对象','现有承载或逻辑结构','键、状态与一致性要求'],WORK_DATA if self.work else PROFILE_DATA,[2.36,2.8,4.87,6.77])

    def dynamic(self):
        self.chapter(5)
        self.h('5.1  系统时序与边界交互')
        self.p('时序图的纵向表示时间。实线表示请求，虚线表示响应。图中区分已返回的业务结果与尚需进一步处理的阶段。')
        if self.work:
            self.figure('work_seq','SD01  智能体写入审批与恢复（UC10、UC11）')
            self.p('学生离开后仍可按任务标识恢复待决状态。只对获批且动作一致的请求执行写入；重复决定返回已有处理结果。执行失败时报告错误与现存成果。')
        else:
            self.figure('plan_seq','SD01  计划生成、确认及推荐入口（UC21、UC22、UC25、UC28）')
            self.p('系统获取课程证据和先修状态，并在确认前说明安排、预计时长及缺口。计划入口携带课程、目标与返回定位；目标失效时回到原步骤。学生确认步骤状态后才产生反馈。')
        self.figure('shared_seq','SD02  作答记录交付与画像查看（UC14、UC27、UC29、UC19）')
        if self.work:
            self.p('答案固定练习版本与提交标识。工作台在返回保存成功后，用原事件标识交付画像侧。回执暂缺或画像更新失败时，工作台继续提供原始作答与解析，并允许交付重试。')
        else:
            self.p('画像侧以源与原标识复用回执，判断记录的概念关联和证据范围。接收成功发生在画像更新之前；重算沿用原标识，状态仍显示最近一次成功更新时间。')
        self.h('5.2  活动图与异常路径')
        if self.work:
            self.figure('work_act','AD01  导入、处理与有效索引发布（UC03、UC05、UC06）')
            self.p('原件可读与索引可用分别处理。发布前复核目标和修订，可用词法时标明降级；处理失败或取消时说明可保留阶段。完成回传后，问答仅使用当前可访问的证据。')
            self.table('补充状态与转换',['业务','主要转换','失败或并发结果'],[
                ('学习制品','候选 → 校验通过 → 结构已保存 → 渲染完成或无需渲染','参数或证据不符时返回校验原因。渲染故障从已保存结构独立重试。'),
                ('工作台恢复','查询用户和课程 → 读取现场 → 核验绑定 → 恢复布局','绑定失效标记对应面板，其余内容可继续打开。'),
                ('计划推荐资源','取得来源步骤 → 验权及确认目标可用 → 打开并保留返回入口','无权限、目标删除或已不可读时保留原步骤。浏览不确认进度。'),
            ],[3.0,6.4,7.4])
        else:
            self.figure('profile_act','AD01  计划修订、复核与版本切换（UC23）')
            self.p('候选与当前安排同时可查。确认过程中发现新增反馈或资源变化时提示重新确认。只有有效切换成功后才改变当前安排；历史版本的步骤和事实继续按原键查阅。')
            self.table('补充状态与转换',['业务','主要转换','失败或并发结果'],[
                ('证据归并','已接收 → 有效证据或事实留存 → 按治理规则更新','处理失败进入待重试，保留原事实、已有回执与最近有效画像。'),
                ('步骤反馈','选定有效版本及步骤 → 学生确认状态 → 保存并交付','同次提交返回既有反馈；保存失败提示使用原标识重试。'),
            ],[3.0,6.4,7.4])

    def verification(self):
        self.chapter(6)
        self.h('6.1  业务验收场景')
        self.p('每条用例按输入、状态变化及可核查结果验证。测试可使用独立课程和隔离的服务故障条件。', 'Compact')
        tests=work_tests() if self.work else profile_tests()
        self.table('测试操作与判定标准',['验收 / 需求','设置及操作','结果判据'],[
            (self.code('AT',i)+'\n'+req,setup,outcome) for i,req,setup,outcome in tests
        ],[3.75,6.05,7.0])
        self.h('6.2  需求、用例和对象追踪',new=True)
        self.p('表中列出各用例对应的功能需求、关键建模对象及验收场景。D 为实体，V 为值对象，S 为领域服务。UC25 在工作台定义，规划侧按复用对象追踪。','Compact')
        mapping=(
            [[1,2,7,8],[3,4,5,6,9,25],[10,11],[12,13,26],[14,15,16,27],[17,18,28],[24]] if self.work
            else [[29,19],[20,19],[21,25],[22,29],[23]]
        )
        def acc(n):
            return '\n'.join(self.code('AT',i) for i,g in enumerate(mapping,1) if int(n[2:]) in g)
        rows=[]
        for uid,name in self.catalog.items():
            owntrace=domain.SCOPE_TRACE.get(self.key,{}).get(uid)
            types,_,_=owntrace or domain.TRACE[uid]
            criterion=acc(uid)
            assert criterion
            rows.append((uid+' '+name,'、'.join(self.fr_by_case[uid]),types,criterion))
        self.table('范围内用例逐项追踪',['用例','功能需求','实验三建模对象','验收'],rows,[5.65,3.15,5.65,2.35],compact=True)

    def references(self):
        h=self.h(CHAPTERS[6],1)
        h._p.insert(1,ox('bookmarkStart',id=7,name='chapter7'))
        h._p.append(ox('bookmarkEnd',id=7))
        references=[
            '[1] 课程材料。《期中要求》。《第一周：确定分组及选题》。',
            '[2] 朱业鑫、于子强。Synapse Link 两个子系统的实验一《需求分析》。',
            '[3] 朱业鑫、于子强。Synapse Link 两个子系统的实验二《用例建模分析》。',
            '[4] 朱业鑫、于子强。Synapse Link 两个子系统的实验三《静态领域建模分析》。',
            '[5] 《Synapse-Link 技术文档》及项目介绍材料。',
            '[6] Synapse-Link 项目可运行包。backend/prisma/schema.prisma 及对应业务服务。',
        ]
        for idx,line in enumerate(references):
            self.p(line,'Compact',idx<len(references)-1)

    def build(self,pages):
        self.cover(); self.contents(pages); self.requirements(); self.use_cases()
        self.static(); self.data(); self.dynamic(); self.verification(); self.references()
        meta=self.d.core_properties
        meta.author=self.name
        meta.title='Synapse Link '+self.scope+'子系统软件需求规格说明书'
        meta.subject='软件系统分析与设计课程期中作业'
        meta.keywords='Synapse Link, SRS, 课程实践'
        out=HERE/'drafts'/f'{self.student}_{self.name}_需规说明书.docx'
        out.parent.mkdir(exist_ok=True)
        self.d.save(out)
        return out

def read_cases(path):
    from docx import Document
    d=Document(path)
    cases={}
    current=None
    field=None
    for p in d.paragraphs:
        t=p.text.strip()
        if p.style.name.startswith('Heading'):
            current=None
            field=None
        if not t:
            continue
        if t.startswith('用例名称'):
            match=re.match(r'用例名称\s+(UC\d{2})\s+(.+)$',t)
            uid,name=match.groups()
            current=OrderedDict()
            cases[uid]=(name,current)
        if current is not None:
            label,_,rest=t.partition('  ')
            if label in LABELS:
                field=label
                current[field]=[rest] if rest else []
            elif field:
                current[field].append(t)
    for uid,(name,fields) in cases.items():
        assert set(fields)==LABELS,(path,uid,list(fields))
    catalog=OrderedDict((r.cells[0].text,r.cells[1].text) for r in d.tables[2].rows[1:])
    actors=[tuple(c.text for c in r.cells) for r in d.tables[1].rows[1:]]
    return cases,actors,catalog

def work_tests():
    return [
        (1,'W-FR01 / W-FR02 / W-FR04 / W-NFR02','创建两账号与各自课程。甲绑定本人讲义后移动和重命名，再尝试访问乙的资源。关闭面板并删除工作台。','甲绑定仍解析原身份，乙内容与元数据不可见。共享原件继续可读。'),
        (2,'W-FR02 / W-FR03 / W-FR05 / W-NFR01','导入讲义，令向量索引不可用。在部分索引下提问并回查位置。换版后打开旧引用，取消一次媒体处理。','索引与受理状态可查；词法降级注明范围，旧定位标明失效或历史。媒体原件和可用阶段保留。'),
        (3,'W-FR06 / W-NFR04','分别提交拒绝、批准后变更内容、有效批准后并发重发决定。待决期间刷新页面。','拒绝及内容变化时无对应写入。重新打开可查同一提议；有效动作最多生效一次并返回可用产物。'),
        (4,'W-FR07 / W-FR08 / W-NFR04','限定一份讲义生成练习，指定题型题量。另生成课件，模拟渲染失败；重生成已人工修改制品。','题型、题量、可定位来源符合要求；结构可读、导出可单独重试，人工版本可找回。'),
        (5,'W-FR09 / W-NFR03 / W-NFR04','完成练习和卡片反馈，重复发送同一事件，再进行新作答。模拟代码超时及画像接收延迟。','重发复用原事实；新作答产生新事件。超时及接收延迟分别可知，原始结果仍可查询。'),
        (6,'W-FR10 / W-FR11 / W-NFR02','从讲义确认“队列 → 广度优先遍历”。从计划打开练习；删除推荐资料后尝试再次打开及返回。','先修方向和依据可核查。入口复核权限与可用状态，失效后返回原步骤，进度未被浏览动作修改。'),
        (7,'W-FR12 / W-NFR05','校验匹配的备份，另用缺失制品文件的快照尝试恢复。模拟媒体或渲染服务不可用。','缺文件的快照不能生效；可用快照恢复后核对引用并重建索引。独立的本地功能仍可使用。'),
        (8,'W-NFR01','在规定条件下分别采集常规操作延迟和长任务受理用时，保留环境及样本。','常规操作逐项 P95 ≤ 3 秒。长任务 5 秒内返回受理或明确错误。'),
    ]

def profile_tests():
    return [
        (1,'P-FR01 / P-FR02 / P-NFR03','工作台保存作答 e1 后重复传送，再发送一次实际新作答。模拟画像更新失败，随后用原来源重试。','e1 只产生一份回执和一份对应业务事实。新作答可独立回查。投影失败仍显示最近有效画像，重试后可核对更新时间。'),
        (2,'P-FR02 / P-FR03 / P-NFR02','用作答证据形成候选判断，学生纠正并冻结，再送入相反证据。随后停用并用相同资料发起计划。测试跨账户读取。','冻结值保留。停用条目不进入新计划；已有计划仍可说明当时依据。跨账户访问被拒。'),
        (3,'P-FR04 / P-NFR04','给定“队列 → 广度优先遍历”先修，限制复习时间为 30 分钟并移除一条可用资料。请求计划。','候选说明先修顺序、耗时、可用来源、缺口和暂缓步骤。学生确认后才形成有效安排。'),
        (4,'P-FR05 / P-NFR03','从有效计划打开推荐练习并返回，重复提交一次步骤反馈，再尝试打开已删除资源。','打开不写进度。重复提交复用原反馈，反馈关联实际版本和步骤。删除后显示原因并保留返回位置。'),
        (5,'P-FR06 / P-NFR03 / P-NFR04','执行 v1，生成候选修订后为 v1 保存新反馈。复核后确认 v2，再尝试跨族切换，最后回滚同族 v1。','新增进度触发复核。跨族请求被拒，原有效版本保留。回滚切换有效安排且 v2 来源和步骤反馈仍可查。'),
        (6,'P-NFR01','固定环境逐项记录画像查询、计划打开、保存进度与异步受理。','常规操作 P95 ≤ 3 秒。计划生成及修订 5 秒内反馈受理或明确错误。'),
    ]

if __name__=='__main__':
    cache=HERE/'pages.json'
    pages=json.loads(cache.read_text()) if cache.exists() else {}
    for key in PEOPLE:
        print(Report(key).build(pages.get(key,{})))
