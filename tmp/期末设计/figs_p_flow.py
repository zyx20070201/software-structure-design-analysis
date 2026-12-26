"""State machines and activity diagrams of the profile & planning subsystem."""
from lib import Flow
from figs_w_flow import el, RH, H


def ad_diag():
    f = Flow(900, H(12.7), ['DiagnosisStateUpdateService', '追踪模型与课程图谱', 'LearnerStateService'], row_h=RH, lane_ws=[320, 290, 290])
    f.start('s', 0, 0)
    f.action('a1', 0, 1, '取时间窗内事件，排除上一轮已采纳的')
    f.action('a2', 0, 2, '抽取候选概念，对应到图谱概念')
    f.action('a3', 0, 3, '按概念聚合，计算证据均值与置信度')
    f.decision('d1', 0, 4)
    f.decision('d2', 0, 5)
    f.action('r1', 1, 5, '记入“待确认”', kind='warn')
    f.action('r2', 0, 6, '记入“已拒绝”', kind='warn')
    f.action('b1', 1, 4, '混合知识追踪（BKT、IRT、PFA）', kind='sys')
    f.decision('d3', 1, 7)
    f.action('b2', 1, 8, '以估计值覆盖概念状态', kind='sys')
    f.action('b3', 0, 8, '按 Δ × 置信度增减概念状态')
    f.action('b4', 1, 9, '记激活；需要支持时登记误解', kind='sys')
    f.action('c1', 2, 9, '提议知识、误解、复习三类变更')
    f.action('c2', 2, 10, '事务内归并，版本加一，写快照')
    f.action('c3', 2, 11, '高置信信号回写课程图谱')
    f.end('e', 2, 12)
    n = f.nodes
    f.flow('s', 'a1'); f.flow('a1', 'a2'); f.flow('a2', 'a3'); f.flow('a3', 'd1')
    f.flow('d1', 'b1', '[可采纳]', sides=('r', 'l'), label_off=(-34, -10))
    f.flow('d1', 'd2', '[否]')
    f.flow('d2', 'r1', '[信号强但不足]', sides=('r', 'l'), label_off=(-24, -10))
    f.flow('d2', 'r2', '[否]')
    x = n['b1'].x + n['b1'].w + 16
    f.flow('b1', 'd3', sides=('r', 'r'), via=[(x, n['b1'].cy), (x, n['d3'].cy)])
    f.flow('d3', 'b2', '[有观察序列]')
    f.flow('d3', 'b3', '[没有]', sides=('l', 't'), fr=(.5, .5), label_at=(330, n['d3'].cy - 10))
    f.flow('b2', 'b4')
    f.flow('b3', 'b4', sides=('b', 'l'))
    f.flow('b4', 'c1', sides=('r', 'l'))
    f.flow('c1', 'c2'); f.flow('c2', 'c3'); f.flow('c3', 'e')
    f.text(160, n['c2'].cy, '采纳条件：置信度 ≥ 阈值，且', 11.5)
    f.text(160, n['c2'].cy + 18, '有明确结果，且已对应到概念', 11.5)
    return f.render('p_ad_diag')


def ad_path():
    f = Flow(900, H(12), ['KnowledgeGraphPlanningAgent', '优化器与约束规划器', '① 课程图谱与先修推理'], row_h=RH, lane_ws=[310, 290, 300])
    f.start('s', 0, 0)
    f.action('a1', 0, 1, '读取学习状态与当前目标')
    f.action('a2', 0, 2, '整理已掌握、薄弱、目标三组概念')
    f.action('g1', 2, 2, '按概念键匹配；缺少时补建概念', kind='partner')
    f.action('g2', 2, 3, '取种子概念、一跳邻居与内部关系', kind='partner')
    f.action('a3', 0, 3, '多源最短路，为概念标注角色')
    f.action('a4', 0, 4, '回填桥接概念，选出候选集合')
    f.action('o1', 1, 5, '束搜索与帕累托筛选', kind='sys')
    f.decision('d1', 1, 6)
    f.action('a5', 0, 6, '沿用候选次序', kind='warn')
    f.action('o0', 1, 7, '采用优化后的次序', kind='sys')
    f.action('g3', 2, 8, '查询目标概念的先修缺口', kind='partner')
    f.action('o2', 1, 9, '拓扑排序，贪心补足证据覆盖', kind='sys')
    f.action('a7', 0, 9, '生成诊断、讲解、练习、测验步骤')
    f.action('a8', 0, 10, '计算约束得分，附图谱快照与轨迹')
    f.end('e', 0, 11)
    n = f.nodes
    f.flow('s', 'a1'); f.flow('a1', 'a2')
    f.flow('a2', 'g1', sides=('r', 'l')); f.flow('g1', 'g2')
    f.flow('g2', 'a3', sides=('l', 'r')); f.flow('a3', 'a4')
    f.flow('a4', 'o1', sides=('r', 't')); f.flow('o1', 'd1')
    f.flow('d1', 'a5', '[失败]', sides=('l', 'r'), label_off=(0, -10))
    f.flow('d1', 'o0', '[得到路径]')
    f.flow('o0', 'g3', sides=('r', 't'))
    f.flow('a5', 'g3', sides=('b', 'l'))
    f.flow('g3', 'o2', sides=('b', 'r'))
    f.flow('o2', 'a7', sides=('l', 'r'))
    f.flow('a7', 'a8'); f.flow('a8', 'e')
    return f.render('p_ad_path')


def st_signal():
    f = Flow(900, 250)
    f.free('start', 's', 30, 110)
    f.state('c', 220, 110, 'candidate', ['置信度不足，仅供观察', '不作为稳定特征引用'], w=200)
    f.state('a', 640, 110, 'active', ['达到维度阈值', '进入稳定画像与学习上下文'], w=216, kind='good')
    f.state('p', 415, 212, 'suppressed_polluted', ['内容属提示词等非学习信息，置信度置 0'], w=290, kind='bad')
    f.flow('s', 'c', sides=('r', 'l'))
    f.flow('s', 'a', '首次即达到阈值', sides=('t', 't'), via=[(30, 26), (640, 26)], label_at=(320, 26))
    f.flow('c', 'a', '新证据的置信度达到阈值', sides=('r', 'l'), fr=(.28, .28), label_off=(0, -10))
    f.flow('a', 'c', '新证据低于阈值，或治理降级', sides=('l', 'r'), fr=(.75, .75), label_off=(0, 11))
    f.flow('c', 'p', sides=('b', 'l'))
    f.flow('a', 'p', sides=('b', 'r'))
    f.text(826, 86, '学习目标、偏好、特质', 11.5)
    f.text(826, 104, '的阈值为 0.58', 11.5)
    f.text(826, 122, '掌握、薄弱、常见错误', 11.5)
    f.text(826, 140, '的阈值为 0.62', 11.5)
    return f.render('p_st_signal')


def st_memory():
    f = Flow(900, 300)
    f.free('start', 's', 30, 150)
    f.state('n', 170, 150, '正常使用', ['没有生效的控制记录'], w=170, kind='good')
    f.state('c', 520, 40, '已更正', ['以 correctedText 替换原文'], w=210)
    f.state('d', 520, 112, '已降权', ['权重乘数 0～1，默认 0.4'], w=210)
    f.state('z', 520, 184, '已冻结', ['停止自动升降级', '目前也不进入上下文'], w=210)
    f.state('x', 520, 256, '已删除', ['不再进入上下文'], w=210, kind='grey')
    f.flow('s', 'n', sides=('r', 'l'))
    N = f.nodes
    for k, fa, x, lab in (('c', .14, 292, 'correct'), ('d', .38, 316, 'downrank'), ('z', .62, 316, 'freeze'), ('x', .86, 292, 'delete')):
        A, B = N['n'], N[k]
        y1, y2 = A.y + fa * A.h, B.cy
        f.flow('n', k, lab, sides=('r', 'l'), fr=(fa, .5), via=[(x, y1), (x, y2)], label_at=(370, y2 - 10))
    for k in 'cdzx':
        B = N[k]
        f.flow(k, 'n', sides=('r', 'b'), fr=(.5, .5), via=[(680, B.cy), (680, 292), (170, 292)])
    f.text(746, 150, 'restore', 12)
    f.text(746, 168, '旧控制置为 inactive', 11.5)
    return f.render('p_st_memory')


def st_plan():
    f = Flow(900, 330)
    f.free('start', 's', 30, 150)
    f.state('a', 220, 150, 'active', ['当前计划，展示下一步', '同一工作台至多一个'], w=190, kind='good')
    f.state('p', 640, 50, 'paused', ['保留步骤状态'], w=190)
    f.state('c', 640, 150, 'completed', ['步骤全部 done 或 skipped'], w=200)
    f.state('u', 640, 250, 'superseded', ['历史版本，仍可查看'], w=190, kind='grey')
    f.flow('s', 'a', '保存', sides=('r', 'l'), label_off=(0, -11))
    f.flow('a', 'p', 'pause', sides=('t', 'l'), fr=(.5, .3), label_at=(420, 39))
    f.flow('p', 'a', 'start、resume', sides=('l', 't'), fr=(.75, .8), label_at=(430, 77))
    A, C = f.nodes['a'], f.nodes['c']
    ya, yb = A.cy - 14, A.cy + 14
    fr = lambda n, y: (y - n.y) / n.h
    f.flow('a', 'c', '步骤全部结束或 complete', sides=('r', 'l'), fr=(fr(A, ya), fr(C, ya)), label_at=(428, ya - 11))
    f.flow('c', 'a', '重新打开步骤或 reopen', sides=('l', 'r'), fr=(fr(C, yb), fr(A, yb)), label_at=(428, yb + 12))
    f.flow('a', 'u', '保存新版本、apply、archive', sides=('b', 'l'), fr=(.8, .3), label_at=(430, 239))
    f.flow('u', 'a', 'rollback、restore', sides=('l', 'b'), fr=(.75, .5), label_at=(420, 278))
    f.flow('p', 'u', sides=('r', 'r'), via=[(790, 50), (790, 250)])
    f.flow('c', 'u', 'archive', sides=('b', 't'), label_off=(30, 0))
    f.text(820, 150, 'archive', 12)
    f.text(450, 312, '删除计划时先把后继版本的 previousPlanId 置空，再删除本记录', 11.5)
    return f.render('p_st_plan')


def st_step():
    f = Flow(900, 270)
    f.free('start', 's', 30, 120)
    f.state('p', 160, 120, 'pending', ['等待执行'], w=140)
    f.state('a', 450, 120, 'active', ['nextStepId 指向本步骤'], w=196, kind='good')
    f.state('d', 770, 40, 'done', ['计入完成'], w=150)
    f.state('k', 770, 120, 'skipped', ['计入完成'], w=150, kind='grey')
    f.state('b', 770, 200, 'blocked', ['等待资料或先修'], w=150, kind='bad')
    f.flow('s', 'p', sides=('r', 'l'))
    f.flow('p', 'a', '开始', sides=('r', 'l'), fr=(.3, .3), label_off=(0, -10))
    f.flow('a', 'p', '其他步骤被设为 active', sides=('b', 'b'), fr=(.3, .5), via=[(450 - 98 + .3 * 196, 196), (160, 196)], label_at=(275, 196))
    el(f, 'a', 'd', 580, .2, .5, '完成')
    f.flow('a', 'k', '跳过', sides=('r', 'l'), label_off=(12, -10))
    el(f, 'a', 'b', 580, .8, .35, '受阻')
    N = f.nodes
    f.flow('b', 'a', '解除阻塞', sides=('l', 'b'), fr=(.75, .8), label_at=(612, N['b'].y + .75 * N['b'].h + 11))
    f.text(450, 252, '每次变更后重算 nextStepId；全部步骤为 done 或 skipped 时计划转为 completed', 11.5)
    return f.render('p_st_step')


if __name__ == '__main__':
    import sys
    for f in [ad_diag, ad_path, st_signal, st_memory, st_plan, st_step]:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            print(f())
