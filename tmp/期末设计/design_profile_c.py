"""Profile & planning subsystem: planning engine, plan lifecycle, UI, chapters 5 and 6."""
from design_common import platform_component, errors_table
from design_work_a import classes
from design_db import P_REL, relation_rows, CONVENTIONS, normal_form, delete_table, dic

P5 = [
    ('h2', '4.5  C-P5 规划引擎'),
    ('p', '规划引擎根据目标、学习状态和课程证据给出计划候选。类图见{fig:p_cls_planning}。引擎有两条生成路径，适用于不同场景，见{tab:two-paths}；两条路径输出相同结构的 LearningPlan，由同一个构件保存。'),
    ('fig', 'p_cls_planning', '规划引擎类图'),
    ('table', 'two-paths', '两条规划路径', ['', '模型主导（MclPlannerService）', '图谱约束（KnowledgeGraphPlanningAgentService）'], [
        ('入口', '计划面板“生成计划”，POST /mcl/execute', '智能体与制品模板 study_plan（接口⑤），POST /learning/planning/kg-plan'),
        ('主要依据', '学生的目标描述、时间约束、学习状态；图谱与资料用于补充', '图谱中的概念、先修关系和掌握估计'),
        ('顺序由谁决定', '模型拟定，再以先修提示修订', '算法计算，模型不参与排序'),
        ('结果特点', '说明充分，适合直接阅读', '步骤规整，每步有计算依据'),
        ('没有模型时', '运行失败并说明原因，保留当前计划', '照常可用'),
    ], [2.4, 7.0, 7.4], {'compact': True, 'size': 9}),
    classes('p5-cls', '规划引擎类说明', [
        ('MclOrchestrator', '控制', '登记运行并立即返回，后台依次执行各阶段，保存计划和事件。'),
        ('MclPlannerService', '控制', '模型主导规划的六个阶段，每个阶段留下状态、耗时和降级原因。'),
        ('PlanStructurerService', '控制', '把 Markdown 正文切分为带标题的阶段。只切分，不改写内容。'),
        ('KgConstraintProviderService', '控制', '为正文中的概念查询先修关系和候选路径，形成修订提示。'),
        ('KnowledgeGraphPlanningAgentService', '控制', '图谱约束规划的主流程。'),
        ('LearningPathOptimizationService', '控制', '束搜索与帕累托筛选。'),
        ('GraphConstrainedPlannerService', '控制', '先修拓扑排序，以贪心策略选择覆盖概念的候选步骤。'),
        ('KnowledgeGapAnalysisService', '控制', '比较目标结构与当前掌握，给出每个概念的差距与建议动作。'),
    ]),
    ('h3', '4.5.1  模型主导的计划生成'),
    ('p', '{fig:p_seq_plan}描述计划从请求到保存的过程。消息 1–3 登记运行并立即返回 runId。消息 4 汇总目标、学习状态、可用资料和当前计划。消息 5–6 由模型写出计划正文，这一步没有替代方案，失败时整个运行失败。消息 7 从正文中提取至多 12 个概念和至多 8 个检索意图；消息 8–10 查询这些概念的先修关系；消息 11–12 取前 4 个意图检索课程资料。消息 13 把先修提示和资料合入正文，消息 14 切分为阶段。消息 15–19 保存计划、登记事件并结束运行；前端在此期间轮询进度（消息 20–21）。'),
    ('fig', 'p_seq_plan', '计划生成顺序图'),
    ('p', '各阶段的失败影响不同。正文生成是必要阶段；其余阶段都有替代结果：概念提取失败时改用本地规则，检索为空时标出资料缺口，合入失败时保留原正文，切分失败时只保存正文，此时计划可以阅读，但没有可以单独修改的阶段。每个阶段的状态写入 LearningRunStep，前端可以显示“正在查找资料”，也可以事后查明哪一步降级。'),
    ('h3', '4.5.2  图谱约束的路径规划'),
    ('p', '{fig:p_ad_path}给出图谱约束规划的过程：先把学习状态和目标中的概念对应到图谱，取出相关子图；再以已掌握的概念为起点、目标与薄弱概念为终点求最短路；最后优化次序并生成步骤。'),
    ('fig', 'p_ad_path', '图谱约束规划活动图'),
    ('p', '**第一步：多源最短路**　从所有已掌握的概念同时出发，用 Dijkstra 算法求到各概念的最短距离，见{alg:dijkstra}。边 $(u,v)$ 的代价为'),
    ('eq', r"\mathrm{cost}(u,v)=\kappa_{\mathrm{type}}+0.35\,(1-\mathrm{conf})+0.2\,(1-\mathrm{weight})", 'edge'),
    ('p', '其中 $\\kappa$ 随关系类型取值：先修 0.55，组成 0.72，支持 0.82，其他 1.05。先修关系只能沿“前置 → 后继”方向走；其他关系可以反向，代价另加 0.18。距离越短，说明从已有基础到达该概念越容易。'),
    ('alg', 'dijkstra', '多源最短路与候选概念选择', r"""
\KwData{子图 $(V,A)$，已掌握概念 $S$，目标与薄弱概念 $Z$，概念数上限 $N$}
\KwResult{至多 $N$ 个候选概念及其角色}
\lIf{$S=\varnothing$}{$S \leftarrow$ 掌握估计不低于 $0.72$ 的概念}
\lForEach{$s\in S$}{$\id{dist}(s)\leftarrow 0$，将 $s$ 加入优先队列 $Q$}
\While{$Q$ 非空}{
  取出距离最小的概念 $u$；已有更短距离时跳过\;
  \ForEach{邻接概念 $v$}{
    \If{$\id{dist}(u)+\mathrm{cost}(u,v)<\id{dist}(v)$}{
      更新 $\id{dist}(v)$，记录前驱 $\id{pred}(v)\leftarrow u$，$v$ 加入 $Q$\;
    }
  }
}
\ForEach{$v\in V$}{标注角色：已掌握、先修缺口、薄弱目标、目标或桥接；计算优先级（式 \ref{eq:priority}）\;}
从每个目标和先修缺口沿 $\id{pred}$ 回溯，得到途经的桥接概念 $R$\;
依次选取：已掌握概念至多 3 个；$R$ 中由近到远至多 5 个；全部先修缺口；全部目标与薄弱概念；其他桥接概念至多 4 个\;
\Return 前 $N$ 个不重复的概念\;
"""),
    ('p', '某概念是目标的直接先修，并且就绪估计低于 0.62 或薄弱估计不低于 0.48 时，标为先修缺口。先修缺口、目标等各组内部按优先级排序，优先级由角色和学习状态共同决定：'),
    ('eq', r"""\begin{aligned}
\mathrm{pri}(v)={}&0.28\,[v\in Z]+0.26\,[v\text{ 为先修缺口}]+0.22\,w_v+0.16\,(1-r_v)\\
&+\min(0.08,\,0.02\,b_v)+\max(0,\,0.14-0.025\,\mathrm{dist}(v))
\end{aligned}""", 'priority'),
    ('p', '其中 $w_v$、$r_v$ 是薄弱与就绪估计，$b_v$ 是绑定的资料数。方括号内条件成立时取 1，否则取 0。'),
    ('p', '**第二步：路径优化**　候选概念的次序用束搜索确定，见{alg:beam}。一条路径 $p$ 的收益和代价为'),
    ('eq', r"""\begin{aligned}
\mathrm{reward}(p)&=1.2\,\mathrm{Cov}+0.8\,\mathrm{Pre}+0.9\,\mathrm{Zpd}+0.65\,\mathrm{Evi}\\
&\quad+0.72\,\mathrm{Rem}+0.35\,\mathrm{Nov}+0.55\,\mathrm{Conf}\\
\mathrm{cost}(p)&=0.12\,|p|+0.55\,(1-\mathrm{Load})+0.45\,(1-\mathrm{Pre})+0.4\max(0,\,0.62-\mathrm{Evi})
\end{aligned}""", 'reward'),
    ('table', 'objectives', '路径优化的目标', ['记号', '含义', '计算依据'], [
        ('Cov', '目标覆盖率', '路径包含的目标概念占全部目标的比例'),
        ('Pre', '先修契合度', '相邻概念间关系的平均置信度，非先修关系打 0.76 折'),
        ('Zpd', '难度适宜度', '就绪估计与 0.62 的接近程度；0.62 表示略有挑战而能够完成'),
        ('Evi', '证据充足度', '概念证据质量、资料覆盖和练习覆盖的加权和'),
        ('Rem', '补救价值', '薄弱程度、未就绪程度和误解的加权和'),
        ('Nov', '新颖度', '未掌握的程度，避免重复已会内容'),
        ('Load', '负担适宜度', '概念超过 8 个或难度明显高于就绪程度时降低'),
        ('Conf', '路径可信度', '关系置信度、证据和路径长度的综合'),
    ], [2.0, 3.4, 11.4], {'compact': True}),
    ('alg', 'beam', '束搜索与帕累托筛选', r"""
\KwData{起点 $S$，目标 $Z$，邻接表，束宽 $B=8$，长度上限 $N=10$}
\KwResult{收益减代价最大的路径}
$\id{beam} \leftarrow \{(s)\mid s\in S\}$（$S$ 为空时取前两个目标）；$\id{done}\leftarrow\varnothing$\;
\For{至多 $N-1$ 轮}{
  $X \leftarrow \varnothing$\;
  \ForEach{$p\in\id{beam}$}{
    $D \leftarrow p$ 末端的邻接概念，去掉已在 $p$ 中的，按转移收益取前 $B$ 个\;
    \leIf{$D=\varnothing$}{将 $p$ 加入 $\id{done}$}{将 $p$ 与 $D$ 中各概念连接后加入 $X$}
  }
  $\id{beam} \leftarrow \fn{pareto}(X\cup\id{beam},\,B)$\;
  把 $\id{beam}$ 中到达目标的路径加入 $\id{done}$\;
  \lIf{$|\id{done}|\ge 2B$ \textbf{且}最优路径的目标覆盖率不低于 $0.78$}{\Break}
}
\Return $\fn{pareto}(\id{done}\cup\id{beam},\,B)$ 中 $\mathrm{reward}-\mathrm{cost}$ 最大者\;
"""),
    ('p', '帕累托筛选去掉“各项都不优于另一条”的路径，再按综合得分保留 $B$ 条，因此不会过早丢掉在某一方面突出的路径。优化失败时沿用第一步的优先级次序，计划仍然能够生成。'),
    ('p', '**第三步：生成步骤**　按优化后的次序，为每个未掌握的概念依次安排三步：先诊断、阅读资料或讲解（先修缺口用诊断，有绑定资料用阅读，否则用讲解），再练习，后测验，最后加一步“根据新证据重新规划”。计划至多保留 12 个步骤，超出的步骤舍去，因此一份计划至多覆盖 4 个概念，学完后再生成下一份，不会一次排出过长的计划。每一步写明目标概念、前提、理由、负担和预期证据，规划过程以 kg_planning_trace.v1 保存。'),
    ('h3', '4.5.3  概念差距分析'),
    ('p', '图谱页的差距分析由 KnowledgeGapAnalysisService 计算，列出已覆盖、有差距和受阻的概念数量及下一步建议。设掌握差距、就绪差距和证据差距分别为 $\\Delta_m$、$\\Delta_r$、$\\Delta_e$，存在未就绪的先修概念时 $\\beta=1$，差距得分为'),
    ('eq', r"G=0.46\,\Delta_m+0.28\,\Delta_r+0.18\,\Delta_e+0.24\,\beta", 'gapscore'),
    ('p', '不低于 0.62 为严重，不低于 0.38 为中等。每个概念给出一个建议动作：已达标的跳过，证据不足的先诊断，先修受阻的先补救，其余练习或测评。学生由此能看到每个概念排在前面或被跳过的原因。'),
]

P6 = [
    ('h2', '4.6  C-P6 计划生命周期'),
    ('p', '该构件保存计划并管理它之后的全部变化：执行、反馈、修改、替换和回滚。类图见{fig:p_cls_plan}，LearningMemoryService 是计划的唯一写入者，PlanGovernanceService 只提出建议和解释，不写入数据库。'),
    ('fig', 'p_cls_plan', '计划生命周期类图'),
    classes('p6-cls', '计划生命周期类说明', [
        ('LearningMemoryService', '控制', '保存计划版本，更新步骤，记录反馈，执行计划级动作和回滚。'),
        ('PlanGovernanceService', '控制', '针对某个阶段提出修改建议，解释安排理由，检查整份计划。'),
        ('LearningGoal', '实体', '学习目标，同一目标下可以有多个计划版本。'),
        ('LearningPlan', '实体', '一个计划版本，以 previousPlanId 指向前一版本。'),
        ('LearningPlanStep', '值对象', '步骤，保存在 stepsJson 中，含类型、理由、前提、预期证据和状态。'),
        ('FeedbackType', '枚举', '由反馈类别的字符串取值归纳：太难、太易、受阻、资料不合适、要求重新规划、其他。'),
    ]),
    ('h3', '4.6.1  计划版本与状态'),
    ('p', '计划状态见{fig:p_st_plan}。同一工作台同时至多有一份 active 计划，保存新版本时把旧版本改为 superseded，并让新版本的 previousPlanId 指向它，形成版本链。版本号取“计划自带版本”与“上一版本加一”中较大的一个。全部步骤结束时计划自动转为 completed；之后若学生重新打开某个步骤，计划随之恢复为 active。'),
    ('fig', 'p_st_plan', '学习计划状态图'),
    ('h3', '4.6.2  步骤执行与反馈'),
    ('p', '{fig:p_seq_step}描述学生执行一个步骤的过程。消息 1–2 取得计划和下一步；消息 3 经推荐入口③打开资料，这一动作不改变步骤状态，因为打开资料不代表完成。消息 4–11 是学生明确更新状态的过程：修改步骤、保证至多一个步骤处于 active、重新计算下一步和计划状态，然后交付事件。消息 12–15 保存反馈。步骤状态见{fig:p_st_step}。'),
    ('fig', 'p_seq_step', '步骤执行与反馈顺序图'),
    ('fig', 'p_st_step', '计划步骤状态图'),
    ('alg', 'step', '更新步骤状态', r"""
\KwData{计划 $p$，步骤 $x$，目标状态 $t$}
\KwResult{更新后的计划}
\lIf{$p$ 不属于当前课程 \textbf{或} $x\notin p$}{报告错误，计划不变}
\If{$t=\text{active}$}{把 $p$ 中其他 active 步骤改为 pending\;}
$x.\id{status}\leftarrow t$\;
\eIf{$t=\text{active}$}{$p.\id{nextStepId}\leftarrow x$\;}{$p.\id{nextStepId}\leftarrow$ 第一个既非 done 也非 skipped 的步骤，没有时为空\;}
\uIf{所有步骤都为 done 或 skipped}{$p.\id{status}\leftarrow$ completed\;}
\ElseIf{$p.\id{status}=\text{completed}$}{$p.\id{status}\leftarrow$ active\;}
保存 $p$；交付 learning\_plan.step\_status\_updated 事件\;
\Return $p$\;
"""),
    ('p', '反馈保存在当前计划版本中，同时作为学习事件交给 C-P1。这样，“太难”之类的反馈既显示在计划上，也会随近期事件进入下一次规划的输入。反馈本身不会自动改变计划，是否重新规划由学生决定。'),
    ('h3', '4.6.3  修订与回滚'),
    ('p', '修订和回滚见{fig:p_seq_rollback}。消息 1–4 由模型针对学生的意见提出修改建议，包括标题、正文、理由和风险，此时不写数据库。学生接受或自行修改后，消息 5–7 才更新该阶段，修改前的内容存入修订记录，至多保留 50 条。学生放弃时计划没有任何变化。消息 8–12 是回滚：把目标版本恢复为 active，其他版本改为 superseded，不删除任何版本，因此可以再切换回来。'),
    ('fig', 'p_seq_rollback', '计划修订与回滚顺序图'),
    ('p', '修订分为两个层次：小改动在当前版本内留下修订记录，整体重新规划产生新版本。若每次小改都产生新版本，版本列表会很快变得难以辨认；若重新规划也在原处修改，又会丢失旧安排的执行记录。'),
]

UI = [
    ('h2', '4.8  界面设计'),
    ('p', '本子系统的界面分布在课程主页和工作台两处，见{tab:p-ui}。课程主页用于查看画像、制定和修改计划；计划应用到工作台后，学生在工作台侧栏中执行步骤，不必在学习时来回切换页面。'),
    ('table', 'p-ui', '主要界面', ['界面', '前端组件', '内容', '对应用例'], [
        ('课程主页：学习画像', 'LearningIntelligenceDashboard（memory）', '稳定画像、近期状态与长期记忆；编辑、查看证据、删除', 'UC19、UC20'),
        ('课程主页：规划', 'LearningIntelligenceDashboard（planning）', '提出目标、规划进度、计划阶段；修改建议、人工修改、解释与检查', 'UC21、UC23'),
        ('课程主页：诊断', 'LearningIntelligenceDashboard（diagnosis）', '概念诊断与最近的判定报告', 'UC19'),
        ('工作台：计划侧栏', 'WorkbenchSidebar', '步骤状态、步骤说明、反馈，计划的暂停、完成与版本回滚', 'UC22、UC23'),
    ], [3.2, 5.2, 6.0, 2.4], {'compact': True, 'size': 9}),
    ('p', '界面遵循三条约定。第一，推断与事实分开显示，每条推断都能展开查看证据。第二，证据不足时显示“暂无稳定画像”并说明需要重复证据，不给出看似精确的分数。第三，对计划阶段的修改建议先单独显示，学生点击应用后才生效。'),
    ('h2', '4.9  异常处理与安全设计'),
    ('p', '可预期的错误以统一格式返回，状态码约定见{tab:errors}。'),
    errors_table(),
    ('p', '本子系统的失败处理以“不丢事实、不毁现状”为准：'),
    ('ul', [
        '**诊断失败**　事件已经保存，下一次诊断会重新处理时间窗内的事件。',
        '**归并失败**　事务回滚，变更仍为 pending，学习状态停留在上一版本。',
        '**模型失败**　画像使用规则结果；计划生成报告失败的阶段，当前计划不变；修改建议不可用时返回原阶段内容。',
        '**检索失败**　按没有资料处理，在计划中标出缺口。',
    ]),
    ('p', '画像属于敏感信息。发送给模型的内容是裁剪后的信号，不含账户信息；学习上下文附带使用限制，要求不把信号表述为学生的固定特质；画像、证据和计划的查询都以课程空间限定范围。'),
]

INDEXES = [
    ('LearningEvent', 'idempotencyKey', '唯一', '重复交付只保存一次'),
    ('LearningEventSchemaRegistry', '(schemaKey, version, workspaceId)', '唯一', '规格版本不重复'),
    ('LearningEventSequencePattern', '(workspaceId, patternKey)', '唯一', '同一模式更新而不重复'),
    ('LearnerStateCore', '(workspaceId, scope)', '唯一', '每个作用域一份学习状态'),
    ('LearnerStateSignal', '(learnerStateCoreId, signalKey)', '唯一', '同一判断合并为一条'),
    ('LearnerObservation', '(learnerStateCoreId, observationKey)', '唯一', '同一观察合并为一条'),
    ('LearnerStateSnapshotVersion', '(learnerStateCoreId, version)', '唯一', '版本号不重复，可据此发现并发写入'),
    ('LearnerProfileCandidate', '(workspaceId, candidateKey)', '唯一', '候选重新计算时更新原记录'),
    ('LearnerProfileEntity', '(workspaceId, entityKey)', '唯一', '条目重新归并时更新原记录'),
    ('SavedMemory', '(workspaceId, memoryKey)', '唯一', '同一内容只记一次'),
]

CH5 = [
    ('h1', '5  数据库逻辑设计'),
] + CONVENTIONS + [
    ('h2', '5.2  关系模式'),
    ('p', '本子系统的 17 张表按业务分为四组，见{tab:p-rel}。第二列在中文名下给出需求阶段的对象编号，多个对象合并到一张表的情况在 5.4 节说明。'),
    ('table', 'p-rel', '规划子系统关系模式', ['表', '名称与编号', '属性'], relation_rows(P_REL), [4.4, 2.8, 9.6], {'compact': True, 'size': 9}),
    ('h2', '5.3  实体联系图'),
    ('p', '实体联系图采用鸦脚表示法，图中只列主键、外键和主要属性。'),
    ('h3', '5.3.1  学习事件'),
    ('p', '{fig:p_er_event}中，学习事件属于课程空间，可以关联工作台和学习目标。事件通过 objectType 与 objectId 指向题目、卡片、制品等对象；对象分布在多张表中，因此不设外键，由交付方保证标识有效。序列模式以 eventIdsJson 记录组成它的事件。'),
    ('fig', 'p_er_event', '学习事件实体联系图'),
    ('h3', '5.3.2  学习状态'),
    ('p', '{fig:p_er_state}以 LearnerStateCore 为中心。信号和观察是当前状态的明细，随状态主体级联删除；变更记录“由谁提出、依据哪条证据、在哪个版本应用”；快照保存每个版本的完整内容。当前状态可以由最近一次快照恢复，也可以由变更记录重新推导。'),
    ('fig', 'p_er_state', '学习状态实体联系图'),
    ('h3', '5.3.3  画像与记忆'),
    ('p', '{fig:p_er_profile}中，候选与条目是多对一关系，条目以 candidateKeysJson 记录合并自哪些候选。治理记录以 memoryKey 与画像内容对应，不引用条目的主键，因为条目会重新计算，而学生的决定需要长期有效。长期记忆与画像条目之间没有联系，体现“学生输入”与“系统推断”的区分。'),
    ('fig', 'p_er_profile', '画像与记忆实体联系图'),
    ('h3', '5.3.4  目标与计划'),
    ('p', '{fig:p_er_plan}中，一个目标可以有多个计划版本，版本以 previousPlanId 自关联成链。步骤和反馈以虚线框表示，它们是计划中的 JSON 元素，不是独立的表。'),
    ('fig', 'p_er_plan', '目标与计划实体联系图'),
    ('h2', '5.4  需求对象到表的映射'),
    ('p', '需求阶段的多数持久对象与表一一对应，以下几处作了拆分或合并：'),
    ('ul', [
        '**课程学习状态（D34）**拆为状态主体、信号、观察和快照四张表，另以变更表记录过程。信号需要按维度和状态筛选，因此单独成表；快照只按版本整体读取，因此用一个 JSON 列。',
        '**画像条目（D31）**拆为候选与条目两张表。候选保存规则构造的原始判断，条目保存归并和润色后的结果，模型出错时可以从候选重新生成。',
        '**学习计划（D35）与计划版本（D36）**分别对应 LearningGoal 与 LearningPlan。目标不随版本变化，版本随每次重新规划增加。',
        '**计划步骤（D37）与步骤反馈（D38）**以 JSON 保存在 LearningPlan 中。步骤必须随版本整体保留，单独成表会使每次重新规划都要复制大量行；代价是不能直接按步骤做跨计划统计。',
        '**学习记录接收回执（D42）**由 LearningEvent 的幂等键承担，同一来源的重复交付返回原事件。',
    ]),
    ('h2', '5.5  完整性与索引设计'),
    ('p', '**实体完整性与参照完整性**　所有表都有主键，跨表引用建立外键。外键的删除策略按从属记录的意义分为三类，见{tab:delete}。'),
    delete_table(),
    ('p', '删除计划时，先把后继版本的 previousPlanId 置空，再删除该版本，其余版本不受影响。'),
    ('p', '**唯一约束**　本子系统的数据大多由程序重复计算得到，唯一键的作用是让“再算一次”成为更新而不是新增，见{tab:p-index}。'),
    ('table', 'p-index', '主要唯一键', ['表', '列', '类型', '用途'], INDEXES, [5.0, 5.4, 1.4, 5.0], {'compact': True, 'size': 9}),
    normal_form('LearnerStateSignal 等明细表中的 workspaceId，由状态主体也能推出', '状态快照、计划中的图谱快照和诊断报告'),
    ('p', '**事务边界**　一次状态归并涉及主体、信号、观察、快照和变更五张表，在一个事务中完成。模型调用放在事务之外。事件写入与后续诊断不在同一事务，因为诊断耗时较长，且失败时不应回滚事件。'),
    ('h2', '5.6  核心表数据字典'),
    ('p', '下面给出六张核心表的字段说明，其余表的字段见 5.2 节。类型一列中 S 为文本，I 为整数，F 为浮点数，T 为时间。'),
    dic('d-event', 'LearningEvent 学习事件', [
        ('id', 'S', '主键', '事件标识'),
        ('eventType', 'S', '非空', '事件类型，如 quiz.answer_submitted、flashcard.reviewed'),
        ('eventFamily', 'S', '非空', '事件族，决定是否触发诊断'),
        ('actor', 'S', '非空', '执行者：学生、助手或系统'),
        ('objectType、objectId', 'S', '可空', '活动针对的对象'),
        ('idempotencyKey', 'S', '唯一，可空', '去重键，没有来源标识时为空'),
        ('payloadJson', 'S', 'JSON', '活动原文与实际结果'),
        ('cognitiveSignalsJson', 'S', 'JSON', '掌握、错误、困惑、求助等信号'),
        ('diagnosticFeaturesJson', 'S', 'JSON', '候选概念、难度、对话行为等特征'),
        ('qualityJson', 'S', 'JSON', '可信度、完整度、质量得分与标记'),
        ('confidence', 'F', '0–1', '合成后的事件置信度'),
        ('observedAt', 'T', '非空', '活动发生时间，与保存时间分开'),
        ('workspaceId', 'S', '外键，非空', '所属课程空间'),
        ('workbenchId、goalId', 'S', '外键，可空', '所在工作台与学习目标'),
    ]),
    dic('d-core', 'LearnerStateCore 学习状态', [
        ('id', 'S', '主键', '状态标识'),
        ('scope', 'S', '与 workspaceId 联合唯一', 'workspace、workbench:标识 或 goal:标识'),
        ('version', 'I', '默认 1', '每次归并加一'),
        ('summary', 'S', '非空', '可阅读的概述'),
        ('currentPositionJson', 'S', 'JSON', '当前学习位置'),
        ('governanceJson', 'S', 'JSON', '治理设置与统计'),
        ('lastEvidenceAt', 'T', '可空', '最近一次证据时间'),
        ('userId', 'S', '外键，级联删除', '所属学生'),
    ]),
    dic('d-signal', 'LearnerStateSignal 状态信号', [
        ('id', 'S', '主键', '记录标识'),
        ('signalKey', 'S', '与状态主体联合唯一', '层、维度与规范化取值'),
        ('layer、dimension', 'S', '非空', '所在层与维度'),
        ('label、value', 'S', '非空', '信号名称与内容'),
        ('confidence', 'F', '0–1', '置信度，合并时取较大值'),
        ('status', 'S', '非空', 'candidate、active 或 suppressed_polluted'),
        ('evidenceIdsJson', 'S', 'JSON', '支持它的证据标识'),
        ('rationale', 'S', '非空', '形成理由'),
        ('firstObservedAt、lastObservedAt', 'T', '可空', '首次与最近出现时间'),
    ]),
    dic('d-transition', 'LearnerStateTransition 状态变更', [
        ('id', 'S', '主键', '变更标识'),
        ('status', 'S', '非空', 'pending 或 applied'),
        ('proposedBy', 'S', '非空', '提出变更的构件'),
        ('targetDimension、operation', 'S', '非空', '目标维度；merge、append 或 replace'),
        ('payloadJson', 'S', 'JSON', '变更内容'),
        ('confidence、rationale', 'F、S', '非空', '置信度与理由'),
        ('evidenceId', 'S', '外键，可空', '依据的证据'),
        ('appliedVersion、appliedAt', 'I、T', '可空', '应用到的版本与时间'),
    ]),
    dic('d-plan', 'LearningPlan 学习计划', [
        ('id', 'S', '主键', '计划版本标识'),
        ('scope', 'S', '非空', 'workspace、workbench 或 goal'),
        ('status', 'S', '非空', 'active、paused、completed、superseded'),
        ('version', 'I', '默认 1', '版本号'),
        ('objective、rationale', 'S', '非空', '目标与总体理由'),
        ('constraintsJson', 'S', 'JSON', '学习约束：期限、可用时间等'),
        ('milestonesJson、stepsJson', 'S', 'JSON', '阶段与步骤'),
        ('evidenceJson、diagnosticReportJson', 'S', 'JSON', '采用的证据与诊断'),
        ('candidateResourcesJson', 'S', 'JSON', '推荐资料及定位'),
        ('knowledgeGraphSnapshotJson', 'S', 'JSON', '生成时的图谱快照；另存正文、修订记录与反馈'),
        ('constraintScoresJson', 'S', 'JSON', '先修、难度、证据等约束得分'),
        ('revisionCount', 'I', '默认 0', '在本版本内修改的次数'),
        ('nextStepId', 'S', '可空', '下一步'),
        ('previousPlanId', 'S', '外键，可空', '前一版本'),
    ]),
    dic('d-control', 'LearnerMemoryControl 记忆治理', [
        ('id', 'S', '主键', '记录标识'),
        ('memoryKey', 'S', '非空', '维度与规范化文本，截取前 80 个字符'),
        ('action', 'S', '非空', 'correct、downrank、freeze、delete、restore'),
        ('status', 'S', '非空', 'active 或 inactive，同一键至多一条 active'),
        ('originalText、correctedText', 'S', '非空', '原文与更正后的内容'),
        ('weightMultiplier', 'F', '默认 1', '权重系数，降权时默认 0.4'),
        ('reason、createdBy', 'S', '非空', '理由与操作者'),
    ]),
]

TRACE = [
    ('P-FR01 学习记录接收与去重', 'UC29', 'C-P1', 'LearningEvent、LearnerEvidence', '{fig:p_seq_collect}、{tab:families}'),
    ('P-FR02 证据判定与画像展示', 'UC19、UC29', 'C-P2、C-P3、C-P4', 'LearnerStateSignal、LearnerProfileEntity', '{alg:diag}、{alg:kt}、{fig:p_seq_portrait}'),
    ('P-FR03 画像与长期记忆治理', 'UC20', 'C-P4、C-P3', 'LearnerMemoryControl、SavedMemory', '{fig:p_seq_control}、{tab:controls}'),
    ('P-FR04 计划生成与证据复用', 'UC21、UC25', 'C-P5', 'LearningPlan、LearningRun', '{fig:p_seq_plan}、{fig:p_ad_path}、{alg:beam}'),
    ('P-FR05 计划执行、推荐入口与反馈', 'UC22', 'C-P6', 'LearningPlan、LearningEvent', '{fig:p_seq_step}、{alg:step}'),
    ('P-FR06 计划修订、冲突处理与回滚', 'UC23', 'C-P6', 'LearningPlan', '{fig:p_seq_rollback}、{fig:p_st_plan}'),
]

GAPS = [
    ('__group__', '安全'),
    ('※1 路由缺少登录与归属校验', '/learning 与 /mcl 两组路由只检查是否传入 workspaceId，没有挂载 requireAuth 和归属校验；工作台侧的 /studio、/flashcards 等四组相同。', '在路由注册处统一挂载，从请求中取 workspaceId 后调用 requireWorkspaceAccess。画像属于敏感数据，应最先处理。'),
    ('__group__', '判断的准确性'),
    ('※2 事件可能重复计入', '诊断只排除上一轮已采纳的事件。同一事件可能在 6 小时窗口内的第三轮再次被采纳，而此时先验已经包含它。', '在事件上记录处理它的诊断报告标识，已采纳的不再参与。'),
    ('※3 观察难以升级', '观察的置信度上限为 0.58，而治理升级的缺省阈值为 0.62，反复出现的观察按缺省设置无法升级。', '升级时按证据数量提高置信度，或把观察的升级阈值单列并设为低于 0.58。'),
    ('※4 约束得分为常量', '模型主导的计划中，除资料依据外，难度、负担等约束得分是固定值，不反映计划内容。', '用图谱约束路径的计算方法对生成的阶段重新评分；无法计算时不显示。'),
    ('__group__', '学生的控制'),
    ('※5 冻结的条目退出了使用', '需求规定冻结是锁定已确认的值并继续使用，当前上下文适配器把冻结项与删除项一起去掉。', '适配器只去掉删除项；冻结项以锁定的内容进入上下文，治理和诊断仍不得改写。'),
    ('※6 部分治理动作没有入口', '降权、冻结和恢复已有接口，但画像页的菜单只提供编辑、查看证据和删除。', '在同一菜单中补充这三项，并提供已删除条目的列表以便恢复。'),
    ('__group__', '计划的一致性'),
    ('※7 回滚目标未校验', '回滚只检查目标计划属于当前课程，没有检查它与当前计划是否属于同一版本链。', '沿 previousPlanId 查找，或比较目标标识，不属于同一计划时拒绝。'),
    ('※8 修改阶段会重置进度', '修改一个阶段后，步骤由阶段重新生成，已完成的步骤恢复为未开始。', '按阶段标识把原有状态带到新步骤；只有被修改的阶段需要重新确认。'),
    ('※9 多次写入不在同一事务', '保存新版本与回滚都要先改旧版本、再写目标版本，两步没有放在事务中，中途失败时可能没有 active 计划。', '两步放入同一事务。'),
    ('※10 并发归并', '应用变更时没有比较版本号，两个归并同时执行时后者可能覆盖前者。', '更新时加上“版本等于读取时的版本”的条件，不满足则重新读取后再归并。'),
    ('__group__', '可维护性'),
    ('※11 未使用的规划辅助类', 'GoalSkillMapperService、PlanMemoryService、StepEvidenceGroundingService、ResourcePlanningProfileService 已实现但没有被调用。', '其中 StepEvidenceGroundingService 可用于※4 的依据检查，其余确认不再需要后删除。'),
    ('※12 计划事件未归类', '事件族按类型前缀判定，learning_plan 前缀没有登记，步骤状态和反馈事件被标为 unknown。', '把该前缀登记为 planning 事件族，仍不触发诊断。'),
]

CH6 = [
    ('h1', '6  设计核对'),
    ('h2', '6.1  需求与设计的对应'),
    ('p', '{tab:p-trace}逐项列出功能需求由哪些构件和表实现，以及对应的设计说明。非功能需求的设计措施见{tab:p-quality}。'),
    ('table', 'p-trace', '功能需求追踪', ['功能需求', '用例', '构件', '主要数据表', '设计说明'], TRACE, [4.0, 2.0, 2.2, 4.0, 4.8], {'compact': True, 'size': 9, 'long': True}),
    ('h2', '6.2  设计补充'),
    ('p', '第 3–5 章描述的是已经实现的设计。对照需求逐项核对代码时，发现下列内容尚未达到要求，这里给出现状和补充设计，以“※”编号。'),
    ('table', 'p-gaps', '设计补充', ['项目', '现状', '补充设计'], GAPS, [3.8, 6.6, 6.4], {'compact': True, 'size': 9, 'long': True}),
    ('h2', '6.3  小结'),
    ('p', '本子系统的设计沿着“事实、判断、状态、计划”逐层推进：事件保存事实，诊断给出带置信度的判断，学习状态以版本方式归并判断，计划依据状态和课程证据安排学习。每一层都能追溯到上一层，学生也可以在任何一层提出更正。与工作台子系统的协作集中在五个接口上，双方可以各自修改内部实现，而不影响对方。'),
]
P7 = platform_component('4.7')
