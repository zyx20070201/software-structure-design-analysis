"""State machines and activity diagrams of the workbench subsystem (values are the persisted status strings)."""
from lib import Flow

RH = 62
H = lambda n: int(44 + RH * n + 20)


def el(f, a, b, x, fa, fb, label=None, at=None):
    """Right-to-left elbow through a vertical at x, always axis-parallel."""
    A, B = f.nodes[a], f.nodes[b]
    y1, y2 = A.y + fa * A.h, B.y + fb * B.h
    f.flow(a, b, label, sides=('r', 'l'), fr=(fa, fb), via=[(x, y1), (x, y2)], label_at=at or ((x + B.x) / 2 - 4, y2))


def st_index():
    f = Flow(900, 330)
    f.free('start', 's', 30, 150)
    f.state('q', 130, 150, 'queued', ['已登记，等待领取'], w=150)
    f.state('r', 420, 150, 'running', ['extracting → chunking', '→ embedding → upserting', '→ verifying'], w=196)
    f.state('ok', 794, 40, 'completed', ['词法与向量索引可用'], w=176, kind='good')
    f.state('dg', 794, 115, 'degraded', ['仅词法索引可用'], w=176, kind='bad')
    f.state('sk', 794, 190, 'skipped', ['内容未变，沿用旧索引'], w=176, kind='grey')
    f.state('fa', 794, 265, 'failed', ['片段已清除，记录阶段'], w=176, kind='bad')
    f.flow('s', 'q', sides=('r', 'l'))
    f.flow('q', 'r', '领取成功', sides=('r', 'l'), label_off=(0, -11))
    f.flow('r', 'q', 'updatedAt 超过 30 分钟', sides=('b', 'b'), via=[(420, 262), (130, 262)], label_at=(275, 262))
    el(f, 'r', 'ok', 548, .14, .5, '核对通过')
    el(f, 'r', 'dg', 566, .36, .5, '向量写入异常')
    el(f, 'r', 'sk', 566, .64, .5, 'sourceHash 相同')
    el(f, 'r', 'fa', 548, .86, .5, '提取或切分异常')
    f.text(275, 304, '再次入队时：若该文件已有未结束的任务则直接复用，否则新建任务记录', 11.5)
    return f.render('w_st_indexjob')


def st_job():
    f = Flow(900, 235)
    f.free('start', 's', 30, 95)
    f.state('q', 150, 95, 'queued', ['内存队列'], w=130)
    f.state('r', 450, 95, 'running', ['attempts + 1，至多 2 个并行'], w=210)
    f.state('ok', 790, 45, 'completed', w=130, kind='good')
    f.state('fa', 790, 145, 'failed', ['lastError'], w=130, kind='bad')
    f.flow('s', 'q', sides=('r', 'l'))
    f.flow('q', 'r', '取出执行', sides=('r', 'l'), label_off=(0, -11))
    f.flow('r', 'q', '异常且 attempts < 3，3 s 后', sides=('t', 't'), via=[(450, 28), (150, 28)], label_at=(300, 28))
    el(f, 'r', 'ok', 580, .28, .5, '处理完成')
    el(f, 'r', 'fa', 580, .72, .5, '次数用尽或请求取消')
    f.flow('q', 'fa', '出队前取消（cancelled）', sides=('b', 'b'), via=[(150, 205), (790, 205)], label_at=(470, 205))
    return f.render('w_st_job')


def st_video():
    f = Flow(900, 330)
    f.free('start', 's', 30, 130)
    f.state('q', 130, 130, 'queued', ['登记 runId 与作业'], w=150)
    f.state('p', 430, 130, 'processing', ['取元数据 → 取字幕或转写', '→ 章节分析 → 抽帧与 OCR', '→ 对齐 → 写入片段'], w=216)
    f.state('ok', 770, 45, 'ready', ['completed 或 degraded'], w=176, kind='good')
    f.state('fa', 770, 130, 'failed', ['错误码与可否重试'], w=176, kind='bad')
    f.state('c', 770, 215, 'cancelled', ['不发布本次结果'], w=176, kind='grey')
    f.flow('s', 'q', sides=('r', 'l'))
    f.flow('q', 'p', '作业开始', sides=('r', 'l'), label_off=(0, -11))
    el(f, 'p', 'ok', 580, .15, .5, '章节可用')
    f.flow('p', 'fa', '异常', sides=('r', 'l'), fr=(.5, .5), label_at=(610, 119))
    el(f, 'p', 'c', 580, .85, .5, '学生取消')
    f.flow('fa', 'q', '重试，生成新的 runId', sides=('r', 'b'), via=[(882, 130), (882, 285), (130, 285)], label_at=(450, 285))
    f.flow('c', 'q', sides=('b', 'b'), via=[(770, 285), (130, 285)])
    f.flow('p', 'p', '心跳', sides=('t', 't'), fr=(.35, .65), via=[(430 - .15 * 216, 56), (430 + .15 * 216, 56)], label_at=(430, 44))
    f.text(450, 314, '心跳中断超过 90 s 且作业已不在运行时，查询操作把记录置为 failed（job_interrupted）', 11.5)
    return f.render('w_st_video')


def st_agent():
    f = Flow(900, 440)
    f.free('start', 's', 30, 175)
    f.state('r', 190, 175, '推进中', ['stopReason 为空', 'stepCount < maxSteps'], w=176)
    f.state('ap', 540, 175, '等待审批', ['approval_required', 'pendingApproval 已保存'], w=190)
    f.state('ask', 540, 60, '等待补充', ['ask_user'], w=150)
    f.state('ok', 190, 330, '已完成', ['model_final'], w=150, kind='good')
    f.state('x', 540, 330, '已中止', ['loop_guard', 'consecutive_tool_failures', 'delivery_contract_unsatisfied'], w=220, kind='bad')
    f.state('rj', 790, 175, '已拒绝', ['approval_rejected'], w=150, kind='grey')
    f.free('end', 'e1', 190, 415)
    f.free('end', 'e2', 540, 415)
    f.free('end', 'e3', 790, 330)
    f.flow('s', 'r', sides=('r', 'l'))
    f.flow('r', 'ask', '缺少必要信息', sides=('t', 'l'), fr=(.7, .5), label_at=(360, 60))
    f.flow('ask', 'r', '学生补充说明（新一轮）', sides=('b', 'r'), fr=(.5, .25), via=[(540, 118), (330, 118), (330, f.nodes['r'].y + .25 * f.nodes['r'].h)], label_at=(436, 118))
    f.flow('r', 'ap', '写入类工具', sides=('r', 'l'), fr=(.55, .55), label_at=(388, 169))
    n = f.nodes
    xa, yr = n['ap'].x + .35 * n['ap'].w, n['r'].y + .85 * n['r'].h
    f.flow('ap', 'r', '批准并执行后继续', sides=('b', 'r'), fr=(.35, .85), via=[(xa, 232), (300, 232), (300, yr)], label_at=(400, 232))
    f.flow('ap', 'rj', '拒绝', sides=('r', 'l'), label_off=(0, -11))
    f.flow('r', 'ok', '目标达成且交付约定满足', sides=('b', 't'), label_at=(170, 250))
    xr = n['r'].x + .88 * n['r'].w
    f.flow('r', 'x', '重复达阈值、连续失败', sides=('b', 't'), fr=(.88, .5), via=[(xr, 266), (540, 266)], label_at=(410, 266))
    f.flow('ok', 'e1'); f.flow('x', 'e2'); f.flow('rj', 'e3')
    return f.render('w_st_agent')


def st_render():
    f = Flow(900, 270)
    f.free('start', 's', 30, 110)
    f.state('q', 130, 110, 'queued', ['已登记'], w=130)
    f.state('r', 430, 110, 'running', ['preflight → rendering'], w=180)
    f.state('ok', 770, 40, 'succeeded', ['输出文件写入目录'], w=170, kind='good')
    f.state('sk', 770, 110, 'skipped', ['无对应渲染器'], w=170, kind='grey')
    f.state('fa', 770, 180, 'failed', ['缺运行时、超时或出错'], w=170, kind='bad')
    f.flow('s', 'q', sides=('r', 'l'))
    f.flow('q', 'r', 'setImmediate(run)', sides=('r', 'l'), label_off=(0, -11))
    f.flow('q', 'ok', 'markdown、html、pptx 立即完成', sides=('t', 'l'), via=[(130, 40)], label_at=(330, 40))
    el(f, 'r', 'ok', 580, .2, .82, '产出文件')
    f.flow('r', 'sk', '不支持', sides=('r', 'l'), label_at=(628, 110))
    el(f, 'r', 'fa', 580, .8, .5, '异常')
    f.flow('fa', 'q', '重试（同一记录重新排队）', sides=('b', 'b'), via=[(770, 245), (130, 245)], label_at=(450, 245))
    return f.render('w_st_render')


def st_card():
    f = Flow(900, 330)
    f.free('start', 's', 30, 160)
    f.state('n', 130, 160, 'new', ['建立卡片组时写入'], w=150)
    f.state('l', 400, 70, 'learning', ['10 分钟后到期'], w=150)
    f.state('v', 650, 160, 'review', ['按稳定度安排到期时间'], w=190, kind='good')
    f.state('x', 400, 255, 'relearning', ['15 分钟后到期', 'lapseCount + 1'], w=150, kind='bad')
    f.flow('s', 'n', sides=('r', 'l'))
    f.flow('n', 'l', 'again', sides=('t', 'l'), via=[(130, 70)], label_at=(230, 70))
    f.flow('n', 'v', 'hard / good / easy', sides=('r', 'l'), label_at=(478, 160))
    f.flow('l', 'v', 'hard / good / easy', sides=('r', 't'), via=[(650, 70)], label_at=(560, 70))
    f.flow('l', 'x', 'again', sides=('b', 't'), label_at=(400, 116))
    f.flow('v', 'x', 'again', sides=('b', 'r'), fr=(.4, .35), label_at=(560, 243))
    f.flow('x', 'v', 'hard / good / easy', sides=('r', 'b'), fr=(.8, .75), label_at=(590, 273))
    f.flow('v', 'v', 'hard / good / easy', sides=('r', 'r'), fr=(.25, .75), via=[(790, f.nodes['v'].y + .25 * f.nodes['v'].h), (790, f.nodes['v'].y + .75 * f.nodes['v'].h)], label_at=(836, 130))
    f.text(450, 316, '每次转移都更新 dueAt、stability、fsrsDifficulty，并写入一条 FlashcardReviewLog', 11.5)
    return f.render('w_st_card')


def ad_search():
    f = Flow(900, H(12.5), ['KnowledgeSearchService', 'DocumentChunkStore', 'VectorStore、EmbeddingService'], row_h=RH, lane_ws=[300, 300, 300])
    f.start('s', 0, 0)
    f.action('a1', 0, 1, '分词，确定可见文件范围')
    f.action('l1', 1, 2, '按倒排词项取候选（160）', kind='sys')
    f.decision('d1', 1, 3)
    f.action('l2', 1, 4, '回退：扫描片段（250）', kind='warn')
    f.action('v1', 2, 5, '查询向量化，取相似片段（40）', kind='sys')
    f.decision('d2', 2, 6)
    f.action('v2', 2, 7, '记录“向量检索不可用”', kind='warn')
    f.action('a3', 0, 7, '两路候选各自计分，按片段合并')
    f.action('a4', 0, 8, 'MMR 取 24 条，补全父片段与引文')
    f.action('v3', 2, 8.6, '重排模型打分', kind='sys')
    f.decision('d3', 2, 9.6)
    f.action('v4', 2, 10.6, '得分加 30 倍重排分', kind='sys')
    f.action('v5', 1, 9.6, '沿用合并得分并附提示', kind='warn')
    f.action('a5', 0, 10.6, '取前 limit 条，附得分构成与提示')
    f.end('e', 0, 11.6)
    n = f.nodes
    f.flow('s', 'a1')
    f.flow('a1', 'l1', sides=('r', 't'))
    f.flow('l1', 'd1')
    f.flow('d1', 'l2', '[少于 12 条]')
    f.flow('d1', 'v1', '[足够]', sides=('r', 't'), label_at=(540, n['d1'].cy - 10))
    f.flow('l2', 'v1', sides=('b', 'l'))
    f.flow('v1', 'd2')
    f.flow('d2', 'v2', '[异常]')
    f.flow('d2', 'a3', '[正常]', sides=('l', 't'), label_at=(660, n['d2'].cy - 10))
    f.flow('v2', 'a3', sides=('l', 'r'))
    f.flow('a3', 'a4')
    f.flow('a4', 'v3', sides=('r', 't'))
    f.flow('v3', 'd3')
    f.flow('d3', 'v4', '[可用]')
    f.flow('d3', 'v5', '[异常]', sides=('l', 'r'), label_off=(0, -10))
    f.flow('v5', 'a5', sides=('l', 't'), fr=(.5, .8))
    f.flow('v4', 'a5', sides=('l', 'r'))
    f.flow('a5', 'e')
    return f.render('w_ad_search')


def ad_graph():
    f = Flow(900, H(12.7), ['CourseGraphBuildService', 'ExtractionService 与模型', 'CourseKnowledgeGraphService'], row_h=RH, lane_ws=[300, 300, 300])
    f.start('s', 0, 0)
    f.action('a1', 0, 1, '扫描工作台与空间资料，按文件去重')
    f.decision('d0', 0, 2)
    f.action('a2', 0, 3, '无片段或要求重建时先建立索引')
    f.decision('d1', 0, 4)
    f.action('a3', 0, 5, '记录跳过原因', kind='warn')
    f.action('x1', 1, 4, '取片段语义层（至多 24 段）', kind='sys')
    f.action('x2', 1, 5, '抽取概念、关系、练习与误解', kind='ext')
    f.action('x3', 1, 6, '规范化，与已有概念对齐（180 个内）', kind='ext')
    f.action('x4', 1, 7, '审查，剔除无证据或无关项', kind='ext')
    f.action('g1', 2, 7, '写入或合并概念，更新别名与证据', kind='sys')
    f.action('g2', 2, 8, '绑定资料片段，累加激活度与准备度', kind='sys')
    f.action('g3', 2, 9, '写入关系、练习绑定与误解', kind='sys')
    f.action('a4', 0, 9, '累计概念、绑定、跳过与失败数')
    f.action('a5', 0, 10.4, '校验抽取质量，形成构建报告')
    f.end('e', 0, 11.6)
    n = f.nodes
    f.flow('s', 'a1'); f.flow('a1', 'd0')
    f.flow('d0', 'a2', '[还有文件]')
    f.flow('a2', 'd1')
    f.flow('d1', 'a3', '[不可索引、已抽取过]')
    f.flow('d1', 'x1', '[待抽取]', sides=('r', 'l'), label_off=(0, -10))
    f.flow('x1', 'x2'); f.flow('x2', 'x3'); f.flow('x3', 'x4')
    f.flow('x4', 'g1', sides=('r', 'l'))
    f.flow('g1', 'g2'); f.flow('g2', 'g3')
    f.flow('g3', 'a4', sides=('l', 'r'))
    f.flow('a3', 'a4')
    f.flow('a4', 'd0', sides=('l', 'l'), via=[(8, n['a4'].cy), (8, n['d0'].cy)])
    f.flow('d0', 'a5', '[全部处理完]', sides=('r', 'r'), via=[(296, n['d0'].cy), (296, n['a5'].cy)], label_at=(232, n['d0'].cy - 10))
    f.flow('a5', 'e')
    return f.render('w_ad_graph_build')


if __name__ == '__main__':
    import sys
    for f in [st_index, st_job, st_video, st_agent, st_render, st_card, ad_search, ad_graph]:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            print(f())
