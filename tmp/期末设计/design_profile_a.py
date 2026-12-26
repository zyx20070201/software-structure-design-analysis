"""Profile & planning subsystem: chapters 2, 3 (subsystem parts)."""
from design_common import contracts

CH2 = [
    ('h1', '2  设计概述'),
    ('h2', '2.1  设计目标与范围'),
    ('p', '本报告在需求规格说明书的基础上，给出学习画像与个性化规划子系统的体系结构设计、详细设计和数据库逻辑设计。子系统覆盖 6 个用例：接收学习记录、查看画像、治理画像与记忆、生成计划、跟踪执行、修订与回滚。用例数量不多，但每个用例背后都有较长的数据处理过程，设计重点在算法、状态和版本。'),
    ('p', '设计要解决四个主要问题：'),
    ('ul', [
        '**怎样从行为判断掌握程度**　同样是做错一题，可能是不会、粗心或题目太难。系统把每次活动转为带质量的观察，用多种模型综合估计，并标明证据是否充分（C-P1、C-P2）。',
        '**怎样保证判断可纠正**　推断会出错，学生必须能看到依据，也能更正、降权、冻结或删除。学生的决定优先于后来的推断（C-P3、C-P4）。',
        '**怎样排出可执行的顺序**　计划既要符合先修关系，又要兼顾难度、资料和学习量，还要说明为什么这样安排（C-P5）。',
        '**怎样在变化中保留历史**　计划会因反馈而修改，任何修改和回滚都不能丢掉旧版本（C-P6）。',
    ]),
]

MAPPING = [
    ('画像页、计划面板（边界类）', '前端组件；接入层路由', 'LearningIntelligenceDashboard、/api/learning、/api/mcl'),
    ('证据判定、归并、规划等控制类', '业务服务类', 'LearnerDiagnosisStateUpdateService、MclPlannerService'),
    ('D 类持久对象', '数据表，或表中的 JSON 文档', 'LearningEvent、LearnerProfileEntity、LearningPlan'),
    ('V 类值对象', '内存中的值对象，或表中的 JSON 片段', 'V04 证据条目 → 计划步骤的依据；V05 学习约束 → LearningPlan.constraintsJson'),
    ('S 类协作服务', '控制整个流程的服务类', 'S04 学习状态归并 → LearnerStateService；S05 学习计划治理 → LearningMemoryService、PlanGovernanceService'),
    ('顺序图中的消息', '接口操作或服务的公开方法', 'collect()、applyPendingPatches()、rollbackLearningPlanToVersion()'),
    ('状态图中的状态', '状态字段的取值与转移条件', 'LearningPlan.status、LearnerStateSignal.status'),
]

CH2_TAIL = [
    ('h2', '2.5  从需求模型到设计模型'),
    ('p', '需求阶段用边界类、控制类和实体类描述系统行为。设计阶段按{tab:mapping}的规则把它们转为可以实现的元素，编号保持不变，便于对照。'),
    ('table', 'mapping', '需求模型元素与设计元素的对应', ['需求模型元素', '设计元素', '本子系统示例'], MAPPING, [4.4, 4.8, 7.6], {'compact': True}),
    ('p', '有三处转换不是一一对应。其一，需求中的“课程学习状态”是一个对象，设计中分为状态主体、信号、观察、变更和快照五张表，使每次变化都能说明由哪条证据引起。其二，“计划步骤”和“步骤反馈”作为 JSON 保存在计划版本中，因为它们总是随计划整体读取，并且必须随版本一起保留。其三，“学习记录接收回执”没有单独建表，由学习事件的幂等键承担。'),
]

PKG_ROWS = [
    ('event', '学习事件采集', '分类、质量评估、去重、序列识别', 'diagnosis、state', '—'),
    ('diagnosis', '诊断与追踪', '证据判定、知识追踪、单次结果分析', 'state', 'graph'),
    ('state', '学习状态', '状态归并、信号治理、上下文裁剪', '—', 'graph'),
    ('profile', '画像与记忆', '画像条目、长期记忆、治理控制', 'state、event', 'conversation'),
    ('planning', '规划引擎', '学习状态汇总、图谱路径、优化、计划生成', 'plan、state、diagnosis、event', 'graph、knowledge、workbench、resource'),
    ('plan', '计划生命周期', '版本、步骤、反馈、回滚', 'event、state、planning（仅类型）', 'graph、workbench'),
]

COMPONENTS = [
    ('C-P1', '学习事件采集', '② ILearningRecord', 'IDiagnosisUpdate、ILearnerState', 'UC29'),
    ('C-P2', '诊断与知识追踪', 'IDiagnosisUpdate、IConceptDiagnosis', 'ILearnerState、ICourseGraph', 'UC19、UC29'),
    ('C-P3', '学习状态', 'ILearnerState、④ ILearnerContext', 'ICourseGraph', 'UC19、UC20'),
    ('C-P4', '画像与记忆治理', 'IPortrait、IMemoryControl', 'ILearnerState、IModelProvider', 'UC19、UC20'),
    ('C-P5', '规划引擎', '⑤ IPlanCandidate', 'IPlanStore、ILearnerContext、IConceptDiagnosis、①、IModelProvider、IRunLog', 'UC21'),
    ('C-P6', '计划生命周期', 'IPlanStore、IPlanLifecycle', 'ILearningRecord、ILearnerState、ICourseGraph', 'UC22、UC23'),
]

SUB = [
    ('h2', '3.5  本子系统的包与构件'),
    ('h3', '3.5.1  包结构'),
    ('p', '规划子系统分为 6 个业务包，见{fig:p_packages}。图中每条依赖都注明了用途，虚线框表示工作台子系统。上一行的 event、diagnosis、state 把活动逐步转为学习状态，下一行的 plan、planning、profile 使用学习状态。完整依赖见{tab:p-pkg}。'),
    ('fig', 'p_packages', '学习画像与个性化规划子系统包图'),
    ('table', 'p-pkg', '子系统包说明与依赖', ['包', '职责', '主要内容', '依赖的本子系统包', '依赖的工作台侧包'], PKG_ROWS, [2.0, 2.8, 5.2, 3.8, 3.6], {'compact': True, 'size': 9}),
    ('p', '依赖关系有两点需要说明：'),
    ('ul', [
        '**plan 与 planning 之间**　planning 调用 plan 保存计划，plan 只从 planning 引入计划的类型定义，没有运行时调用，因此不构成调用环。',
        '**state 处在底层**　state 不调用本子系统的其他服务，只从 profile 包引入记忆键的计算函数。所有对学习状态的修改都从外部以“提议变更”的形式进入，由它统一归并。',
    ]),
    ('h3', '3.5.2  构件划分'),
    ('p', '{fig:p_components}是子系统构件图，6 个构件与包一一对应，接口见{tab:p-comp}。图下方是工作台子系统和平台支撑构件，跨子系统的接口在边界上标出编号。'),
    ('fig', 'p_components', '学习画像与个性化规划子系统构件图'),
    ('table', 'p-comp', '构件与接口', ['编号', '构件', '提供的接口', '需要的接口', '实现的用例'], COMPONENTS, [1.4, 3.0, 4.4, 5.4, 2.6], {'compact': True, 'size': 9}),
    ('p', '构件按“事实、判断、状态、展示、计划”分开，每一层都可以单独替换：诊断算法改进时只改 C-P2，画像展示的维度变化时只改 C-P4，规划算法变化时只改 C-P5。C-P3 是学习状态的唯一写入者，其他构件无论多么确定，也只能提出变更。'),
]

IFACES = [
    ('ILearningRecord ②', 'LearningEventCollectionService', 'collect(input)、list(filter)'),
    ('IDiagnosisUpdate', 'LearnerDiagnosisStateUpdateService', 'run({ workspaceId, since, limit, minConfidence, apply })'),
    ('IConceptDiagnosis', 'LearningDiagnosisEngine', 'diagnose(input)、diagnoseAndPersist(input)'),
    ('ILearnerState', 'LearnerStateService', 'ensureState、recordEvidence、proposePatch、applyPendingPatches、refreshFromExistingEvidence'),
    ('ILearnerContext ④', 'LearnerStateContextAdapter', 'build({ workspaceId, audience, tokenBudget })'),
    ('IPortrait', 'LearnerProfileViewService', 'build({ workspaceId, workbenchId, forcePortrait })'),
    ('IMemoryControl', 'LearnerMemoryControlService、SavedMemoryService', 'listKeyMemories、explain、control、lifecycle；list、upsert、update、delete、restore'),
    ('IPlanCandidate ⑤', 'KnowledgeGraphPlanningAgentService', 'plan({ objective, targetConcepts, maxConcepts })'),
    ('IPlanStore', 'LearningMemoryService', 'saveLearningPlan、listLearningPlans、createTrace'),
    ('IPlanLifecycle', 'LearningMemoryService、PlanGovernanceService', 'updateLearningPlanStepStatus、recordLearningPlanFeedback、performLearningPlanAction、rollbackLearningPlanToVersion；proposeStagePatch、explainStage、reviewPlan'),
    ('ICourseEvidence ①', 'KnowledgeSearchService、CourseKnowledgeReasoningService', 'search、getPrerequisiteGaps、recommendRemediationPath'),
    ('ICourseGraph', 'CourseKnowledgeGraphService', 'getGraph、updateLearnerConceptState、activateConcept、bindPlan'),
    ('IModelProvider、IRunLog', 'AiModelProviderService、LearningRunService', 'json、chat；startRun、startStep、completeStep、completeRun'),
]

REST = [
    ('学习事件', 'GET、POST /learning/events；GET events/diagnostics、events/sequences、events/schemas', 'C-P1'),
    ('诊断', 'GET /learning/diagnosis；POST diagnosis/state-update、diagnosis/knowledge-tracing', 'C-P2'),
    ('学习状态', 'GET /learning/learner-state、learner-state/context；POST learner-state/refresh、govern', 'C-P3'),
    ('画像', 'GET /learning/learner-state/profile-view', 'C-P4'),
    ('记忆治理', 'GET learner-state/memories、memories/explain；POST memories/control；saved-memories 的增删改查；memory/candidates 的查看与决定', 'C-P4'),
    ('计划生成', 'POST /mcl/execute；POST /learning/planning/kg-plan；GET planning/graph-candidates、runs/:id', 'C-P5'),
    ('计划执行', 'GET planning/plans；POST plans/:planId/apply、actions、feedback；PATCH plans/:planId/steps/:stepId', 'C-P6'),
    ('计划修订', 'PATCH plans/:planId/stages/:stageId；POST stages/:stageId/patch-proposal、explain；POST plans/:planId/review、rollback；DELETE plans/:planId', 'C-P6'),
]

IFACE = [
    ('h2', '3.6  接口设计'),
    ('h3', '3.6.1  构件接口'),
    ('p', '构件图中的接口以 I 开头命名，是设计层面的契约。实现中没有单独声明 TypeScript interface，而是由服务类的公开方法直接承担，并以单例对象导出。{tab:p-ifaces}给出接口与实现类、操作的对应关系，带编号的是跨子系统接口。'),
    ('table', 'p-ifaces', '构件接口与实现类', ['接口', '实现类', '主要操作'], IFACES, [3.4, 5.0, 8.4], {'long': True, 'compact': True, 'size': 9}),
    ('h3', '3.6.2  对外接口'),
    ('p', '前端经 HTTP 访问后端，统一前缀为 /api，请求与响应采用 JSON。本子系统的接口集中在 /learning 和 /mcl 两组路由，按功能分类见{tab:p-rest}。'),
    ('table', 'p-rest', '对外接口分组', ['类别', '主要操作', '构件'], REST, [2.4, 12.4, 2.0], {'long': True, 'compact': True, 'size': 9}),
    ('p', '计划生成耗时较长，POST /mcl/execute 立即返回 runId，前端以 GET /learning/runs/:id 查询各阶段的状态，运行结束后从结果中取得计划。画像页的“重新生成”是同步请求，等待期间页面保留原有画像。'),
    ('h3', '3.6.3  跨子系统接口'),
] + contracts()

QUALITY = [
    ('P-NFR01 性能', '画像页使用已保存的条目和 6 小时内的模型缓存，不在打开时等待模型；计划生成改为后台运行；计划与状态的查询只访问本课程的少量记录。', 'C-P4、C-P5'),
    ('P-NFR02 权限与最小披露', '所有查询带 workspaceId；学习上下文按用途裁剪并限制长度，只把与当前任务有关的信号交给模型；删除的记忆不进入上下文。', 'C-P3、C-P4'),
    ('P-NFR03 可靠性', '学习状态的一次归并在事务内完成；事件以幂等键去重；计划修改形成修订或新版本；镜像和诊断失败不影响事件保存。', 'C-P1、C-P3、C-P6'),
    ('P-NFR04 可解释与可回查', '信号带证据标识，状态带版本快照；计划保存诊断报告、图谱快照和规划轨迹；每个步骤说明理由和预期证据。', 'C-P3、C-P5、C-P6'),
]

CH3_TAIL = [
    ('h2', '3.9  质量属性的实现'),
    ('p', '需求规格说明书提出的四项非功能需求由架构中的下列机制支持。'),
    ('table', 'p-quality', '非功能需求的设计措施', ['非功能需求', '设计措施', '相关构件'], QUALITY, [3.6, 10.0, 3.2], {'here': True, 'compact': True}),
    ('p', '性能需求中的 P95 响应时间须在固定设备上实测，本报告只给出设计措施，不给出未经测量的数值。'),
]
