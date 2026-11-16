from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

folder = Path(__file__).resolve().parent
root = folder.parents[2]
output = root / 'output/docx'
original = Document(output / 'Synapse-Link_实验1_需求分析.docx')
source = [p.text.strip() for p in original.paragraphs if p.text.strip()]


def between(start, end):
    first = next(i for i, line in enumerate(source) if line.startswith(start))
    last = next(i for i, line in enumerate(source) if line.startswith(end))
    return source[first:last]


workspace_scope = """## 一 需求依据与子系统范围
Synapse Link 面向大学生的个人课程学习。学生在同一课程空间中管理资料、开展学习任务、向智能体提问或生成学习资源，也能根据学习画像安排和调整后续计划。需求主要依据项目技术文档、演示材料和源码中的业务流程梳理[1–3]。
课程资源与智能学习工作台子系统负责账户和课程空间、资料处理、工作台、问答、智能体任务、资源生成、学习实践及课程知识图谱。课程空间确定资料、活动和学习数据的归属，工作台保存一次复习或实验的资料范围、布局及进度。
本子系统向学习画像与个性化规划子系统提供可访问的资料、概念关系和学习活动记录。对方根据有效记录形成画像，并结合图谱先修关系和可用资料生成计划。学生可从计划打开对应的工作台、资料或练习。本子系统按授权读取有效画像辅助问答和生成，优先遵循学生当前明确指定的资料范围、难度和输出形式。"""

practice = """## 五 学习实践与课程知识图谱需求
### 5.1 练习、卡片与代码实验
学生应能在工作台中打开已有练习，完成作答并查看判定和解析。系统应保留每次尝试所用的题目版本、提交时间和实际结果。同一提交在网络重试后应返回已有处理结果；学生主动重做时，应记录新的尝试。卡片复习应允许学生先回忆再查看答案，并对当前卡片给出掌握反馈。关闭复习界面后，学生应能查看已经完成的记录。
学生应能运行和重跑代码实验，并区分测试通过、测试未通过、程序报错及超时等结果。系统向画像与规划子系统提供实际提交或运行结果、来源和课程归属。有可核对的知识点关联时，应一并提供。仅打开资料、启动练习或发生运行超时的事实应准确记录，使接收方能够判断其是否可作为学习证据。"""

workspace_end = """## 六 性能与非功能需求
### 6.1 响应与任务处理
在固定测试设备、正常本地网络和单课程不超过一千条资源元数据的条件下，资源列表、工作台列表和已保存内容的查看等常规操作，以百分之九十五的请求在三秒内完成为验收目标。索引、音视频分析、图谱构建和资源生成应在五秒内反馈是否受理，并提供可查询的处理状态。外部服务超时应指出受影响的环节及可重试的操作，学生等待期间仍可查看资料和编辑笔记。
### 6.2 安全与隐私
系统应在资料读取、下载、检索、工具调用和保存时检查账户及课程归属，拒绝跨课程访问和越出允许目录的文件操作。发送给外部模型的资料应限于当前任务所需范围。学生输入或模型生成的代码应在受限环境中运行，限制运行时间和可访问资源。代码运行和交互式讲解应与认证信息、课程文件和后端服务隔离。
### 6.3 保存、恢复与追溯
已保存的笔记、资源、工作台布局和任务状态应能在刷新或重新登录后恢复。模型、检索、渲染和媒体服务失败时，应保留已落地的内容，标明可用部分与待处理部分。取消任务应停止尚未执行的写入，并列明已保存的结果。课程数据和文件应支持备份与恢复，恢复后应能检查资料引用和索引是否一致。
问答引用、审批决定、工具执行结果和资源版本应能回查。界面应显示当前课程、工作台和资料范围；资料失效、权限变化或任务失败时，应指出受影响对象和可采取的操作。核心学习流程应能通过常用桌面浏览器完成。
## 七 子系统协作场景
学生复习图的遍历时，可将讲义导入课程，在工作台中指定范围并要求智能体生成练习。系统读取授权资料，按确认的题型和难度校验并保存题目。学生作答后，工作台提供实际结果、来源和关联概念。画像与规划子系统据此更新近期状态；学生要求调整计划时，可结合图谱建议先复习队列，再完成广度优先遍历练习。学生确认后可从计划返回工作台继续学习。原讲义、题目版本、作答记录和计划中的资源引用应能相互核对。"""

core = between('二、账户', '五、知识组织')
core = [re.sub(r'^([二三四])、', r'## \1 ', line) if re.match(r'^[二三四]、', line)
        else '### ' + line if re.match(r'^\d\.\d ', line) else line for line in core]
for index, line in enumerate(core):
    if line.startswith('学生应能创建、查看'):
        core[index] = line.replace('资料检索、资源生成和计划操作', '资料检索和资源生成')
    if line.startswith('学生应能提出包含'):
        core[index] = line.replace('知识分析、学习诊断、规划、资源生成和文件操作等专业能力',
                                   '知识分析、资源生成和文件操作等能力。需要个性化依据时，应读取已授权的有效画像；需要调整计划时，应请求画像与规划子系统提供候选结果。各环节应')
        core[index] = core[index].replace('各环节应，共享', '各环节应共享')
graph = between('5.1 课程知识图谱', '5.2 学习证据')
graph[0] = '### 5.2 课程知识图谱'
graph.append('系统应向画像与规划子系统提供当前课程中可核对的概念、先修关系和来源位置。被标记为待核查的关系应带上状态，供接收方判断是否可用于安排学习顺序。')
refs = between('参考资料', '[3]') + [source[-1]]
refs[0] = '## 参考资料'
workspace = '\n'.join([workspace_scope, *core, practice, *graph, workspace_end, *refs])


def set_face(style, face):
    style.font.name = face
    style.font.color.rgb = RGBColor(0, 0, 0)
    fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    for attribute in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
        fonts.set(qn('w:' + attribute), face)


def build(filename, subsystem, identity, content, author='', line_height=19):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.1)
    sec.left_margin = sec.right_margin = Cm(2.5)
    sec.footer_distance = Cm(1)

    normal = doc.styles['Normal']
    set_face(normal, 'Songti SC')
    normal.font.size = Pt(12)
    p = normal.paragraph_format
    p.line_spacing = Pt(line_height)
    p.space_after = Pt(4)
    p.first_line_indent = Pt(24)
    p.widow_control = True
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for name, size, before, after in [('Title', 18, 0, 6), ('Subtitle', 12, 0, 5),
                                       ('Heading 1', 13, 9, 4), ('Heading 2', 12, 5, 3)]:
        style = doc.styles[name]
        set_face(style, 'Heiti SC')
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.italic = False
        p = style.paragraph_format
        p.first_line_indent = Pt(0)
        p.keep_with_next = True
        p.space_before, p.space_after = Pt(before), Pt(after)
        p.line_spacing = 1.25
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for node in style.element.xpath('.//w:pBdr'):
            node.getparent().remove(node)

    doc.add_paragraph('实验一 需求分析', 'Title').alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(f'Synapse Link 智能学习辅助平台\n{subsystem}子系统', 'Subtitle').alignment = WD_ALIGN_PARAGRAPH.CENTER
    header = doc.add_paragraph(identity)
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header.paragraph_format.first_line_indent = Pt(0)
    header.paragraph_format.keep_with_next = True

    for line in content.splitlines():
        if line.startswith('### '):
            doc.add_paragraph(line[4:], 'Heading 2')
        elif line.startswith('## '):
            doc.add_paragraph(line[3:], 'Heading 1')
        elif line.startswith('['):
            para = doc.add_paragraph(line)
            para.paragraph_format.first_line_indent = Pt(0)
            para.paragraph_format.line_spacing = Pt(16)
            para.paragraph_format.space_after = Pt(2)
        elif line:
            doc.add_paragraph(line)

    for node in sec._sectPr.findall(qn('w:docGrid')):
        sec._sectPr.remove(node)
    for paragraph in doc.paragraphs:
        snap = OxmlElement('w:snapToGrid')
        snap.set(qn('w:val'), '0')
        paragraph._p.get_or_add_pPr().append(snap)
        face = 'Songti SC' if paragraph.style.name == 'Normal' else 'Heiti SC'
        for run in paragraph.runs:
            run.font.name = face
            run.font.color.rgb = RGBColor(0, 0, 0)
            run.font.size = paragraph.style.font.size
            fonts = run._element.get_or_add_rPr().get_or_add_rFonts()
            for attribute in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
                fonts.set(qn('w:' + attribute), face)

    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.first_line_indent = Pt(0)
    footer.paragraph_format.space_after = Pt(0)
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'PAGE')
    footer._p.append(field)

    doc.core_properties.title = f'实验一 需求分析 {subsystem}'
    doc.core_properties.subject = 'Synapse Link 智能学习辅助平台'
    doc.core_properties.author = author
    doc.save(output / filename)
    assert not doc.tables and not doc.inline_shapes
    print(filename, '正文字符数', len(content.split('## 参考资料')[0]))


build('2412411001_朱业鑫_实验1.docx', '课程资源与智能学习工作台',
      '2412411001  朱业鑫', workspace, '朱业鑫', line_height=17.5)
build('Synapse-Link_实验1_学习画像与个性化规划_讨论稿.docx', '学习画像与个性化规划',
      '分工讨论稿 · 由负责同学核对和完善', (folder / '画像与规划.md').read_text())
