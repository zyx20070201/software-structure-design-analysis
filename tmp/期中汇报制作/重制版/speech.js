// 讲稿 .docx
const fs = require("fs");
const D = require("docx");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, AlignmentType, HeadingLevel, Footer, PageNumber, TabStopType } = D;

const [, , IN_JSON, OUT_DOCX] = process.argv;
const S = JSON.parse(fs.readFileSync(IN_JSON, "utf8"));
const FONT = "Microsoft YaHei";
const INK = "1A1D2E", INDIGO = "4552CC", TEAL = "0B9A93", ORANGE = "EC6A2F", MUTED = "666D8C", LINE = "D5D9E8", TINT = "EEF0FB";

const PART = ["开场", "开场", "需求概述", "需求概述", "用例建模", "用例建模", "用例建模", "领域静态建模", "领域静态建模", "数据建模", "系统动态建模", "系统动态建模", "总结"];
const NAME = ["封面", "汇报结构", "平台定位与业务闭环", "子系统分工与需求规模", "用例总览", "用例关系：include 与 extend", "用例规约：UC11", "领域类图：工作台", "领域类图：学习计划", "数据模型与键约束", "时序图 SD01", "活动图 AD01", "总结：可追溯的需求链"];
const KEY = [
  ["Synapse Link"], ["五个部分", "广度优先遍历"], ["原文位置", "学习事件", "先补队列、再练遍历"], ["按业务分工", "五条接口", "29 个用例", "P95 不超过 3 秒"],
  ["8 个功能域", "29 个用例"], ["UC25", "include", "EP1", "UC11"], ["重新检查", "最多执行一次"], ["组合关系", "关联引用", "I04"],
  ["版本", "原版本"], ["Prisma", "唯一键"], ["alt 片段", "只保存一次"], ["复核", "原子切换", "实际生效的版本"], ["W-FR06", "W-AT03", "谢谢大家"],
];

const run = (text, o = {}) => new TextRun({ text, font: FONT, size: o.size ?? 22, bold: o.bold, color: o.color ?? INK, italics: o.italics });
function emph(text, keys, size = 24) {
  // bold the first occurrence of each key phrase
  const marks = [];
  keys.forEach((k) => { const i = text.indexOf(k); if (i >= 0) marks.push([i, i + k.length]); });
  marks.sort((a, b) => a[0] - b[0]);
  const out = []; let p = 0;
  marks.forEach(([a, b]) => { if (a < p) return; if (a > p) out.push(run(text.slice(p, a), { size })); out.push(run(text.slice(a, b), { size, bold: true, color: INDIGO })); p = b; });
  if (p < text.length) out.push(run(text.slice(p), { size }));
  return out;
}
const P = (children, o = {}) => new Paragraph({ children, spacing: { before: o.before ?? 0, after: o.after ?? 120, line: o.line ?? 300 }, alignment: o.align, keepNext: o.keepNext, keepLines: o.keepLines, border: o.border, shading: o.shading, indent: o.indent });
const border = { style: BorderStyle.SINGLE, size: 4, color: LINE };
const cell = (text, w, o = {}) => new TableCell({
  width: { size: w, type: WidthType.DXA }, margins: { top: 70, bottom: 70, left: 110, right: 110 },
  shading: o.fill ? { type: ShadingType.CLEAR, color: "auto", fill: o.fill } : undefined,
  borders: { top: border, bottom: border, left: border, right: border },
  children: [P([run(text, { size: o.size ?? 19, bold: o.bold, color: o.color })], { after: 0, line: 260 })],
});

const W = 9638; // A4 with 2 cm margins
const cols = [800, 1300, 3338, 2400, 1800];
const header = new TableRow({ tableHeader: true, children: ["页", "时间", "内容", "对应要求", "时长"].map((t, i) => cell(t, cols[i], { fill: TINT, bold: true, color: INDIGO })) });
const rows = S.map((s, i) => new TableRow({ children: [
  cell(String(s.n).padStart(2, "0"), cols[0]), cell(s.time, cols[1]), cell(NAME[i], cols[2]), cell(PART[i], cols[3], { color: MUTED }), cell(`${s.dur} 秒`, cols[4], { color: MUTED }),
] }));
const total = S.reduce((a, s) => a + s.dur, 0);
const fmt = (v) => `${Math.floor(v / 60)} 分 ${v % 60} 秒`;

const body = [];
body.push(P([run("软件系统分析与设计 · 期中课堂展示", { size: 20, color: MUTED })], { after: 60 }));
body.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [run("Synapse Link 期中汇报讲稿", { size: 44, bold: true })], spacing: { after: 120 } }));
body.push(P([run("汇报人　朱业鑫（2412411001）　　组员　于子强（2428403041）", { size: 21, color: MUTED })], { after: 60 }));
body.push(P([run(`配套 PPT 共 13 页；正文约 ${fmt(total)}（按每分钟约 280 字估算），为停顿和翻页预留约 ${300 - total} 秒。`, { size: 21, color: MUTED })], { after: 240 }));

body.push(P([run("怎么用这份讲稿", { size: 22, bold: true, color: INDIGO })], { after: 80, keepNext: true }));
[["每一段对应一页 PPT，标题里给出页码、起止时间和本页内容。"], ["绿色小字是指图和翻页提示，不用念出来。"], ["蓝色加粗的是关键词，讲到时放慢语速、看一眼听众。"], ["演讲稿同时写进了 PPT 每页的演讲者备注，放映时可在演讲者视图中查看。"]].forEach(([t]) =>
  body.push(new Paragraph({ numbering: { reference: "dots", level: 0 }, children: [run(t, { size: 21 })], spacing: { after: 60, line: 290 } })));

body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [run("时间安排", { size: 30, bold: true })], spacing: { before: 280, after: 140 }, keepNext: true }));
body.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: cols, rows: [header, ...rows] }));
body.push(P([run("本汇报按《期中要求》第 1 条的结构组织：需求概述 → 需求建模（用例建模、领域静态建模）→ 数据建模 → 系统动态建模（时序图、活动图）。", { size: 19, color: MUTED })], { before: 100, after: 0 }));

body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [run("逐页讲稿", { size: 30, bold: true })], spacing: { before: 360, after: 120 }, pageBreakBefore: true, keepNext: true }));
let lastPart = null;
S.forEach((s, i) => {
  if (PART[i] !== lastPart) {
    body.push(P([run(PART[i], { size: 20, bold: true, color: ORANGE })], { before: 200, after: 40, keepNext: true }));
    lastPart = PART[i];
  }
  body.push(new Paragraph({
    heading: HeadingLevel.HEADING_2, keepNext: true, spacing: { before: 120, after: 60 },
    tabStops: [{ type: TabStopType.RIGHT, position: W }],
    children: [run(String(s.n).padStart(2, "0") + "　" + NAME[i], { size: 26, bold: true }), run("\t" + s.time, { size: 20, color: MUTED })],
  }));
  body.push(P([run("▸ " + s.cue, { size: 19, color: TEAL })], { after: 80, keepNext: true }));
  body.push(P(emph(s.speech, KEY[i]), { after: 200, line: 380, keepLines: true }));
});

body.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [run("提问准备", { size: 30, bold: true })], spacing: { before: 360, after: 120 }, pageBreakBefore: true, keepNext: true }));
body.push(P([run("老师或同学可能追问的问题，以及可以直接说的回答要点。依据均来自两份《软件需求规格说明书》。", { size: 20, color: MUTED })], { after: 160 }));
const QA = [
  ["为什么 UC25 用 include，而不是让各用例自己检索？", "问答、资源生成、图谱构建和学习计划在正常路径上都必须取证，而且取证本身有独立规则：只读授权范围、越权部分拒绝、向量服务不可用时降级、没命中返回缺口。抽成 UC25 后这些规则只写一次。include 不代表每次都有命中，“空证据 + 缺口”也是有效结果，由调用方处理。"],
  ["审批为什么是 extend，不是 include？", "不是每次智能体任务都要审批。只有在扩展点 EP1，即将执行有副作用的写入，而这次具体动作还没有获得有效授权时，才触发 UC11。读取类步骤，或学生已提交具体生成参数的保存，都不需要再审批。"],
  ["怎么保证“批准的动作最多执行一次”？", "检查点登记原动作、审批决定和内容指纹。重放时先按动作键查有没有已有结果，再核验授权和目标，成功后用同一个动作键提交结果。验收场景 W-AT03 专门测试拒绝、批准后改内容、并发重复提交这三种情况。"],
  ["领域模型和数据模型有什么区别？", "领域模型表达业务概念和责任，比如组合与关联、领域不变量；数据模型只保留需要跨会话保存和恢复的实体，并明确主键、外键、唯一键和保存边界。例如任务与审批在领域层是独立的类，在数据层嵌入会话元数据和智能体检查点。"],
  ["两个人的子系统会不会重叠？", "我们按业务分工，不按前后端分。两侧只通过五条接口协作，跨子系统只传业务身份、访问范围和必要状态，各自对自己持有的数据负责。比如原始作答由工作台保存，画像侧只接收并判定证据。"],
];
QA.forEach(([q, a], i) => {
  body.push(P([run(`Q${i + 1}　${q}`, { size: 22, bold: true, color: INDIGO })], { before: 120, after: 60, keepNext: true }));
  body.push(P([run(a, { size: 21 })], { after: 140, line: 330, keepLines: true }));
});
body.push(P([run("超时预案", { size: 22, bold: true, color: ORANGE })], { before: 200, after: 60, keepNext: true }));
body.push(P([run("如果前半段超时，第 5 页只说“29 个用例、8 个功能域”一句，第 9 页只说“反馈固定在发生时的版本上”一句，可以省下约 20 秒。", { size: 21 })], { after: 0, line: 330 }));

const doc = new Document({
  creator: "朱业鑫", title: "Synapse Link 期中汇报讲稿",
  styles: {
    default: { document: { run: { font: FONT, size: 22, color: INK } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: FONT, size: 44, bold: true }, paragraph: { spacing: { before: 0, after: 120 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 30, bold: true }, paragraph: { spacing: { before: 280, after: 140 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 26, bold: true }, paragraph: { spacing: { before: 120, after: 60 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "dots", levels: [{ level: 0, format: D.LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 260 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ font: FONT, size: 18, color: MUTED, children: ["Synapse Link 期中汇报讲稿　·　第 ", PageNumber.CURRENT, " 页"] })] })] }) },
    children: body,
  }],
});
Packer.toBuffer(doc).then((b) => fs.writeFileSync(OUT_DOCX, b));
