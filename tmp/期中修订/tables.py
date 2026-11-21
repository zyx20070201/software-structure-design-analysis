"""Persistent tables for both subsystems.

Each table: (中文名, logical, fields). logical=True means the structure is required by the
specification but is currently carried inside JSON columns of an existing table.
Field: (keys, name, type, description). '※' in a type marks a field added by this specification.
"""

T = {}


def table(name, cn, fields, logical=False, carrier=''):
    T[name] = dict(cn=cn, logical=logical, fields=fields, carrier=carrier)


# ---------------------------------------------------------------- workbench side
table('User', '用户', [
    ('PK', 'id', 'String', '用户标识，UUID'),
    ('UQ', 'username', 'String', '登录名，全局唯一'),
    ('UQ', 'email', 'String?', '邮箱，可空；非空时唯一'),
    ('', 'password', 'String', '口令散列值，不保存明文'),
    ('', 'emailVerifiedAt', 'DateTime?', '邮箱验证时间'),
    ('', 'createdAt', 'DateTime', '注册时间'),
])
table('Workspace', '课程空间', [
    ('PK', 'id', 'String', '课程空间标识'),
    ('FK', 'userId', 'String', '所属用户，引用 User.id'),
    ('', 'name', 'String', '课程名称，不能为空'),
    ('', 'description', 'String?', '课程描述'),
    ('', 'major', 'String?', '专业或方向'),
    ('', 'archivedAt', 'DateTime? ※', '归档时间；为空表示正常使用'),
    ('', 'createdAt', 'DateTime', '创建时间'),
])
table('FileSystemObject', '资源节点', [
    ('PK', 'id', 'String', '资源节点标识，移动与重命名时不变'),
    ('FK,UQ', 'workspaceId', 'String', '所属课程空间；与 path 组成唯一键'),
    ('FK', 'parentId', 'String?', '父文件夹，引用本表；为空表示位于根目录'),
    ('FK', 'ownerWorkbenchId', 'String?', '仅属于某工作台的私有资源，引用 Workbench.id'),
    ('UQ', 'path', 'String', '课程内的目录路径'),
    ('', 'name', 'String', '显示名称'),
    ('', 'nodeType', 'String', 'file 或 folder，区分学习资源与文件夹'),
    ('', 'resourceType', 'String', 'source、note、generated、artifact 等资源类别'),
    ('', 'origin', 'String', '来源：upload、web、ai、user 等'),
    ('', 'storageKey', 'String?', '二进制原件的存储键'),
    ('', 'metadataJson', 'String', '原始地址、内容指纹、处理状态等元数据'),
])
table('ResourceRevision', '资源修订', [
    ('PK', 'revisionId', 'String', '修订标识'),
    ('FK', 'fileObjectId', 'String', '所属学习资源'),
    ('', 'contentHash', 'String', '该修订的内容指纹'),
    ('', 'createdAt', 'DateTime', '修订形成时间'),
    ('', 'available', 'Boolean', '历史正文是否仍可读取'),
], logical=True, carrier='FileSystemObject.metadataJson')
table('KnowledgeIndexJob', '资源处理任务', [
    ('PK', 'id', 'String', '处理任务标识'),
    ('FK', 'workspaceId', 'String', '所属课程空间'),
    ('FK', 'fileObjectId', 'String', '处理目标资源'),
    ('FK', 'revisionId', 'String ※', '固定的目标修订，发布前据此复核'),
    ('', 'status', 'String', 'pending、running、completed、partial、failed、cancelled'),
    ('', 'extractor', 'String?', '使用的解析器'),
    ('', 'errorMessage', 'String?', '失败阶段与原因'),
    ('', 'chunkCount', 'Int', '已生成的片段数'),
    ('', 'startedAt', 'DateTime?', '开始时间'),
    ('', 'completedAt', 'DateTime?', '结束时间'),
])
table('KnowledgeChunk', '知识片段', [
    ('PK', 'id', 'String', '片段标识'),
    ('FK,UQ', 'fileObjectId', 'String', '来源资源；与 chunkIndex 组成唯一键'),
    ('UQ', 'chunkIndex', 'Int', '片段在资源中的序号'),
    ('FK', 'workspaceId', 'String', '所属课程空间，检索时限定范围'),
    ('', 'text', 'String', '片段正文'),
    ('', 'summary', 'String?', '片段摘要'),
    ('', 'metadataJson', 'String', '页码、段落或时码等来源定位及修订指纹'),
    ('', 'tokenEstimate', 'Int', '估计长度，用于控制上下文预算'),
])
table('Workbench', '学习工作台', [
    ('PK', 'id', 'String', '工作台标识'),
    ('FK', 'workspaceId', 'String', '所属课程空间'),
    ('', 'name', 'String', '任务名称'),
    ('', 'description', 'String', '任务描述'),
    ('', 'layout', 'String?', '整体布局配置（JSON）'),
    ('', 'stateJson', 'String?', '最近一次保存的现场状态'),
    ('', 'lastOpenedAt', 'DateTime?', '最近打开时间'),
])
table('WorkbenchResource', '资源绑定', [
    ('PK', 'id', 'String', '绑定标识'),
    ('FK,UQ', 'workbenchId', 'String', '所属工作台'),
    ('FK,UQ', 'fileObjectId', 'String', '引用的课程资源'),
    ('UQ', 'role', 'String', '资源在现场中的角色；三列联合唯一'),
    ('', 'source', 'String', 'shared、copied、generated 等引用方式'),
    ('', 'pinned', 'Boolean', '是否置顶'),
    ('', 'orderIndex', 'Int', '显示顺序'),
])
table('Panel', '面板', [
    ('PK', 'id', 'String', '面板标识'),
    ('FK', 'workbenchId', 'String', '所属工作台'),
    ('FK', 'fileObjectId', 'String?', '展示的资源，助手等面板可为空'),
    ('', 'panelType', 'String', '预览、笔记、代码、助手等面板类型'),
    ('', 'layoutInfo', 'String?', '位置、尺寸与显示状态（面板布局值）'),
    ('', 'config', 'String?', '面板专属配置'),
])
table('ConversationSession', '课程会话', [
    ('PK', 'id', 'String', '会话标识'),
    ('FK', 'workspaceId', 'String', '所属课程空间'),
    ('FK', 'workbenchId', 'String?', '关联的工作台；删除工作台时置空'),
    ('FK', 'userId', 'String', '会话所属用户'),
    ('', 'title', 'String', '会话标题'),
    ('', 'source', 'String', '会话入口'),
    ('', 'metadataJson', 'String', '会话元数据，含智能体任务检查点'),
])
table('ConversationMessage', '会话消息', [
    ('PK', 'id', 'String', '消息标识'),
    ('FK,UQ', 'sessionId', 'String', '所属会话；与 contentHash 组成唯一键'),
    ('UQ', 'contentHash', 'String', '内容摘要，防止重复写入同一消息'),
    ('', 'role', 'String', 'user、assistant 或 tool'),
    ('', 'content', 'String', '消息正文'),
    ('', 'metadataJson', 'String', '证据引用、资料范围与降级提示'),
    ('', 'createdAt', 'DateTime', '消息时间'),
])
table('AgentTask', '智能体任务', [
    ('PK', 'checkpointThreadId', 'String', '任务检查点标识'),
    ('FK', 'sessionId', 'String', '承载任务的会话'),
    ('', 'workspaceId', 'String', '任务所属课程'),
    ('', 'contextControl', 'JSON', '冻结的资料范围（V02）'),
    ('', 'stepCount', 'Int', '已执行步数'),
    ('', 'maxSteps', 'Int', '步数预算上限'),
    ('', 'stopReason', 'String?', '结束原因'),
    ('', 'finalReply', 'String?', '最终交付说明'),
], logical=True, carrier='ConversationSession.metadataJson')
table('ActionProposal', '动作提议', [
    ('PK', 'id', 'String', '动作标识'),
    ('FK', 'taskId', 'String', '所属任务'),
    ('', 'tool', 'String', '拟调用的写入能力'),
    ('', 'inputJson', 'JSON', '目标对象与拟写入内容'),
    ('', 'inputDigest', 'String ※', '内容指纹，批准时核对'),
    ('', 'risk', 'String', '影响范围与风险等级'),
    ('', 'createdAt', 'DateTime', '提议时间'),
], logical=True, carrier='ConversationSession.metadataJson')
table('ApprovalDecision', '审批决定', [
    ('PK,FK', 'actionId', 'String', '被决定的动作，一个动作至多一个决定'),
    ('', 'decision', 'String', 'approve 或 reject'),
    ('FK', 'decidedBy', 'String', '作出决定的用户'),
    ('', 'objectDigest', 'String', '决定时看到的对象摘要'),
    ('', 'decidedAt', 'DateTime', '决定时间'),
], logical=True, carrier='ConversationSession.metadataJson')
table('ToolCallRecord', '执行记录', [
    ('PK', 'id', 'String', '执行标识'),
    ('FK', 'taskId', 'String', '所属任务'),
    ('FK,UQ', 'actionId', 'String?', '对应的获批动作，读取类调用为空；非空时唯一'),
    ('', 'tool', 'String', '调用的能力'),
    ('', 'status', 'String', 'success、failed、skipped'),
    ('', 'artifactRefs', 'JSON', '真实产生的资源或制品引用'),
    ('', 'finishedAt', 'DateTime', '完成时间'),
], logical=True, carrier='ConversationSession.metadataJson')
table('EvidenceItem', '证据条目', [
    ('PK', 'id', 'String', '证据条目标识'),
    ('FK', 'setId', 'String', '所属证据集合（任务或问答轮次）'),
    ('', 'kind', 'String', '证据类别'),
    ('', 'source', 'String', '来源定位（资源、修订、页段或时码）'),
    ('', 'summary', 'String', '支持片段摘要'),
    ('', 'score', 'Float?', '相关度'),
], logical=True, carrier='ConversationSession.metadataJson / ConversationMessage.metadataJson')
table('StudioArtifact', '生成制品版本', [
    ('PK', 'id', 'String', '版本标识（一行即一个制品版本）'),
    ('FK,UQ', 'workspaceId', 'String', '所属课程；与 artifactKey 组成唯一键'),
    ('UQ', 'artifactKey', 'String', '制品业务键'),
    ('FK', 'parentArtifactId', 'String?', '前一版本，引用本表；首版为空'),
    ('FK', 'workbenchId', 'String?', '生成时所在工作台'),
    ('FK', 'fileObjectId', 'String?', '目录中的文件载体，删除后置空'),
    ('', 'templateId', 'String', '制品类型模板'),
    ('', 'status', 'String', 'ready、pending_render、failed 等'),
    ('', 'structuredJson', 'String', '校验后的结构化内容'),
    ('', 'renderedContent', 'String', '渲染结果'),
    ('', 'sourceRefsJson', 'String', '引用的证据与来源定位'),
    ('', 'reviewJson', 'String', '质量审查结果与提示'),
    ('', 'metadataJson', 'String', '确认的生成规格（V03）'),
])
table('FlashcardDeck', '卡片组', [
    ('PK', 'id', 'String', '卡片组标识'),
    ('FK', 'workspaceId', 'String', '所属课程空间'),
    ('FK', 'workbenchId', 'String?', '关联工作台'),
    ('FK', 'fileObjectId', 'String?', '目录中的文件载体'),
    ('', 'title', 'String', '标题'),
    ('', 'sourceRefsJson', 'String', '生成来源（制品版本与资料定位）'),
    ('', 'settingsJson', 'String', '复习设置'),
])
table('Flashcard', '记忆卡片', [
    ('PK', 'id', 'String', '卡片标识'),
    ('FK', 'deckId', 'String', '所属卡片组，组删除时级联删除'),
    ('', 'front', 'String', '问题面'),
    ('', 'back', 'String', '答案面'),
    ('', 'explanation', 'String', '解释'),
    ('', 'state', 'String', 'new、learning、review 等复习状态'),
    ('', 'dueAt', 'DateTime', '下次复习时间'),
])
table('FlashcardReviewLog', '卡片复习记录', [
    ('PK', 'id', 'String', '复习记录标识'),
    ('FK', 'cardId', 'String', '被复习的卡片'),
    ('', 'rating', 'String', '学生提交的掌握评价'),
    ('', 'previousState', 'String', '复习前状态'),
    ('', 'nextState', 'String', '复习后状态'),
    ('', 'reviewedAt', 'DateTime', '复习时间'),
])
table('QuizAttempt', '练习作答', [
    ('PK', 'submissionId', 'String', '提交标识，网络重试时复用'),
    ('FK', 'artifactId', 'String', '所用练习版本，引用 StudioArtifact.id'),
    ('', 'answersJson', 'JSON', '逐题答案（题目作答项）'),
    ('', 'gradingJson', 'JSON', '判定、解析与评阅限制'),
    ('', 'submittedAt', 'DateTime', '提交时间'),
], logical=True, carrier='LearningEvent.payloadJson')
table('CodeRun', '代码运行', [
    ('PK', 'runId', 'String', '运行标识'),
    ('FK', 'artifactId', 'String', '所用代码实验版本'),
    ('', 'codeDigest', 'String', '提交代码的指纹'),
    ('', 'inputJson', 'JSON', '输入与测试用例'),
    ('', 'resultJson', 'JSON', '编译、输出、用例结果与超时状态'),
    ('', 'executedAt', 'DateTime', '执行时间'),
], logical=True, carrier='LearningEvent.payloadJson')
table('LearningEvent', '学习事件', [
    ('PK', 'id', 'String', '事件标识'),
    ('FK', 'workspaceId', 'String', '所属课程空间'),
    ('FK', 'workbenchId', 'String?', '发生时所在工作台'),
    ('FK', 'goalId', 'String?', '关联的学习目标'),
    ('UQ', 'idempotencyKey', 'String?', '幂等键（来源类型 + 原记录标识），非空时唯一'),
    ('', 'eventType', 'String', '作答、卡片复习、代码运行、步骤反馈等'),
    ('', 'objectType', 'String?', '来源对象类型'),
    ('', 'objectId', 'String?', '来源对象标识（提交、复习记录、运行或反馈）'),
    ('', 'payloadJson', 'String', '对象版本与实际结果'),
    ('', 'observedAt', 'DateTime', '发生时间'),
])
table('CourseKnowledgeConcept', '课程概念', [
    ('PK', 'id', 'String', '概念标识'),
    ('FK,UQ', 'workspaceId', 'String', '所属课程；与 conceptKey 组成唯一键'),
    ('UQ', 'conceptKey', 'String', '规范化概念键'),
    ('', 'title', 'String', '概念名称'),
    ('', 'aliasesJson', 'String', '别名列表'),
    ('', 'status', 'String', 'active、candidate 等'),
    ('', 'evidenceJson', 'String', '形成该概念的依据摘要'),
])
table('CourseKnowledgeConceptTag', '概念标签', [
    ('PK', 'id', 'String', '标签标识'),
    ('FK,UQ', 'conceptId', 'String', '所属概念'),
    ('UQ', 'normalizedLabel', 'String', '规范化标签；与概念、课程联合唯一'),
    ('', 'label', 'String', '显示文字'),
    ('', 'state', 'String', 'candidate 或 confirmed'),
])
table('CourseKnowledgeRelation', '概念关系', [
    ('PK', 'id', 'String', '关系标识'),
    ('FK,UQ', 'fromConceptId', 'String', '起点概念（先修关系中为前置概念）'),
    ('FK,UQ', 'toConceptId', 'String', '终点概念（先修关系中为后继概念）'),
    ('UQ', 'relationType', 'String', 'prerequisite、related 等；与课程、起终点联合唯一'),
    ('', 'confidence', 'Float', '置信度'),
    ('', 'evidenceJson', 'String', '支持依据，待核查标记'),
])
table('CourseKnowledgeBinding', '概念来源绑定', [
    ('PK', 'id', 'String', '绑定标识'),
    ('FK,UQ', 'conceptId', 'String', '被支持的概念'),
    ('UQ', 'targetType', 'String', '来源对象类型'),
    ('UQ', 'targetId', 'String', '来源对象标识；与 role 等联合唯一'),
    ('UQ', 'role', 'String', '支持角色'),
    ('FK', 'fileObjectId', 'String?', '文件型来源，资源删除后置空'),
    ('', 'evidenceJson', 'String', '来源定位与失效原因'),
])
table('ServiceCapability', '服务能力', [
    ('PK', 'capabilityKey', 'String', '能力标识（模型、检索、媒体、渲染、执行）'),
    ('', 'provider', 'String', '提供方与配置引用'),
    ('', 'status', 'String', 'available、degraded、unavailable'),
    ('', 'diagnosis', 'String', '最近一次检查结果'),
    ('', 'checkedAt', 'DateTime', '检查时间'),
], logical=True, carrier='部署配置与健康检查')
table('BackupSnapshot', '备份快照', [
    ('PK', 'snapshotId', 'String', '快照标识'),
    ('', 'createdAt', 'DateTime', '快照时间'),
    ('', 'scope', 'String', '备份范围'),
    ('', 'integrity', 'String', '完整性核验结果；仅 verified 可用于恢复'),
    ('', 'location', 'String', '保存位置'),
], logical=True, carrier='备份清单文件')
table('BackupManifestItem', '备份清单项', [
    ('PK,FK', 'snapshotId', 'String', '所属快照'),
    ('PK', 'objectKey', 'String', '在线对象键；与 snapshotId 组成主键'),
    ('', 'objectType', 'String', '业务数据、上传文件或生成资源'),
    ('', 'relativePath', 'String', '快照内相对位置'),
    ('', 'digest', 'String', '版本与内容指纹'),
], logical=True, carrier='备份清单文件')

# ---------------------------------------------------------------- profile & planning side
table('LearningRecordReceipt', '学习记录接收回执', [
    ('PK', 'id', 'String', '回执标识'),
    ('UQ', 'workspaceId', 'String', '课程；与来源类型、原记录标识组成唯一键'),
    ('UQ', 'sourceType', 'String', '作答、卡片复习、代码运行、步骤反馈'),
    ('UQ', 'sourceRecordId', 'String', '发送方的原记录标识'),
    ('FK', 'eventId', 'String', '对应的已保存学习事件'),
    ('', 'status', 'String', 'received、judged、profile_updated、retry_pending'),
    ('', 'evidenceResult', 'String', '证据判定结果：可诊断、仅留存或待核查'),
    ('', 'attempts', 'Int', '处理尝试次数'),
    ('', 'lastError', 'String?', '最近失败原因'),
    ('', 'updatedAt', 'DateTime', '最近处理时间'),
], logical=True, carrier='LearningEvent 幂等键与 LearnerEvidence 来源字段')
table('LearnerEvidence', '学习者证据', [
    ('PK', 'id', 'String', '证据标识'),
    ('FK', 'workspaceId', 'String', '所属课程'),
    ('FK', 'workbenchId', 'String?', '产生证据的工作台'),
    ('', 'evidenceType', 'String', '作答表现、显式输入、对话反馈等'),
    ('', 'sourceType', 'String', '来源类型，与 sourceId 一起解释来源'),
    ('', 'sourceId', 'String?', '来源记录标识（多为学习事件）'),
    ('', 'summary', 'String', '证据摘要'),
    ('', 'confidence', 'Float', '置信度'),
    ('', 'observedAt', 'DateTime', '证据发生时间'),
])
table('LearnerStateCore', '课程学习状态', [
    ('PK', 'id', 'String', '状态标识'),
    ('FK,UQ', 'workspaceId', 'String', '所属课程；与 scope 组成唯一键'),
    ('UQ', 'scope', 'String', '状态作用域'),
    ('FK', 'userId', 'String', '所属学生'),
    ('', 'version', 'Int', '当前快照版本号'),
    ('', 'summary', 'String', '近期目标与困难摘要'),
    ('', 'governanceJson', 'String', '应用的治理控制'),
    ('', 'lastEvidenceAt', 'DateTime?', '最近一次有效更新所依据的证据时间'),
])
table('LearnerStateSnapshotVersion', '状态历史快照', [
    ('PK', 'id', 'String', '快照标识'),
    ('FK,UQ', 'learnerStateCoreId', 'String', '所属学习状态；与 version 组成唯一键'),
    ('UQ', 'version', 'Int', '快照版本号，单调递增'),
    ('', 'snapshotJson', 'String', '当时的完整状态'),
    ('', 'changeReason', 'String', '变化原因'),
    ('', 'evidenceIdsJson', 'String', '引用的证据'),
    ('', 'createdAt', 'DateTime', '形成时间'),
])
table('LearnerObservation', '状态观察项', [
    ('PK', 'id', 'String', '观察项标识'),
    ('FK,UQ', 'learnerStateCoreId', 'String', '所属学习状态；与 observationKey 组成唯一键'),
    ('UQ', 'observationKey', 'String', '观察项键'),
    ('', 'dimension', 'String', '维度：目标、困难、偏好等'),
    ('', 'value', 'String', '观察值'),
    ('', 'confidence', 'Float', '置信度'),
    ('', 'evidenceIdsJson', 'String', '支持证据'),
    ('', 'expiresAt', 'DateTime?', '近期判断的失效时间'),
])
table('LearnerProfileCandidate', '画像候选条目', [
    ('PK', 'id', 'String', '候选标识'),
    ('FK,UQ', 'workspaceId', 'String', '所属课程；与 candidateKey 组成唯一键'),
    ('UQ', 'candidateKey', 'String', '候选语义键'),
    ('', 'dimension', 'String', '画像维度'),
    ('', 'title', 'String', '判断内容'),
    ('', 'status', 'String', 'candidate、promoted、rejected'),
    ('', 'confidence', 'Float', '置信度'),
    ('', 'evidenceIdsJson', 'String', '支持证据'),
])
table('LearnerProfileEntity', '稳定画像条目', [
    ('PK', 'id', 'String', '条目标识'),
    ('FK,UQ', 'workspaceId', 'String', '所属课程；与 entityKey 组成唯一键'),
    ('UQ', 'entityKey', 'String', '条目语义键，治理记录按此定位'),
    ('', 'dimension', 'String', '画像维度'),
    ('', 'title', 'String', '判断内容'),
    ('', 'status', 'String', 'active、frozen、disabled'),
    ('', 'confidence', 'Float', '置信度'),
    ('', 'evidenceCount', 'Int', '有效证据数，稳定推断至少为 1'),
    ('', 'candidateKeysJson', 'String', '来源候选键'),
])
table('SavedMemory', '长期记忆', [
    ('PK', 'id', 'String', '记忆标识'),
    ('FK,UQ', 'workspaceId', 'String', '所属课程；与 memoryKey 组成唯一键'),
    ('UQ', 'memoryKey', 'String', '记忆键'),
    ('FK', 'userId', 'String', '所属学生'),
    ('', 'text', 'String', '学生要求记住的内容'),
    ('', 'category', 'String', '目标、偏好或约束'),
    ('', 'source', 'String', '固定为显式用户请求'),
    ('', 'status', 'String', 'active、disabled'),
])
table('LearnerMemoryControl', '记忆治理记录', [
    ('PK', 'id', 'String', '治理记录标识'),
    ('FK', 'workspaceId', 'String', '所属课程'),
    ('', 'targetKind', 'String ※', '目标类别：画像条目或长期记忆'),
    ('', 'memoryKey', 'String', '目标语义键；目标删除后仍保留'),
    ('', 'action', 'String', 'correct、freeze、disable、delete'),
    ('', 'status', 'String', '控制是否生效'),
    ('', 'correctedText', 'String', '纠正后的内容'),
    ('', 'reason', 'String', '原因'),
    ('', 'createdAt', 'DateTime', '生效时间'),
])
table('LearningGoal', '学习计划（计划族）', [
    ('PK', 'id', 'String', '计划族标识'),
    ('FK', 'workspaceId', 'String', '所属课程'),
    ('', 'title', 'String', '学习目标标题'),
    ('', 'goalText', 'String', '目标描述'),
    ('FK', 'currentPlanId', 'String? ※', '当前有效版本，引用 LearningPlan.id'),
    ('', 'status', 'String', 'active、archived'),
])
table('LearningPlan', '计划版本', [
    ('PK', 'id', 'String', '版本标识'),
    ('FK', 'goalId', 'String?', '所属计划族'),
    ('FK', 'workspaceId', 'String', '所属课程'),
    ('FK', 'previousPlanId', 'String?', '前一版本，引用本表；同族且无环'),
    ('FK', 'workbenchId', 'String?', '推荐的学习现场'),
    ('', 'version', 'Int', '版本号'),
    ('', 'status', 'String', 'candidate、active、superseded'),
    ('', 'objective', 'String', '本版目标'),
    ('', 'constraintsJson', 'String', '学习约束（V05）'),
    ('', 'stepsJson', 'String', '阶段与步骤'),
    ('', 'evidenceJson', 'String', '采用的课程证据与缺口'),
    ('', 'reflectionHistoryJson', 'String', '步骤反馈历史'),
])
table('PlanStep', '计划步骤', [
    ('PK', 'planId', 'String', '所属版本'),
    ('PK', 'stepKey', 'String', '步骤键；与 planId 组成主键'),
    ('', 'order', 'Int', '顺序'),
    ('', 'conceptKeys', 'JSON', '目标概念'),
    ('', 'resourceRefs', 'JSON', '推荐资源、制品或工作台'),
    ('', 'estimatedMinutes', 'Int', '预计耗时'),
    ('', 'doneCriteria', 'String', '完成条件'),
], logical=True, carrier='LearningPlan.stepsJson')
table('StepFeedback', '步骤反馈', [
    ('PK', 'feedbackId', 'String', '反馈标识（提交标识）'),
    ('FK', 'planId', 'String', '反馈发生时的版本'),
    ('FK', 'stepKey', 'String', '反馈发生时的步骤'),
    ('', 'status', 'String', 'in_progress、blocked、done、skipped'),
    ('', 'note', 'String', '学生说明'),
    ('', 'submittedAt', 'DateTime', '提交时间'),
], logical=True, carrier='LearningPlan.reflectionHistoryJson')


def er_fields(name, only=None, brief=False):
    """Fields for the ER diagram: (keys, name, type)."""
    rows = [(k, n, t.replace(' ※', '※')) for k, n, t, _ in T[name]['fields']]
    if only:
        rows = [r for r in rows if r[1] in only]
    if brief:
        rows = [r for r in rows if r[0]]
    return rows
