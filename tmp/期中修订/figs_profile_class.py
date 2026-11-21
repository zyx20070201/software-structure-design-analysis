from diagram import ClassDiagram
from model import put

W = 200
X = (25, 350, 675)
LEG = [('assoc', '关联'), ('comp', '组合（菱形在整体端）'), ('ext', '其他分组或子系统的类')]
WBN = '工作台子系统'


def cd_fact():
    d = ClassDiagram(900, 560)
    a = put(d, 'D21', X[0], 40, w=W, style='ext', brief=True, note=WBN)
    b = put(d, 'D24', X[0], 175, w=W, style='ext', brief=True, note=WBN)
    c = put(d, 'D25', X[0], 310, w=W, style='ext', brief=True, note=WBN)
    d29 = put(d, 'D29', X[1], 160, w=W, style='focus')
    put(d, 'D38', X[1], 385, w=W)
    put(d, 'D02', X[2], 40, w=W, style='ext', brief=True)
    put(d, 'D42', X[2], 205, w=W)
    for k, f, r, lab in (('D21', .2, 'R43', '练习反馈'), ('D24', .5, 'R44', '复习反馈'), ('D25', .8, 'R45', '运行反馈')):
        n = d.nodes[k]
        d.rel(k, 'D29', 'assoc', ('r', 'l'), f'{r} {lab}', '0..1', '0..1', fr=(.5, f), mid=290,
              label_at=(n.x + W + 3 + 40, n.cy - 13))
    d.rel('D29', 'D38', 'assoc', ('b', 't'), 'R46 步骤反馈记录事件', '0..1', '0..1', am_flip=True, bm_flip=True)
    d.rel('D02', 'D29', 'assoc', ('l', 't'), 'R70 归属课程事实', '1', '0..*', fr=(.5, .7), label_at=(560, 52))
    d.rel('D29', 'D42', 'assoc', ('r', 'l'), 'R77 接收已保存的事实', '1', '0..1', fr=(None, .4))
    d.legend(30, 540, LEG + [('focus', '核心类')])
    return d.render('p_cd_fact')


def cd_state():
    d = ClassDiagram(900, 520)
    put(d, 'D29', X[0], 30, w=W, style='ext', brief=True)
    d30 = put(d, 'D30', X[1], 30, w=W, style='focus')
    d34 = put(d, 'D34', X[2], 30, w=W)
    put(d, 'D01', X[0], 230, w=W, style='ext', brief=True)
    s4 = put(d, 'S04', X[1], 340, w=W)
    put(d, 'D02', X[2], 260, w=W, style='ext', brief=True)
    d.rel('D29', 'D30', 'assoc', ('r', 'l'), 'R53 提供学习事实依据', '0..*', '0..*', fr=(.5, None))
    d.rel('D30', 'D34', 'assoc', ('r', 'l'), 'R55 形成近期状态', '0..*', '0..*', fr=(.3, None))
    d.rel('D01', 'D30', 'assoc', ('r', 'b'), 'R71 归属学习者证据', '1', '0..*', fr=(.5, .3), label_at=(310, 248))
    d.rel('D02', 'D34', 'assoc', ('t', 'b'), 'R58 当前课程学习状态', '1', '0..1')
    d.rel('S04', 'D30', 'dep', ('t', 'b'), '«归并证据»', fr=(.72, .72))
    d.rel('S04', 'D34', 'dep', ('r', 'l'), '«更新状态»', fr=(.5, .78), mid=612, label_at=(612, 300))
    d.legend(30, 500, LEG + [('dep', '依赖'), ('service', '领域服务')])
    return d.render('p_cd_state')


def cd_profile():
    d = ClassDiagram(900, 640)
    put(d, 'D30', X[0], 30, w=W, style='ext', brief=True)
    s4 = put(d, 'S04', X[2], 30, w=W)
    d31 = put(d, 'D31', X[0], 220, w=W, style='focus')
    put(d, 'D33', X[1], 220, w=W)
    put(d, 'D32', X[2], 220, w=W)
    put(d, 'D01', X[1], 500, w=W, style='ext', brief=True)
    d.rel('D30', 'D31', 'assoc', ('b', 't'), 'R54 支持画像判断', '0..*', '0..*', fr=(.4, .4))
    d.rel('S04', 'D31', 'dep', ('b', 't'), '«按治理规则归并»', fr=(.5, .8),
          via=[(s4.cx, 192), (d31.x + .8 * W, 192)], label_at=(470, 178))
    d.rel('D33', 'D31', 'assoc', ('l', 'r'), 'R56 可选治理画像', '0..*', '0..1', fr=(.35, None))
    d.rel('D33', 'D32', 'assoc', ('r', 'l'), 'R57 可选治理记忆', '0..*', '0..1', fr=(.35, None))
    d.rel('D01', 'D31', 'assoc', ('l', 'b'), 'R72 归属画像条目', '1', '0..*', fr=(.5, .5), label_at=(190, 515))
    d.rel('D01', 'D33', 'assoc', ('t', 'b'), 'R73 归属治理记录', '1', '0..*')
    d.rel('D01', 'D32', 'assoc', ('r', 'b'), 'R59 拥有显式长期记忆', '1', '0..*', fr=(.5, .5), label_at=(720, 515))
    d.legend(30, 620, LEG + [('dep', '依赖'), ('service', '领域服务'), ('focus', '核心类')])
    return d.render('p_cd_profile')


def cd_plan():
    d = ClassDiagram(900, 820)
    put(d, 'D02', X[0], 30, w=W, style='ext', brief=True)
    d35 = put(d, 'D35', X[1], 30, w=W, style='focus')
    s5 = put(d, 'S05', X[2], 30, w=W)
    put(d, 'V05', X[0], 285, w=W)
    d36 = put(d, 'D36', X[1], 255, w=W)
    yb = d36.y + d36.h
    d37 = put(d, 'D37', X[1], yb + 95, w=W)
    put(d, 'D38', X[2], yb + 95, w=W)
    put(d, 'D29', X[2], yb + 300, w=W, style='ext', brief=True)
    d.rel('D02', 'D35', 'assoc', ('r', 'l'), 'R60 归属课程计划', '1', '0..*', fr=(.5, None))
    d.rel('D35', 'D36', 'comp', ('b', 't'), 'R61 拥有计划版本', '1', '1..*', fr=(.27, .27), label_at=(405, 205), am_flip=True, bm_flip=True)
    d.rel('D35', 'D36', 'assoc', ('b', 't'), 'R62 当前有效版本', '0..1', '1', fr=(.73, .73), label_at=(530, 205))
    d.rel('D36', 'V05', 'comp', ('l', 'r'), 'R65 记录学习约束', '1', '1', fr=(None, .5))
    d.rel('D36', 'D36', 'assoc', ('r', 'b'), 'R63 前版／后继版', '0..1', '0..*', fr=(.6, .85),
          via=[(612, d36.y + .6 * d36.h), (612, yb + 34), (d36.x + .85 * W, yb + 34)], label_at=(680, yb + 12))
    d.rel('S05', 'D36', 'dep', ('b', 'r'), '«生成、修订、回滚»', fr=(.5, .22), label_at=(775, 230))
    d.rel('D36', 'D37', 'comp', ('b', 't'), 'R64 包含执行步骤', '1', '1..*', fr=(.35, .35), label_at=(420, yb + 62), am_flip=True, bm_flip=True)
    d.rel('D37', 'D38', 'assoc', ('r', 'l'), 'R66 记录步骤反馈', '1', '0..*', fr=(.3, None))
    d.rel('D38', 'D29', 'assoc', ('b', 't'), 'R46 步骤反馈记录事件', '0..1', '0..1')
    d.legend(30, 800, LEG + [('dep', '依赖'), ('value', '值对象'), ('service', '领域服务')])
    return d.render('p_cd_plan')


def cd_basis():
    d = ClassDiagram(900, 620)
    d36 = put(d, 'D36', X[1], 25, w=W, brief=True)
    put(d, 'D18', X[2], 25, w=W, style='ext', brief=True, note=WBN)
    d37 = put(d, 'D37', X[1], 200, w=W, style='focus')
    put(d, 'D05', X[0], 95, w=W, style='ext', brief=True, note=WBN)
    put(d, 'D09', X[0], 395, w=W, style='ext', brief=True, note=WBN)
    put(d, 'D19', X[2], 210, w=W, style='ext', brief=True, note=WBN)
    d26 = put(d, 'D26', X[1], 430, w=W, style='ext', brief=True, note=WBN)
    put(d, 'D27', X[2], 430, w=W, style='ext', brief=True, note=WBN)
    d.rel('D36', 'D18', 'assoc', ('r', 'l'), 'R76 引用规划课程证据', '0..*', '0..*', fr=(.5, None))
    d.rel('D36', 'D37', 'comp', ('b', 't'), 'R64 包含执行步骤', '1', '1..*')
    d.rel('D37', 'D05', 'assoc', ('l', 'b'), 'R67 推荐学习资源', '0..*', '0..*', fr=(.25, .5))
    d.rel('D37', 'D09', 'assoc', ('l', 't'), 'R74 指定学习现场', '0..*', '0..1', fr=(.78, .5))
    d.rel('D37', 'D19', 'assoc', ('r', 'l'), 'R75 推荐学习制品', '0..*', '0..*', fr=(.3, None))
    d.rel('D37', 'D26', 'assoc', ('b', 't'), 'R68 指向目标概念', '0..*', '0..*')
    d.rel('D26', 'D27', 'assoc', ('r', 'l'), 'R48／R49 起点、终点', '1', '0..*', fr=(.5, None))
    d.legend(30, 600, [('assoc', '关联'), ('comp', '组合'), ('own', '本子系统的类'), ('focus', '核心类'), ('ext', '工作台子系统的类')])
    return d.render('p_cd_basis')


ALL = [cd_fact, cd_state, cd_profile, cd_plan, cd_basis]

if __name__ == '__main__':
    import sys
    names = sys.argv[1:]
    for f in ALL:
        if not names or f.__name__ in names:
            print(f())
