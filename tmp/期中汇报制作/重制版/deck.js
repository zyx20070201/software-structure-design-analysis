// Synapse Link 期中汇报 deck — builds PPTX + HTML preview + speech JSON
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const JSZip = require("jszip");
const { PAL, THEME, Slide, icon, renderPptx, renderHtml } = require("./engine");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");
const fa = require("react-icons/fa");

const OUT_PPTX = process.argv[2];
const OUT_HTML = process.argv[3];
const OUT_JSON = process.argv[4];

const L = 0.6, R = 12.733;
const STAGES = ["需求概述", "用例建模", "领域建模", "数据建模", "动态建模"];
const FOOTER = "Synapse Link 智能学习辅助平台 · 软件需求规格说明书期中汇报";

// ---------- reusable pieces ----------
function tracker(s, k) {
  const xs = [9.2, 10.07, 10.94, 11.81, 12.68].map(v => v - 0.35);
  const y = 0.62;
  s.line(xs[0], y, xs[4], y, { c: "a5", w: 1.5, name: "progress-track" });
  xs.forEach((cx, i) => {
    const cur = i === k, done = i < k;
    const d = cur ? 0.24 : 0.16;
    s.shape("ellipse", cx - d / 2, y - d / 2, d, d, {
      fill: cur || done ? "a1" : "white", line: cur || done ? null : { c: "a6", w: 1.25 }, name: `progress-node-${i + 1}`,
    });
    s.text(cx - 0.45, y + 0.2, 0.9, 0.26, STAGES[i], { size: 10, color: cur ? "a1" : "a4", bold: cur, align: "center", name: `progress-label-${i + 1}` });
  });
}
function kicker(s, t) { s.text(L, 0.3, 7.9, 0.3, t, { size: 11, color: "a1", bold: true, name: "kicker" }); }
function card(s, x, y, w, h, o = {}) {
  return s.shape("round", x, y, w, h, { fill: o.fill ?? "white", line: o.line === undefined ? { c: "a5", w: 0.75 } : o.line, r: o.r ?? 0.1, shadow: o.shadow ?? false, name: o.name });
}
function noteCard(s, x, y, w, h, title, body, o = {}) {
  card(s, x, y, w, h, { fill: o.fill, line: o.line ?? null, shadow: o.shadow, name: (o.name || "note") + "-card" });
  s.text(x + 0.22, y + 0.18, w - 0.44, h - 0.32, [
    { text: title, b: true, size: o.tsize ?? 14, c: o.tcolor ?? "ink", br: true, pa: 5 },
    { text: body, size: o.bsize ?? 13, c: "ink" },
  ], { name: (o.name || "note") + "-text", ls: 1.05 });
}
function chip(s, x, y, w, h, t, col, o = {}) {
  s.shape("round", x, y, w, h, { fill: o.fill ?? { c: col, a: 86 }, line: o.line ?? null, r: h / 2, text: t, size: o.size ?? 11, color: o.color ?? col, bold: o.bold ?? true, align: "center", valign: "middle", name: o.name });
}
function circleIcon(s, cx, cy, d, col, data, name) {
  s.shape("ellipse", cx - d / 2, cy - d / 2, d, d, { fill: col, name: name + "-circle" });
  const k = d * 0.48;
  s.image(data, cx - k / 2, cy - k / 2, k, k, { name: name + "-icon" });
}
function uc(s, x, cy, w, h, id, nm, col, o = {}) {
  s.shape("ellipse", x, cy - h / 2, w, h, {
    fill: { c: col, a: o.strong ? 80 : 90 }, line: { c: col, w: 1.25 }, align: "center", valign: "middle",
    text: [{ text: id, b: true, size: 12, c: col, br: true }, { text: nm, size: 12, c: "ink", b: !!o.strong }], name: `uc-${id}`,
  });
}
function cls(s, x, y, w, h, title, lines, col) {
  const neutral = !col;
  s.shape("round", x, y, w, h, { fill: "white", line: { c: neutral ? "a6" : col, w: 1.25 }, r: 0.06, shadow: true, name: `class-${title}` });
  s.shape("round", x, y, w, 0.42, { fill: neutral ? "panel" : { c: col, a: 86 }, line: { c: neutral ? "a6" : col, w: 1.25 }, r: 0.06, text: title, size: 13, bold: true, color: neutral ? "ink" : col, align: "center", valign: "middle", name: `class-${title}-head` });
  s.text(x + 0.16, y + 0.52, w - 0.32, h - 0.58, lines.map((t, i) => ({ text: t, size: 12, c: "ink", br: i < lines.length - 1, pa: 2 })), { name: `class-${title}-attrs` });
}
function mult(s, x, y, t, align = "left", o = {}) { s.text(x, y, 0.55, 0.24, t, { size: 11, color: o.c ?? "a4", align, name: `mult-${t}` }); }
function relLabel(s, x, y, w, t, o = {}) { s.text(x, y, w, 0.28, t, { size: 11, color: o.c ?? "a4", bold: o.b ?? false, align: o.align ?? "center", fill: o.fill, valign: "middle", name: `rel-${t}` }); }
function actor(s, cx, cy, label, o = {}) {
  const c = o.c ?? "ink";
  s.shape("ellipse", cx - 0.12, cy - 0.58, 0.24, 0.24, { fill: "white", line: { c, w: 1.5 }, name: `actor-${label}-head` });
  s.line(cx, cy - 0.34, cx, cy + 0.04, { c, w: 1.5 });
  s.line(cx - 0.22, cy - 0.2, cx + 0.22, cy - 0.2, { c, w: 1.5 });
  s.line(cx, cy + 0.04, cx - 0.17, cy + 0.32, { c, w: 1.5 });
  s.line(cx, cy + 0.04, cx + 0.17, cy + 0.32, { c, w: 1.5 });
  s.text(cx - 0.65, cy + 0.38, 1.3, 0.28, label, { size: 12, bold: true, align: "center", name: `actor-${label}` });
}
function bfsGraph(s, ox, oy, k, o = {}) {
  const P = (x, y) => [ox + x * k, oy + y * k];
  const N = {
    s: P(0, 2.15), a: P(1.3, 0.75), b: P(1.3, 2.15), c: P(1.3, 3.55),
    d: P(2.6, 0), e: P(2.6, 1.35), f: P(2.6, 2.95), g: P(2.6, 4.3), h: P(3.7, 0.7), i: P(3.7, 3.6),
  };
  const tree = [["s", "a"], ["s", "b"], ["s", "c"], ["a", "d"], ["a", "e"], ["c", "f"], ["c", "g"], ["e", "h"], ["f", "i"]];
  tree.forEach(([u, v]) => s.line(N[u][0], N[u][1], N[v][0], N[v][1], { c: "a4", w: 1.5, name: `graph-edge-${u}${v}` }));
  s.line(N.b[0], N.b[1], N.f[0], N.f[1], { c: "a4", w: 1, dash: true, name: "graph-edge-bf" });
  const lvl = { s: ["a3", 0.62], a: ["a1", 0.48], b: ["a1", 0.48], c: ["a1", 0.48], d: ["a2", 0.4], e: ["a2", 0.4], f: ["a2", 0.4], g: ["a2", 0.4], h: ["a6", 0.32], i: ["a6", 0.32] };
  Object.entries(N).forEach(([key, [x, y]]) => {
    const [col, d0] = lvl[key]; const d = d0 * k;
    s.shape("ellipse", x - d * 0.8, y - d * 0.8, d * 1.6, d * 1.6, { fill: { c: col, a: 82 }, name: `graph-halo-${key}` });
    s.shape("ellipse", x - d / 2, y - d / 2, d, d, { fill: col, name: `graph-node-${key}` });
  });
  if (o.labels) ["第 0 层", "第 1 层", "第 2 层", "第 3 层"].forEach((t, i) => {
    const x = ox + [0, 1.3, 2.6, 3.7][i] * k;
    s.text(x - 0.45, oy - 0.75 * k, 0.9, 0.26, t, { size: 10, color: "a6", align: "center", name: `graph-layer-${i}` });
  });
}

// ---------- speech ----------
const SPEECH = [];
function speak(s, cue, text) { s.cue = cue; s.speech = text; SPEECH.push(s); }

(async () => {
  const IC = {
    clock: await icon(fa.FaRegClock), imp: await icon(fa.FaFileImport), idx: await icon(fa.FaLayerGroup),
    qa: await icon(fa.FaComments), ex: await icon(fa.FaPencilAlt), prof: await icon(fa.FaChartLine),
    plan: await icon(fa.FaRoute), stu: await icon(fa.FaUserGraduate), ops: await icon(fa.FaTools),
  };
  const slides = [];
  const add = (master, section) => { const s = new Slide(master, section); slides.push(s); return s; };

  // ===== 1 封面 =====
  {
    const s = add("COVER", "开场");
    s.setTitle("Synapse Link");
    s.text(0.8, 1.15, 6.8, 0.35, "软件系统分析与设计 · 期中汇报", { size: 14, color: "a5", name: "cover-kicker" });
    s.text(0.8, 2.72, 7.0, 0.72, "智能学习辅助平台", { size: 34, bold: true, color: "white", name: "cover-subtitle" });
    s.shape("round", 0.8, 3.68, 4.1, 0.5, { fill: "a3", r: 0.25, text: "《软件需求规格说明书》期中汇报", size: 15, bold: true, color: "white", align: "center", valign: "middle", name: "cover-pill" });
    [["a1", "子系统一　课程资源与智能学习工作台"], ["a2", "子系统二　学习画像与个性化规划"]].forEach(([c, t], i) => {
      const y = 4.62 + i * 0.5;
      s.shape("ellipse", 0.82, y + 0.1, 0.17, 0.17, { fill: c, name: `cover-dot-${i + 1}` });
      s.text(1.1, y, 6.2, 0.36, t, { size: 16, color: "white", valign: "middle", name: `cover-subsystem-${i + 1}` });
    });
    s.text(0.8, 6.25, 7.4, 0.32, "汇报人　朱业鑫（2412411001）　　组员　于子强（2428403041）", { size: 13, color: "a5", name: "cover-people" });
    s.text(0.8, 6.6, 6, 0.3, "2026 年 11 月 16 日", { size: 12, color: "a6", name: "cover-date" });
    bfsGraph(s, 8.75, 1.6, 1.0, { labels: true });
    speak(s, "开场看观众，自我介绍后翻页。",
      "老师、同学们好，我是朱业鑫，代表我们组汇报 Synapse Link 智能学习辅助平台的期中需求规格说明书。我和于子强按业务各负责一个子系统。");
  }

  // ===== 2 汇报结构 =====
  {
    const s = add("CONTENT", "开场");
    kicker(s, "汇报结构 · 对应《期中要求》第 1 条");
    s.setTitle("按需规说明书的五个部分展开");
    const xs = [1.75, 4.2, 6.65, 9.1, 11.55], y = 3.15;
    s.line(xs[0], y, xs[4], y, { c: "a5", w: 2, name: "agenda-track" });
    s.line(xs[1], 2.42, xs[2], 2.42, { c: "a1", w: 1.25, name: "bracket-top" });
    s.line(xs[1], 2.42, xs[1], 2.6, { c: "a1", w: 1.25, name: "bracket-l" });
    s.line(xs[2], 2.42, xs[2], 2.6, { c: "a1", w: 1.25, name: "bracket-r" });
    s.text(xs[1], 2.02, xs[2] - xs[1], 0.32, "需求建模", { size: 13, bold: true, color: "a1", align: "center", name: "bracket-label" });
    const items = [
      ["需求概述", ["定位与使用场景", "子系统分工与接口", "功能与质量需求"]],
      ["用例建模", ["29 个用例", "include 与 extend", "用例规约"]],
      ["领域静态建模", ["领域类与关系", "组合与关联", "领域不变量"]],
      ["数据建模", ["持久化实体", "主键、外键、唯一键", "对照 Prisma 模型"]],
      ["系统动态建模", ["时序图 SD01", "活动图 AD01", "异常与恢复路径"]],
    ];
    items.forEach(([nm, lines], i) => {
      const cx = xs[i];
      s.shape("ellipse", cx - 0.4, y - 0.4, 0.8, 0.8, { fill: "night", text: String(i + 1).padStart(2, "0"), size: 18, bold: true, color: "white", align: "center", valign: "middle", name: `agenda-node-${i + 1}` });
      s.text(cx - 1.15, 3.78, 2.3, 0.42, nm, { size: 18, bold: true, align: "center", name: `agenda-name-${i + 1}` });
      s.text(cx - 1.15, 4.28, 2.3, 0.95, lines.map((t, j) => ({ text: t, size: 14, c: "a4", br: j < 2, pa: 2 })), { align: "center", name: `agenda-desc-${i + 1}` });
    });
    card(s, L, 5.5, R - L, 1.15, { fill: { c: "a3", a: 90 }, line: null, r: 0.12, name: "case-banner" });
    circleIcon(s, 1.2, 6.075, 0.66, "a3", IC.clock, "case");
    s.text(1.8, 5.55, 10.6, 1.05, [
      { text: "贯穿案例　", b: true, size: 16, c: "a3" },
      { text: "学生只有 30 分钟，要复习《数据结构》中的「广度优先遍历」。", size: 16, c: "ink", br: true, pa: 3 },
      { text: "后面每一部分都用这个场景说明模型如何工作。", size: 14, c: "a4" },
    ], { valign: "middle", name: "case-text" });
    speak(s, "依次扫过五个节点，最后指向底部案例。",
      "汇报按说明书的结构展开：需求概述，需求建模里的用例建模和领域静态建模，然后是数据建模和系统动态建模。全程用一个场景串起来：一名学生只有半小时，要复习广度优先遍历。");
  }

  // ===== 3 需求概述：定位 =====
  {
    const s = add("CONTENT", "需求概述");
    tracker(s, 0);
    kicker(s, "需规说明书 §1.1 使用情境与责任边界");
    s.setTitle("在一个平台里完成学、问、练、规划");
    const st = [
      [IC.imp, "导入课程资料", "导入《数据结构》讲义，原件与来源一起保存", "a1"],
      [IC.idx, "解析与索引", "按页段切分讲义，建立可定位的检索索引", "a1"],
      [IC.qa, "工作台问答", "问“为什么用队列？”，回答附原文位置", "a1"],
      [IC.ex, "生成与练习", "按讲义生成遍历练习，作答记为学习事件", "a1"],
      [IC.prof, "画像判定", "漏写入队操作，提示“近期困难”，不直接下掌握结论", "a2"],
      [IC.plan, "学习计划", "30 分钟：先补队列，再练遍历", "a2"],
    ];
    const w = 1.86, g = (R - L - 6 * w) / 5;
    const cxs = st.map((_, i) => L + i * (w + g) + w / 2);
    st.forEach(([ic, nm, ex, col], i) => {
      const x = L + i * (w + g), cx = cxs[i];
      circleIcon(s, cx, 2.05, 0.72, col, ic, `flow-${i + 1}`);
      if (i < 5) s.line(cx + 0.46, 2.05, cxs[i + 1] - 0.46, 2.05, { c: "a6", w: 1.5, tail: "tri", name: `flow-arrow-${i + 1}` });
      s.text(x, 2.55, w, 0.4, nm, { size: 16, bold: true, align: "center", name: `flow-name-${i + 1}` });
      card(s, x, 3.05, w, 1.5, { fill: { c: col, a: 91 }, line: null, name: `flow-case-${i + 1}` });
      s.text(x + 0.14, 3.17, w - 0.28, 1.3, [{ text: "案例", b: true, size: 11, c: col, br: true, pa: 3 }, { text: ex, size: 13, c: "ink" }], { name: `flow-case-text-${i + 1}`, ls: 1.05 });
    });
    s.poly([[cxs[5], 4.55], [cxs[5], 4.98], [cxs[2], 4.98], [cxs[2], 4.55]], { c: "a2", w: 1.5, tail: "tri", name: "loop" });
    s.text(cxs[2], 5.05, cxs[5] - cxs[2], 0.32, "推荐入口：从计划步骤直接回到讲义和练习", { size: 12, bold: true, color: "a2", align: "center", name: "loop-label" });
    card(s, L, 5.7, R - L, 0.8, { fill: "panel", line: null, name: "legend-bar" });
    s.shape("round", 0.9, 6.01, 0.18, 0.18, { fill: "a1", r: 0.03, name: "legend-w" });
    s.text(1.18, 5.92, 2.0, 0.36, "工作台子系统", { size: 13, valign: "middle", name: "legend-w-text" });
    s.shape("round", 3.1, 6.01, 0.18, 0.18, { fill: "a2", r: 0.03, name: "legend-p" });
    s.text(3.38, 5.92, 2.4, 0.36, "画像与规划子系统", { size: 13, valign: "middle", name: "legend-p-text" });
    s.text(6.0, 5.92, 6.5, 0.36, [{ text: "范围　", b: true, size: 13, c: "a4" }, { text: "服务于个人学习；教务管理、正式成绩和教师授课不在本项目内", size: 13, c: "a4" }], { valign: "middle", name: "scope" });
    speak(s, "从左到右指六个环节，最后沿绿色箭头回到“工作台问答”。",
      "Synapse Link 面向大学生的个人学习。学生先导入讲义，系统解析并建立能定位到页段的索引。在工作台里问“这里为什么要用队列”，回答附原文位置。智能体按讲义生成练习，作答记成学习事件；画像据此提示近期困难，规划排出“先补队列、再练遍历”，并把学生带回对应资料。");
  }

  // ===== 4 需求概述：分工与需求 =====
  {
    const s = add("CONTENT", "需求概述");
    tracker(s, 0);
    kicker(s, "需规说明书 §1.1–1.4 · 表 1–4");
    s.setTitle("两个子系统，五条协作接口");
    const box = (x, col, tag, nm, owner, items, key) => {
      card(s, x, 1.65, 2.75, 5.0, { fill: { c: col, a: 92 }, line: null, name: `${key}-box` });
      s.text(x + 0.22, 1.82, 2.3, 0.28, tag, { size: 11, bold: true, color: col, name: `${key}-tag` });
      s.text(x + 0.22, 2.1, 2.35, 0.72, nm, { size: 16, bold: true, name: `${key}-name`, ls: 1.0 });
      s.text(x + 0.22, 2.85, 2.3, 0.3, "负责人　" + owner, { size: 12, color: "a4", name: `${key}-owner` });
      s.text(x + 0.22, 3.35, 2.35, 3.1, items.map((t, i) => ({ text: t, size: 14, c: "ink", br: i < items.length - 1, pa: 9 })), { name: `${key}-items` });
    };
    box(L, "a1", "子系统一", [{ text: "课程资源与", br: true }, { text: "智能学习工作台" }], "朱业鑫",
      ["课程空间与资料导入", "解析、索引与媒体理解", "工作台与有依据的问答", "智能体任务与写入审批", "资源生成、练习与图谱", "运行能力与备份恢复"], "w");
    box(6.0, "a2", "子系统二", [{ text: "学习画像与", br: true }, { text: "个性化规划" }], "于子强",
      ["学习记录接收与去重", "证据判定与画像展示", "画像和记忆治理", "候选计划与证据复用", "执行反馈与推荐入口", "版本修订与回滚"], "p");
    const arrows = [
      [2.5, "UC25　授权课程证据", 1], [3.35, "UC27 → UC29　活动记录", 1], [4.2, "UC10 → UC23　计划候选", 1],
      [5.05, "UC22 → UC28　推荐入口", -1], [5.9, "UC20 → UC09/12　有效画像", -1],
    ];
    arrows.forEach(([y, t, dir], i) => {
      const col = dir > 0 ? "a1" : "a2";
      if (dir > 0) s.line(3.45, y, 5.9, y, { c: col, w: 1.5, tail: "tri", name: `iface-${i + 1}` });
      else s.line(5.9, y, 3.45, y, { c: col, w: 1.5, tail: "tri", name: `iface-${i + 1}` });
      s.text(3.4, y - 0.36, 2.55, 0.3, t, { size: 12, color: col, bold: true, align: "center", name: `iface-label-${i + 1}` });
    });
    const stats = [["29", "个用例", "工作台 23 · 规划 6"], ["18", "条功能需求", "W-FR 12 · P-FR 6"], ["9", "条质量要求", "W-NFR 5 · P-NFR 4"], ["≤3 s", "常规操作 P95", "长任务 5 s 内受理"]];
    stats.forEach(([n, lb, sub], i) => {
      const x = 9.1 + (i % 2) * 1.87, y = 1.65 + Math.floor(i / 2) * 1.55;
      card(s, x, y, 1.76, 1.42, { shadow: true, name: `stat-${i + 1}` });
      s.text(x + 0.18, y + 0.12, 1.5, 0.62, n, { size: 32, bold: true, color: "a1", valign: "middle", name: `stat-num-${i + 1}` });
      s.text(x + 0.18, y + 0.76, 1.5, 0.6, [{ text: lb, size: 12, b: true, c: "ink", br: true }, { text: sub, size: 10, c: "a4" }], { name: `stat-label-${i + 1}` });
    });
    noteCard(s, 9.1, 4.8, 3.63, 1.85, "质量要求举例", "", { fill: "panel", name: "nfr" });
    s.text(9.32, 5.25, 3.25, 1.3, [
      { text: "访问隐私　", b: true, size: 13, c: "a1" }, { text: "读写均复核课程归属", size: 13, br: true, pa: 6 },
      { text: "执行隔离　", b: true, size: 13, c: "a1" }, { text: "代码在受限环境运行", size: 13, br: true, pa: 6 },
      { text: "可追溯　　", b: true, size: 13, c: "a1" }, { text: "引用可定位，决定可回查", size: 13 },
    ], { name: "nfr-items" });
    speak(s, "先指左右两个子系统，再扫过中间五条箭头，最后指右侧数字。",
      "我们按业务分工，而不是按技术层。我负责课程资源与智能学习工作台，于子强负责学习画像与个性化规划，两侧通过中间五条接口协作。全系统共 29 个用例、18 条功能需求、9 条质量要求，比如常规操作 P95 不超过 3 秒。");
  }

  // ===== 5 用例总览 =====
  {
    const s = add("CONTENT", "需求建模");
    tracker(s, 1);
    kicker(s, "需规说明书 §2.1 功能分解与行为者 · 表 5、表 6");
    s.setTitle("29 个用例，8 个功能域");
    card(s, L, 1.65, 2.75, 5.0, { fill: "panel", line: null, name: "actors-panel" });
    s.text(0.82, 1.82, 2.3, 0.3, "主要行为者", { size: 12, bold: true, color: "a4", name: "actors-h1" });
    [[IC.stu, "a1", "A1 学生", "学习操作与写入决定"], [IC.ops, "a4", "A2 维护人员", "运行能力与备份恢复"]].forEach(([ic, c, t, d], i) => {
      const y = 2.5 + i * 0.75;
      circleIcon(s, 1.12, y, 0.56, c, ic, `actor-${i + 1}`);
      s.text(1.55, y - 0.3, 1.7, 0.6, [{ text: t, b: true, size: 14, br: true }, { text: d, size: 11, c: "a4" }], { valign: "middle", name: `actor-text-${i + 1}` });
    });
    s.text(0.82, 3.82, 2.3, 0.3, "外部服务（按需参与）", { size: 12, bold: true, color: "a4", name: "actors-h2" });
    ["大模型", "检索增强", "音视频分析", "渲染导出", "代码执行", "网络资源"].forEach((t, i) => {
      chip(s, 0.82 + (i % 2) * 1.2, 4.25 + Math.floor(i / 2) * 0.55, 1.1, 0.4, t, "ink", { fill: "white", line: { c: "a5", w: 0.75 }, bold: false, size: 12, name: `svc-${i + 1}` });
    });
    s.text(0.82, 5.95, 2.35, 0.55, "服务只在对应用例中参与，不主动发起业务", { size: 11, color: "a4", name: "svc-note" });
    const doms = [
      ["a1", "工作台", 6, "账户与课程资源", "UC01–UC06"], ["a1", "工作台", 4, "学习现场与问答", "UC07 UC08 UC09 UC28"],
      ["a1", "工作台", 5, "智能体任务与资源生成", "UC10–UC13 · UC26"], ["a1", "工作台", 4, "学习实践与活动记录", "UC14–UC16 · UC27"],
      ["a1", "工作台", 3, "课程知识图谱", "UC17 UC18 UC25"], ["a1", "工作台", 1, "运行维护", "UC24"],
      ["a2", "画像与规划", 3, "学习证据与画像", "UC19 UC20 UC29"], ["a2", "画像与规划", 3, "个性化学习计划", "UC21 UC22 UC23"],
    ];
    doms.forEach(([col, tag, n, nm, ucs], i) => {
      const x = 3.6 + (i % 4) * 2.333, y = 1.65 + Math.floor(i / 4) * 2.6;
      card(s, x, y, 2.13, 2.4, { shadow: true, name: `domain-${i + 1}` });
      chip(s, x + 0.18, y + 0.2, tag.length > 3 ? 1.12 : 0.8, 0.3, tag, col, { name: `domain-tag-${i + 1}` });
      s.text(x + 0.18, y + 0.58, 1.8, 0.66, [{ text: String(n), b: true, size: 36, c: col }, { text: " 个用例", size: 12, c: "a4" }], { valign: "bottom", name: `domain-count-${i + 1}` });
      s.text(x + 0.18, y + 1.32, 1.8, 0.56, nm === "智能体任务与资源生成" ? [{ text: "智能体任务与", br: true }, { text: "资源生成" }] : nm, { size: 14, bold: true, name: `domain-name-${i + 1}`, ls: 1.0 });
      s.text(x + 0.18, y + 1.92, 1.8, 0.32, ucs, { size: 11, color: "a4", name: `domain-ucs-${i + 1}` });
    });
    speak(s, "先指左侧行为者，再扫一遍八个功能域。",
      "用例建模从学生的业务目标往下分解，得到 8 个功能域、29 个用例。主要行为者是学生和维护人员；大模型、检索、代码执行等外部服务，只在对应用例里参与。");
  }

  // ===== 6 用例关系 =====
  {
    const s = add("CONTENT", "需求建模");
    tracker(s, 1);
    kicker(s, "需规说明书 §2.2 用例关系 · 图 2、图 3");
    s.setTitle("include 复用取证，extend 守住写入");
    s.shape("round", 1.55, 1.62, 6.6, 5.15, { line: { c: "a5", w: 1.25 }, r: 0.12, name: "system-boundary" });
    s.text(1.72, 1.7, 3, 0.28, "Synapse Link", { size: 11, bold: true, color: "a4", name: "boundary-label" });
    actor(s, 0.95, 4.05, "学生");
    const bases = [["UC09", "课程问答", 2.35, "a1"], ["UC12", "生成学习资源", 3.3, "a1"], ["UC17", "构建课程图谱", 4.25, "a1"], ["UC21", "生成学习计划", 5.2, "a2"]];
    const tgt = [[5.52, 3.58], [5.47, 3.71], [5.47, 3.84], [5.52, 3.97]];
    bases.forEach(([id, nm, cy, col], i) => {
      uc(s, 1.85, cy, 2.15, 0.74, id, nm, col);
      s.line(1.22, 3.82, 1.85, cy, { c: "a4", w: 1, name: `assoc-${id}` });
      s.line(4.0, cy, tgt[i][0], tgt[i][1], { c: "a1", w: 1.25, dash: true, tail: "open", name: `include-${id}` });
      const mx = (4.0 + tgt[i][0]) / 2, my = (cy + tgt[i][1]) / 2;
      s.text(mx - 0.4, my - 0.11, 0.8, 0.22, "«include»", { size: 10, color: "a1", align: "center", valign: "middle", fill: "white", name: `include-label-${id}` });
    });
    uc(s, 5.45, 3.775, 2.45, 0.82, "UC25", "获取限定范围课程证据", "a1", { strong: true });
    uc(s, 1.85, 6.15, 2.15, 0.74, "UC10", "执行智能体任务", "a1");
    s.line(1.22, 3.82, 1.85, 6.15, { c: "a4", w: 1, name: "assoc-UC10" });
    uc(s, 5.45, 6.15, 2.45, 0.74, "UC11", "审批智能体写入动作", "a3");
    s.line(5.45, 6.15, 4.0, 6.15, { c: "a3", w: 1.25, dash: true, tail: "open", name: "extend" });
    s.text(4.05, 5.82, 1.35, 0.24, "«extend» [EP1]", { size: 10, color: "a3", align: "center", valign: "middle", name: "extend-label" });
    actor(s, 8.75, 3.95, "检索增强服务", { c: "a4" });
    s.line(7.9, 3.775, 8.5, 3.73, { c: "a4", w: 1, name: "assoc-retrieval" });
    noteCard(s, 9.55, 1.65, 3.18, 1.6, "include｜必经复用", "问答、生成、图谱与学习计划都先调用 UC25；未命中时返回“空证据 + 缺口”。", { fill: { c: "a1", a: 92 }, tcolor: "a1", name: "include-note" });
    noteCard(s, 9.55, 3.4, 3.18, 1.6, "extend｜条件扩展", "UC10 在扩展点 EP1 发现写入缺少针对该动作的授权时，才进入 UC11。", { fill: { c: "a3", a: 90 }, tcolor: "a3", name: "extend-note" });
    noteCard(s, 9.55, 5.15, 3.18, 1.55, "案例", "问“为什么用队列”、出遍历练习、排 30 分钟计划，都只从授权讲义取证。", { fill: "panel", tcolor: "a4", name: "case-note" });
    speak(s, "先指四条 include 虚线汇到 UC25，再指下方 extend。",
      "用例关系有两处关键设计。第一，问答、资源生成、图谱和学习计划都要从资料里取证，我们把它抽成 UC25，用 include 复用；没检索到就如实返回缺口，不编造引用。第二，智能体要把练习写进工作台时，在扩展点 EP1 检查授权，缺少针对这个动作的批准，才扩展出 UC11 审批。");
  }

  // ===== 7 用例规约 =====
  {
    const s = add("CONTENT", "需求建模");
    tracker(s, 1);
    kicker(s, "需规说明书 §2.3 用例规约");
    s.setTitle("用例规约示例：UC11 审批写入动作");
    const meta = [["参与者　", "学生", 1.45], ["关系　", "extend UC10 @ EP1", 2.45], ["前置　", "存在尚未执行的待审批动作", 3.2], ["追溯　", "W-FR06 · W-AT03", 2.3]];
    let mx = L;
    meta.forEach(([k, v, w], i) => {
      s.shape("round", mx, 1.62, w, 0.42, { fill: "panel", r: 0.21, text: [{ text: k, size: 12, c: "a4" }, { text: v, size: 12, b: true, c: "ink" }], align: "center", valign: "middle", name: `meta-${i + 1}` });
      mx += w + 0.15;
    });
    s.text(L, 2.28, 4, 0.34, "正常事件流", { size: 14, bold: true, name: "main-flow-h" });
    const steps = ["展示具体动作、目标与覆盖影响", "学生检查方案，提交批准或拒绝", "重新检查权限、目标与内容指纹", "只执行本次批准的动作并记录", "恢复 UC10，报告实际执行结果"];
    const sw = (R - L - 4 * 0.15) / 5;
    steps.forEach((t, i) => {
      const x = L + i * (sw + 0.15);
      card(s, x, 2.72, sw, 1.42, { shadow: true, name: `step-${i + 1}` });
      s.shape("ellipse", x + 0.18, 2.88, 0.4, 0.4, { fill: i === 2 ? "a3" : "a1", text: String(i + 1), size: 13, bold: true, color: "white", align: "center", valign: "middle", name: `step-num-${i + 1}` });
      s.text(x + 0.18, 3.38, sw - 0.36, 0.7, t, { size: 13, name: `step-text-${i + 1}`, ls: 1.05 });
    });
    const cols = [
      ["备选事件流", "a1", [["2a　", "学生拒绝：动作不落地"], ["", "离开页面：保持待审批，可恢复"], ["3b　", "重复提交：返回已有决定与结果"]]],
      ["异常事件流", "a3", [["3a　", "权限失效、目标变化或内容改动"], ["", "→ 停止执行，重新核实并批准"], ["", "未获有效批准的动作一律不执行"]]],
      ["后置条件", "a2", [["", "批准的动作最多执行一次"], ["", "拒绝决定生效且没有副作用"], ["", "批准不等于全课程永久授权"]]],
    ];
    const cw = (R - L - 0.4) / 3;
    cols.forEach(([h, col, items], i) => {
      const x = L + i * (cw + 0.2);
      card(s, x, 4.42, cw, 2.25, { fill: { c: col, a: 91 }, line: null, name: `flow-card-${i + 1}` });
      s.text(x + 0.25, 4.6, cw - 0.5, 0.36, h, { size: 15, bold: true, color: col, name: `flow-card-h-${i + 1}` });
      const runs = [];
      items.forEach(([id, t], j) => {
        if (id) runs.push({ text: id, b: true, size: 13, c: col });
        runs.push({ text: t, size: 13, c: "ink", br: j < items.length - 1, pa: 8 });
      });
      s.text(x + 0.25, 5.08, cw - 0.4, 1.45, runs, { name: `flow-card-items-${i + 1}` });
    });
    speak(s, "沿五个步骤讲，重点指橙色的第 3 步，再指下方三栏。",
      "主要用例都写了完整规约。以 UC11 为例：学生批准后，系统要重新检查权限、目标和内容指纹，只执行这一次批准的动作。中途离开，待审批状态保留；重复点批准，返回原结果；内容变了，必须重新批准。后置条件写明：批准的动作最多执行一次。");
  }

  // ===== 8 领域类图：工作台 =====
  const GX = [0.6, 6.1], GY = [1.7, 3.65, 5.6], CWID = 2.8, CH = 1.15;
  {
    const s = add("CONTENT", "需求建模");
    tracker(s, 2);
    kicker(s, "需规说明书 §3.2 关键结构与约束 · 图 4");
    s.setTitle("工作台“拥有”现场，只“引用”讲义");
    card(s, 5.92, 1.52, 3.16, 5.4, { fill: { c: "a1", a: 95 }, line: null, r: 0.14, name: "aggregate-backdrop" });
    cls(s, GX[0], GY[0], CWID, CH, "D05 学习资源", ["资源标识 · 当前修订", "来源 · 处理状态"]);
    cls(s, GX[1], GY[0], CWID, CH, "D10 工作台资源绑定", ["角色 · 位置 · 可用状态", "绑定资源并保留来源"], "a1");
    cls(s, GX[0], GY[1], CWID, CH, "D12 会话", ["会话标识 · 标题", "关联课程与可选工作台"]);
    cls(s, GX[1], GY[1], CWID, CH, "D09 工作台", ["工作台标识 · 布局", "保存学习现场"], "a1");
    cls(s, GX[0], GY[2], CWID, CH, "D13 消息", ["消息标识 · 角色 · 内容", "保留会话语境"]);
    cls(s, GX[1], GY[2], CWID, CH, "D11 面板", ["面板类型 · 显示状态", "可关联学习资源"], "a1");
    const cxL = GX[0] + CWID / 2, cxR = GX[1] + CWID / 2, xr = GX[0] + CWID, xl = GX[1];
    // R12 association
    s.line(xl, 2.3, xr, 2.3, { c: "a4", w: 1.25, name: "R12" });
    relLabel(s, 3.9, 1.98, 1.7, "R12　引用资源");
    mult(s, xr + 0.08, 2.33, "1"); mult(s, xl - 0.63, 2.33, "0..*", "right");
    // R11, R13 composition (whole = D09)
    s.line(cxR, GY[1], cxR, GY[0] + CH, { c: "ink", w: 1.25, head: "diamond", name: "R11" });
    s.line(cxR, GY[1] + CH, cxR, GY[2], { c: "ink", w: 1.25, head: "diamond", name: "R13" });
    relLabel(s, cxR - 0.95, 3.12, 0.8, "R11", { align: "right" }); relLabel(s, cxR - 0.95, 5.07, 0.8, "R13", { align: "right" });
    mult(s, cxR + 0.1, 3.37, "1"); mult(s, cxR + 0.1, 2.9, "0..*");
    mult(s, cxR + 0.1, 4.84, "1"); mult(s, cxR + 0.1, 5.33, "0..*");
    // R17 association
    s.line(xr, 4.25, xl, 4.25, { c: "a4", w: 1.25, name: "R17" });
    relLabel(s, 3.9, 3.93, 1.7, "R17　可选关联现场");
    mult(s, xr + 0.08, 4.28, "0..*"); mult(s, xl - 0.63, 4.28, "0..1", "right");
    // R18 composition (whole = D12)
    s.line(cxL, GY[1] + CH, cxL, GY[2], { c: "ink", w: 1.25, head: "diamond", name: "R18" });
    relLabel(s, cxL - 0.95, 5.07, 0.8, "R18", { align: "right" });
    mult(s, cxL + 0.1, 4.84, "1"); mult(s, cxL + 0.1, 5.33, "0..*");
    noteCard(s, 9.35, 1.7, 3.38, 1.55, "◆ 组合：同生命周期", "工作台删除时，其资源绑定与面板一并清理（R11、R13）。", { fill: { c: "a1", a: 91 }, tcolor: "a1", name: "comp-note" });
    noteCard(s, 9.35, 3.42, 3.38, 1.55, "— 关联：只引用", "绑定经 R12 指向课程里的讲义；删掉工作台，讲义原件仍在课程中。", { fill: "panel", name: "assoc-note" });
    noteCard(s, 9.35, 5.14, 3.38, 1.55, "领域不变量 I04", "现场引用不独占资料：课程持有的资源，不能沿普通关联被隐式删除。", { line: { c: "a5", w: 0.75 }, shadow: true, tcolor: "a3", name: "inv-note" });
    speak(s, "先指蓝色区域里的两个黑菱形，再指 R12 这条普通关联。",
      "领域静态建模从用例的输入和后置状态里提取对象。工作台和资源绑定、面板是组合关系，生命周期一致；而绑定只是关联引用课程里的讲义。所以删掉这次复习的工作台，讲义原件仍在课程里，这就是不变量 I04。");
  }

  // ===== 9 领域类图：规划 =====
  {
    const s = add("CONTENT", "需求建模");
    tracker(s, 2);
    kicker(s, "规划侧需规说明书 §3.2 · 图 5");
    s.setTitle("计划按版本演进，反馈固定在原版本");
    cls(s, GX[0], GY[0], CWID, CH, "D35 学习计划", ["计划标识 · 目标", "指向当前有效版本"], "a2");
    cls(s, GX[1], GY[0], CWID, CH, "D36 计划版本", ["版本标识 · 约束 · 依据", "同族前驱 · 当前状态"], "a2");
    cls(s, GX[0], GY[1], CWID, CH, "D18 证据集合", ["工作台提供的资料依据", "授权范围 · 缺口"], "a1");
    cls(s, GX[1], GY[1], CWID, CH, "D37 计划步骤", ["步骤键 · 顺序 · 预计耗时", "资源引用 · 完成条件"], "a2");
    cls(s, GX[0], GY[2], CWID, CH, "D29 学习事件", ["原事件标识 · 发生时间", "来源 · 对象与实际结果"], "a1");
    cls(s, GX[1], GY[2], CWID, CH, "D38 步骤反馈", ["提交标识 · 时间 · 状态", "固定原版本及原步骤"], "a2");
    const cxR = GX[1] + CWID / 2, xr = GX[0] + CWID, xl = GX[1];
    s.line(xr, 2.15, xl, 2.15, { c: "ink", w: 1.25, head: "diamond", name: "R61" });
    relLabel(s, 3.9, 1.83, 1.7, "R61　拥有版本");
    mult(s, xr + 0.1, 2.18, "1"); mult(s, xl - 0.63, 2.18, "1..*", "right");
    s.poly([[xl, 2.62], [4.75, 2.62], [4.75, 4.25], [xr, 4.25]], { c: "a4", w: 1.25, name: "R76" });
    s.text(4.85, 3.2, 1.2, 0.5, [{ text: "R76", size: 11, c: "a4", br: true }, { text: "引用课程证据", size: 11, c: "a4" }], { name: "R76-label" });
    mult(s, xl - 0.63, 2.65, "0..*", "right"); mult(s, xr + 0.08, 4.28, "0..*");
    s.line(cxR, GY[0] + CH, cxR, GY[1], { c: "ink", w: 1.25, head: "diamond", name: "R64" });
    relLabel(s, cxR - 0.95, 3.12, 0.8, "R64", { align: "right" });
    mult(s, cxR + 0.1, 2.9, "1"); mult(s, cxR + 0.1, 3.37, "1..*");
    s.line(cxR, GY[1] + CH, cxR, GY[2], { c: "a4", w: 1.25, name: "R66" });
    relLabel(s, cxR - 0.95, 5.07, 0.8, "R66", { align: "right" });
    mult(s, cxR + 0.1, 4.84, "1"); mult(s, cxR + 0.1, 5.33, "0..*");
    s.line(xr, 6.2, xl, 6.2, { c: "a4", w: 1.25, name: "R46" });
    relLabel(s, 3.9, 5.88, 1.7, "R46　记录学习事件");
    mult(s, xr + 0.08, 6.23, "0..1"); mult(s, xl - 0.63, 6.23, "0..1", "right");
    card(s, 9.35, 1.7, 3.38, 3.1, { shadow: true, name: "instance-card" });
    s.text(9.57, 1.86, 3.0, 0.34, "实例：BFS 复习计划", { size: 14, bold: true, color: "a2", name: "instance-h" });
    [["v1", "a6", "先看遍历讲义，再做练习"], ["v2", "a2", "新增步骤 s1「先复习队列」"], ["f2", "a3", "学生在 v2·s1 提交的反馈"], ["回滚", "ink", "切回 v1，f2 仍可回查"]].forEach(([p, c, t], i) => {
      const y = 2.35 + i * 0.6;
      s.shape("round", 9.57, y + 0.04, 0.6, 0.32, { fill: c, r: 0.16, text: p, size: 11, bold: true, color: "white", align: "center", valign: "middle", name: `instance-pill-${i + 1}` });
      s.text(10.3, y - 0.04, 2.3, 0.5, t, { size: 13, valign: "middle", name: `instance-text-${i + 1}` });
    });
    noteCard(s, 9.35, 5.0, 3.38, 1.68, "领域不变量 I12", "结构修订建立新版本；回滚只切换有效指针，旧反馈与事实继续可追溯。", { fill: { c: "a2", a: 91 }, tcolor: "a2", name: "inv12" });
    speak(s, "沿右列从计划版本指到步骤反馈，再指右侧实例。",
      "规划侧也一样。计划组合拥有版本，版本拥有步骤，步骤反馈固定在发生时的版本上。比如第二版新增“先复习队列”，学生在这一步提交过反馈；即使回滚到第一版，这条反馈仍能按原版本查到。");
  }

  // ===== 10 数据建模 =====
  {
    const s = add("CONTENT", "数据建模");
    tracker(s, 3);
    kicker(s, "需规说明书 §4 持久化数据建模 · 图 6 · 表 9");
    s.setTitle("持久化实体与键约束");
    const ent = (x, y, nm, zh, rows, col) => {
      const lines = rows.map((r) => r);
      s.shape("round", x, y, CWID, CH, { fill: "white", line: { c: col, w: 1.25 }, r: 0.06, shadow: true, name: `entity-${nm}` });
      s.shape("round", x, y, CWID, 0.42, { fill: { c: col, a: 86 }, line: { c: col, w: 1.25 }, r: 0.06, text: [{ text: nm, b: true, size: 12, c: col }, { text: "  " + zh, size: 12, c: "ink" }], align: "center", valign: "middle", name: `entity-${nm}-head` });
      const runs = [];
      lines.forEach((row, i) => row.forEach(([k, v], j) => {
        runs.push({ text: k + " ", b: true, size: 11, c: k === "UQ" ? "a3" : col });
        runs.push({ text: v + (j < row.length - 1 ? "　" : ""), size: 11, c: "ink", br: j === row.length - 1 && i < lines.length - 1, pa: 3 });
      }));
      s.text(x + 0.15, y + 0.52, CWID - 0.25, CH - 0.58, runs, { name: `entity-${nm}-keys` });
    };
    ent(GX[0], GY[0], "Workspace", "课程空间", [[["PK", "id"]], [["FK", "userId"]]], "a1");
    ent(GX[1], GY[0], "Workbench", "工作台", [[["PK", "id"]], [["FK", "workspaceId"]]], "a1");
    ent(GX[0], GY[1], "FileSystemObject", "资源", [[["PK", "id"], ["FK", "workspaceId"]], [["UQ", "workspaceId + path"]]], "a1");
    ent(GX[1], GY[1], "WorkbenchResource", "绑定", [[["PK", "id"], ["FK", "workbenchId"]], [["FK", "fileObjectId"], ["", "role"]]], "a1");
    ent(GX[0], GY[2], "KnowledgeChunk", "片段", [[["PK", "id"], ["FK", "fileObjectId"]], [["UQ", "fileObjectId + chunkIndex"]]], "a1");
    ent(GX[1], GY[2], "StudioArtifact", "制品", [[["PK", "id"], ["FK", "workspaceId"]], [["UQ", "workspaceId + artifactKey"]]], "a1");
    const cxL = GX[0] + CWID / 2, cxR = GX[1] + CWID / 2, xr = GX[0] + CWID, xl = GX[1];
    s.line(xr, 2.3, xl, 2.3, { c: "a4", w: 1.25, name: "rel-ws-wb" }); relLabel(s, 3.9, 1.98, 1.7, "所属课程");
    mult(s, xr + 0.08, 2.33, "1"); mult(s, xl - 0.63, 2.33, "0..*", "right");
    s.line(cxL, GY[0] + CH, cxL, GY[1], { c: "a4", w: 1.25, name: "rel-ws-fso" }); relLabel(s, cxL - 1.25, 3.12, 1.1, "目录与资源", { align: "right" });
    mult(s, cxL + 0.1, 2.9, "1"); mult(s, cxL + 0.1, 3.37, "0..*");
    s.line(cxR, GY[0] + CH, cxR, GY[1], { c: "a4", w: 1.25, name: "rel-wb-wr" }); relLabel(s, cxR - 1.25, 3.12, 1.1, "现场绑定", { align: "right" });
    mult(s, cxR + 0.1, 2.9, "1"); mult(s, cxR + 0.1, 3.37, "0..*");
    s.line(xr, 4.25, xl, 4.25, { c: "a4", w: 1.25, name: "rel-fso-wr" }); relLabel(s, 3.9, 3.93, 1.7, "所引资源");
    mult(s, xr + 0.08, 4.28, "1"); mult(s, xl - 0.63, 4.28, "0..*", "right");
    s.line(cxL, GY[1] + CH, cxL, GY[2], { c: "a4", w: 1.25, name: "rel-fso-chunk" }); relLabel(s, cxL - 1.25, 5.07, 1.1, "可定位片段", { align: "right" });
    mult(s, cxL + 0.1, 4.84, "1"); mult(s, cxL + 0.1, 5.33, "0..*");
    s.line(xr, 6.2, xl, 6.2, { c: "a4", w: 1.25, dash: true, name: "rel-chunk-art" }); relLabel(s, 3.75, 5.88, 2.0, "来源引用（逻辑关联）");
    mult(s, xr + 0.08, 6.23, "0..*"); mult(s, xl - 0.63, 6.23, "0..*", "right");
    s.text(9.35, 1.66, 3.38, 0.4, [{ text: "唯一键", b: true, size: 15, c: "a3" }, { text: " = 业务规则", b: true, size: 15, c: "ink" }], { name: "uq-h" });
    [["workspaceId + path", "课程内路径唯一，目录树无环"], ["fileObjectId + chunkIndex", "重建索引不重复累计片段"], ["workbenchId + fileObjectId + role", "同一讲义同一角色只绑定一次"], ["workspaceId + artifactKey", "制品在课程内唯一"]].forEach(([k, v], i) => {
      const y = 2.15 + i * 1.0;
      card(s, 9.35, y, 3.38, 0.88, { fill: "panel", line: null, name: `uq-card-${i + 1}` });
      s.text(9.52, y + 0.1, 3.1, 0.7, [{ text: k, b: true, size: 12, c: "a3", br: true, pa: 3 }, { text: v, size: 13, c: "ink" }], { name: `uq-text-${i + 1}` });
    });
    s.text(9.35, 6.25, 3.38, 0.42, "已对照项目 Prisma Schema（48 个 model）", { size: 11, color: "a4", name: "prisma-note" });
    speak(s, "先指左侧实体之间的连线，再逐条指右侧四个唯一键。",
      "数据建模只保留需要跨会话保存和恢复的实体，并对照项目里的 Prisma 模型。每个唯一键都对应一条业务规则：课程内路径唯一；片段按文件加序号唯一，重建索引不会重复累计；同一讲义在同一工作台的同一角色只绑定一次。");
  }

  // ===== 11 时序图 =====
  {
    const s = add("CONTENT", "系统动态建模");
    tracker(s, 4);
    kicker(s, "需规说明书 §5.1 系统时序 · 图 7（UC10、UC11）");
    s.setTitle("时序图 SD01：智能体写入审批与恢复");
    const X = { stu: 1.55, wb: 4.95, ex: 8.35 };
    [["stu", "学生", null], ["wb", "工作台子系统", "a1"], ["ex", "受控执行能力", null]].forEach(([k, t, c]) => {
      s.line(X[k], 2.15, X[k], 6.75, { c: "a6", w: 1, dash: true, name: `lifeline-${k}` });
      s.shape("round", X[k] - 0.95, 1.65, 1.9, 0.5, { fill: c ? { c, a: 88 } : "panel", line: { c: c ?? "a6", w: 1.25 }, r: 0.08, text: t, size: 13, bold: true, color: c ?? "ink", align: "center", valign: "middle", name: `head-${k}` });
    });
    // alt frame
    s.shape("rect", 0.8, 3.76, 8.5, 2.94, { line: { c: "ink", w: 1 }, name: "alt-frame" });
    s.shape("snip", 0.8, 3.76, 0.6, 0.3, { fill: "panel", line: { c: "ink", w: 1 }, flipV: true, name: "alt-tag" });
    s.text(0.8, 3.76, 0.5, 0.3, "alt", { size: 11, bold: true, align: "center", valign: "middle", name: "alt-tag-text" });
    s.text(1.5, 3.78, 4.2, 0.28, "[授权有效、动作一致且未执行]", { size: 12, bold: true, color: "a1", valign: "middle", name: "guard-1" });
    s.line(0.8, 5.46, 9.3, 5.46, { c: "ink", w: 0.75, dash: true, name: "alt-separator" });
    s.text(1.5, 5.5, 4.6, 0.28, "[拒绝、失效、动作变化或重复决定]", { size: 12, bold: true, color: "a3", valign: "middle", name: "guard-2" });
    // activation bars
    s.shape("rect", X.wb - 0.07, 2.36, 0.14, 4.08, { fill: "white", line: { c: "a1", w: 1 }, name: "activation-wb" });
    s.shape("rect", X.ex - 0.07, 4.14, 0.14, 0.72, { fill: "white", line: { c: "a4", w: 1 }, name: "activation-ex" });
    const msg = (y, from, to, t, ret, col = "ink", nm) => {
      s.line(from, y, to, y, { c: ret ? (col === "ink" ? "a4" : col) : col, w: 1.25, dash: ret, tail: ret ? "open" : "tri", name: nm });
      s.text(Math.min(from, to), y - 0.33, Math.abs(to - from), 0.3, t, { size: 12, color: col === "ink" ? "ink" : col, align: "center", valign: "middle", name: nm + "-label" });
    };
    msg(2.55, X.stu, X.wb - 0.07, "① 提交学习任务与资料范围", false, "ink", "m1");
    msg(3.05, X.wb - 0.07, X.stu, "② 报告进展与待审批动作", true, "ink", "m2");
    msg(3.55, X.stu, X.wb - 0.07, "③ 批准或拒绝同一动作", false, "ink", "m3");
    msg(4.35, X.wb + 0.07, X.ex - 0.07, "④ 执行已授权动作", false, "ink", "m4");
    msg(4.82, X.ex - 0.07, X.wb + 0.07, "⑤ 返回实际执行结果", true, "ink", "m5");
    msg(5.25, X.wb - 0.07, X.stu, "⑥ 返回已核验产物或执行错误", true, "ink", "m6");
    msg(6.3, X.wb - 0.07, X.stu, "⑦ 返回原因或已有处理结果", true, "a3", "m7");
    noteCard(s, 9.6, 1.65, 3.13, 1.55, "待审批可恢复", "学生中途离开，回来仍处理同一个动作。", { fill: { c: "a1", a: 91 }, tcolor: "a1", name: "sd-note-1" });
    noteCard(s, 9.6, 3.38, 3.13, 1.55, "执行前再复核", "权限、动作内容和目标位置都一致，才调用执行能力。", { line: { c: "a5", w: 0.75 }, shadow: true, name: "sd-note-2" });
    noteCard(s, 9.6, 5.11, 3.13, 1.55, "重复批准不重复写", "第二次点批准返回已有结果，练习只保存一次。", { fill: { c: "a3", a: 90 }, tcolor: "a3", name: "sd-note-3" });
    speak(s, "从上往下指消息①到③，进入 alt 后先讲上半，再指橙色分支。",
      "动态建模先看时序图。学生让智能体出题并写进工作台，工作台先报告待审批动作。学生批准后进入 alt 片段：授权有效、动作一致且没执行过，才调用执行能力并返回实际结果；被拒绝、权限失效、内容变化或重复提交，就返回原因或已有结果，练习只保存一次。");
  }

  // ===== 12 活动图 =====
  {
    const s = add("CONTENT", "系统动态建模");
    tracker(s, 4);
    kicker(s, "规划侧需规说明书 §5.2 · 图 9（UC23）");
    s.setTitle("活动图 AD01：计划修订与版本切换");
    [["学生", "panel", 0.6], ["画像与规划", { c: "a2", a: 90 }, 3.6], ["版本确认", { c: "a2", a: 84 }, 6.6]].forEach(([t, f, x], i) => {
      s.shape("rect", x, 1.65, 3.0, 5.05, { line: { c: "a5", w: 1 }, name: `lane-${i + 1}` });
      s.shape("rect", x, 1.65, 3.0, 0.45, { fill: f, line: { c: "a5", w: 1 }, text: t, size: 14, bold: true, color: i ? "a2" : "ink", align: "center", valign: "middle", name: `lane-head-${i + 1}` });
    });
    const act = (x, y, w, h, t, o = {}) => s.shape("round", x, y, w, h, { fill: o.fill ?? "white", line: { c: o.c ?? "a2", w: 1.25 }, r: 0.14, text: t, size: 13, bold: o.b ?? false, color: o.tc ?? "ink", align: "center", valign: "middle", margin: 6, name: o.name });
    s.shape("ellipse", 0.72, 2.69, 0.22, 0.22, { fill: "ink", name: "start" });
    act(1.15, 2.4, 2.3, 0.8, [{ text: "比较候选与当前安排", br: true }, { text: "并确认" }], { c: "a4", name: "A1" });
    act(3.85, 2.4, 2.5, 0.8, [{ text: "复核当前版本、引用", br: true }, { text: "与期间新增进度" }], { name: "A2" });
    act(6.85, 2.4, 2.5, 0.8, "判断能否原子切换有效版本", { name: "A3" });
    s.line(0.94, 2.8, 1.15, 2.8, { c: "ink", w: 1.25, tail: "tri", name: "e0" });
    s.line(3.45, 2.8, 3.85, 2.8, { c: "ink", w: 1.25, tail: "tri", name: "e1" });
    s.line(6.35, 2.8, 6.85, 2.8, { c: "ink", w: 1.25, tail: "tri", name: "e2" });
    s.shape("diamond", 7.82, 3.67, 0.56, 0.56, { fill: "white", line: { c: "a2", w: 1.5 }, name: "decision" });
    s.line(8.1, 3.2, 8.1, 3.67, { c: "ink", w: 1.25, tail: "tri", name: "e3" });
    s.poly([[7.82, 3.95], [5.1, 3.95], [5.1, 4.75]], { c: "a2", w: 1.5, tail: "tri", name: "guard-yes" });
    s.text(5.9, 3.62, 1.6, 0.28, "[条件满足]", { size: 12, bold: true, color: "a2", align: "center", valign: "middle", name: "guard-yes-label" });
    s.line(8.1, 4.23, 8.1, 4.75, { c: "a3", w: 1.5, tail: "tri", name: "guard-no" });
    s.text(8.2, 4.22, 1.35, 0.48, [{ text: "[条件变化", size: 11, b: true, c: "a3", br: true }, { text: "或核验失败]", size: 11, b: true, c: "a3" }], { name: "guard-no-label" });
    act(3.85, 4.75, 2.5, 0.8, [{ text: "切换当前版本", br: true }, { text: "原版本反馈继续可查" }], { name: "A4" });
    act(6.85, 4.75, 2.5, 0.8, [{ text: "保留当前版本", br: true }, { text: "说明变化并请求再确认" }], { fill: { c: "a3", a: 90 }, c: "a3", name: "A5" });
    act(3.85, 5.85, 2.5, 0.75, [{ text: "返回实际生效版本", br: true }, { text: "与反馈回查入口" }], { c: "ink", b: true, name: "A6" });
    s.line(5.1, 5.55, 5.1, 5.85, { c: "ink", w: 1.25, tail: "tri", name: "e4" });
    s.poly([[8.1, 5.55], [8.1, 6.225], [6.35, 6.225]], { c: "a3", w: 1.5, tail: "tri", name: "e5" });
    s.line(3.85, 6.225, 2.62, 6.225, { c: "ink", w: 1.25, tail: "tri", name: "e6" });
    s.shape("ellipse", 2.34, 6.085, 0.28, 0.28, { fill: "white", line: { c: "ink", w: 1.5 }, name: "end-ring" });
    s.shape("ellipse", 2.4, 6.145, 0.16, 0.16, { fill: "ink", name: "end-dot" });
    noteCard(s, 9.85, 1.65, 2.88, 2.15, "案例：比较时又做完一道题", "复核发现期间新增进度，走右侧分支：保留正在执行的版本，提示受影响步骤，请学生重新确认。", { fill: { c: "a3", a: 90 }, tcolor: "a3", name: "ad-note-1" });
    noteCard(s, 9.85, 3.98, 2.88, 1.55, "两条路径，同一出口", "无论是否切换，都返回实际生效的版本和反馈回查入口。", { fill: { c: "a2", a: 91 }, tcolor: "a2", name: "ad-note-2" });
    noteCard(s, 9.85, 5.71, 2.88, 0.98, "另见", "工作台侧另有 AD01：资料导入与索引发布", { fill: "panel", tcolor: "a4", bsize: 12, tsize: 12, name: "ad-note-3" });
    speak(s, "沿上排三步讲到菱形，先走左边“条件满足”，再走右边橙色分支。",
      "活动图看计划修订。学生确认候选版本后，系统复核引用和比较期间新增的进度。如果他比较时又做完了一道题，条件变了，就走右侧分支：保留当前版本，请他重新确认；条件满足才原子切换。两条路径最后都返回实际生效的版本。");
  }

  // ===== 13 总结 =====
  {
    const s = add("CLOSING", "总结");
    s.setTitle("一条可追溯的需求链");
    s.text(0.8, 0.82, 8, 0.34, "总结 · 以“智能体写入练习”为例", { size: 13, color: "a5", name: "closing-kicker" });
    const chain = [["功能需求", "W-FR06", "受控任务与写入审批"], ["用例", "UC10–11", "执行任务、审批写入"], ["领域类", "D14–D17", "任务、提议、决定、执行"], ["数据", "动作键 + 指纹", "检查点与幂等确认"], ["时序图", "SD01", "审批与恢复交互"], ["验收", "W-AT03", "拒绝、变更、重复决定"]];
    const w = 1.72, g = (R - L - 6 * w) / 5;
    chain.forEach(([k, v, d], i) => {
      const x = L + i * (w + g);
      card(s, x, 2.45, w, 1.55, { fill: { c: "white", a: 91 }, line: { c: i === 0 || i === 5 ? "a3" : "a4", w: 1 }, name: `chain-${i + 1}` });
      s.text(x + 0.15, 2.58, w - 0.3, 1.35, [
        { text: k, size: 11, c: "a5", br: true, pa: 3 }, { text: v, size: 16, b: true, c: "white", br: true, pa: 4 }, { text: d, size: 11, c: "a6" },
      ], { name: `chain-text-${i + 1}` });
      if (i < 5) s.line(x + w + 0.06, 3.225, x + w + g - 0.06, 3.225, { c: "a5", w: 1.5, tail: "tri", name: `chain-arrow-${i + 1}` });
    });
    s.text(0.8, 4.65, 7.6, 0.75, "谢谢！欢迎提问", { size: 32, bold: true, color: "white", name: "thanks" });
    s.text(0.8, 5.45, 7.6, 0.6, "回到开头的学生：在一个平台里学、问、练，并按有依据的计划继续复习。", { size: 14, color: "a5", name: "closing-case" });
    s.text(0.8, 6.3, 7.6, 0.32, "朱业鑫 · 于子强　|　Synapse Link 智能学习辅助平台", { size: 12, color: "a6", name: "closing-people" });
    bfsGraph(s, 9.35, 4.85, 0.42);
    speak(s, "从左到右扫一遍六张卡片，最后看观众致谢。",
      "最后，这些模型能逐层追溯。以智能体写入为例，从功能需求 W-FR06 到用例、领域类、数据、时序图 SD01，最后落到验收场景 W-AT03。回到开头的学生，他能在一个平台里学、问、练，并按有依据的计划继续复习。我的汇报到这里，谢谢大家。");
  }

  // ---------- timing ----------
  const RATE = 4.7; // 汉字/秒，约 280 字/分钟
  let t = 0;
  const fmt = (v) => `${Math.floor(v / 60)}:${String(Math.round(v % 60)).padStart(2, "0")}`;
  slides.forEach((s, i) => {
    const n = [...s.speech.replace(/\s/g, "")].length;
    const d = Math.round(n / RATE);
    s.time = `${fmt(t)}–${fmt(t + d)}`; s.chars = n; s.dur = d; t += d;
    s.notes = `【${s.time}】${s.cue}\n\n${s.speech}`;
  });
  console.log("total seconds", t, "chars", slides.reduce((a, s) => a + s.chars, 0));

  // ---------- pptx ----------
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Synapse Link 期中汇报";
  pres.author = "朱业鑫、于子强";
  pres.subject = "软件需求规格说明书期中汇报";
  const C = pres.SchemeColor;
  pres.defineSlideMaster({
    title: "CONTENT", background: { color: C.background1 },
    objects: [
      { text: { text: FOOTER, options: { x: L, y: 7.02, w: 7, h: 0.26, fontSize: 10, color: C.accent4, margin: 0, valign: "middle" } } },
      { placeholder: { options: { name: "title", type: "title", x: L, y: 0.6, w: 7.9, h: 0.72, fontSize: 28, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    ],
    slideNumber: { x: 12.13, y: 7.02, w: 0.6, h: 0.26, fontSize: 10, color: PAL.a4, align: "right", margin: 0 },
  });
  pres.defineSlideMaster({
    title: "COVER", background: { color: C.text2 },
    objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.55, w: 7.3, h: 1.1, fontSize: 54, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } }],
  });
  pres.defineSlideMaster({
    title: "CLOSING", background: { color: C.text2 },
    objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.8, y: 1.18, w: 11, h: 0.8, fontSize: 36, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } }],
  });
  renderPptx(pres, slides);
  await pres.writeFile({ fileName: OUT_PPTX });
  await applyTheme(OUT_PPTX, THEME);
  // East Asian theme font so Chinese text uses Microsoft YaHei too
  const zip = await JSZip.loadAsync(fs.readFileSync(OUT_PPTX));
  for (const f of Object.keys(zip.files).filter((n) => /^ppt\/theme\/theme\d+\.xml$/.test(n))) {
    let x = await zip.file(f).async("string");
    x = x.replace(/<a:ea typeface="[^"]*"\s*\/>/g, '<a:ea typeface="Microsoft YaHei"/>');
    zip.file(f, x);
  }
  const clean = new JSZip(); // copy files only, so the package has no folder entries
  for (const n of Object.keys(zip.files)) if (!zip.files[n].dir) clean.file(n, await zip.file(n).async("nodebuffer"), { createFolders: false });
  fs.writeFileSync(OUT_PPTX, await clean.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));

  // ---------- preview ----------
  const md = {
    CONTENT: {
      bg: "white",
      decor: [{ t: "shape", kind: "rect", x: L, y: 7.02, w: 7, h: 0.26, text: FOOTER, size: 10, color: "a4", valign: "middle" }],
      title: { t: "shape", kind: "rect", x: L, y: 0.6, w: 7.9, h: 0.72, size: 28, bold: true, color: "ink", valign: "middle" },
      number: { t: "shape", kind: "rect", x: 12.13, y: 7.02, w: 0.6, h: 0.26, size: 10, color: "a4", align: "right", valign: "middle" },
    },
    COVER: { bg: "night", title: { t: "shape", kind: "rect", x: 0.8, y: 1.55, w: 7.3, h: 1.1, size: 54, bold: true, color: "white", valign: "middle" } },
    CLOSING: { bg: "night", title: { t: "shape", kind: "rect", x: 0.8, y: 1.18, w: 11, h: 0.8, size: 36, bold: true, color: "white", valign: "middle" } },
  };
  fs.writeFileSync(OUT_HTML, renderHtml(slides, md));
  fs.writeFileSync(OUT_JSON, JSON.stringify(slides.map((s, i) => ({ n: i + 1, title: s.title, section: s.section, time: s.time, dur: s.dur, chars: s.chars, cue: s.cue, speech: s.speech })), null, 2));
})().catch((e) => { console.error(e); process.exit(1); });
