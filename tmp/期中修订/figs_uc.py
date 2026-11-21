from diagram import UseCase, Canvas, tw, wrap, INK, SUB, BLUE, BLUE_BG, TEAL, TEAL_BG, VIOLET, VIOLET_BG, GREY, GREY_BG, WARN, BORDER, WHITE, EDGE

NAMES = {
    'UC01': '登录与维护账户', 'UC02': '管理课程空间', 'UC03': '导入课程资料', 'UC04': '组织与维护课程资料',
    'UC05': '解析资料并建立索引', 'UC06': '分析音视频资料', 'UC07': '管理学习工作台', 'UC08': '开展现场学习并保存内容',
    'UC09': '进行课程或现场问答', 'UC10': '执行智能体学习任务', 'UC11': '审批智能体写入动作', 'UC12': '生成个性化学习资源',
    'UC13': '管理与导出生成资源', 'UC14': '完成练习并获取反馈', 'UC15': '开展记忆卡片复习', 'UC16': '运行代码实验',
    'UC17': '构建与更新课程知识图谱', 'UC18': '探索与维护知识概念', 'UC19': '查看学习画像与证据', 'UC20': '治理画像与长期记忆',
    'UC21': '生成个性化学习计划', 'UC22': '跟踪计划步骤并反馈', 'UC23': '修订与回滚学习计划', 'UC24': '维护运行能力与备份恢复',
    'UC25': '获取限定范围课程证据', 'UC26': '校验并保存生成资源', 'UC27': '记录学习活动反馈', 'UC28': '打开计划推荐资源',
    'UC29': '接收学习记录并更新画像',
}


def uc_work():
    W = 900
    AX, BX = 205, 462
    UW, UH = 194, 34
    BW = 182
    top = 60
    rowh = 39
    pk_gap = 24
    groups = [
        ('账户与课程资源', ['UC01', 'UC02', 'UC03', 'UC04', 'UC05', 'UC06']),
        ('学习现场与问答', ['UC07', 'UC08', 'UC09', 'UC28']),
        ('课程知识图谱', ['UC17', 'UC18']),
        ('智能体任务与资源生成', ['UC10', 'UC11', 'UC12', 'UC13']),
        ('学习实践与活动记录', ['UC14', 'UC15', 'UC16']),
        ('运行维护', ['UC24']),
    ]
    y = top + 26
    Y = {}
    pk = []
    for title, ucs in groups:
        y0 = y
        y += 12
        for u in ucs:
            Y[u] = y + rowh / 2
            y += rowh
        pk.append((title, y0, y + 5 - y0))
        y += 5 + pk_gap
    bottom = y - pk_gap + 8
    py = bottom + 40
    H = py + 128
    d = UseCase(W, H)
    d.boundary(80, 28, 540, bottom - 28, '课程资源与智能学习工作台子系统')
    for title, y0, h in pk:
        d.package(92, y0 + 4, 516, h - 4, title)
    for u, yy in Y.items():
        d.case(u, AX, yy, u, NAMES[u], UW, UH)
    Y['UC25'] = (Y['UC17'] + Y['UC18']) / 2
    Y['UC26'] = Y['UC12']
    Y['UC27'] = Y['UC15']
    for u in ('UC25', 'UC26', 'UC27'):
        d.case(u, BX, Y[u], u, NAMES[u], BW, UH, kind='shared')
    # the student is drawn three times to keep association lines short
    sets = [['UC01', 'UC02', 'UC03', 'UC04', 'UC05', 'UC06'],
            ['UC07', 'UC08', 'UC09', 'UC28', 'UC17', 'UC18'],
            ['UC10', 'UC11', 'UC12', 'UC13', 'UC14', 'UC15', 'UC16']]
    for i, ucs in enumerate(sets):
        cy = (Y[ucs[0]] + Y[ucs[-1]]) / 2
        d.actor(f'stu{i}', 36, cy - 6, '学生')
        for u in ucs:
            d.assoc(f'stu{i}', u, aim='l')
    d.actor('ops', 36, Y['UC24'] - 8, '维护人员')
    d.assoc('ops', 'UC24', aim='l')
    RX = 790
    svc = [
        ('net', '网络资源服务', Y['UC03'], ['UC03']),
        ('media', '音视频分析服务', Y['UC06'] + 14, ['UC06']),
        ('rag', '检索增强服务', Y['UC28'] + 6, ['UC05', 'UC25']),
        ('llm', '大模型服务', Y['UC18'] + 40, ['UC06', 'UC09', 'UC10', 'UC12', 'UC14', 'UC17']),
        ('render', '渲染导出服务', Y['UC13'] + 26, ['UC13', 'UC26']),
        ('code', '代码执行服务', Y['UC16'] + 30, ['UC16']),
    ]
    for k, name, yy, ucs in svc:
        d.actor(k, RX, yy, name, kind='service')
        for u in ucs:
            if k == 'llm' and u == 'UC17':
                d.assoc(k, u, via=[(600, Y['UC17'] - 42), (330, Y['UC17'] - 42)], aim='r')
            else:
                d.assoc(k, u, aim='r')
    d.rel('UC09', 'UC25', 'include', via=[(385, Y['UC09']), (385, Y['UC25'] - 30)], label_t=.5, label_off=(34, 0))
    d.rel('UC17', 'UC25', 'include', label_t=.5, label_off=(0, -9))
    d.rel('UC12', 'UC25', 'include', via=[(345, Y['UC12'] - 10), (345, Y['UC25'] + 24)], label_t=.5, label_off=(34, 0))
    d.rel('UC12', 'UC26', 'include', label_t=.5, label_off=(0, -9))
    d.rel('UC14', 'UC27', 'include', label_t=.45, label_off=(0, -9))
    d.rel('UC15', 'UC27', 'include', label_t=.5, label_off=(0, -9))
    d.rel('UC16', 'UC27', 'include', label_t=.45, label_off=(0, 10))
    d.rel('UC11', 'UC10', 'extend', via=[(AX + UW / 2 + 18, Y['UC11']), (AX + UW / 2 + 18, Y['UC10'])], label_t=.5, label_off=(30, 0))
    # the partner subsystem (context only)
    d.boundary(80, py, 810, H - py - 10, '学习画像与个性化规划子系统（同组成员负责，仅示协作）', kind='partner')
    P = {}
    for x, u in zip([145, 280, 415, 550, 685, 820], ['UC19', 'UC20', 'UC29', 'UC21', 'UC22', 'UC23']):
        P[u] = (x, py + 70)
        d.case(u, x, py + 70, u, NAMES[u], 130, 48, kind='partner')
    d.rel('UC21', 'UC25', 'include', via=[(P['UC21'][0], py - 14), (583, py - 14), (583, Y['UC25'])], label_t=.8, label_off=(-34, 0))
    d.rel('UC22', 'UC28', 'flow', via=[(P['UC22'][0], py - 26), (600, py - 26), (600, Y['UC28'])])
    d.rel('UC27', 'UC29', 'flow')
    return d, Y, P, H


def render_uc_work():
    d, Y, P, H = uc_work()
    return d.render('w_uc_all')


def uc_profile():
    W, H = 860, 700
    d = UseCase(W, H)
    d.boundary(120, 30, 420, 640, '学习画像与个性化规划子系统')
    d.package(135, 74, 390, 250, '学习证据与画像')
    d.package(135, 362, 390, 290, '个性化学习计划')
    X = 330
    Y = {'UC19': 130, 'UC20': 195, 'UC29': 270, 'UC21': 415, 'UC22': 505, 'UC23': 600}
    for u, y in Y.items():
        d.case(u, X, y, u, NAMES[u], 210, 42)
    d.actor('stu', 48, 360, '学生')
    for u in ('UC19', 'UC20', 'UC21', 'UC22', 'UC23'):
        d.assoc('stu', u, aim='l')
    d.boundary(590, 30, 260, 640, '课程资源与智能学习工作台子系统', kind='partner')
    WB = {'UC27': (720, 270), 'UC09': (720, 130), 'UC12': (720, 195), 'UC25': (720, 415), 'UC28': (720, 505), 'UC10': (720, 600)}
    for u, (x, y) in WB.items():
        d.case(u, x, y, u, NAMES[u], 196, 42, kind='partner')
    d.actor('llm', 48, 560, '大模型服务', kind='service')
    d.assoc('llm', 'UC21', aim='l')
    d.assoc('llm', 'UC23', aim='l')
    d.rel('UC21', 'UC25', 'include', label_t=.5, label_off=(0, -9))
    d.rel('UC27', 'UC29', 'flow')
    d.rel('UC22', 'UC29', 'flow', via=[(440, 470), (440, 300)])
    d.rel('UC22', 'UC28', 'flow')
    d.rel('UC20', 'UC09', 'flow')
    d.rel('UC20', 'UC12', 'flow')
    d.rel('UC10', 'UC23', 'flow')
    return d.render('p_uc_all')


if __name__ == '__main__':
    print(render_uc_work())
    print(uc_profile())


def boundary_fig():
    c = Canvas(900, 560)
    # top: student
    c.rect(300, 18, 300, 40, fill='#EEF3F8', stroke=BORDER, sw=1.4, r=20)
    c.text(450, 38, '学生：两个子系统的共同使用者', 13.5, INK, True)
    c.path([(205, 58), (205, 88)], stroke=EDGE, sw=1.4)
    c.path([(695, 58), (695, 88)], stroke=EDGE, sw=1.4)
    c.path([(300, 38), (205, 38), (205, 58)], stroke=EDGE, sw=1.4)
    c.path([(600, 38), (695, 38), (695, 58)], stroke=EDGE, sw=1.4)

    def box(x, w, title, who, chips, stroke, fill):
        c.rect(x, 88, w, 372, fill=WHITE, stroke=stroke, sw=1.8, r=10)
        c.rect(x + 1, 89, w - 2, 56, fill=fill, stroke='none', sw=0, r=9)
        c.text(x + w / 2, 108, title, 14.5, INK, True)
        c.text(x + w / 2, 130, who, 12, SUB)
        y = 158
        ch = (460 - 14 - y) / len(chips)
        for name, ucs in chips:
            c.rect(x + 14, y, w - 28, ch - 8, fill=fill, stroke=stroke, sw=1.1, r=6)
            c.text(x + 26, y + (ch - 8) / 2 - 8, name, 12.5, INK, True, anchor='start')
            c.text(x + 26, y + (ch - 8) / 2 + 10, ucs, 11.5, SUB, anchor='start')
            y += ch

    box(30, 350, '课程资源与智能学习工作台子系统', '朱业鑫（2412411001）负责 · 23 个用例', [
        ('账户与课程资源', 'UC01–UC06'), ('学习现场与问答', 'UC07–UC09、UC28'),
        ('智能体任务与资源生成', 'UC10–UC13、UC26'), ('学习实践与活动记录', 'UC14–UC16、UC27'),
        ('课程知识图谱', 'UC17、UC18、UC25'), ('运行维护', 'UC24')], BLUE, BLUE_BG)
    box(520, 350, '学习画像与个性化规划子系统', '于子强（2428403041）负责 · 6 个用例', [
        ('学习证据与画像', 'UC29 接收学习记录、UC19 查看、UC20 治理'),
        ('个性化学习计划', 'UC21 生成、UC22 跟踪反馈、UC23 修订回滚')], VIOLET, VIOLET_BG)
    flows = [('① 课程证据', 'UC25 → UC21', 1), ('② 活动记录', 'UC27 → UC29', 1), ('③ 推荐入口', 'UC22 → UC28', -1),
             ('④ 有效画像', 'UC20 → UC09/12', -1), ('⑤ 计划候选', 'UC10 → UC23', 1)]
    for i, (name, ucs, d) in enumerate(flows):
        y = 178 + i * 58
        a, b = (382, 518) if d > 0 else (518, 382)
        col = TEAL if d > 0 else VIOLET
        c.path([(a, y), (b, y)], stroke=col, sw=1.7)
        c.head((b, y), (a, y), 'filled', color=col, size=10)
        c.label(450, y - 13, name, 12, INK, bold=True, pad=2)
        c.label(450, y + 13, ucs, 11, SUB, pad=2)
    c.rect(30, 484, 840, 52, fill=GREY_BG, stroke='#C3CDD8', sw=1.2, r=8)
    c.text(450, 501, '外部服务（参与者）', 12.5, INK, True)
    c.text(450, 521, '大模型 · 检索增强 · 音视频分析 · 渲染导出 · 代码执行 · 网络资源', 12, SUB)
    c.path([(205, 460), (205, 484)], stroke=EDGE, sw=1.3, dash='5 3')
    c.path([(695, 460), (695, 484)], stroke=EDGE, sw=1.3, dash='5 3')
    return c.save('boundary')


if __name__ == '__main__':
    print(boundary_fig())
