"""Package and component views of the two subsystems (edges taken from the import graph of the code)."""
from lib import Arch


def w_packages():
    a = Arch(900, 800)
    a.pkg('L', 14, 118, 872, 520, 'learningspace（课程资源与智能学习工作台子系统）', outer=True)
    a.pkg('api', 300, 26, 300, 48, 'access', ['routes、controllers、middleware'])
    P = [('conv', 34, 160, 'conversation', ['会话与消息、普通问答']), ('agent', 250, 160, 'agent', ['决策循环、工具、审批']),
         ('studio', 480, 160, 'studio', ['模板、生成、审查、渲染']), ('prac', 712, 326, 'practice', ['卡片复习、代码运行']),
         ('graph', 34, 326, 'graph', ['概念、先修、构建、推理']), ('wb', 365, 326, 'workbench', ['现场状态、上下文']),
         ('acc', 712, 160, 'account', ['会话签名、口令、归属']),
         ('know', 250, 476, 'knowledge', ['抽取、切分、索引、检索']), ('media', 590, 476, 'media', ['视频、录音、资料理解']),
         ('res', 250, 584 - 8, 'resource', ['目录、预览、网页导入'])]
    for k, x, y, t, r in P:
        a.pkg(k, x, y, 158, 48, t, r)
    a.pkg('pf', 60, 726, 330, 48, 'platform', ['model、job、run、config、types'])
    a.pkg('st', 510, 726, 330, 48, 'storage', ['LocalStorageService'])
    a.pkg('P', 712, 576, 158, 48, 'learnerplanning', ['规划子系统 ②④⑤'], dash='5 3')
    a.dep('api', 'L', '«use» 调用业务服务', fr=(.5, None), label_at=(450, 96))
    a.dep('agent', 'studio', '«use»\n生成制品', sides=('r', 'l'), label_at=(444, 166))
    a.dep('studio', 'prac', '«use» 建卡片组', sides=('b', 't'), fr=(.92, .5), mid=258, label_at=(700, 238))
    a.dep('agent', 'graph', '«use» 概念查询', sides=('b', 't'), fr=(.18, .5), mid=262, label_at=(180, 250))
    a.dep('agent', 'know', '«use» 证据检索', sides=('b', 't'), fr=(.42, None), label_at=(316, 292))
    a.dep('agent', 'wb', '«use»\n建工作台', sides=('b', 't'), fr=(.85, None), label_at=(384, 250))
    a.dep('studio', 'wb', '«use» 上下文', sides=('b', 't'), fr=(.18, None), label_at=(505, 250))
    a.dep('studio', 'know', '«use» 资料正文', sides=('b', 'r'), fr=(.6, .3), label_at=(575, 380))
    a.dep('conv', 'know', '«use» 证据检索', sides=('r', 'l'), fr=(.7, .3), via=[(222, 193.6), (222, 490.4)], label_at=(222, 226), off=(0, 60))
    a.dep('graph', 'know', '«use» 片段', sides=('b', 'l'), fr=(.5, .75), label_at=(113, 440))
    a.dep('graph', 'wb', '«use» 资源范围', sides=('r', 'l'), fr=(.3, .3), label_at=(276, 330), off=(10, 0))
    a.dep('wb', 'know', '«use» 索引与检索', sides=('b', 't'), fr=(.15, None), label_at=(404, 420))
    a.dep('wb', 'media', '«use» 视频分析', sides=('b', 't'), fr=(.7, .3), mid=430, label_at=(556, 418))
    a.dep('media', 'know', '«use» 写入片段', sides=('l', 'r'), fr=(.7, .7), label_at=(499, 520))
    a.dep('know', 'res', '«use» 读原件', sides=('b', 't'), fr=(.25, None), label_at=(252, 545))
    a.dep('res', 'know', '«use» 登记索引', sides=('t', 'b'), fr=(.75, None), label_at=(414, 545))
    a.dep('media', 'res', '«use» 读原件', sides=('b', 'r'), fr=(.5, .5), label_at=(560, 611))
    a.dep('prac', 'P', '«use» ② 活动记录', sides=('b', 't'), fr=(.85, None), label_at=(822, 440))
    a.dep('L', 'pf', '«use» 模型、作业、运行、数据库', fr=(.24, None), label_at=(223, 680))
    a.dep('L', 'st', '«access» 原件与生成文件', fr=(.76, None), label_at=(677, 680))
    a.dep('api', 'acc', '«use» 登录与归属校验', sides=('r', 't'), label_at=(700, 38))
    return a.render('w_packages')


def w_components():
    """Provided / required interfaces of every component of the workbench subsystem."""
    a = Arch(900, 846)
    a.layer(14, 14, 872, 740, '课程资源与智能学习工作台子系统', key='S', stereo='«subsystem»')
    C = [('c1', 330, 50, 'C-W1 账户与访问控制', 'authSessionService'),
         ('c7', 60, 170, 'C-W6 智能体运行时', 'WorkspaceAgentV2Runtime'), ('c8', 640, 170, 'C-W7 生成制品', 'StudioV2Service'),
         ('c5', 350, 310, 'C-W5 工作台与上下文', 'WorkbenchService'), ('c9', 660, 310, 'C-W8 学习实践', 'FlashcardService'),
         ('c10', 24, 500, 'C-W9 课程知识图谱', 'CourseKnowledgeGraphService'),
         ('c3', 350, 490, 'C-W3 知识索引与检索', 'KnowledgeSearchService'), ('c4', 660, 490, 'C-W4 媒体解析', 'VideoAnalysisService'),
         ('c2', 350, 650, 'C-W2 资源目录与存储', 'FileSystemService')]
    for k, x, y, t, r in C:
        a.comp(k, x, y, 180 if k == 'c10' else 200, 74, t, [r])
    a.comp('m', 40, 650, 200, 74, 'C-S1 平台支撑', ['AiModelProviderService 等'], dash='5 3')
    a.lolli('c1', 'r', .5, 'IAuthSession', length=30)
    a.lolli('c1', 'l', .5, 'IAccessGuard', length=30)
    a.asm('c7', 'c8', 'IStudioGeneration', sides=('r', 'l'), label_at=(450, 188))
    a.asm('c8', 'c9', 'IFlashcardDeck', sides=('b', 't'), fr=(None, .5), label_at=(816, 277))
    a.asm('c8', 'c5', 'IWorkbenchContext', sides=('l', 't'), fr=(.8, .8), label_at=(574, 262), t=.7)
    a.asm('c7', 'c5', 'IWorkbenchCatalog', sides=('r', 't'), fr=(.8, .3), label_at=(338, 262), t=.5)
    a.asm('c7', 'c10', 'ICourseGraph', sides=('b', 't'), fr=(.3, None), label_at=(64, 380))
    a.asm('c7', 'c3', 'IKnowledgeSearch', sides=('b', 'l'), fr=(.8, .25), label_at=(290, 384), t=.5)
    a.asm('c10', 'c3', 'IKnowledgeIndex', sides=('r', 'l'), fr=(.66, None), label_at=(278, 574))
    a.asm('c5', 'c3', 'IKnowledgeSearch', sides=('b', 't'), label_at=(518, 437))
    a.asm('c5', 'c4', 'IMediaAnalysis', sides=('r', 'l'), fr=(.8, .3), mid=610, label_at=(672, 462), t=.62)
    a.asm('c4', 'c3', 'IChunkStore', sides=('l', 'r'), fr=(.8, .8), label_at=(605, 573))
    a.asm('c3', 'c2', 'IFileStorage', sides=('b', 't'), fr=(.35, None), label_at=(364, 607))
    a.asm('c2', 'c3', 'IIndexQueue', sides=('t', 'b'), fr=(.75, None), label_at=(552, 607))
    a.asm('c4', 'c2', 'IResourceCatalog', sides=('b', 'r'), label_at=(654, 712))
    a.asm('c2', 'm', 'IPrisma', sides=('l', 'r'), label_at=(296, 664))
    a.lolli('c9', 'b', .5, 'ICodeSandbox', kind='require', length=16)
    a.layer(14, 790, 872, 40, '学习画像与个性化规划子系统', key='P', stereo='«subsystem»', dash='6 3')
    a.asm('S', 'P', '② ILearningRecord　④ ILearnerContext　⑤ IPlanCandidate', fr=(.4, None), label_at=(610, 773))
    a.asm('P', 'S', '① ICourseEvidence', sides=('t', 'b'), fr=(.12, None), label_at=(184, 773))
    return a.render('w_components')


def p_packages():
    a = Arch(900, 760)
    a.pkg('L', 14, 118, 872, 310, 'learnerplanning（学习画像与个性化规划子系统）', outer=True)
    a.pkg('api', 300, 26, 300, 48, 'access', ['routes：learning、mcl'])
    P = [('event', 34, 190, 'event', ['采集、分类、去重、序列']), ('diag', 366, 190, 'diagnosis', ['证据判定、知识追踪']),
         ('state', 698, 190, 'state', ['状态归并、治理、上下文']), ('plan', 34, 350, 'plan', ['版本、步骤、反馈、回滚']),
         ('planning', 366, 350, 'planning', ['目标、图谱路径、优化']), ('profile', 698, 350, 'profile', ['画像、记忆、治理控制'])]
    for k, x, y, t, r in P:
        a.pkg(k, x, y, 168, 48, t, r)
    a.pkg('W', 14, 528, 560, 86, 'learningspace（工作台子系统）', outer=True, dash='5 3')
    for i, (t, r) in enumerate([('graph', '概念、先修、推理'), ('knowledge', '检索与片段'), ('workbench', '现场与资源范围')]):
        a.pkg(f'w{i}', 30 + i * 182, 554, 166, 46, t, [r])
    a.pkg('pf', 640, 554, 230, 46, 'platform', ['model、run、config、types'])
    a.pkg('st', 640, 690, 230, 46, '@prisma/client', ['数据访问'])
    a.dep('api', 'L', '«use» 调用业务服务', fr=(.5, None), label_at=(450, 96))
    a.dep('event', 'diag', '«use» 触发诊断', sides=('r', 'l'), fr=(.6, .6), label_at=(284, 206))
    a.dep('diag', 'state', '«use» 提出状态补丁', sides=('r', 'l'), fr=(.6, .6), label_at=(616, 206))
    a.dep('event', 'state', '«use» 写入证据', sides=('t', 't'), fr=(.8, .7), via=[(168.4, 154), (815.6, 154)], label_at=(560, 154))
    a.dep('profile', 'state', '«use» 读状态、登记转换', sides=('t', 'b'), fr=(.6, None), label_at=(799, 290))
    a.dep('planning', 'diag', '«use» 概念诊断', sides=('t', 'b'), fr=(.3, None), label_at=(416, 290))
    a.dep('planning', 'state', '«use» 读取状态', sides=('t', 'b'), fr=(.8, .2), mid=306, label_at=(610, 306))
    a.dep('planning', 'plan', '«use» 保存计划', sides=('l', 'r'), fr=(.3, .3), label_at=(284, 351))
    a.dep('plan', 'planning', '«import» 计划类型', sides=('r', 'l'), fr=(.75, .75), label_at=(284, 400))
    a.dep('plan', 'event', '«use» 记录事件', sides=('t', 'b'), fr=(.4, None), label_at=(102, 290))
    a.dep('plan', 'w0', '«use» 绑定概念', sides=('b', 't'), fr=(.4, None), label_at=(102, 470))
    a.dep('planning', 'W', '«use» ① 课程证据、先修关系、资源范围', sides=('b', 't'), fr=(.3, None), label_at=(416, 470))
    a.dep('L', 'pf', '«use» 模型、运行', fr=(.85, None), label_at=(755, 490))
    a.dep('pf', 'st', '«import»', label_at=(755, 648))
    a.dep('W', 'pf', None, sides=('r', 'l'), fr=(.55, None))
    a.text(607, 562, '«use»', 11)
    return a.render('p_packages')


def p_components():
    a = Arch(900, 790)
    a.layer(14, 14, 872, 560, '学习画像与个性化规划子系统', key='S', stereo='«subsystem»')
    C = [('p1', 26, 60, 'C-P1 学习事件采集', 'LearningEventCollectionService'), ('p2', 352, 60, 'C-P2 诊断与知识追踪', 'LearnerDiagnosisStateUpdateService'),
         ('p3', 650, 220, 'C-P3 学习状态', 'LearnerStateService'), ('p4', 650, 400, 'C-P4 画像与记忆治理', 'LearnerPortraitPipelineService'),
         ('p5', 352, 400, 'C-P5 规划引擎', 'MclPlannerService'), ('p6', 26, 400, 'C-P6 计划生命周期', 'LearningMemoryService')]
    for k, x, y, t, r in C:
        a.comp(k, x, y, 215, 76, t, [r])
    a.asm('p1', 'p2', 'IDiagnosisUpdate', sides=('r', 'l'), label_at=(296, 78))
    a.asm('p2', 'p3', 'ILearnerState', sides=('r', 't'), label_at=(700, 80), t=.5)
    a.asm('p1', 'p3', 'ILearnerState', sides=('b', 'l'), fr=(.7, .3), label_at=(272, 222), t=.33)
    a.asm('p5', 'p3', 'ILearnerContext', sides=('t', 'l'), fr=(.8, .7), label_at=(594, 345), t=.5)
    a.asm('p5', 'p2', 'IConceptDiagnosis', sides=('t', 'b'), fr=(.3, None), label_at=(338, 330), t=.35)
    a.asm('p4', 'p3', 'ILearnerState', sides=('t', 'b'), label_at=(706, 348))
    a.asm('p5', 'p6', 'IPlanStore', sides=('l', 'r'), label_at=(297, 416))
    a.asm('p6', 'p1', 'ILearningRecord', sides=('t', 'b'), fr=(.3, None), label_at=(160, 290))
    a.lolli('p6', 'b', .3, 'IPlanLifecycle', length=26)
    a.lolli('p4', 'b', .75, 'IMemoryControl', length=26)
    a.lolli('p4', 'b', .25, 'IPortrait', length=26)
    a.lolli('p5', 'b', .7, '⑤ IPlanCandidate', length=26)
    a.comp('w1', 60, 682, 230, 76, '课程资源与智能学习工作台', ['C-W3 检索、C-W9 图谱、C-W5 现场'], stereo='«subsystem»', dash='5 3')
    a.comp('m', 620, 682, 230, 76, 'C-S1 平台支撑', ['模型接入、运行记录、数据访问'], dash='5 3')
    a.asm('S', 'w1', '① ICourseEvidence、ICourseGraph', sides=('b', 't'), fr=(.185, None), label_at=(300, 632), t=.6)
    a.asm('w1', 'S', '② ILearningRecord\n④ ILearnerContext', sides=('r', 'b'), fr=(.5, .5), label_at=(382, 698), t=.45)
    a.asm('S', 'm', 'IModelProvider、IRunLog', sides=('b', 't'), fr=(.83, None), label_at=(650, 632), t=.6)
    return a.render('p_components')


if __name__ == '__main__':
    import sys
    for f in [w_packages, w_components, p_packages, p_components]:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            print(f())
