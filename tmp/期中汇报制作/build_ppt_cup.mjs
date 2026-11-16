import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const build = path.dirname(fileURLToPath(import.meta.url));
const workspaceDir = path.resolve(build, '../..');
const skill = '/Users/zhuyexin/.codex/plugins/cache/openai-primary-runtime/presentations/26.1111.10930/skills/presentations';
const python = '/Users/zhuyexin/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3';
const finalPath = path.join(workspaceDir, 'output/期中汇报/Synapse Link 期中汇报（含参赛界面）.pptx');
const content = JSON.parse(await fs.readFile(path.join(build, 'content.json'), 'utf8'));
const descriptions = JSON.parse(await fs.readFile(path.join(build, 'right_descriptions.json'), 'utf8'));
const ppt = Presentation.create({slideSize: {width:1280, height:720}});
const ink = '#14292C';
const dark = '#0C282A';
const teal = '#006D70';
const mint = '#ACE2D0';
const muted = '#4C6667';
const white = '#FFFFFF';
const font = 'Microsoft YaHei';
const latin = 'Aptos';

function rect(slide, name, x, y, w, h, fill) {
  return slide.shapes.add({name, geometry:'rect', position:{left:x,top:y,width:w,height:h}, fill,
    line:{fill:'none',width:0}});
}
function label(slide, name, value, x, y, w, h, options={}) {
  const s = slide.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},
    fill:options.fill ?? 'none',line:{fill:'none',width:0}});
  s.text=value;
  s.text.style={typeface:options.font ?? font,fontSize:options.size ?? 24, bold:options.bold ?? false,
    color:options.color ?? ink, alignment:options.align ?? 'left', verticalAlignment:'middle',
    insets:0, autoFit:'none', wrap:'none'};
  return s;
}
async function img(slide, filename, alt, x, y, w, h, fit='contain') {
  slide.images.add({blob:await fs.readFile(path.join(build, 'figures',filename+'.png')),contentType:'image/png',
    alt,fit,position:{left:x,top:y,width:w,height:h}});
}
function note(slide, item, source) {
  slide.speakerNotes.text = [item.time+'  '+item.cue, item.speech, source].filter(Boolean).join('\n\n');
}
function footer(slide, index, source) {
  rect(slide,'Footer rule',54,656,1172,1,'#D9E5E2');
  label(slide,'Source caption',source,56,668,1080,24,{size:14,color:muted});
  label(slide,'Slide number',String(index).padStart(2,'0')+' / 09',1135,664,90,30,{size:17,font:latin,color:muted,align:'right'});
}
function includeLabel(slide, position, box, i) {
  const sx=position.w/2048, sy=position.h/box.imageHeight;
  label(slide,'UML include '+i,'«include»',
    position.x+box.x*sx,position.y+box.y*sy,box.w*sx,box.h*sy,
    {font:latin,size:15,color:teal,align:'center',fill:white});
}
async function model(item, index) {
  const slide=ppt.slides.add();
  slide.background.fill=white;
  label(slide,'Model type',item.kind,55,36,1158,34,{size:21,bold:true,color:teal});
  label(slide,'Slide title',item.title,53,72,1165,64,{size:49,bold:true});
  rect(slide,'Title rule',54,150,1172,1,'#D9E5E2');
  const w=831, h=w*item.size[1]/item.size[0];
  const picture={x:53,y:163+(479-h)/2,w,h};
  await img(slide,item.figure,item.title+'，'+item.source,picture.x,picture.y,picture.w,picture.h);
  const includeBoxes={
    'use-plan': [{x:934,y:416,w:201,h:46,imageHeight:910}],
    'use-ai': [{x:903,y:312,w:207,h:48,imageHeight:912},
               {x:903,y:455,w:207,h:50,imageHeight:912},
               {x:903,y:660,w:207,h:50,imageHeight:912}],
  };
  includeBoxes[item.figure]?.forEach((box,i)=>includeLabel(slide,picture,box,i));
  rect(slide,'Annotation separator',908,192,1,420,'#D9E5E2');
  descriptions[item.figure].forEach(([head,lines],ix)=>{
    const y=206+ix*203;
    label(slide,'Key point '+(ix+1),head,933,y,292,36,{size:26,bold:true,color:teal});
    lines.forEach((line,n)=>label(slide,'Key point detail '+ix+' '+n,line,934,y+48+n*30,299,30,{size:21}));
  });
  footer(slide,index,item.source);
  note(slide,item,'图示来源：'+item.source);
}
async function screen(slide, name, description, x, y, maxW, maxH, ratio, shade='#406260') {
  const w=Math.min(maxW,maxH*ratio), h=w/ratio;
  const left=x+(maxW-w)/2, top=y+(maxH-h)/2;
  rect(slide,name+' frame',left-1,top-1,w+2,h+2,shade);
  slide.images.add({
    blob:await fs.readFile(path.join(build,'figures',name+'.jpg')),
    contentType:'image/jpeg', alt:description, fit:'contain',
    position:{left,top,width:w,height:h},
  });
  return {left,top,bottom:top+h};
}
async function cover(item) {
  const slide=ppt.slides.add();
  slide.background.fill=dark;
  label(slide,'Course and assignment','软件系统分析与设计    期中汇报',60,68,625,38,{size:23,color:mint});
  label(slide,'Project name','Synapse Link',55,174,575,108,{font:latin,size:84,bold:true,color:white});
  label(slide,'Platform name','智能学习辅助平台',62,280,552,68,{size:48,bold:true,color:white});
  label(slide,'Platform position','面向大学生的一站式个人学习平台',63,371,530,42,{size:25,color:'#D1E8E2'});
  label(slide,'Platform mode','课程资源管理、Agentic 辅导与个性化规划',63,416,550,38,{size:22,color:'#C2DAD6'});
  label(slide,'Case','汇报案例  广度优先遍历复习',63,503,548,38,{size:23,color:mint});
  label(slide,'Presenter','朱业鑫   2412411001',63,634,500,34,{size:21,color:'#D1E8E2'});

  label(slide,'Cover screenshot title','学习工作台',620,142,590,42,{size:30,bold:true,color:white});
  const shot=await screen(slide,'cup-workbench','参赛版工作台，左侧是课程视频与资料，中间是学习笔记，右侧是 AI 助手。',620,201,605,304,3568/1792);
  label(slide,'Cover screenshot caption','视频与资料、笔记和 AI 助手在同一个学习现场。',shot.left,shot.bottom+18,605,34,{size:21,color:'#D1E8E2'});
  label(slide,'Cover image source','参赛版本界面  /  中国软件杯技术文档 图 5.19',shot.left,shot.bottom+58,605,29,{size:16,color:mint});
  note(slide,item,'界面出处：《Synapse-Link-技术文档》图 5.19，PDF 第 45 页。截图为数据库课程示例，本次口述采用广度优先遍历案例。');
}

async function closing(item) {
  const slide=ppt.slides.add();
  slide.background.fill=dark;
  label(slide,'Project name','Synapse Link',64,54,600,52,{font:latin,size:33,bold:true,color:mint});
  label(slide,'Closing title',item.title,60,112,1160,84,{size:58,bold:true,color:white});
  rect(slide,'Closing rule',64,208,1152,1,'#47706C');
  const steps=[
    ['课程资料','从讲义出发，在工作台答疑和练习。'],
    ['学习画像','根据作答和反馈，了解下一步要补什么。'],
    ['个性化计划','学生确认安排后，按步骤回到推荐资源。'],
  ];
  steps.forEach(([heading,body],i)=>{
    const y=238+i*104;
    label(slide,'Closing heading '+i,heading,64,y,525,42,{size:28,bold:true,color:mint});
    label(slide,'Closing detail '+i,body,65,y+43,540,34,{size:22,color:'#E2F0EA'});
  });
  label(slide,'Thanks','谢谢大家',64,621,390,40,{size:26,color:'#E2F0EA'});

  label(slide,'Plan screenshot title','计划阶段与步骤',645,228,565,38,{size:24,bold:true,color:white});
  const shot=await screen(slide,'cup-plan-detail','参赛版本学习计划局部截图，左侧是学习阶段，右侧是当前选中阶段的步骤详情。',645,278,568,350,1.419);
  label(slide,'Plan screenshot source','参赛版本界面局部  /  中国软件杯技术文档 图 5.10',shot.left,shot.bottom+16,570,26,{size:16,color:mint});
  note(slide,item,'界面出处：《Synapse-Link-技术文档》图 5.10，PDF 第 38 页。第 10–11 页为问答备查页。');
}

async function appendix({title,file,alt,ratio,caption,source,notes,points,ix}) {
  const slide=ppt.slides.add();
  slide.hidden=true;
  slide.background.fill=white;
  label(slide,'Appendix type','界面附录    '+caption,55,36,1160,34,{size:21,bold:true,color:teal});
  label(slide,'Slide title',title,53,72,1165,64,{size:49,bold:true});
  rect(slide,'Title rule',54,150,1172,1,'#D9E5E2');
  await screen(slide,file,alt,54,176,828,446,ratio,'#CDDCD9');
  rect(slide,'Annotation separator',908,191,1,414,'#D9E5E2');
  points.forEach(([heading,lines],i)=>{
    const y=208+i*195;
    label(slide,'Appendix point '+i,heading,932,y,291,37,{size:26,bold:true,color:teal});
    lines.forEach((line,j)=>label(slide,'Appendix detail '+i+' '+j,line,933,y+46+j*30,300,30,{size:21}));
  });
  rect(slide,'Footer rule',54,656,1172,1,'#D9E5E2');
  label(slide,'Source caption',source,56,668,1080,24,{size:15,color:muted});
  label(slide,'Appendix page','附录 '+ix+' / 02',1085,664,140,30,{size:17,color:muted,align:'right'});
  slide.speakerNotes.text=notes+'\n\n'+source;
}

await cover(content[0]);
for(const [i,item] of content.slice(1,-1).entries()) await model(item,i+2);
await closing(content.at(-1));
await appendix({
  title:'智能体调用 AI Studio 生成练习',file:'cup-agent-detail',ratio:1.766,
  alt:'参赛版界面局部，左侧为智能体对话和工具结果，右侧为生成的 SQL 练习。',
  caption:'智能体与资源生成',ix:'01',
  source:'中国软件杯技术文档 图 5.16  /  PDF 第 42 页  /  截图局部',
  notes:'可在问答时展示。右侧是生成的 SQL 练习，左侧保留提出任务及调用能力的过程。课程规格中对写入审批与恢复的要求见主讲第 7 页。',
  points:[
    ['左侧对话',['学生用自然语言提出出题任务。','智能体结合课程资料，把任务','交给 AI Studio 生成练习。']],
    ['右侧练习',['生成后，学生可直接查看题目','并继续作答。课程规格中的写入','审批规则见主讲第 7 页。']],
  ],
});
await appendix({
  title:'学习画像与活动记录',file:'cup-profile-detail',ratio:2.000,
  alt:'参赛版学习画像局部截图，上方是学习统计，下方列出画像经验和历史记录。',
  caption:'学习事实与画像',ix:'02',
  source:'中国软件杯技术文档 图 5.11  /  PDF 第 39 页  /  截图局部',
  notes:'可在问答时展示。上方是学习统计，下方展示画像和活动相关条目。课堂报告对学习事件、证据和画像的建模关系见主讲第 5 页。',
  points:[
    ['上方学习统计',['学生可以查看近期学习活动，','了解不同阶段的学习进展。']],
    ['下方画像与记录',['页面呈现画像条目和相关记录。','在期中规格中，画像判断保留','依据，可回查相关学习事实。']],
  ],
});

const draft=path.join(build,'candidate-cup.pptx');
await (await PresentationFile.exportPptx(ppt)).save(draft);
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const result=await finalizePresentation({
  workspaceDir,candidatePath:draft,finalPath,pythonExecutable:python,
  integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],
  explicitTotalSlideCount:11,fontPolicy:{basis:'design',families:[font,latin]},
  verifyArtifactToolImport:true,receiptPath:path.join(build,'qa/pptx-cup.validation.json'),
});
console.log(JSON.stringify(result));
