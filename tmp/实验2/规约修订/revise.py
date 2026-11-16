from copy import deepcopy
from pathlib import Path
import re

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parents[2] / 'output/docx'
LABELS = (
    '用例名称', '用例简述', '参与者', '正常事件流', '前置事件流',
    '后置事件流', '备选事件流', '异常事件流',
)
CASE = re.compile(r'^4\.\d+\s+(UC\d\d)\s+(.+)$')

# Branches are assigned per case after reviewing the actual Word text.
ALTERNATIVES = {
    2: {'1a', '1b', '1c'}, 3: {'2a'}, 4: {'4a'}, 6: {'处理期间学生取消'},
    7: {'删除分支'}, 8: {'学生选区提问时'}, 9: {'2a', 'UC25未取得足够证据', '3b'},
    10: {'1a', 'EP1满足审批条件'}, 11: {'2a', '学生离开页面'},
    12: {'2a', '2b'}, 13: {'1a', '2a'}, 14: {'2a', '网络重试同一提交'},
    15: {'2a', '3a'}, 16: {'学生取消或重试'}, 17: {'2a'}, 18: {'1a'},
    19: {'1a', '3a'}, 20: {'2a'}, 21: {'2a', '3a', '4a'}, 22: {'3a', '4b'},
    23: {'2a', '3a', '4b'}, 24: {'1a', '1b'}, 25: {'2a'},
    27: {'1a', '2a', '4a'}, 29: {'1a', '2a', '3a'},
}
SPLIT = {
    (4, '4a'): ('4a 学生取消删除时，系统保留原资源。', '4b 下载失败时，系统提示学生重试。'),
    (10, '4a'): ('4a 学生取消时，系统停止尚未执行的步骤并列明已保存成果。', '4b 连续失败、重复无进展或预算到限时，系统终止循环并交付已完成部分，说明停止原因。'),
    (11, '3a'): ('3b 同一决定重复提交时，系统沿用已记录决定和执行结果。', '3a 权限失效、目标变化或动作内容改动时，系统停止执行并要求重新核实和批准。'),
    (13, '4a'): ('4b 学生希望重新生成时，可转入UC12，原件及人工修改继续保留。', '4a 渲染失败或超时时，系统保留已保存的结构化内容，允许单独重试导出。'),
    (22, '4a'): ('4a 同一反馈重复提交时，系统使用原反馈标识返回既有结果。', '4c 网络中断或保存失败时，系统保留原进度并提示使用原反馈标识重试。'),
    (24, '1a'): ('1a 维护人员发起能力检查或配置时，系统检查服务可用性。配置调整后重新检查并说明影响。', '1c 配置调整失败时，系统保留原有效配置并说明失败原因。'),
}
TRACE_WORK = {
    '2.1': '账户与课程空间管理',
    '2.2': '资料导入与统一组织',
    '2.2、2.3': '资料处理状态与文档内容提取',
    '2.3': '文档与音视频理解',
    '3.1': '学习任务与现场恢复',
    '3.2': '课程问答与证据引用',
    '4.1、4.2': '自然语言任务与协同执行、操作审批与任务恢复',
    '4.2': '操作审批与任务恢复',
    '4.3、4.4': '个性化生成与内容要求、资源校验与持续使用',
    '4.4': '资源校验与持续使用',
    '5.1': '练习、卡片与代码实验',
    '5.2': '课程知识图谱',
    '6.2、6.3': '安全与隐私、保存、恢复与追溯',
    '第1、7章': '子系统范围与协作场景中的计划资源入口',
}
COLLABORATION = [
    ('UC27', 'UC29'),
    ('UC17、UC18、UC25', 'UC21'),
    ('UC22', 'UC28'),
    ('UC20', 'UC09、UC12'),
    ('UC10', 'UC23'),
]

def remove(element):
    element.getparent().remove(element)

def sentence_list(*items):
    return ' '.join(item.strip().rstrip('。') + '。' for item in items if item.strip())

def no_reference(text):
    return text.split('［', 1)[0].rstrip()

def format_section(fields):
    return [(label, fields[label]) for label in LABELS]

def standard_fields(case_id, name, body):
    number = int(case_id[2:])
    if number == 1:
        return format_section({
            '用例名称': case_id + ' ' + name,
            '用例简述': '学生建立有效会话，并可维护本人账户资料。',
            '参与者': '学生。',
            '正常事件流': ['1. 学生输入账号凭据并提交。', '2. 系统校验凭据并建立会话。', '3. 系统加载学生有权访问的课程。'],
            '前置事件流': '学生已有账户。维护本人账户资料前须已登录。',
            '后置事件流': '登录成功后形成有效会话。修改资料成功后，系统保存并展示更新结果。',
            '备选事件流': ['2a 已登录的学生可进入账户设置，提交本人资料的变更。系统校验后保存。'],
            '异常事件流': ['2b 凭据无效时，系统提示失败，不建立会话。', '2c 会话失效时，系统要求重新登录，并保留原有账户资料。'],
        })
    if body[0].startswith('所属与调用方'):
        return format_section({
            '用例名称': case_id + ' ' + name,
            '用例简述': '生成个性化学习计划（UC21）时，复用工作台提供的课程资料证据获取行为，取得可推荐资源与可定位来源。',
            '参与者': '课程资源与智能学习工作台子系统。检索增强服务按可用性参与。',
            '正常事件流': [line for line in body if re.match(r'^\d+\. ', line)],
            '前置事件流': 'UC21已明确学习目标。系统已取得账户、课程及允许使用的资料范围，并满足C1。',
            '后置事件流': 'UC21取得课程资源标识、来源位置及检索状态，按实际结果编排计划步骤。',
            '备选事件流': ['2a 资料未索引、失效或无命中时，系统返回其余可访问的证据，并标明资料缺口。'],
            '异常事件流': ['1a 发现越权资料时，系统拒绝对应访问，保护目标内容和元数据。', '2b 检索增强服务不可用时，系统返回仍能取得的授权证据，标明降级状态。'],
        })
    values = dict(line.split('  ', 1) for line in body if '  ' in line)
    participants, trigger = values['行为者与触发'].rsplit('。', 2)[:2]
    rel = no_reference(values.get('关系与来源', ''))
    if rel.startswith('无显式用例依赖'):
        rel = ''
    participants = {
        24: '维护人员。相应外部能力服务按检查目标参与',
        25: '检索增强服务按可用性参与',
        26: '渲染导出服务按资源的预览类型参与',
        27: '无独立外部参与者，由学习实践用例内部调用',
        29: '课程资源与智能学习工作台子系统，负责提供学习活动记录',
    }.get(number, participants)
    rules = values.get('业务规则', '').removeprefix('各类资源的验收要求见第六章。')
    start = body.index('替代与异常流程') + 1
    end = next(i for i, line in enumerate(body) if line.startswith('成功后置条件  '))
    alt, exc = [], []
    for branch in body[start:end]:
        tag = branch.split(' ', 1)[0] if re.match(r'^\d+[a-z] ', branch) else branch.split('。', 1)[0]
        if (number, tag) in SPLIT:
            a, e = SPLIT[number, tag]
            alt.append(a)
            exc.append(e)
        elif tag in ALTERNATIVES.get(number, set()):
            alt.append(branch)
        else:
            exc.append(branch)
    if not alt:
        alt.append('无独立备选路径。')
    exc.append(values['最小保证'])
    flow = [line for line in body if re.match(r'^\d+\. ', line)]
    return format_section({
        '用例名称': case_id + ' ' + name,
        '用例简述': sentence_list(values['目标'], rel),
        '参与者': sentence_list(participants),
        '正常事件流': flow,
        '前置事件流': sentence_list(values['前置条件'].replace('；', '。'), trigger, '本次所需信息包括' + values['输入'].replace('；', '、')),
        '后置事件流': sentence_list(values['成功后置条件'], rules),
        '备选事件流': alt,
        '异常事件流': exc,
    })

def insert_fields(anchor, fields):
    for label, value in fields:
        q = anchor.insert_paragraph_before()
        q.paragraph_format.first_line_indent = Pt(0)
        q.add_run(label).bold = True
        if isinstance(value, list):
            q.paragraph_format.keep_with_next = True
            for line in value:
                step = anchor.insert_paragraph_before(line.replace('；', '。'))
                step.paragraph_format.first_line_indent = Pt(0)
        else:
            q.add_run('  ' + value.replace('；', '。'))

def replace_text(paragraph, text):
    if paragraph.runs:
        paragraph.runs[0].text = text
        for run in paragraph.runs[1:]:
            remove(run._r)
    else:
        paragraph.add_run(text)

def revise(path, names):
    doc = Document(path)
    for paragraph in doc.paragraphs:
        if paragraph.text == '2.1 用例目录续':
            remove(paragraph._p)
    catalogues = [t for t in doc.tables if t.rows[0].cells[0].text == '编号']
    if len(catalogues) == 2:
        for row in catalogues[1].rows[1:]:
            catalogues[0]._tbl.append(deepcopy(row._tr))
        remove(catalogues[1]._tbl)
    for table in doc.tables:
        header = table.rows[0].cells[0].text
        if header == '工作台实验一来源':
            for row in table.rows[1:]:
                replace_text(row.cells[0].paragraphs[0], TRACE_WORK[row.cells[0].text])
        if header == '画像与规划实验一来源':
            for row in table.rows[1:]:
                label = re.sub(r'^(?:第\d章|\d\.\d)\s+', '', row.cells[0].text)
                replace_text(row.cells[0].paragraphs[0], label)
        if header == '两份报告中的用例':
            for row, (source, destination) in zip(table.rows[1:], COLLABORATION, strict=True):
                def label(group):
                    return '、'.join(f'{case_id} {names[case_id]}' for case_id in group.split('、'))
                replace_text(row.cells[0].paragraphs[0], label(source) + '\n→ ' + label(destination))
    paragraphs = doc.paragraphs
    positions = [i for i, p in enumerate(paragraphs) if CASE.match(p.text)]
    boundary = next(i for i, p in enumerate(paragraphs) if p.text.startswith('五 子系统协作'))
    for start, end in zip(positions, positions[1:] + [boundary]):
        heading = paragraphs[start]
        case_id, name = CASE.match(heading.text).groups()
        old = paragraphs[start+1:end]
        fields = standard_fields(case_id, name, [p.text for p in old])
        insert_fields(paragraphs[end], fields)
        for paragraph in old:
            remove(paragraph._p)
    body = doc._element.body
    for item in list(body):
        if item.tag != qn('w:p'):
            continue
        text = ''.join(item.xpath('.//w:t/text()'))
        if text.startswith(('六 生成资源约束', '5.2 非功能要求落点', '参考资料')):
            tail = [item] + list(item.itersiblings())
            for element in tail:
                if element.tag != qn('w:sectPr'):
                    remove(element)
            break
    for p in doc.paragraphs:
        if p.text.startswith('人形符号表示行为者'):
            replace_text(p, p.text.replace('主成功流程', '正常事件流'))
    doc.save(HERE / path.name)

paths = sorted(OUTPUT.glob('[0-9]*实验2.docx'))
names = {match[1]: match[2] for path in paths for p in Document(path).paragraphs if (match := CASE.match(p.text))}
for path in paths:
    revise(path, names)
