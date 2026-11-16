import re
from collections import Counter

from model import *

ROOT = BASE.parent.parent
HERE = BASE / '分稿'
OUTPUT = ROOT / 'output/docx'
src = (ROOT/'tmp/实验2/build.py').read_text()
exec(src[:src.index('ROOT=Path')])
helpers = src[src.index('d=Document()'):src.index("p('实验二 用例建模分析'")]
font_tail = src[src.index('# Direct installed fonts'):src.index("d.core_properties.title=")]

WORK = '课程资源与智能学习工作台子系统'
PROFILE = '学习画像与个性化规划子系统'
PARTS = {
    'work': ('2412411001','朱业鑫',WORK,WORK_OWN,WORK_REF,WORK_REL,WORK_INV, [0,1,2,3,4,5,6,7,10]),
    'profile': ('2428403041','于子强',PROFILE,PROFILE_OWN,PROFILE_REF,PROFILE_REL,PROFILE_INV,[8,9]),
}
NEW_VIEWS = {
    'entries': ('计划推荐资源与学习现场','UC28，衔接UC22','R67 R74 R75',
        '一次计划跳转由计划步骤D37发起。步骤可引用多个学习资源D05和生成制品D19，也可指定一个工作台D09。同一目标可以供多个步骤使用；这些关系都是普通关联，资源、制品和工作台仍按课程空间管理。',
        '打开目标时检查课程归属、当前权限和可用状态。练习入口定位到可用制品版本，之后实际作答固定所用版本。返回入口保留计划版本与步骤的定位；目标被删除或访问被拒绝时，学生可回到原步骤。打开目标后，进度仍由UC22处理。'),
    'receipt': ('学习记录接收与证据判定','UC29，衔接UC27与UC22','R53 R55 R77',
        'UC27交付工作台活动，UC22交付已经保存的步骤反馈，两条路径均以D29学习事件定位原始事实。D42回执记录接收和处理结果。R77的0..1允许原事件已保存而画像侧尚未收到；重复送达时沿用原回执。',
        '符合判定条件的事件经R53支持学习者证据，再由有效证据经R55形成近期状态。缺少知识点关联、仅打开资源或仅代码超时的事件仍可回查。画像更新失败时保留原记录和最近有效状态，按原标识继续处理。'),
    'plan_basis': ('计划版本与课程证据','UC21复用UC25','R27至R29 R76',
        '工作台通过S01返回资料范围、可定位的证据条目和缺口。D36确认版本经R76引用实际采用的D18证据集合；同一份集合可被多个版本采用，版本也可引用多份集合。资料证据不足时，版本仍可保存明确的缺口和适用的安排。',
        '规划还读取D26课程概念和D27带方向的先修关系，并结合有效画像、当前目标和可用时间。课程证据用于说明资料依据，D30学习者证据用于解释学生的学习状态。回查历史来源时重新校验权限与有效性。'),
}
BOUNDARY = {
    'D01':'以用户标识校验画像、记忆及计划的访问主体。',
    'D02':'共同的课程归属边界和访问上下文。',
    'D05':'被步骤推荐的课程资料。通过课程和资源标识定位。',
    'D09':'步骤可指定的工作台，打开时验证当前状态。',
    'D18':'工作台交付的课程证据集合，包含授权范围、条目及缺口。',
    'D19':'步骤可推荐的练习等生成制品。打开时由工作台解析可用版本。',
    'D26':'步骤目标及先修关系的课程概念。',
    'D27':'工作台维护的带方向概念关系，先修方向为前置到后继。',
    'D37':'规划侧拥有的版本内步骤。向工作台提供课程、目标及返回定位。',
    'V01':'定位原文页段、时码等，回查时核验有效性。',
    'V02':'指定课程和本次允许使用的资料范围。',
    'V04':'证据集合中的支持材料及其有效状态。',
    'S01':'按UC25接收规划请求并返回授权证据或缺口，职责归工作台。',
}
WORK_SCOPE = [
    ('账户与资料','课程归属、目录、资源修订、解析索引与媒体处理','UC01至UC06'),
    ('现场与问答','工作台、课程会话、限定范围的问答与计划入口','UC07至UC09、UC28'),
    ('智能体与生成','任务、审批、制品校验保存、版本与导出','UC10至UC13、UC26'),
    ('实践与记录','练习、卡片、代码实验及原始活动事实','UC14至UC16、UC27'),
    ('图谱与证据','课程概念、来源、先修关系与限定范围证据','UC17、UC18、UC25'),
    ('运行维护','部署能力检查、备份与恢复','UC24'),
]
PROFILE_SCOPE = [
    ('学习记录与画像','接收事实、提炼证据、查看近期状态与治理记忆','UC29、UC19、UC20'),
    ('个性化学习计划','生成计划、步骤反馈、修订和回滚','UC21至UC23'),
    ('课程证据复用','读取工作台提供的限定范围课程证据','UC25'),
]
COMMON_BACKING = {
    'work': [
        ('课程资源与修订','FileSystemObject以nodeType区分目录和文件。D03至D05是业务分类；D06由内容、指纹及元数据支撑。KnowledgeChunk关联可定位内容。'),
        ('会话、任务与审批','ConversationSession与会话消息保存历史，Agent V2状态经stateStore保存。动作提议、决定与执行轨迹可由状态和记录承载。'),
        ('生成与实践','StudioArtifact的结构、来源和parentArtifactId支撑制品版本。卡片结构对应FlashcardDeck、Flashcard、FlashcardReviewLog。练习与代码结果可由交互载荷或执行记录承载。'),
        ('事件与备份','LearningEvent提供课程、类型、对象、载荷和幂等标识。D40和V07是用于恢复核验的分析类型，依据来自课程维护需求。'),
    ],
    'profile': [
        ('事件、回执与证据','LearningEvent提供课程、对象和幂等键，LearnerEvidence保存证据类型及来源。D42表达UC29要求的接收和重试状态，属于分析层实体。'),
        ('画像、近期状态与治理','LearnerProfileCandidate和LearnerProfileEntity共同支撑D31；LearnerStateCore、观察和快照支撑D34。LearnerMemoryControl以业务键保存治理。'),
        ('计划与版本','LearningPlan含version、previousPlanId、stepsJson、constraintsJson和evidenceJson。D35是目标与版本族，D36是一份安排，D37由步骤结构承载，D38可对应反馈和事件记录。'),
        ('课程依据与推荐入口','candidateResourcesJson和knowledgeGraphSnapshotJson可保存候选资源和图谱依据；工作台及资源引用在打开时重新核验。R67与R74至R76定义业务层引用语义。'),
    ],
}

def chunks(items, limit):
    return [items[i:i+limit] for i in range(0,len(items),limit)]

def subsection_page(title):
    pending_break = h(title)
    pending_break.paragraph_format.page_break_before = True
    return pending_break

def class_figure(file, title, num, width=16.4):
    path = HERE/'diagrams'/f'{file}.png'
    if not path.exists():
        path = BASE/'diagrams'/f'{file}.png'
    fig(path, f'图{num}  {title}', width)
    d.inline_shapes[-1]._inline.docPr.set('descr', title)

def numbered(table_chunks, chapter):
    for i, chunk in enumerate(table_chunks):
        subsection_page(chapter + ('（续）' if i else ''))
        yield i, chunk

def uc_table_from_doc(path):
    for table in Document(path).tables:
        if [c.text for c in table.rows[0].cells] == ['编号','用例名称','规约']:
            return {row.cells[0].text:row.cells[1].text for row in table.rows[1:]}
    raise ValueError(path)

def split_view(index, is_work):
    title,file,ucs,rels,a,b = views[index]
    if index == 6:
        rels = 'R37至R45；R43另见关系表'
        b = '作答、复习和运行可各自产生学习事件。一次工作台反馈对应一种实际来源，尚未记录时关联可以为空。同次提交或交付重试沿用事件标识，画像侧UC29按该标识接收。单次翻面或执行超时可以保留为活动事实，掌握程度由有效证据判定。'
    if index == 8:
        ucs = 'UC29 UC19 UC20；支撑UC21'
    if index == 9:
        ucs = 'UC21 UC22 UC23，衔接UC28与UC29'
        rels = 'R46 R60至R68；推荐入口另见R74 R75'
        b = '步骤反馈固定到原版本的原步骤，形成学习事件并交给UC29。回滚切换有效版本，保留旧版、旧步骤及其反馈。R67、R68列出资料与概念的多对多引用；面向制品和学习现场的入口见图4。'
    return title,file,ucs,rels,a,b

def author_document(key):
    global ROOT,TMP,d,sec
    student,name,subsystem,owned,referenced,rels,inv,indices = PARTS[key]
    work = key=='work'
    exec(helpers,globals())
    TMP = HERE
    cases = uc_table_from_doc(OUTPUT/f'{student}_{name}_实验2.docx')
    assert len(cases)==(23 if work else 7)
    assert set(cases) <= TRACE.keys()
    for ident in rels:
        assert {REL[ident]['a'],REL[ident]['b']} <= set(owned+referenced), ident
    for ident in cases:
        assert set(SCOPE_TRACE.get(key,{}).get(ident,TRACE[ident])[0].split()) <= set(owned+referenced), ident
    scope = WORK_SCOPE if work else PROFILE_SCOPE
    scope_views = [split_view(i,work) for i in indices]
    extra = ['entries'] if work else ['receipt','entries','plan_basis']
    for file in extra:
        title,ucs,r,a,b = NEW_VIEWS[file]
        if not work and file=='entries':
            ucs = 'UC22衔接工作台UC28'
        scope_views.append((title,file,ucs,r,a,b))
    p('实验三 静态领域建模分析','Title',False).alignment=WD_ALIGN_PARAGRAPH.CENTER
    p('Synapse Link 智能学习辅助平台','Subtitle',False).alignment=WD_ALIGN_PARAGRAPH.CENTER
    p(subsystem,'Subtitle',False).alignment=WD_ALIGN_PARAGRAPH.CENTER
    p(f'{student}  {name}',indent=False).alignment=WD_ALIGN_PARAGRAPH.CENTER
    h('一 建模目标与范围')
    p('本报告承接实验一的需求分析与实验二的用例规约。以课程资料进入、学习现场恢复、智能体受控执行、资源生成和学习实践为主线，识别需要保存的事实、对象职责与生命周期。图谱和活动记录为画像与规划侧提供共同的课程依据。' if work else '本报告承接实验一的需求分析与实验二的用例规约。以学习记录接收、证据判定、画像治理、计划生成及版本调整为主线，明确已发生的活动、对学习者的推断、已确认的安排与实际进度如何分别保存和回查。')
    table(['功能域','领域建模内容','实验二用例'],scope,[3.0,8.5,4.9])
    h('1.1 对象范围与编号',2)
    kinds = Counter(CLASSES[i]['kind'] for i in owned)
    sizes = f"{kinds['entity']}个实体、{kinds['valueObject']}个值对象和{kinds['domainService']}项业务服务"
    if kinds['abstract']:
        sizes = sizes.replace('个实体、','个具体实体、1个抽象实体、',1)
    p(f'本报告建模{sizes}，另列{len(referenced)}个协作引用类型及{len(rels)}条结构关系。D29学习事件为两侧共用的事实类。类、关系及约束沿用全系统编号，分图中的同编号表示同一类型。' + ('两侧在课程证据获取、学习记录交付和计划入口三处交换带归属的业务数据。' if work else 'UC25为工作台提供的公共用例，UC27和UC28在工作台报告展开。'))
    h('1.2 协作边界',2)
    p('UC25提供课程资料和可定位证据，图谱提供概念及有方向的先修关系。UC27保存活动后向UC29交付事实；工作台可按授权读取有效画像辅助生成。规划侧经UC22发起的资料入口由UC28解析并打开，返回计划后由学生提交步骤进度。' if work else '工作台提供课程证据、概念先修关系和原始实践记录。本子系统负责接收、判定和应用学习证据，也负责计划版本与步骤进度。计划步骤保存推荐对象和返回定位。UC28在工作台校验入口，UC29按原标识接收工作台活动和本侧步骤反馈。')

    subsection_page('二 图符与建模约定')
    table(['表示','语义'],[
        ('三层矩形','依次为类型和类名、代表性属性、业务职责。完整语义见类字典。'),
        ('«entity»','由稳定的业务标识区分对象。'),
        *([('«entity · abstract»','抽象实体类，通过具体子类实例化。')] if work else []),
        ('«valueObject»','按值比较，无独立业务身份。'),
        ('«domainService»','承载跨对象的业务职责，与持久化实体协作。'),
        ('普通实线','关联。无箭头时未指定实现层的导航方向。'),
        ('实心菱形','组合，菱形在整体端，每个部件同一时刻只有一个组合所有者。'),
        *([('空心三角实线','泛化，三角指向父类。')] if work else []),
        ('虚线开口箭头','使用依赖，箭头由服务指向其使用的对象类型。'),
        ('带下划线的对象名称','表示某一时刻的具体实例，分隔线下列出属性槽。')],
        [4.6,11.8])
    label('关联多重性','1表示恰好一个，0..1表示可选一个，0..*表示零到多个，1..*表示至少一个。标注限定相对对象可关联到该端的对象数。' +
          ('例如R12中每个绑定引用一个资源，一个资源可以被多个绑定引用。' if work else '例如R77中，一个接收回执固定关联一个学习事件，尚未被接收的事件可以没有回执。'))
    h('三 从业务过程识别领域类')
    candidate = [
        ('导入与解析','用修订固定内容，分别保存解析任务和带位置的知识片段。'),
        ('现场与问答','工作台通过资源绑定引用资料，以面板和布局恢复现场，课程会话保存消息。'),
        ('行动与生成','审批决定绑定具体提议；制品版本固定内容及依据，载体和渲染有独立状态。'),
        ('实践与图谱','保留作答、复习和运行实际结果，分别建模课程概念、关系及其来源。'),
    ] if work else [
        ('接收与诊断','事实由学习事件记录，回执保存接收结果，证据保留来源及判定。'),
        ('查看与治理','画像条目区分候选和稳定判断，近期状态保留时效，治理记录约束画像和长期记忆。'),
        ('安排与反馈','计划表示持续目标，版本保存本次已确认安排，步骤反馈保存真实进度。'),
    ]
    table(['业务过程','领域类及拆分理由'],candidate,[4.0,12.4])

    for i,(title,file,ucs,rel,a,b) in enumerate(scope_views,1):
        subsection_page('四 分领域类图与解释' + ('（续）' if i>1 else ''))
        h(f'4.{i} {title}',2)
        class_figure(file,title+'类图',i)
        label('用例及关系',f'{ucs}　｜　{rel}')
        p(a)
        p(b)
    n = len(scope_views)+1
    subsection_page('五 跨对象业务服务')
    class_figure(f'{key}_services','业务服务及代表性使用依赖',n)
    service_rows = [
        ('S01 课程证据获取','固定允许范围，核对读权限并定位证据或返回缺口。','UC25'),
        ('S02 智能体行动协调','校验任务范围、动作摘要、具体审批与执行结果。','UC10、UC11'),
        ('S03 学习资源生成','使用已确认参数，校验内容与来源并保存版本。','UC12、UC26'),
    ] if work else [
        ('S04 学习状态归并','核验事实来源、归并可用证据，根据治理规则更新画像和近期状态。','UC29、UC20'),
        ('S05 学习计划治理','组合课程证据、有效状态和目标约束，协调版本生成、确认、修订与回滚。','UC21、UC23'),
    ]
    table(['领域服务','职责','用例'], service_rows,[4.6,9.0,2.8])
    p('生成服务根据当前参数、授权证据及有效画像选取依据；画像不可用时，使用能够说明的默认设置。图中箭头表示使用关系。' if work else 'S05按UC25调用工作台的S01获取课程资料证据。S04与S05使用已核验的业务对象，分别维护状态有效性及版本一致性。')

    subsection_page('六 对象图与场景核查')
    if work:
        h('6.1 尚未批准的智能体写入',2)
        class_figure('13_object_approval','等待保存练习审批时的局部对象快照',n+1)
        p('用户u1在数据结构课程ws1内使用会话cs1，任务t1锁定资料F1，取得证据ev1，形成指纹H1的练习保存提议p1。此时R22与R25的关联均为空，审批决定、写入结果和正式制品尚未出现。批准后，执行记录须能核对同一目标、范围和指纹；拒绝后保留决定及任务状态。')
    else:
        h('6.1 回滚计划后保留学习反馈',2)
        class_figure('14_object_rollback','回滚到旧版本后的局部对象快照',n+1)
        p('plan1在回滚后以pv1为当前有效版本。pv2及其步骤s2仍可回查；fb1记录s2已完成，对应事件le1支持证据e1。该证据可按治理规则支持近期状态st1。旧版反馈继续归属于原步骤，对当前版本中不同内容的步骤仍需核实进度。')
    h('6.2 协作场景核查',2)
    p('学生从计划步骤打开已有BFS练习。若目标失效，返回位置仍指向原计划步骤。学生再次实际作答时产生新学习事件；同一次结果交付重试则继续使用原标识。' if work else 'BFS练习记录到达后，UC29按原标识接收。重复记录复用回执。若画像更新暂时失败，原作答与最近有效画像仍可回查，后续从同一接收记录继续处理。')

    for idx,items in numbered(chunks(owned,7),'七 领域类字典'):
        if idx==0:
            p('下表给出类的关键属性、职责、约束及实现对应。D29的事件标识及来源随已保存事实在两个子系统间传递。',size=10.5)
        rows = []
        for ident in items:
            c = CLASSES[ident]
            attrs = '、'.join(c['attrs']) if c['attrs'] else '无独立业务状态'
            rows.append((ident+' '+c['name']+'\n'+attrs,c['detail']+'\n职责  '+c['ops']+'\n约束  '+c['rule'],c['code']))
        table(['类与关键属性','业务含义、职责与约束','实现承载或分析说明'],rows,[4.0,8.3,4.1])
    if not work:
        subsection_page('七 领域类字典（续）')
    h('协作引用类型',2)
    table(['类编号与名称','在当前子系统中的使用方式'],[(i+' '+CLASSES[i]['name'],BOUNDARY[i]) for i in referenced],[4.5,11.9])
    if work:
        p('工作台读取步骤携带的权限范围及目标引用，保留返回原计划版本和步骤所需的定位信息。步骤反馈与计划版本由规划侧保存。')
    else:
        p('同编号的引用类型由工作台维护，规划侧保存对该类实例的业务引用。历史计划可继续展示当时采纳的来源；打开内容时按当前权限核验。')

    for idx,items in numbered(chunks(rels,12),'八 类间结构关系'):
        if idx==0:
            p('多重性标在它所约束的一端。组合的A端为整体。泛化的A端为子类，B端为父类。类图中的服务依赖见第五章。',size=10.5)
        rows = []
        for ident in items:
            r=REL[ident]
            kind={'association':'关联','composition':'组合','generalization':'泛化'}[r['kind']]
            rows.append((ident+'\n'+kind,r['a']+' '+CLASSES[r['a']]['name']+'\n'+(r['am'] or '—'),
                         r['b']+' '+CLASSES[r['b']]['name']+'\n'+(r['bm'] or '—'),r['name']+'  '+r['rule']))
        table(['编号','A端及多重性','B端及多重性','角色含义与关系约束'],rows,[1.2,3.25,3.25,8.7])

    for idx,items in numbered(chunks(inv,7),'九 跨类业务约束'):
        if idx==0:
            p('多重性约束参与数量。以下条件约束归属、有效性、允许动作以及失败或重试时须保留的业务状态。',size=10.5)
        rows=[]
        for ident in items:
            title,rule,refs=INVARIANTS[ident]
            refs=SCOPED_INVARIANT_REFS[key].get(ident,refs)
            rule=SCOPED_INVARIANT_RULES[key].get(ident,rule)
            rows.append((ident+' '+title,rule,refs))
        table(['编号与主题','业务条件','关联定位'],rows,[3.0,9.85,3.55])
    for idx,items in numbered(chunks(list(cases),12),'十 与实验二用例逐项匹配'):
        if idx==0:
            p('用例名称和编号采用个人版实验二。表中列出直接参与的领域类、需保存的事实及相关约束。',size=10.5)
        rows=[]
        for ident in items:
            ids_,purpose,ref=SCOPE_TRACE.get(key,{}).get(ident,TRACE[ident])
            for prefix,digits,end in re.findall(r'([RI])(\d+)(?:至[RI](\d+))?',ref):
                allowed = rels if prefix=='R' else inv
                assert set(ids(prefix,range(int(digits),int(end or digits)+1))) <= set(allowed), (ident,ref)
            rows.append((ident+'\n'+cases[ident],ids_,purpose,ref))
        table(['用例','核心类及服务','支撑的业务事实','关系及约束'],rows,[4.05,3.65,5.15,3.55])

    subsection_page('十一 实现对应与模型核查')
    table(['分析对象','与现有实现的对应'],COMMON_BACKING[key],[3.9,12.5])
    h('11.1 模型核查',2)
    p('原文件改名或同课程移动后，其业务身份仍可定位；修订与证据继续对应实际内容。审批对象变化时需要重新决定，未获授权的操作不产生写入。练习提交后可回查所用版本，活动重复交付时只保留同一业务记录，计划入口失效也可返回来源步骤。' if work else '重复事件复用原回执，暂时缺少证据的事实保留待核查。稳定判断应有有效证据及明确作用域，冻结与停用产生不同的使用效果。计划回滚只切换当前版本，旧步骤反馈及其证据链可回查，资源失效时仍能继续其他步骤。')
    h('参考资料',2)
    for item in [
        '［1］《实验3要求》及《软件系统分析与设计课程实践要求》。',
        f'［2］{name}，《实验一 需求分析》《实验二 用例建模分析》，{subsystem}。',
        f'［3］{"于子强" if work else "朱业鑫"}，《实验一 需求分析》《实验二 用例建模分析》，{PROFILE if work else WORK}（协作部分）。',
        '［4］《Synapse-Link 技术文档》，2026年7月；项目源码 backend/prisma/schema.prisma 及工作台、学习记忆和规划服务。',
    ]:
        p(item,indent=False,size=10.5)

    exec(font_tail,globals())
    d.core_properties.title = '实验三 静态领域建模分析'
    d.core_properties.subject = subsystem
    d.core_properties.author = name
    destination = OUTPUT/f'{student}_{name}_实验3.docx'
    d.save(destination)
    print(f'{destination}  | 类 {len(owned)}+{len(referenced)}，关系 {len(rels)}，用例 {len(cases)}，图 {len(d.inline_shapes)}')

for key in PARTS:
    author_document(key)
