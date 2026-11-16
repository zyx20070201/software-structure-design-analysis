from model import CASES, HERE, ROOT, WORK, PROFILE, WORK_GROUPS, PROFILE_GROUPS
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# Reuse the original report's table, label and figure formatting.
base = (HERE.parent / 'build.py').read_text()
exec(base[base.index('def p('):base.index("p('实验二 用例建模分析'")])

ACTORS = {
    'A1 学生': '打开本人课程，进行学习或维护本人学习资料。',
    'A2 维护人员': '检查支撑工作台的能力，执行备份与恢复（UC24）。',
    'A3 大模型服务': '支持问答、智能体执行、生成、评阅或图谱候选提取（UC06、UC09、UC10、UC12、UC14、UC17）。',
    'A4 检索增强服务': '支持课程资料的向量索引、检索或重排序（UC05、UC25）。',
    'A5 音视频分析服务': '按需要提供转写、章节分析和关键帧（UC06）。',
    'A6 渲染导出服务': '提供特定资源的预览渲染及导出（UC13、UC26）。',
    'A7 代码执行服务': '在受限环境下执行课程代码，返回输出及测试结果（UC16）。',
    'A8 网络资源服务': '提供网页正文或网络候选资料（UC03）。',
}

WORK_LINKS = [
    ('UC27 → UC29', '工作台提供课程、事件标识、实际结果、时间、资源版本、来源及可核对的知识点。UC29接受同一标识的重试，画像处理延迟时原活动仍可回查。'),
    ('UC17、UC18、UC25 → UC21', '工作台提供可访问的资源引用、可定位资料片段和带核查状态的先修关系。规划侧据此提示先修及资料缺口。'),
    ('UC22 → UC28', '学生从计划进入资料、工作台或练习。入口传递课程和资源引用，访问时重新核验。进度由学生在UC22确认。'),
    ('UC20 → UC09、UC12', '问答和生成按权限读取当前有效画像。停用或删除条目退出后续上下文，冻结条目按确认值读取。'),
    ('UC10 → UC23', '任务涉及调整计划时请求候选建议，由学生在规划侧比较并确认后生效。'),
]

TYPES = [
    ('学习笔记','指定资料、主题和详细程度','有概念层次、解释及可定位来源。'),
    ('思维导图','中心主题与来源范围','节点、层级及关系可展示。'),
    ('练习题','题型、数量、难度与知识范围','包含题目、答案和解析，客观题答案与选项一致。'),
    ('记忆卡片','知识范围与复习目标','问题和答案分别呈现，支持翻面与明确反馈。'),
    ('代码实验','语言与实验任务','提供题意、代码、输入输出、测试用例和验收标准。'),
    ('演示课件','讲解主题、资料与要求','可按页预览并按支持格式导出，导出失败可单独重试。'),
    ('交互式讲解','目标概念或算法','有必要的操作说明，可观察步骤或状态变化。'),
]

def figure(key, index, caption, width=16.0):
    q = p('', indent=False)
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q.paragraph_format.line_spacing = 1.0
    q.paragraph_format.space_after = Pt(2)
    q.paragraph_format.keep_with_next = True
    drawing = q.add_run().add_picture(str(HERE / 'diagrams' / f'{key}.png'), width=Cm(width))
    drawing._inline.docPr.set('descr', caption)
    q = p(f'图{index}  {caption}', 'Caption', False, size=10)
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER

def page_heading(title, level=1):
    h(title, level).paragraph_format.page_break_before = True

# h in the original builder doesn't return the paragraph.
def h(title, level=1):
    return p(title, f'Heading {level}', False)

def format_fonts():
    for q in [*d.paragraphs, *(q for t in d.tables for row in t.rows for cell in row.cells for q in cell.paragraphs), *sec.footer.paragraphs]:
        face = 'Heiti SC' if q.style.name in ('Title', 'Subtitle', 'Heading 1', 'Heading 2', 'Heading 3') else 'Songti SC'
        snap = OxmlElement('w:snapToGrid')
        snap.set(qn('w:val'), '0')
        q._p.get_or_add_pPr().append(snap)
        for r in q.runs:
            r.font.name = face
            r.font.color.rgb = RGBColor(0, 0, 0)
            r.font.italic = False
            rf = r._element.get_or_add_rPr().get_or_add_rFonts()
            for attr in list(rf.attrib):
                del rf.attrib[attr]
            for attr in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
                rf.set(qn('w:'+attr), face)

def setup():
    global d, sec
    d = Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.top_margin, sec.bottom_margin = Cm(2.1), Cm(2)
    sec.left_margin = sec.right_margin = Cm(2.3)
    sec.footer_distance = Cm(.9)
    for st in d.styles:
        if st.type == 1:
            for border in st.element.xpath('.//w:pBdr'):
                border.getparent().remove(border)
    for name, size, line, before, after in [
        ('Normal', 11, 16, 0, 3), ('Title', 19, 26, 0, 4),
        ('Subtitle', 13, 19, 0, 3), ('Heading 1', 15, 22, 9, 5),
        ('Heading 2', 12, 19, 7, 4), ('Caption', 10, 15, 0, 7),
    ]:
        st = d.styles[name]
        st.font.size = Pt(size)
        st.font.bold = name in ('Title', 'Heading 1', 'Heading 2')
        st.font.italic = False
        f = st.paragraph_format
        f.line_spacing = Pt(line)
        f.space_before = Pt(before)
        f.space_after = Pt(after)
        f.widow_control = True
        f.keep_together = True
        if name in ('Title', 'Subtitle', 'Heading 1', 'Heading 2'):
            f.keep_with_next = True
    f = sec.footer.paragraphs[0]
    f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f.add_run('第 ').font.size = Pt(10)
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'PAGE')
    f._p.append(field)
    f.add_run(' 页').font.size = Pt(10)

def brief(text):
    return p(text, indent=False)

def block_title(text):
    q = brief(text)
    q.runs[0].bold = True
    q.paragraph_format.keep_with_next = True

def ids(numbers):
    return ' '.join(f'UC{x:02}' for x in numbers)

def define_scope(is_work, groups):
    h('一 建模范围与功能分解')
    if is_work:
        p('Synapse Link 智能学习辅助平台服务于高校学生的个人课程学习。平台分为课程资源与智能学习工作台、学习画像与个性化规划两个子系统。本报告建模前者，承接实验一中从导入资料、开展学习任务到保存学习成果和活动记录的需求。')
        p('课程空间管理资料、会话和成果的长期归属。学习工作台保存一次学习任务的资料范围、布局和编辑内容。工作台向画像与规划侧提供课程资源、图谱先修关系和真实活动记录，并可打开学生从计划选中的资源。')
    else:
        p('Synapse Link 智能学习辅助平台服务于高校学生的个人课程学习。平台分为课程资源与智能学习工作台、学习画像与个性化规划两个子系统。本报告建模后者，承接实验一中从接收学习记录、形成画像到安排及修订计划的需求。')
        p('画像与规划侧接收工作台保存的练习、卡片和代码实验记录，判定证据并维护当前学习状态。制定计划时读取当前课程可访问资料、图谱先修关系和有效画像。计划步骤可把学生带回工作台继续学习。')
    h('1.1 自上而下分解', 2)
    p('先定位平台中的子系统，再按业务目标划分功能域。功能域继续分解为下列用例，可复用行为单列，并在关系图中标明。')
    table(['功能域','目标与职责','用例编号'],[(name, goal, ids(numbers)) for name, numbers, goal in groups],
          [3.1, 7.25, 6.05])
    h('1.2 行为者', 2)
    if is_work:
        p('学生和维护人员在各自权限内发起操作。大模型、检索、媒体、渲染、代码执行和网络资源服务提供所需能力。智能体、课程空间、工作台和平台内部的画像与规划属于系统内部。')
    else:
        table(['编号与角色','目标或支持范围'], [
            ('A1 学生','查看证据及画像、管理记忆，生成与维护本人的学习计划。'),
            ('A3 大模型服务','参与计划建议及解释（UC21、UC23）。'),
            ('A4 检索增强服务','按可用性参与课程资料证据获取（UC25）。'),
            ('工作台子系统','作为本子系统的协作行为者，提供可追溯的学习活动记录（UC29）。'),
        ], [4.1, 12.3])
        p('工作台是平台内部的协作子系统，对本报告的建模边界而言是UC29的外部记录来源。计划侧自身产生的步骤反馈也可触发UC29。')

def catalog(is_work, groups):
    page_heading('二 用例目录与建模约定')
    if is_work:
        table(['编号与行为者','交互范围'], list(ACTORS.items()), [4.1, 12.3])
        h('2.1 用例目录', 2)
    else:
        h('2.1 用例目录', 2)
    rows=[]
    for group, numbers, _ in groups:
        for number in numbers:
            c=CASES[f'UC{number:02}']
            form = '简述' if number==1 else '公共规约与来源' if not is_work and number==25 else '详细规约'
            rows.append((c['id'], c['name'], form))
    if is_work:
        for offset, end in ((0, 10), (10, len(rows))):
            if offset:
                page_heading('2.1 用例目录续',2)
            table(['编号','用例名称','规约'], rows[offset:end], [2.0, 10.3, 4.1])
    else:
        table(['编号','用例名称','规约'], rows, [2.0, 9.5, 4.9])
    h('2.2 用例关系与通用约束', 2)
    p('人形符号表示行为者，椭圆表示用例，矩形表示图中建模的边界。无箭头实线表示参与关系。«include»从包含方指向被包含方，表示主成功流程达到对应步骤时复用该行为。«extend»从扩展方指向基础用例，在指定扩展点满足条件时发生。')
    label('C1 访问权限', '用户已登录且对当前课程及操作对象有相应权限。资源打开、任务恢复及写入前应核查权限及对象状态。')
    if is_work:
        label('C2 资料范围', '本轮明确范围和账户、课程边界贯穿检索、问答和生成。发送给模型的资料限于所需且已获授权的内容。')
        label('C3 处理与恢复', '长任务给出可查询状态。失败或取消时说明执行到哪一步，保留已保存成果并提示可重试的操作。')
    else:
        label('C2 隐私与有效性', '画像、记忆、证据和计划按账户及课程限制访问。模型只接收当前目标所需且允许使用的信息。')
        label('C3 版本与进度', '处理失败保留最近有效画像、执行计划和已保存进度。同一反馈重试使用同一标识，刷新后可查已保存状态。')

def diagrams(is_work):
    if is_work:
        page_heading('三 用例图与关系')
        p('图1至图6展示各功能域的参与关系。图7至图9给出跨用例复用及审批扩展。图中排布用于阅读，各用例的业务顺序见规约。')
        figure('resources', 1, '账户与课程资源用例图')
        h('3.1 学习现场与问答',2)
        figure('desk', 2, '学习现场与问答用例图')
        page_heading('3.2 智能体与学习实践',2)
        figure('agent',3,'智能体与资源生成用例图')
        figure('practice',4,'练习、卡片与代码实验用例图')
        page_heading('3.3 图谱与运行维护',2)
        figure('graph',5,'课程知识图谱用例图')
        figure('maintenance',6,'运行维护用例图')
        brief('外部能力服务按检查目标参与UC24。UC26涉及特定类型预览时由渲染导出服务参与。')
        page_heading('3.4 课程证据与学习活动记录复用',2)
        figure('work_evidence',7,'获取限定范围课程证据的包含关系')
        figure('work_feedback',8,'记录学习活动反馈的包含关系')
        p('UC09、UC12及UC17复用UC25获取资料片段和来源。UC14、UC15、UC16复用UC27保存已发生的活动。UC27保存成功后，画像与规划侧可以接收记录。')
        page_heading('3.5 写入审批与产物校验',2)
        figure('approval',9,'审批扩展与生成结果保存关系')
        p('UC11在UC10主流程第3步的EP1写入前检查触发。未获有效授权时，UC10等候学生决定。UC12由UC26校验并保存生成产物，系统以实际保存和可用状态作为交付依据。')
        h('3.6 需求追踪',2)
        from model import sources
        table(['工作台实验一来源','对应用例'],[(k,ids(v)) for k,v in sources.items()],
              [6.2,10.2])
    else:
        page_heading('三 用例图与关系')
        p('图1展示学习证据与画像的范围和学生目标，图2展示计划管理，图3展示UC21复用工作台的课程资料证据。')
        figure('profile',1,'学习记录、画像与记忆用例图')
        figure('plan',2,'计划生成、进度与版本用例图')
        page_heading('3.1 课程证据复用与需求追踪',2)
        figure('plan_evidence',3,'计划生成获取限定范围课程证据的包含关系')
        p('UC21的成功路径固定执行UC25，以获得当前课程的有权访问资源和可定位证据。UC25可返回资料缺口。先修关系由工作台图谱提供，计划生成按其核查状态和有效画像判断学习顺序。')
        p('UC27与UC22保存记录后交给UC29判定。学生在UC22可以选择由UC28打开工作台资源。以上衔接通过活动记录或资源引用表达。')
        table(['画像与规划实验一来源','对应用例'], [
            ('2.1 学习记录与证据', 'UC29'),
            ('2.2 画像展示与更新', 'UC19、UC20、UC29'),
            ('3.1 生成计划与查看依据', 'UC21、UC25'),
            ('3.2 执行步骤与记录反馈', 'UC22、UC29，协作UC28'),
            ('3.3 修订、确认与版本回滚', 'UC23'),
            ('第4章 性能与非功能需求', 'C1至C3及UC19至UC23、UC29的异常处理'),
            ('第5章 子系统协作场景', 'UC19、UC21至UC23、UC29'),
        ], [7.0, 9.4])

def spec(number, ordinal, is_work):
    c = CASES[f'UC{number:02}']
    h(f"4.{ordinal}  {c['id']} {c['name']}",2)
    if number == 1:
        label('目标与行为者', '学生建立会话并维护本人账户。')
        label('流程', '学生提交凭据。校验通过后加载有权访问的课程，并可在账户设置修改本人资料。')
        label('异常与结果', '凭据无效时提示失败。会话失效后重新登录，原资料继续保留。［工作台需求稿2.1］')
        return
    if number == 25 and not is_work:
        label('所属与调用方', '工作台提供此公共行为，UC21复用。检索增强服务按可用性参与。')
        label('目标与触发', 'UC21编排路线前，获取可推荐的课程资源和可定位的资料证据。')
        label('前置条件与输入', '满足C1。UC21提交课程、允许资料范围和学习目标。')
        block_title('主成功流程')
        brief('1. 检查账户和课程归属，确定本次可使用的资料范围。')
        brief('2. 读取指定资料，按任务检索相关内容并核验来源状态。')
        brief('3. 返回可用资源标识、定位及资料缺口，由UC21组织步骤和推荐。')
        label('替代与异常', '资料失效、越权或未索引时，从可用结果剔除并按权限反馈缺口。检索增强服务不可用时，返回仍可取得的证据及降级提示。')
        label('后置条件与最小保证', 'UC21得到可回查的证据或明确的缺口，证据限于授权课程和资料范围。')
        label('完整规约来源', '朱业鑫的课程资源与智能学习工作台报告UC25。')
        return
    label('目标',c['goal'])
    label('行为者与触发',f"{c['actors'].replace('；','，').rstrip('。')}。{c['trigger']}")
    label('前置条件',c['pre'])
    label('输入',c['inputs'].rstrip('。')+'。')
    for q in d.paragraphs[-4:]:
        q.paragraph_format.keep_with_next = True
    block_title('主成功流程')
    for index,value in enumerate(c['steps'],1):
        brief(f'{index}. {value.replace("；","。")}')
    block_title('替代与异常流程')
    for value in c['alts']:
        brief(value.replace('：', '。', 1).replace('；','。'))
    label('成功后置条件',c['success'].replace('；','。'))
    label('最小保证',c['failure'].replace('；','。'))
    label('业务规则',c['rules'].replace('；','。')).paragraph_format.keep_with_next = True
    label('关系与来源',f"{c['relations'].replace('；','。').rstrip('。')}。［{c['source']}］")

def collaboration(is_work):
    (h if is_work else page_heading)('五 子系统协作与场景核查')
    table(['两份报告中的用例','传递内容与职责'], WORK_LINKS, [5.1,11.3])
    h('5.1 图的遍历复习',2)
    if is_work:
        p('学生导入数据结构讲义，从工作台指定材料并生成广度优先遍历练习。UC12以UC25定位讲义，经UC26保存题目及来源。学生经UC14提交作答，UC27保留结果和题目版本，交给画像侧。规划侧依据画像和图谱提出先复习队列的建议，确认后由UC28打开原讲义和练习。再次作答保留独立尝试。')
        p('核查入口指向的讲义已经删除时，学生回到原计划步骤继续查看。核查智能体提交写入但被拒绝时，保存拒绝及执行状态，未授权动作停止。核查画像侧暂时无法接收时，学生仍能查看原作答和解析。')
    else:
        p('学生在工作台完成广度优先遍历练习。UC29接收结果，UC19展示当前困难和原题来源。学生通过UC21填写目标与时间。规划侧读取图谱中队列到广度优先遍历的先修关系，提出先复习队列再补练的安排。学生确认后，通过UC22进入对应练习并记录步骤结果。')
        p('核查同一次答题重复送达时，画像只计一次。学生缩短可用时间后，UC23展示版本差异及保留、调整或暂缓的步骤。学生取消时继续执行原版本，回滚后仍能追溯各版本上的进度和尝试。')
        h('5.2 非功能要求落点',2)
        p('沿用实验一在固定测试设备和正常网络下的目标。画像查询、计划打开和进度保存的请求有95%在3秒内完成。计划生成和修订在5秒内反馈是否受理。任务等待期间可读取现有画像和计划，失败后保留有效数据。')

def tail(is_work):
    if is_work:
        page_heading('六 生成资源约束与非功能要求')
        table(['资源类型','参数或来源','验收条件'],TYPES,[3.0,4.8,8.6])
        h('6.1 非功能要求落点',2)
        p('固定测试设备、正常本地网络、单课程不超过一千条资源元数据时，常规查询有95%的请求在3秒内完成。索引、媒体、生成及图谱任务在5秒内反馈是否受理并提供可查询状态。')
        p('UC05、UC09、UC25检查索引状态和可访问范围。UC16在受限环境中处理代码，与认证信息、课程文件及后端服务隔离。UC10、UC11支持中断后核查、继续或取消。UC13、UC26保留已保存内容与真实版本。UC24核查恢复后的资源引用和索引。')
    h('参考资料')
    brief('［1］朱业鑫、于子强．Synapse Link 实验一需求分析。课程资源与智能学习工作台、学习画像与个性化规划。')
    brief('［2］软件系统分析与设计课程实践要求。实验2要求。')

def build(is_work):
    setup()
    if is_work:
        subsystem, student, name, groups = WORK, '2412411001', '朱业鑫', WORK_GROUPS
    else:
        subsystem, student, name, groups = PROFILE, '2428403041', '于子强', PROFILE_GROUPS
    for title, style in [('实验二 用例建模分析', 'Title'), ('Synapse Link 智能学习辅助平台','Subtitle'),
                         (subsystem+'子系统','Subtitle'), (student+'  '+name,None)]:
        q = p(title, style, indent=False)
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.keep_with_next = True
    define_scope(is_work, groups)
    catalog(is_work, groups)
    diagrams(is_work)
    page_heading('四 用例规约')
    if is_work:
        sequence = [*range(1,19),24,25,26,27,28]
    else:
        sequence = [29,19,20,21,22,23,25]
    for ordinal, number in enumerate(sequence,1):
        spec(number,ordinal,is_work)
    collaboration(is_work)
    tail(is_work)
    format_fonts()
    d.core_properties.title = f'实验二 用例建模分析 {subsystem}'
    d.core_properties.subject = 'Synapse Link '+subsystem
    d.core_properties.author = name
    out = ROOT / 'output/docx' / f'{student}_{name}_实验2.docx'
    d.save(out)
    print(out)

build(True)
build(False)
