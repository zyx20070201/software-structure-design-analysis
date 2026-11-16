from copy import deepcopy
from pathlib import Path
from shutil import copy2

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.shared import Pt

work = Path(__file__).resolve().parent
output = work.parents[2] / 'output/docx'

contest = ('第十五届“中国软件杯”大学生软件设计大赛', 'A3：基于大模型的个性化资源生成与学习多智能体系统开发', '2026', 'https://www.cnsoftbei.com/content-3-1286-1.html')
notebook_study = ('Google', '6 NotebookLM features to help students learn', '2025-09-08', 'https://blog.google/innovation-and-ai/models-and-research/google-labs/notebooklm-student-features/')
notebook_chat = ('Google', 'Use chat in Gemini Notebook', '', 'https://support.google.com/gemininotebook/answer/16179559')
notion_search = ('Notion', 'Enterprise search in Notion', '', 'https://www.notion.com/en-gb/help/enterprise-search')
notion_tasks = ('Notion', 'Database properties', '', 'https://www.notion.com/help/database-properties')

workspace = (
    '本项目选题源于第十五届“中国软件杯”A3 赛题《基于大模型的个性化资源生成与学习多智能体系统开发》[1]。'
    '需求分析围绕学生从整理课程资料到完成一次复习或实验的过程展开。产品调研关注学生如何依据指定资料提问、回查来源，并把资料转化为练习和复习卡片[2–3]，也关注工作空间内的资料检索及范围选择[4]。'
    '结合高校课程学习场景，本子系统应支持学生在课程空间内集中管理资料，在单次学习任务中选定资料范围，从回答回到原文，并将生成的练习、卡片等资源保存到当前课程，供后续复习使用。'
)
profile = (
    '本项目选题源于第十五届“中国软件杯”A3 赛题[1]。产品调研关注答题后的解析与来源回查[2]，以及按任务状态和日期跟踪进度的方式[3]。'
    '结合课程复习场景，本子系统应让学生回查并纠正画像判断，并根据学习证据、知识点先修关系和可用时间提出分步计划，供学生确认和修订。'
)


def add_link(paragraph, label, url):
    element = OxmlElement('w:hyperlink')
    element.set(qn('r:id'), paragraph.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True))
    run = OxmlElement('w:r')
    run_properties = OxmlElement('w:rPr')
    underline = OxmlElement('w:u')
    underline.set(qn('w:val'), 'single')
    run_properties.append(underline)
    run.append(run_properties)
    text = OxmlElement('w:t')
    text.text = label
    run.append(text)
    element.append(run)
    paragraph._p.append(element)


def revise(name, new_basis, references):
    original_path = output / name
    copy2(original_path, work / '原稿' / name)
    doc = Document(original_path)
    original = [p.text for p in doc.paragraphs]
    matches = [i for i, s in enumerate(original) if '由于本项目来自' in s]
    assert len(matches) == 1
    index, = matches
    intro = doc.paragraphs[index]
    insertion = doc.paragraphs[index + 1].insert_paragraph_before(new_basis, style=intro.style)
    if intro._p.pPr is not None:
        insertion._p.insert(0, deepcopy(intro._p.pPr))
    remove_remainder = False
    for run in intro.runs:
        prefix, found, _ = run.text.partition('由于本项目来自')
        if found:
            if prefix:
                run.text = prefix
            else:
                intro._p.remove(run._r)
            remove_remainder = True
        elif remove_remainder:
            intro._p.remove(run._r)
    assert intro.text == original[index].split('由于本项目来自')[0]
    assert not any(p.text.strip() == '参考资料' for p in doc.paragraphs)
    if not doc.paragraphs[-1].text:
        last = doc.paragraphs[-1]._p
        last.getparent().remove(last)
    heading = doc.add_paragraph('参考资料', 'Heading 1')
    heading.paragraph_format.keep_with_next = True
    for i, (author, title, date, url) in enumerate(references, 1):
        entry = doc.add_paragraph(f'[{i}] {author}. ')
        fmt = entry.paragraph_format
        fmt.left_indent = Pt(17)
        fmt.first_line_indent = Pt(-17)
        fmt.line_spacing = Pt(14)
        fmt.space_after = Pt(2)
        fmt.keep_together = True
        fmt.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_link(entry, title, url)
        entry.add_run('[EB/OL].' + (f' {date}.' if date else ''))
        if i == 1:
            entry.add_run('  ')
            add_link(entry, '高校赛题公告', 'https://www.cuit.edu.cn/info/1006/16577.htm')
    paragraphs = [p.text for p in doc.paragraphs]
    assert paragraphs[:index] == original[:index]
    assert paragraphs[index + 2:paragraphs.index('参考资料')] == original[index + 1:-1]
    doc.save(work / '修订稿' / name)


revise('2412411001_朱业鑫_实验1.docx', workspace, [contest, notebook_study, notebook_chat, notion_search])
revise('Synapse-Link_实验1_学习画像与个性化规划_讨论稿.docx', profile, [contest, notebook_study, notion_tasks])
