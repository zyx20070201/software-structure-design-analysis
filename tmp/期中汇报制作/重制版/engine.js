// Scene engine: one description -> pptxgenjs deck + HTML preview (for visual QA without LibreOffice)
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");

const PAL = {
  ink: "1A1D2E",    // dk1 text1
  night: "151A3A",  // dk2 text2
  white: "FFFFFF",  // lt1
  panel: "F4F5FA",  // lt2
  a1: "4552CC",     // indigo  - 工作台子系统
  a2: "0B9A93",     // teal    - 画像与规划子系统
  a3: "EC6A2F",     // orange  - 异常 / 备选路径 / 强调
  a4: "666D8C",     // muted text
  a5: "D5D9E8",     // hairlines, light text on dark
  a6: "A9B0CB",     // dashed lifelines, secondary lines
};
const TOKEN = { ink: "text1", night: "text2", white: "background1", panel: "background2", a1: "accent1", a2: "accent2", a3: "accent3", a4: "accent4", a5: "accent5", a6: "accent6" };
const THEME = {
  name: "Synapse Link",
  headFontFace: "Microsoft YaHei",
  bodyFontFace: "Microsoft YaHei",
  colors: { dk1: PAL.ink, lt1: PAL.white, dk2: PAL.night, lt2: PAL.panel, accent1: PAL.a1, accent2: PAL.a2, accent3: PAL.a3, accent4: PAL.a4, accent5: PAL.a5, accent6: PAL.a6, hlink: PAL.a1, folHlink: PAL.a4 },
};

async function icon(Comp, color = "FFFFFF", px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { size: px, color: "#" + color }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

class Slide {
  constructor(master, section) { this.master = master; this.section = section; this.els = []; this.notes = ""; this.title = null; }
  add(e) { this.els.push(e); return e; }
  // basic shape (optionally with text)
  shape(kind, x, y, w, h, o = {}) { return this.add({ t: "shape", kind, x, y, w, h, ...o }); }
  text(x, y, w, h, runs, o = {}) { return this.add({ t: "shape", kind: "rect", x, y, w, h, text: runs, ...o }); }
  line(x1, y1, x2, y2, o = {}) { return this.add({ t: "line", x1, y1, x2, y2, ...o }); }
  poly(pts, o = {}) { // orthogonal polyline; arrow heads only on first/last segment
    for (let i = 0; i < pts.length - 1; i++) {
      const [x1, y1] = pts[i], [x2, y2] = pts[i + 1];
      this.line(x1, y1, x2, y2, { ...o, head: i === 0 ? o.head : null, tail: i === pts.length - 2 ? o.tail : null });
    }
  }
  image(data, x, y, w, h, o = {}) { return this.add({ t: "image", data, x, y, w, h, ...o }); }
  setTitle(s) { this.title = s; }
}

// ---------- normalise text runs ----------
function runsOf(text, base) {
  if (text == null) return [];
  if (typeof text === "string") text = [{ text }];
  return text.map((r, i) => ({ ...base, ...r, br: r.br ?? false }));
}

// ---------- PPTX backend ----------
function sc(pres, tok) { return pres.SchemeColor[TOKEN[tok]]; }
function fillOf(pres, f) {
  if (!f) return undefined;
  if (typeof f === "string") return { color: sc(pres, f) };
  return { color: sc(pres, f.c), transparency: f.a ?? 0 };
}
function lineOf(pres, l) {
  if (!l) return undefined;
  const o = { color: sc(pres, l.c), width: l.w ?? 1 };
  if (l.dash) o.dashType = l.dash === true ? "dash" : l.dash;
  return o;
}
const ARROW = { tri: "triangle", open: "arrow", diamond: "diamond", oval: "oval" };

function renderPptx(pres, slides, masters) {
  const SH = pres.shapes;
  const KIND = { rect: SH.RECTANGLE, round: SH.ROUNDED_RECTANGLE, ellipse: SH.OVAL, diamond: SH.DIAMOND, snip: SH.SNIP_1_RECTANGLE };
  const seen = new Set();
  slides.forEach((s, idx) => {
    if (!seen.has(s.section)) { pres.addSection({ title: s.section }); seen.add(s.section); }
    const sl = pres.addSlide({ masterName: s.master, sectionTitle: s.section });
    if (s.title) sl.addText(s.title, { placeholder: "title" });
    let n = 0;
    for (const e of s.els) {
      n++;
      const name = e.name || `${e.t}-${n}`;
      if (e.t === "image") {
        sl.addImage({ data: e.data, x: e.x, y: e.y, w: e.w, h: e.h, altText: e.alt || "", objectName: name });
        continue;
      }
      if (e.t === "line") {
        const x = Math.min(e.x1, e.x2), y = Math.min(e.y1, e.y2);
        const w = Math.abs(e.x2 - e.x1), h = Math.abs(e.y2 - e.y1);
        const ln = lineOf(pres, { c: e.c || "a6", w: e.w ?? 1.25, dash: e.dash });
        if (e.head) ln.beginArrowType = ARROW[e.head];
        if (e.tail) ln.endArrowType = ARROW[e.tail];
        sl.addShape(SH.LINE, { x, y, w, h, flipH: e.x2 < e.x1, flipV: e.y2 < e.y1, line: ln, objectName: name });
        continue;
      }
      const opts = { x: e.x, y: e.y, w: e.w, h: e.h, objectName: name, shape: KIND[e.kind] };
      if (e.fill) opts.fill = fillOf(pres, e.fill);
      if (e.line) opts.line = lineOf(pres, e.line);
      if (e.kind === "round") opts.rectRadius = e.r ?? 0.08;
      if (e.flipV) opts.flipV = true;
      if (e.shadow) opts.shadow = { type: "outer", color: PAL.ink, opacity: 0.10, blur: 9, offset: 2, angle: 90 };
      if (e.text != null) {
        const base = { fontSize: e.size ?? 14, color: e.color ?? "ink", bold: e.bold ?? false };
        const runs = runsOf(e.text, base).map((r, i, arr) => ({
          text: r.text,
          options: {
            fontSize: r.size ?? r.fontSize, bold: r.b ?? r.bold, color: sc(pres, r.c ?? r.color),
            breakLine: i < arr.length - 1 ? r.br : undefined,
            paraSpaceAfter: r.pa, italic: r.i,
          },
        }));
        sl.addText(runs, {
          ...opts, isTextBox: e.kind === "rect" && !e.fill && !e.line, margin: e.margin ?? 0,
          align: e.align ?? "left", valign: e.valign ?? "top", lineSpacingMultiple: e.ls ?? 1.0, fit: "none",
        });
      } else {
        sl.addShape(opts.shape, opts);
      }
    }
    if (s.notes) sl.addNotes(s.notes);
  });
}

// ---------- HTML preview backend ----------
const PX = 96, PT = 96 / 72;
function hex(tok) { return "#" + PAL[tok]; }
function rgba(f) {
  if (!f) return "none";
  if (typeof f === "string") return hex(f);
  const h = PAL[f.c]; const a = 1 - (f.a ?? 0) / 100;
  return `rgba(${parseInt(h.slice(0, 2), 16)},${parseInt(h.slice(2, 4), 16)},${parseInt(h.slice(4, 6), 16)},${a})`;
}
function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }

function htmlText(e, x, y, w, h) {
  const base = { size: e.size ?? 14, color: e.color ?? "ink", bold: e.bold ?? false };
  const runs = runsOf(e.text, base);
  let paras = [[]];
  runs.forEach((r) => { paras[paras.length - 1].push(r); if (r.br) paras.push([]); });
  const m = (e.margin ?? 0) * PT;
  const just = { top: "flex-start", middle: "center", bottom: "flex-end" }[e.valign ?? "top"];
  const inner = paras.filter(p => p.length).map((p) => {
    const pa = p[p.length - 1].pa || 0;
    const spans = p.map(r => `<span style="font-size:${(r.size ?? r.fontSize) * PT}px;font-weight:${(r.b ?? r.bold) ? 700 : 400};color:${hex(r.c ?? r.color)};${r.i ? "font-style:italic;" : ""}">${esc(r.text)}</span>`).join("");
    return `<div style="margin-bottom:${pa * PT}px;text-align:${e.align ?? "left"}">${spans}</div>`;
  }).join("");
  return `<div class="tx" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;padding:${m}px;justify-content:${just};line-height:${(e.ls ?? 1) * 1.3}">${inner}</div>`;
}

function renderHtml(slides, masterDefs) {
  const out = [];
  slides.forEach((s, idx) => {
    const md = masterDefs[s.master];
    let svg = [], divs = [];
    const markers = new Set();
    const mk = (type, col) => { const id = `m-${type}-${col}`; markers.add(id); return `url(#${id})`; };
    const drawEl = (e) => {
      if (e.t === "image") { svg.push(`<image href="data:${e.data}" x="${e.x * PX}" y="${e.y * PX}" width="${e.w * PX}" height="${e.h * PX}"/>`); return; }
      if (e.t === "line") {
        const c = e.c || "a6"; const dash = e.dash ? `stroke-dasharray="${(e.w ?? 1.25) * PT * 4} ${(e.w ?? 1.25) * PT * 3}"` : "";
        svg.push(`<line x1="${e.x1 * PX}" y1="${e.y1 * PX}" x2="${e.x2 * PX}" y2="${e.y2 * PX}" stroke="${hex(c)}" stroke-width="${(e.w ?? 1.25) * PT}" ${dash} ${e.head ? `marker-start="${mk(e.head, c)}"` : ""} ${e.tail ? `marker-end="${mk(e.tail, c)}"` : ""}/>`);
        return;
      }
      const x = e.x * PX, y = e.y * PX, w = e.w * PX, h = e.h * PX;
      const fill = rgba(e.fill), stroke = e.line ? hex(e.line.c) : "none", sw = e.line ? (e.line.w ?? 1) * PT : 0;
      const dash = e.line && e.line.dash ? `stroke-dasharray="${sw * 4} ${sw * 3}"` : "";
      const shadow = e.shadow ? `filter="url(#shadow)"` : "";
      const common = `fill="${fill}" stroke="${stroke}" stroke-width="${sw}" ${dash} ${shadow}`;
      if (e.fill || e.line) {
        if (e.kind === "rect") svg.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" ${common}/>`);
        else if (e.kind === "round") { const r = Math.min((e.r ?? 0.08) * PX, w / 2, h / 2); svg.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" ${common}/>`); }
        else if (e.kind === "ellipse") svg.push(`<ellipse cx="${x + w / 2}" cy="${y + h / 2}" rx="${w / 2}" ry="${h / 2}" ${common}/>`);
        else if (e.kind === "diamond") svg.push(`<polygon points="${x + w / 2},${y} ${x + w},${y + h / 2} ${x + w / 2},${y + h} ${x},${y + h / 2}" ${common}/>`);
        else if (e.kind === "snip") { const c = Math.min(w, h) * 0.3; svg.push(`<polygon points="${x},${y} ${x + w},${y} ${x + w},${y + h - c} ${x + w - c},${y + h} ${x},${y + h}" ${common}/>`); }
      }
      if (e.text != null) divs.push(htmlText(e, x, y, w, h));
    };
    (md.decor || []).forEach(drawEl);
    if (s.title && md.title) drawEl({ ...md.title, text: [{ text: s.title }] });
    s.els.forEach(drawEl);
    if (md.number) drawEl({ ...md.number, text: [{ text: String(idx + 1) }] });
    const defs = [...markers].map((id) => {
      const [, type, col] = id.split("-"); const c = hex(col);
      if (type === "tri") return `<marker id="${id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${c}"/></marker>`;
      if (type === "open") return `<marker id="${id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10" fill="none" stroke="${c}" stroke-width="1.6"/></marker>`;
      if (type === "diamond") return `<marker id="${id}" viewBox="0 0 12 8" refX="0.5" refY="4" markerWidth="10" markerHeight="7" orient="auto-start-reverse"><path d="M0,4 L6,0 L12,4 L6,8 z" fill="${c}"/></marker>`;
      return "";
    }).join("");
    out.push(`<section class="slide" id="s${idx + 1}" style="background:${hex(md.bg)}"><svg width="1280" height="720" viewBox="0 0 1280 720"><defs><filter id="shadow" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="2.7" stdDeviation="4" flood-color="#1A1D2E" flood-opacity="0.10"/></filter>${defs}</defs>${svg.join("")}</svg>${divs.join("")}<div class="lbl">${idx + 1}</div></section>`);
  });
  return `<!doctype html><html><head><meta charset="utf-8"><title>Deck preview</title><style>
  body{margin:0;background:#888;font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif}
  .slide{position:relative;width:1280px;height:720px;margin:0 0 24px 0;overflow:hidden}
  .slide svg{position:absolute;left:0;top:0}
  .tx{position:absolute;box-sizing:border-box;display:flex;flex-direction:column;overflow:visible}
  .tx div{white-space:pre-wrap}
  .lbl{position:absolute;right:-60px;top:0}
  </style></head><body>${out.join("")}</body></html>`;
}

module.exports = { PAL, TOKEN, THEME, Slide, icon, renderPptx, renderHtml };
