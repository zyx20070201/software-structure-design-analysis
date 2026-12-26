"""Design class diagrams of the profile & planning subsystem. Names and signatures follow the code."""
from lib import Tech, place


def event():
    d = Tech()
    d.c_('tax', 'learningEventTaxonomy', '事件增强', [], ['+ classifyLearningEventFamily(type)', '+ classifyDialogueAct(text, …)', '+ extractCognitiveSignals(input)', '+ assessEventQuality(…)', '+ enrichLearningEvent(input)'], 'util')
    d.c_('col', 'LearningEventCollectionService', '学习事件采集', [], ['+ collect(input): LearningEvent', '+ list(input): LearningEvent[]'], 'control')
    d.c_('up', 'LearnerDiagnosisState-', 'UpdateService 诊断更新（C-P2）', [], ['+ run(input): Report'])
    d.c_('seq', 'LearningEventSequenceService', '序列模式识别', [], ['+ detectAndStore(input)', '+ list(input): Pattern[]'])
    d.c_('ev', 'LearningEvent', 'D29 学习事件', ['+ eventType / eventFamily', '+ actor: string', '+ idempotencyKey: string?', '+ cognitiveSignalsJson: Json', '+ diagnosticFeaturesJson: Json', '+ qualityJson: Json', '+ confidence: number', '+ observedAt: Date'], [], 'entity')
    d.c_('le', 'LearnerEvidence', 'D30 学习证据', ['+ evidenceType: string', '+ sourceType / sourceId', '+ summary: string', '+ payloadJson: Json', '+ confidence: number'], [], 'entity')
    d.c_('pt', 'LearningEventSequencePattern', '序列模式', ['+ patternType: string', '+ eventIdsJson: Json', '+ windowStart / windowEnd', '+ confidence: number'], [], 'entity')
    d.c_('dia', 'LearningEventDiagnosticsService', '采集质量统计', [], ['+ summarize(input)'])
    d.c_('reg', 'LearningEventSchema-', 'RegistryService 事件规格登记', [], ['+ list(input?)', '+ upsert(input)'], w=262)
    d.c_('sr', 'LearningEventSchemaRegistry', '事件规格', ['+ schemaKey / version', '+ status: string', '+ schemaJson: Json'], [], 'entity')
    place(d, [['tax', 'col', 'up'], ['seq', 'ev', 'le'], ['pt', 'dia', 'reg'], ['sr']], gap=56)
    N = d.nodes
    N['sr'].x = N['reg'].cx - N['sr'].w / 2
    d.rel('col', 'tax', 'dep', ('l', 'r'), '增强', fr=(.5, None))
    d.rel('col', 'up', 'dep', ('r', 'l'), '触发', fr=(.5, None))
    d.rel('col', 'seq', 'dep', ('b', 't'), '识别模式', fr=(.1, .85), mid=N['seq'].y - 14, label_at=(N['col'].x + 60, N['seq'].y - 26))
    d.rel('col', 'ev', 'dep', ('b', 't'), '持久化', fr=(.5, None))
    d.rel('col', 'le', 'dep', ('b', 't'), '镜像为证据', fr=(.9, .5))
    d.rel('seq', 'pt', 'dep', ('b', 't'), '持久化', fr=(.5, None))
    xg = (N['pt'].x + N['pt'].w + N['dia'].x) / 2
    d.rel('pt', 'ev', 'agg', ('t', 'l'), am='0..*', bm='2..*', fr=(.88, .8))
    d.rel('dia', 'ev', 'dep', ('t', 'b'), '统计', fr=(None, .5))
    d.rel('reg', 'sr', 'dep', ('b', 't'), '持久化', fr=(.5, None))
    return d.render('p_cls_event')


def diag():
    d = Tech()
    d.c_('up', 'LearnerDiagnosisStateUpdateService', '诊断更新流程', [], ['+ run(input): DiagnosisStateUpdateReport', '- buildConceptGroundingIndex(ws)', '- groundConcept(title, index)', '- recordPendingCandidates(input, report)'], 'control')
    d.c_('kt', 'KnowledgeTracingModelService', '知识追踪', [], ['+ traceConcept(input): Report', '+ traceWorkspace(input): Report[]', '- loadObservations(input)', '- runBkt(obs, prior): number', '- runIrt(obs, prior): number', '- runPfa(obs, prior): number'])
    d.c_('an', 'LearnerStateAnalyzer', '单次结果分析', [], ['+ analyzeChat(input)', '+ analyzeQuizResult(input)', '+ analyzeFlashcardReview(input)'])
    d.c_('en', 'LearningDiagnosisEngine', '概念诊断', [], ['+ diagnose(input): Diagnosis[]', '+ diagnoseAndPersist(input)'])
    d.c_('ob', 'KnowledgeTracingObservation', '观察序列项', ['+ score: number?', '+ correct: boolean?', '+ quality: number', '+ hintUsed: boolean', '+ observedAt: Date'], [], 'type')
    d.c_('tr', 'KnowledgeTracingReport', '追踪结果', ['+ estimates: {mastery, …}', '+ bkt / irt / pfa: Component', '+ observationCount: number'], [], 'type')
    d.c_('rp', 'DiagnosisStateUpdateReport', '诊断更新报告', ['+ summary: Counts', '+ updates: Update[]', '+ pendingUpdates: Update[]', '+ rejectedUpdates: Update[]'], [], 'type')
    d.c_('st', 'LearnerStateService', '学习状态（C-P3）', [], ['+ recordEvidence(input)', '+ proposePatch(input)', '+ applyPendingPatches(ws, opt?)'])
    d.c_('kg', 'CourseKnowledgeGraphService', '① 课程图谱（C-W9）', [], ['+ updateLearnerConceptState(input)', '+ activateConcept(input)', '+ upsertMisconception(input)'], 'other')
    place(d, [['kt', 'up'], ['ob', 'tr', 'rp'], ['en', 'kg', 'st'], ['an']], gap=56)
    N = d.nodes
    N['up'].x = 560 if N['up'].w < 320 else 886 - N['up'].w
    N['an'].x = N['st'].cx - N['an'].w / 2
    d.rel('up', 'kt', 'dep', ('l', 'r'), '逐概念追踪', fr=(.55, None))
    d.rel('kt', 'ob', 'dep', ('b', 't'), '读取', fr=(.3, None))
    d.rel('kt', 'tr', 'dep', ('b', 't'), '产生', fr=(.85, .3))
    d.rel('up', 'rp', 'dep', ('b', 't'), '产生', fr=(None, .55))
    xg = (N['tr'].x + N['tr'].w + N['rp'].x) / 2
    d.rel('up', 'kg', 'dep', ('b', 'r'), fr=(.1, .5), via=[(N['up'].x + .1 * N['up'].w, N['tr'].y - 20), (xg, N['tr'].y - 20), (xg, N['kg'].cy)], label='同步概念状态', label_at=(xg, N['kg'].y - 20))
    d.rel('up', 'st', 'dep', ('r', 'r'), fr=(.6, .5), via=[(895, N['up'].y + .6 * N['up'].h), (895, N['st'].cy)], label='提议变更', label_at=(866, N['rp'].y + N['rp'].h + 24))
    d.rel('en', 'kg', 'dep', ('r', 'l'), '读写图谱', fr=(.6, None))
    d.rel('an', 'st', 'dep', ('t', 'b'), '记录证据、提议变更', fr=(.5, None))
    return d.render('p_cls_diag')


def state():
    d = Tech()
    d.c_('sv', 'LearnerStateService', '学习状态唯一写入者', [], ['+ ensureState(input): CentralLearnerState', '+ recordEvidence(input): LearnerEvidence', '+ proposePatch(input): Transition', '+ applyPendingPatches(ws, opt?): Report', '- saveSignals(tx, coreId, ws, state)', '- createSnapshotVersion(tx, input)', '- syncCourseKnowledgeLearnerState(…)'], 'control')
    d.c_('md', 'learnerStateModel', '三层状态模型', [], ['+ blankLearnerStateV2()', '+ makeSignal(input): Signal', '+ mergeSignals(old, new): Signal[]', '+ buildReadableSummary(state)'], 'util')
    d.c_('ad', 'LearnerStateContextAdapter', '④ 上下文裁剪', [], ['+ build({ws, wb?, goal?,', '　　audience}): AgentContext'], 'adapter')
    d.c_('gv', 'LearnerStateGovernanceService', '信号治理', [], ['+ govern(input): Report'])
    d.c_('co', 'LearnerStateCore', 'D34 学习状态', ['+ scope: string', '+ version: number', '+ governanceJson: Json', '+ lastEvidenceAt: Date?'], [], 'entity')
    d.c_('tr', 'LearnerStateTransition', '状态变更', ['+ targetDimension: string', '+ operation: merge | append | …', '+ status: pending | applied | …', '+ appliedVersion: number?'], [], 'entity')
    d.c_('si', 'LearnerStateSignal', '状态信号', ['+ signalKey / layer: string', '+ dimension / value: string', '+ confidence: number', '+ evidenceIdsJson: Json'], [], 'entity')
    d.c_('sn', 'LearnerStateSnapshotVersion', '状态快照版本', ['+ version: number', '+ snapshotJson: Json', '+ transitionIdsJson: Json', '+ changeReason: string'], [], 'entity')
    d.c_('oo', 'LearnerObservation', '近期观察', ['+ dimension / value: string', '+ confidence: number', '+ expiresAt: Date?'], [], 'entity')
    d.c_('ac', 'LearnerStateAgentContext', '④ 学习上下文', ['+ audience: string', '+ summary / promptContext', '+ learningSignals: Json', '+ guardrails: string[]', '+ provenance: Json'], [], 'type')
    place(d, [['md', 'sv', 'ad'], ['gv', 'co', 'ac'], ['tr', 'si', 'sn'], ['oo']], gap=54)
    N = d.nodes
    N['oo'].x = N['si'].cx - N['oo'].w / 2
    d.rel('sv', 'md', 'dep', ('l', 'r'), '合并', fr=(.4, None))
    d.rel('ad', 'sv', 'dep', ('l', 'r'), '读取', fr=(.5, None))
    d.rel('sv', 'co', 'dep', ('b', 't'), '事务写入', fr=(None, .5))
    d.rel('ad', 'ac', 'dep', ('b', 't'), '产生', fr=(None, .5))
    d.rel('gv', 'co', 'dep', ('r', 'l'), '升降级', fr=(.5, None))
    d.rel('co', 'tr', 'comp', ('b', 't'), am='1', bm='0..*', fr=(.12, .5))
    d.rel('co', 'si', 'comp', ('b', 't'), am='1', bm='0..*', fr=(.5, None))
    d.rel('co', 'sn', 'comp', ('b', 't'), am='1', bm='1..*', fr=(.88, .5))
    xo = N['co'].x + N['co'].w + 26
    d.rel('co', 'oo', 'comp', ('r', 'r'), am='1', bm='0..40', fr=(.7, .5), via=[(xo, N['co'].y + .7 * N['co'].h), (xo, N['oo'].cy)])
    return d.render('p_cls_state')


def profile():
    d = Tech()
    d.c_('pp', 'LearnerPortraitPipelineService', '画像流水线', [], ['+ build({ws, wb?, projection,', '　　forcePortrait?}): PortraitBundle'], 'control')
    d.c_('pj', 'LearnerProfileViewService', '画像视图装配', [], ['+ build(input): ProfileView', '（先取投影，再调流水线）'], 'control')
    d.c_('eb', 'LearnerPortraitEntity-', 'BuilderService 候选构造', [], ['+ build(input): Entity[]'])
    d.c_('er', 'LearnerPortraitEntity-', 'ResolverService 实体归并', ['- 缓存 6 h，失败冷却 5 min'], ['+ getCachedOrFallback(input)', '+ generateNow(input)'])
    d.c_('ps', 'LearnerPortraitPolishService', '表述润色', [], ['+ fallbackOnly(entities)', '+ getCachedOrFallback(input)', '+ generateNow(input)'])
    d.c_('rp', 'LearnerProfileRepositoryService', '画像仓储', [], ['+ upsertCandidates(input)', '+ upsertEntities(input)', '+ listEntities(input)'], 'repo')
    d.c_('mc', 'LearnerMemoryControlService', '记忆控制', [], ['+ listKeyMemories(input)', '+ explain({ws, memoryKey})', '+ control(input): Control', '+ evaluate({ws})'])
    d.c_('sm', 'SavedMemoryService', '显式记忆', [], ['+ upsert / update / delete', '+ restore(input)', '+ promptContext(input): string', '+ maybeCaptureExplicitMemory(…)'])
    d.c_('ca', 'LearnerProfileCandidate', '画像候选', ['+ candidateKey: string', '+ dimension / polarity', '+ confidence: number', '+ evidenceIdsJson: Json'], [], 'entity')
    d.c_('en', 'LearnerProfileEntity', 'D31 画像条目', ['+ entityKey / dimension', '+ title / description', '+ confidence: number', '+ evidenceCount: number', '+ resolutionSource: string'], [], 'entity')
    d.c_('ct', 'LearnerMemoryControl', 'D33 控制记录', ['+ memoryKey: string', '+ action: string', '+ correctedText: string', '+ weightMultiplier: number', '+ status: active | inactive'], [], 'entity')
    d.c_('me', 'SavedMemory', 'D32 长期记忆', ['+ memoryKey / text', '+ category / source', '+ status: string'], [], 'entity')
    place(d, [['pj', 'pp', 'ps'], ['eb', 'er', 'mc'], ['rp', 'en', 'ct'], ['ca', 'me', 'sm']], gap=54)
    N = d.nodes
    d.rel('pj', 'pp', 'dep', ('r', 'l'), '调用', fr=(.5, None))
    d.rel('pp', 'ps', 'dep', ('r', 'l'), '润色', fr=(.5, None))
    d.rel('pp', 'eb', 'dep', ('b', 't'), '构造候选', fr=(.12, .5))
    d.rel('pp', 'er', 'dep', ('b', 't'), '归并', fr=(.5, None))
    xg = N['rp'].x + N['rp'].w + 14
    d.rel('pp', 'rp', 'dep', ('b', 't'), fr=(.3, .92), via=[(N['pp'].x + .3 * N['pp'].w, N['er'].y - 14), (N['er'].x - 18, N['er'].y - 14), (N['er'].x - 18, N['rp'].y - 24), (N['rp'].x + .92 * N['rp'].w, N['rp'].y - 24)], label='写入', label_at=(N['er'].x - 18, N['er'].cy + 6)) 
    d.rel('rp', 'en', 'dep', ('r', 'l'), '持久化', fr=(.5, None))
    d.rel('rp', 'ca', 'dep', ('b', 't'), '持久化', fr=(.5, None))
    d.rel('ca', 'en', 'assoc', ('t', 'b'), '归并为', am='1..*', bm='0..1', fr=(.9, .12))
    d.rel('mc', 'ct', 'dep', ('b', 't'), '持久化', fr=(.5, None))
    d.rel('ct', 'en', 'ref', ('l', 'r'), '约束', fr=(.5, None))
    d.rel('sm', 'me', 'dep', ('l', 'r'), '持久化', fr=(.5, None))
    return d.render('p_cls_profile')


def planning():
    d = Tech()
    d.c_('mo', 'MclOrchestrator', '规划运行控制', [], ['+ startPlanningRun(input): Run', '+ execute(input): Result', '- executePlanningRun(runId, …)'], 'control')
    d.c_('mp', 'MclPlannerService', '模型主导规划', [], ['+ planOrRevise(input): LearningPlan', '- runStage(name, …, action)', '- runPlanningQueryCompiler(…)', '- runKgAlignmentPrerequisiteScan(…)', '- runResourceGroundingSearch(…)', '- runPlanningEnhancementComposer(…)'], 'control')
    d.c_('st', 'PlanStructurerService', '计划切分', [], ['+ structure(input): StructuredPlan'])
    d.c_('kc', 'KgConstraintProviderService', '图谱约束提示', [], ['+ build(input): KgPlanningHints'])
    d.c_('ru', 'ResourceLearningUnitService', '资源学习单元', [], ['+ build(input): LearningUnit[]'])
    d.c_('gc', 'GraphConstrainedPlannerService', '先修约束路径', [], ['+ buildCandidatePath(input)'])
    d.c_('ka', 'KnowledgeGraphPlanningAgentService', '图谱约束规划', [], ['+ plan(input): LearningPlan', '- resolveConcepts(ws, titles, src)', '- loadPlanningGraph(ws, seeds, n)', '- selectMultiSourceMultiSinkPath(…)', '- stepsForPath(nodes, gaps, cand)'], 'control')
    d.c_('po', 'LearningPathOptimizationService', '多目标路径优化', [], ['+ optimize(input): Optimized'])
    d.c_('ks', 'KnowledgeSearchService', '① 课程检索（C-W3）', [], ['+ search(input): Result[]'], 'other')
    d.c_('rs', 'CourseKnowledgeReasoningService', '① 先修推理（C-W9）', [], ['+ getPrerequisiteGaps(input)'], 'other')
    d.c_('ga', 'KnowledgeGapAnalysisService', '差距分析', [], ['+ analyze(input): GapAnalysis'])
    d.c_('tk', 'TargetKnowledgeStructureService', '目标知识结构', [], ['+ build(input): TargetStructure'])
    place(d, [['mo', 'mp'], ['st', 'kc', 'ru'], ['ks', 'gc', 'po'], ['tk', 'ka'], ['ga', 'rs']], gap=56)
    N = d.nodes
    N['mp'].x = 886 - N['mp'].w
    N['ka'].x = 450
    N['rs'].x = N['ka'].cx - N['rs'].w / 2
    N['ga'].x = N['tk'].x
    d.rel('mo', 'mp', 'dep', ('r', 'l'), '后台执行', fr=(.5, None))
    d.rel('mp', 'st', 'dep', ('b', 't'), '切分计划', fr=(.08, .6), mid=N['mp'].y + N['mp'].h + 18)
    d.rel('mp', 'kc', 'dep', ('b', 't'), '取先修提示', fr=(.3, .7), mid=N['kc'].y - 16)
    d.rel('mp', 'ru', 'dep', ('b', 't'), '找可用资源', fr=(None, .6))
    d.rel('kc', 'gc', 'dep', ('b', 't'), '取候选路径', fr=(None, .5))
    d.rel('ka', 'gc', 'dep', ('t', 'b'), '组织步骤', fr=(.12, None))
    d.rel('ka', 'po', 'dep', ('t', 'b'), '优化顺序', fr=(.88, None))
    d.rel('ka', 'rs', 'dep', ('b', 't'), '查先修缺口', fr=(.5, None))
    d.rel('ga', 'tk', 'dep', ('t', 'b'), '对照目标', fr=(.5, None))
    d.rel('ga', 'rs', 'dep', ('r', 'l'), '查先修缺口', fr=(.5, None))
    xl = N['ks'].x + N['ks'].w + 20
    d.rel('mp', 'ks', 'dep', ('l', 'r'), fr=(.85, .5), via=[(xl, N['mp'].y + .85 * N['mp'].h), (xl, N['ks'].cy)], label='检索', label_at=(xl, N['ks'].y - 14))
    return d.render('p_cls_planning')


def plan():
    d = Tech()
    d.c_('lm', 'LearningMemoryService', '计划生命周期', [], ['+ saveLearningPlan(input): LearningPlan', '+ applyLearningPlanToWorkbench(input)', '+ updateLearningPlanStepStatus(input)', '+ recordLearningPlanFeedback(input)', '+ performLearningPlanAction(input)', '+ rollbackLearningPlanToVersion(input)', '+ deleteLearningPlan(input)'], 'control')
    d.c_('pg', 'PlanGovernanceService', '修改提议与解释', [], ['+ proposeStagePatch(input): Patch', '+ reviewPlan(input): Review', '+ explainPlan(input): string', '+ explainStage(input): string'])
    d.c_('ec', 'LearningEvent-', 'CollectionService 事件采集（C-P1）', [], ['+ collect(input)'])
    d.c_('go', 'LearningGoal', 'D35 学习目标', ['+ title / goalText', '+ skillsJson: Json', '+ status: string'], [], 'entity')
    d.c_('lp', 'LearningPlan', 'D36 计划版本', ['+ version: number', '+ status: PlanStatus', '+ objective / rationale', '+ stepsJson: LearningPlanStep[]', '+ nextStepId: string?', '+ previousPlanId: string?', '+ knowledgeGraphSnapshotJson'], [], 'entity')
    d.c_('tr', 'LearningTrace', '学习轨迹', ['+ summary: string', '+ masteryJson: Json', '+ nextActionsJson: Json'], [], 'entity')
    d.c_('sp', 'LearningPlanStep', 'D37 计划步骤', ['+ id / title: string', '+ status: StepStatus', '+ targetSkills: string[]', '+ prerequisites: string[]', '+ resourceId: string?', '+ expectedEvidence: string[]'], [], 'type')
    d.c_('ps', 'PlanStatus', '计划状态', ['active | paused', 'completed | superseded'], [], 'enum')
    d.c_('ss', 'StepStatus', '步骤状态', ['pending | active | done', 'skipped | blocked'], [], 'enum')
    d.c_('fb', 'FeedbackType', 'D38 反馈类别', ['too_hard | too_easy | blocked', 'resource_mismatch | replan', 'other'], [], 'enum')
    place(d, [['ec', 'lm', 'pg'], ['go', 'lp', 'tr'], ['ps', 'sp', 'fb'], ['ss']], gap=56)
    N = d.nodes
    N['ss'].x = N['sp'].cx - N['ss'].w / 2
    d.rel('lm', 'ec', 'dep', ('l', 'r'), '记录事件', fr=(.4, None))
    d.rel('pg', 'lp', 'dep', ('b', 'r'), '只读，提出补丁', fr=(.2, .25), label_at=(N['pg'].x + .2 * N['pg'].w, N['pg'].y + N['pg'].h + 24))
    d.rel('lm', 'lp', 'dep', ('b', 't'), '持久化', fr=(.4, .5) if False else (None, .4))
    d.rel('go', 'lp', 'assoc', ('r', 'l'), '服务于', am='0..1', bm='0..*', fr=(.5, None))
    d.rel('lm', 'tr', 'dep', ('b', 't'), '记录轨迹', fr=(.95, .7), mid=N['lp'].y - 40)
    d.rel('lp', 'sp', 'comp', ('b', 't'), am='1', bm='0..*', fr=(None, .5))
    n = N['lp']
    d.rel('lp', 'lp', 'assoc', ('r', 'r'), fr=(.6, .85), via=[(n.x + n.w + 30, n.y + .6 * n.h), (n.x + n.w + 30, n.y + .85 * n.h)], bm='0..1', label='前一版本', label_at=(n.x + n.w + 62, n.y + .72 * n.h))
    d.rel('lp', 'ps', 'dep', ('b', 't'), fr=(.12, .5))
    d.rel('sp', 'ss', 'dep', ('b', 't'), fr=(.5, None))
    d.rel('lp', 'fb', 'dep', ('b', 't'), '反馈写入', fr=(.88, .4))
    return d.render('p_cls_plan')


if __name__ == '__main__':
    import sys
    for f in [event, diag, state, profile, planning, plan]:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            print(f())
