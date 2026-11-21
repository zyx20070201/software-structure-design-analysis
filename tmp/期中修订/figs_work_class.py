from diagram import ClassDiagram
from model import put

W = 200
X = (25, 350, 675)
LEG = [('assoc', '关联'), ('comp', '组合（菱形在整体端）'), ('ext', '其他分组或子系统的类')]


def cd_resource():
    d = ClassDiagram(900, 560)
    put(d, 'D01', X[0], 30, w=W, style='ext')
    put(d, 'D02', X[1], 30, w=W)
    d3 = put(d, 'D03', X[1], 215, w=W)
    put(d, 'D04', 150, 410, w=W)
    put(d, 'D05', 550, 410, w=W)
    d.rel('D01', 'D02', 'assoc', ('r', 'l'), 'R01 拥有课程', '1', '0..*', fr=(.4, None))
    d.rel('D02', 'D03', 'assoc', ('b', 't'), 'R02 归属课程', '1', '0..*')
    d.rel('D04', 'D03', 'gen', ('t', 'b'), 'R04', fr=(.5, .3), mid=380)
    d.rel('D05', 'D03', 'gen', ('t', 'b'), 'R05', fr=(.5, .7), mid=380)
    d.rel('D04', 'D03', 'assoc', ('l', 'l'), 'R03 父目录／子节点', '0..1', '0..*', fr=(.4, .5), mid=95,
          label_at=(150, 330), am_flip=True, bm_flip=True)
    d.legend(30, 540, [('assoc', '关联'), ('gen', '泛化（三角在父类端）'), ('ext', '其他分组的类')])
    return d.render('w_cd_resource')


def cd_processing():
    d = ClassDiagram(900, 470)
    put(d, 'D05', X[0], 30, w=W, style='ext')
    put(d, 'D06', X[1], 30, w=W)
    put(d, 'D07', X[2], 30, w=W)
    put(d, 'D08', X[1], 270, w=W)
    put(d, 'V01', X[2], 270, w=W)
    d.rel('D05', 'D06', 'comp', ('r', 'l'), 'R06 拥有内容修订', '1', '1..*', fr=(.4, None))
    d.rel('D06', 'D07', 'assoc', ('r', 'l'), 'R07 处理目标', '1', '0..*', fr=(.4, None))
    d.rel('D06', 'D08', 'comp', ('b', 't'), 'R08 派生知识片段', '1', '0..*')
    d.rel('D08', 'V01', 'comp', ('r', 'l'), 'R09 嵌入来源定位', '1', '1', fr=(.4, None))
    d.legend(30, 450, LEG + [('value', '值对象')])
    return d.render('w_cd_processing')


def cd_workbench():
    d = ClassDiagram(900, 650)
    put(d, 'D02', X[0], 30, w=W, style='ext')
    d9 = put(d, 'D09', X[1], 30, w=W, style='focus')
    put(d, 'D10', X[2], 30, w=W)
    d12 = put(d, 'D12', X[0], 270, w=W)
    put(d, 'D11', X[1], 270, w=W)
    put(d, 'D05', X[2], 270, w=W, style='ext')
    put(d, 'D13', X[0], 470, w=W)
    put(d, 'V06', X[1], 470, w=W)
    d.rel('D02', 'D09', 'assoc', ('r', 'l'), 'R10 拥有学习现场', '1', '0..*', fr=(.3, None))
    d.rel('D09', 'D10', 'comp', ('r', 'l'), 'R11 拥有资源绑定', '1', '0..*', fr=(.3, None))
    d.rel('D10', 'D05', 'assoc', ('b', 't'), 'R12 引用课程资源', '0..*', '1')
    d.rel('D09', 'D11', 'comp', ('b', 't'), 'R13 拥有面板', '1', '0..*')
    d.rel('D11', 'D05', 'assoc', ('r', 'l'), 'R14 可选展示资源', '0..*', '0..1', fr=(.4, None))
    d.rel('D11', 'V06', 'comp', ('b', 't'), 'R15 保存布局', '1', '1')
    d.rel('D02', 'D12', 'assoc', ('b', 't'), 'R16 拥有课程会话', '1', '0..*')
    d.rel('D09', 'D12', 'assoc', ('b', 't'), 'R17 可选关联现场', '0..1', '0..*', fr=(.12, .82),
          via=[(d9.x + .12 * W, 228), (d12.x + .82 * W, 228)], label_at=(272, 214))
    d.rel('D12', 'D13', 'comp', ('b', 't'), 'R18 拥有消息', '1', '0..*')
    d.legend(30, 630, LEG + [('value', '值对象'), ('focus', '核心类')])
    return d.render('w_cd_workbench')


def cd_agent():
    d = ClassDiagram(900, 710)
    put(d, 'D12', X[0], 30, w=W, style='ext', brief=True)
    d14 = put(d, 'D14', X[1], 30, w=W, style='focus')
    put(d, 'V02', X[2], 30, w=W)
    s2 = put(d, 'S02', X[0], 290, w=W)
    put(d, 'D15', X[1], 290, w=W)
    put(d, 'D17', X[2], 290, w=W)
    put(d, 'D01', X[0], 530, w=W, style='ext', brief=True)
    put(d, 'D16', X[1], 530, w=W)
    d.rel('D12', 'D14', 'assoc', ('r', 'l'), 'R19 承载行动任务', '1', '0..*', fr=(.5, None))
    d.rel('D14', 'V02', 'comp', ('r', 'l'), 'R20 固定任务范围', '1', '1', fr=(.3, None))
    d.rel('D14', 'D15', 'comp', ('b', 't'), 'R21 拥有动作提议', '1', '0..*', fr=(.5, .5))
    d.rel('D14', 'D17', 'comp', ('r', 't'), 'R24 拥有执行记录', '1', '0..*', fr=(.85, .5), label_at=(700, 205))
    d.rel('D15', 'D17', 'assoc', ('r', 'l'), 'R25 对应获批写入', '0..1', '0..1', fr=(.35, None))
    d.rel('D15', 'D16', 'comp', ('b', 't'), 'R22 获得审批决定', '1', '0..1')
    d.rel('D16', 'D01', 'assoc', ('l', 'r'), 'R23 决定作出者', '0..*', '1', fr=(None, .5))
    d.rel('S02', 'D14', 'dep', ('t', 'l'), '«协调»', fr=(.5, .8), label_at=(125, 220))
    d.rel('S02', 'D15', 'dep', ('r', 'l'), '«核对后执行»', fr=(.5, None))
    d.legend(30, 690, LEG + [('dep', '依赖'), ('value', '值对象'), ('service', '领域服务')])
    return d.render('w_cd_agent')


def cd_evidence():
    d = ClassDiagram(900, 610)
    put(d, 'D14', X[0], 30, w=W, style='ext', brief=True)
    d18 = put(d, 'D18', X[1], 30, w=W, style='focus')
    put(d, 'D20', X[2], 30, w=W, style='ext', brief=True)
    put(d, 'S01', X[0], 215, w=W)
    put(d, 'V04', X[1], 250, w=W)
    put(d, 'V02', X[2], 250, w=W)
    put(d, 'D36', X[0], 445, w=W, style='ext', brief=True, note='画像与规划子系统')
    put(d, 'V01', X[1], 440, w=W)
    d.rel('D14', 'D18', 'assoc', ('r', 'l'), 'R26 使用证据集合', '0..1', '0..*', fr=(.5, None))
    d.rel('D20', 'D18', 'assoc', ('l', 'r'), 'R33 引用生成证据', '0..*', '0..*', fr=(.5, None))
    d.rel('D18', 'V04', 'comp', ('b', 't'), 'R27 包含证据条目', '1', '0..*')
    d.rel('D18', 'V02', 'comp', ('r', 't'), 'R28 记录获取范围', '1', '1', fr=(.78, .5), label_at=(775, 200))
    d.rel('V04', 'V01', 'comp', ('b', 't'), 'R29 嵌入引用定位', '1', '1')
    d.rel('S01', 'D18', 'dep', ('t', 'l'), '«创建»', fr=(.5, .62), label_at=(125, 160))
    d.rel('D36', 'D18', 'ref', ('r', 'l'), 'R76 引用规划课程证据', '0..*', '0..*', fr=(.55, .9), mid=292, label_at=(292, 380))
    d.legend(30, 590, LEG + [('dep', '依赖'), ('value', '值对象'), ('service', '领域服务')])
    return d.render('w_cd_evidence')


def cd_artifact():
    d = ClassDiagram(900, 650)
    put(d, 'D02', X[0], 30, w=W, style='ext', brief=True)
    d19 = put(d, 'D19', X[1], 30, w=W, style='focus')
    put(d, 'D05', X[2], 30, w=W, style='ext', brief=True)
    put(d, 'S03', X[0], 290, w=W)
    d20 = put(d, 'D20', X[1], 265, w=W)
    put(d, 'D18', X[2], 290, w=W, style='ext', brief=True)
    put(d, 'V03', X[1], 495, w=W)
    hy = 29.5 / d19.h
    d.rel('D02', 'D19', 'assoc', ('r', 'l'), 'R30 归属课程制品', '1', '0..*', fr=(.5, None))
    d.rel('D19', 'D05', 'assoc', ('r', 'l'), 'R32 可选文件载体', '0..*', '0..1', fr=(None, .5))
    d.rel('D19', 'D20', 'comp', ('b', 't'), 'R31 拥有制品版本', '1', '1..*', fr=(.27, .27), label_at=(405, 210), am_flip=True, bm_flip=True)
    d.rel('D19', 'D20', 'assoc', ('b', 't'), 'R36 当前版本', '0..1', '1', fr=(.73, .73), label_at=(525, 210))
    d.rel('D20', 'D18', 'assoc', ('r', 'l'), 'R33 引用生成证据', '0..*', '0..*', fr=(None, .5))
    d.rel('D20', 'V03', 'comp', ('b', 't'), 'R34 保存生成规格', '1', '1', fr=(.3, .3), am_flip=True, bm_flip=True)
    yb = d20.y + d20.h
    d.rel('D20', 'D20', 'assoc', ('r', 'b'), 'R35 前版／派生版', '0..1', '0..*', fr=(.82, .8),
          via=[(610, d20.y + .82 * d20.h), (610, yb + 38), (d20.x + .8 * W, yb + 38)], label_at=(660, yb + 12))
    d.rel('S03', 'D20', 'dep', ('r', 'l'), '«生成并校验»', fr=(.5, None))
    d.legend(30, 630, LEG + [('dep', '依赖'), ('value', '值对象'), ('service', '领域服务')])
    return d.render('w_cd_artifact')


def cd_practice():
    d = ClassDiagram(900, 830)
    d20 = put(d, 'D20', X[1], 25, w=W, style='ext', brief=True)
    put(d, 'D21', X[0], 190, w=W)
    put(d, 'D25', X[1], 190, w=W)
    put(d, 'D41', X[2], 190, w=W)
    put(d, 'D22', X[0], 390, w=W)
    put(d, 'D23', X[2], 375, w=W)
    put(d, 'D24', X[2], 575, w=W)
    d29 = put(d, 'D29', X[1], 575, w=W, style='focus')
    put(d, 'D02', X[0], 655, w=W, style='ext', brief=True)
    d.rel('D20', 'D21', 'assoc', ('l', 't'), 'R37 作答所用练习版本', '1', '0..*', label_at=(170, 42))
    d.rel('D20', 'D25', 'assoc', ('b', 't'), 'R39 运行所用实验版本', '1', '0..*', label_at=(450, 150))
    d.rel('D20', 'D41', 'assoc', ('r', 't'), 'R40 卡片组生成来源', '0..1', '0..*', label_at=(730, 42))
    d.rel('D21', 'D22', 'comp', ('b', 't'), 'R38 包含单题作答', '1', '1..*')
    d.rel('D41', 'D23', 'comp', ('b', 't'), 'R41 拥有记忆卡片', '1', '0..*')
    d.rel('D23', 'D24', 'assoc', ('b', 't'), 'R42 记录卡片复习', '1', '0..*')
    d.rel('D21', 'D29', 'assoc', ('r', 'l'), 'R43 练习反馈', '0..1', '0..1', fr=(.75, .2), mid=290, label_at=(290, 428))
    d.rel('D25', 'D29', 'assoc', ('b', 't'), 'R45 运行反馈', '0..1', '0..1')
    d.rel('D24', 'D29', 'assoc', ('l', 'r'), 'R44 复习反馈', '0..1', '0..1', fr=(.4, None))
    d.rel('D02', 'D29', 'assoc', ('r', 'l'), 'R70 归属课程事实', '1', '0..*', fr=(.5, None))
    d.legend(30, 810, LEG + [('focus', '核心类')])
    return d.render('w_cd_practice')


def cd_graph():
    d = ClassDiagram(900, 480)
    put(d, 'D02', X[0], 30, w=W, style='ext', brief=True)
    d26 = put(d, 'D26', X[1], 30, w=W, style='focus')
    put(d, 'D27', X[2], 30, w=W)
    put(d, 'D06', X[0], 280, w=W, style='ext', brief=True)
    d28 = put(d, 'D28', X[1], 280, w=W)
    put(d, 'V01', X[2], 280, w=W)
    d.rel('D02', 'D26', 'assoc', ('r', 'l'), 'R47 拥有课程概念', '1', '0..*', fr=(.5, None))
    d.rel('D26', 'D27', 'assoc', ('r', 'l'), 'R48 起点／出向关系', '1', '0..*', fr=(.32, .32))
    d.rel('D26', 'D27', 'assoc', ('r', 'l'), 'R49 终点／入向关系', '1', '0..*', fr=(.75, .75))
    d.rel('D26', 'D28', 'assoc', ('b', 't'), 'R50 具有来源支持', '1', '0..*')
    d.rel('D28', 'V01', 'comp', ('r', 'l'), 'R51 保存来源定位', '1', '1', fr=(.4, None))
    d.rel('D28', 'D06', 'assoc', ('l', 'r'), 'R52 可选定位修订', '0..*', '0..1', fr=(None, .5))
    d.legend(30, 460, LEG + [('value', '值对象'), ('focus', '核心类')])
    return d.render('w_cd_graph')


def cd_entry():
    d = ClassDiagram(900, 520)
    put(d, 'D36', X[1], 25, w=W, style='ext', brief=True, note='画像与规划子系统')
    d37 = put(d, 'D37', X[1], 200, w=W, style='ext', note='画像与规划子系统')
    put(d, 'D05', X[0], 95, w=W, brief=True)
    put(d, 'D09', X[0], 395, w=W, brief=True)
    put(d, 'D19', X[2], 95, w=W, brief=True)
    put(d, 'D26', X[2], 395, w=W, brief=True)
    d.rel('D36', 'D37', 'comp', ('b', 't'), 'R64 包含执行步骤', '1', '1..*')
    d.rel('D37', 'D05', 'assoc', ('l', 'b'), 'R67 推荐学习资源', '0..*', '0..*', fr=(.25, .5))
    d.rel('D37', 'D09', 'assoc', ('l', 't'), 'R74 指定学习现场', '0..*', '0..1', fr=(.78, .5))
    d.rel('D37', 'D19', 'assoc', ('r', 'b'), 'R75 推荐学习制品', '0..*', '0..*', fr=(.25, .5))
    d.rel('D37', 'D26', 'assoc', ('r', 't'), 'R68 指向目标概念', '0..*', '0..*', fr=(.78, .5))
    d.legend(30, 500, [('assoc', '关联'), ('comp', '组合'), ('own', '本子系统的类'), ('ext', '画像与规划子系统的类')])
    return d.render('w_cd_entry')


def cd_ops():
    d = ClassDiagram(900, 480)
    put(d, 'D39', X[0], 30, w=W)
    put(d, 'D40', X[1], 30, w=W, style='focus')
    v = put(d, 'V07', X[1], 230, w=W)
    for k, y, f, m in (('D02', 30, .3, 640), ('D05', 160, .55, 620), ('D19', 290, .8, 600)):
        n = put(d, k, X[2], y, w=W, style='ext', brief=True)
        d.rel('V07', k, 'dep', ('r', 'l'), None, fr=(f, .5), mid=m)
    d.rel('D40', 'V07', 'comp', ('b', 't'), 'R69 包含备份清单', '1', '1..*')
    d.note(X[2], 372, 200, '清单项只记录在线对象的键、版本与指纹，以依赖表示按键引用，不组合拥有在线对象。', 11)
    d.note(X[0], 215, 220, '服务能力是部署方掌握的模型、检索、音视频、渲染和代码执行能力描述，由 UC24 检查和更新，与课程业务对象没有结构关联。', 11)
    d.legend(30, 460, [('comp', '组合'), ('dep', '依赖（按键引用）'), ('value', '值对象'), ('ext', '其他分组的类')])
    return d.render('w_cd_ops')


ALL = [cd_resource, cd_processing, cd_workbench, cd_agent, cd_evidence, cd_artifact, cd_practice, cd_graph, cd_entry, cd_ops]

if __name__ == '__main__':
    import sys
    names = sys.argv[1:]
    for f in ALL:
        if not names or f.__name__ in names:
            print(f())
