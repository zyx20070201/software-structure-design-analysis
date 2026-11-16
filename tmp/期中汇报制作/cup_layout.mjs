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
