import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const build = path.dirname(fileURLToPath(import.meta.url));
const workspaceDir = path.resolve(build, '../..');
const skill = '/Users/zhuyexin/.codex/plugins/cache/openai-primary-runtime/presentations/26.1111.10930/skills/presentations';
const python = '/Users/zhuyexin/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3';
const finalPath = path.join(workspaceDir, 'output/期中汇报/Synapse Link 期中汇报（图文详解版）.pptx');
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
async function cover(item) {
  const slide=ppt.slides.add();
  slide.background.fill=dark;
  await img(slide,'cover','插图：一名大学生在电脑和纸质课程笔记前学习',704,0,576,720,'cover');
  label(slide,'Course and assignment','软件系统分析与设计    期中汇报',60,65,625,38,{size:23,color:mint});
  label(slide,'Project name','Synapse Link',55,167,640,119,{font:latin,size:98,bold:true,color:white});
  label(slide,'Platform name','智能学习辅助平台',62,285,605,68,{size:53,bold:true,color:white});
  label(slide,'Platform position','面向大学生的一站式个人学习平台',63,381,610,42,{size:27,color:'#D1E8E2'});
  label(slide,'Platform mode','课程资源管理、Agentic 辅导与个性化规划',63,438,625,38,{size:23,color:'#C2DAD6'});
  label(slide,'Case','案例  数据结构中的广度优先遍历复习',63,511,615,38,{size:23,color:mint});
  label(slide,'Presenter','朱业鑫   2412411001',63,636,610,30,{size:21,color:'#D1E8E2'});
  label(slide,'Case prompt','半小时怎么复习？',745,54,294,40,{size:27,bold:true,color:mint});
  ['学生从讲义入手，完成一组练习，','再根据作答调整下一步安排。'].forEach((line,i)=>{
    label(slide,'Cover case detail '+i,line,746,107+i*30,335,28,{size:21,color:'#E2F0EA'});
  });
  note(slide,item,'封面插图由 ImageGen 生成，用于呈现大学生个人学习情境。');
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
function closing(item) {
  const slide=ppt.slides.add();
  slide.background.fill=dark;
  label(slide,'Project name','Synapse Link',64,60,600,52,{font:latin,size:33,bold:true,color:mint});
  label(slide,'Closing title',item.title,60,151,1160,91,{size:66,bold:true,color:white});
  rect(slide,'Closing rule',64,269,1152,1,'#47706C');
  const steps=[
    ['课程资料','讲义支持答疑与练习'],
    ['学习画像','作答为学习判断提供依据'],
    ['个性化计划','推荐步骤带学生回到资料与练习'],
  ];
  steps.forEach(([heading,body],i)=>{
    const x=64+i*390;
    label(slide,'Closing heading '+i,heading,x,319,375,58,{size:38,bold:true,color:mint});
    label(slide,'Closing detail '+i,body,x,391,380,42,{size:25,color:'#E2F0EA'});
  });
  ['学生确认计划后，可直接打开推荐讲义。','完成练习后，新的作答与反馈又会成为','下一次调整计划的依据。'].forEach((line,i)=>{
    label(slide,'Closing plan detail '+i,line,844,451+i*32,370,31,{size:21,color:'#C2DAD6'});
  });
  label(slide,'Thanks','谢谢大家',64,580,800,49,{size:27,color:'#E2F0EA'});
  note(slide,item);
}

await cover(content[0]);
for(const [i,item] of content.slice(1,-1).entries()) await model(item,i+2);
closing(content.at(-1));

const draft=path.join(build,'candidate-expanded.pptx');
await (await PresentationFile.exportPptx(ppt)).save(draft);
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const result=await finalizePresentation({
  workspaceDir,candidatePath:draft,finalPath,pythonExecutable:python,
  integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],
  explicitTotalSlideCount:9,fontPolicy:{basis:'design',families:[font,latin]},
  verifyArtifactToolImport:true,receiptPath:path.join(build,'qa/pptx-expanded.validation.json'),
});
console.log(JSON.stringify(result));
