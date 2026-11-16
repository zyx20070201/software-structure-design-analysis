import json
import re
from pathlib import Path
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

root = Path(__file__).resolve().parent
slides = json.loads((root / "content.json").read_text())
doc = Document()
doc.core_properties.title = "Synapse Link 期中汇报讲稿"
doc.core_properties.subject = "软件系统分析与设计课程期中汇报"
doc.core_properties.author = "朱业鑫"
s = doc.sections[0]
s.page_height = Inches(11)
s.page_width = Inches(8.5)
s.top_margin = Inches(0.65)
s.bottom_margin = Inches(0.6)
s.left_margin = Inches(0.89)
s.right_margin = Inches(0.89)

def font(style, size, bold=False, color="000000"):
    style.font.name = "Microsoft YaHei"
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = False
    style.font.color.rgb = RGBColor.from_string(color)
    fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    fonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    for attr in ["asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"]:
        fonts.attrib.pop(qn(f"w:{attr}"), None)
    color_element = style.element.rPr.find(qn("w:color"))
    for attr in ["themeColor", "themeTint", "themeShade"]:
        color_element.attrib.pop(qn(f"w:{attr}"), None)

def layout(style, before, after, line, keep_with_next=False):
    pf = style.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep_with_next
    pf.keep_together = True

title = doc.styles["Title"]
font(title, 27, True)
layout(title, 0, 6, Pt(36),True)
subtitle=doc.styles["Subtitle"]
font(subtitle, 11.5)
layout(subtitle, 0, 14, Pt(17),True)
h=doc.styles["Heading 1"]
font(h, 14, True)
layout(h, 9, 3, Pt(21), True)
for style in (title,subtitle,h):
    for border in style.element.xpath("./w:pPr/w:pBdr"):
        border.getparent().remove(border)
    style.paragraph_format.left_indent = Inches(0)
    style.paragraph_format.right_indent = Inches(0)

body=doc.styles["Normal"]
font(body, 13)
layout(body, 0, 6, Pt(20))
cue=doc.styles.add_style("Presenter cues",WD_STYLE_TYPE.PARAGRAPH)
font(cue,10.5,False,"3E5B59")
layout(cue,0,4,Pt(15),True)

def add_slide(i):
    slide = slides[i-1]
    title = "需求概述" if i==1 else ("总结" if i==9 else slide["title"])
    doc.add_paragraph(f"{i:02d}    {slide['time']}    {title}", "Heading 1")
    doc.add_paragraph(slide["cue"], "Presenter cues")
    doc.add_paragraph(slide["speech"])

doc.add_paragraph("Synapse Link 期中汇报讲稿", "Title")
doc.add_paragraph("朱业鑫    正文目标 4 分 50 秒    预留 10 秒缓冲\n每段标题对应一页 PPT，绿色小字为指图及翻页提示。", "Subtitle")
for i in range(1,6):
    add_slide(i)

page_two_title = doc.add_paragraph("数据建模与系统动态建模", "Title")
page_two_title.paragraph_format.page_break_before = True
doc.add_paragraph("2:10 进入数据建模    2:50 切到时序图    4:35 收尾", "Subtitle")
for i in range(6,10):
    add_slide(i)

out = root.parents[1] / "output/期中汇报/Synapse Link 五分钟汇报讲稿.docx"
doc.save(out)
for i,s in enumerate(slides,1):
    n=len(re.findall(r'[\u4e00-\u9fff]|[a-zA-Z]+',s['speech']))
    print(f"{i:02d} {s['time']} {n}")
print(out)
