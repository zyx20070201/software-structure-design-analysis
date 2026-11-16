from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
root=Path('/Users/zhuyexin/Desktop/软件结构设计分析')
text=(root/'tmp/实验1/正文.md').read_text()
doc=Document(); sec=doc.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
sec.top_margin=Cm(2.3);sec.bottom_margin=Cm(2.2);sec.left_margin=Cm(2.6);sec.right_margin=Cm(2.6)
sec.header_distance=Cm(1);sec.footer_distance=Cm(1)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2']:
 st=doc.styles[name];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0)
 st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'宋体' if name=='Normal' else '黑体')
 st.font.size=Pt(12)
n=doc.styles['Normal'];n.paragraph_format.line_spacing=Pt(20);n.paragraph_format.space_after=Pt(3);n.paragraph_format.first_line_indent=Pt(24)
n.paragraph_format.widow_control=True
for name,size in [('Title',18),('Subtitle',14),('Heading 1',14),('Heading 2',12)]:
 st=doc.styles[name];st.font.size=Pt(size);st.font.bold=True
 pf=st.paragraph_format;pf.first_line_indent=Pt(0);pf.keep_with_next=True;pf.space_before=Pt(12 if name=='Heading 1' else 6);pf.space_after=Pt(6);pf.line_spacing=1.25
for line in text.splitlines():
 if not line.strip():continue
 if line.startswith('# '):
  p=doc.add_paragraph(line[2:],'Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 elif line.startswith('## Synapse'):
  p=doc.add_paragraph(line[3:],'Subtitle');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 elif line.startswith('## '):p=doc.add_paragraph(line[3:],'Heading 1')
 elif line.startswith('### '):p=doc.add_paragraph(line[4:],'Heading 2')
 else:
  p=doc.add_paragraph(line)
  if line.startswith(('项目选题','承担范围')):
   p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.space_after=Pt(2);p.paragraph_format.keep_with_next=True
  elif line.startswith('['):
   p.paragraph_format.first_line_indent=Pt(0);p.paragraph_format.line_spacing=Pt(16);p.paragraph_format.space_after=Pt(2)
  else:p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
# Apply explicit installed CJK fonts and remove inherited decorative styles.
for st in doc.styles:
 if st.type == 1:
  for node in list(st.element.xpath('.//w:pBdr')): node.getparent().remove(node)
for node in list(sec._sectPr.findall(qn('w:docGrid'))): sec._sectPr.remove(node)
for p in doc.paragraphs:
 snap=OxmlElement('w:snapToGrid');snap.set(qn('w:val'),'0');p._p.get_or_add_pPr().append(snap)
 heading=p.style.name in ['Title','Subtitle','Heading 1','Heading 2']
 for r in p.runs:
  face='Heiti SC' if heading else 'Songti SC'
  r.font.name=face;r.font.color.rgb=RGBColor(0,0,0);r.font.italic=False
  rf=r._element.get_or_add_rPr().get_or_add_rFonts()
  for k in list(rf.attrib):del rf.attrib[k]
  for a in ['ascii','hAnsi','eastAsia','cs']:rf.set(qn('w:'+a),face)
  r.font.size=Pt(18 if p.style.name=='Title' else 14 if p.style.name in ['Subtitle','Heading 1'] else 10.5 if p.text.startswith('[') else 12)
# Plain footer with page number
p=sec.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.first_line_indent=Pt(0)
p.add_run('第 ')
f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');p._p.append(f);p.add_run(' 页')
for run in p.runs:run.font.size=Pt(10.5);run.font.name='宋体'
doc.core_properties.title='实验一 需求分析文字描述';doc.core_properties.subject='Synapse Link 智能学习辅助平台 完整系统';doc.core_properties.author='';doc.core_properties.keywords='需求分析,实验一,Synapse Link'
out=root/'output/docx/Synapse-Link_实验1_需求分析.docx';doc.save(out)
print(out);print('正文字符数',len(text));print('段落数',len(doc.paragraphs));print('表格数',len(doc.tables));print('图片数',len(doc.inline_shapes))
