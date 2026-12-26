"""Chapter 5 material: relation schemas, keys, deletion policy and dictionaries of all 50 tables."""

# relation schema: (table, 中文名, 编号, [attrs]); *PK*, #FK, rest plain, ellipsis summarised by hand
W_REL = [
    ('账户与资源', [
        ('User', '用户', 'D01', 'id*, username, email, password, bio, emailVerifiedAt, passwordChangedAt'),
        ('AuthToken', '验证令牌', '—', 'id*, userId#, type, tokenHash, expiresAt, consumedAt'),
        ('Workspace', '课程空间', 'D02', 'id*, userId#, name, description, major, aiTerminalConfig'),
        ('FileSystemObject', '资源节点', 'D03、D05', 'id*, workspaceId#, parentId#, ownerWorkbenchId#, name, nodeType, resourceType, scope, origin, path, storageKey, content, mimeType, size, tags, metadataJson'),
        ('WorkbenchNoteRevision', '笔记修订', 'D06', 'id*, workspaceId#, workbenchId#, fileObjectId#, revisionNumber, actionType, actor, baseContentHash, beforeContent, afterContent'),
        ('GeneratedResource', '生成记录', '—', 'id*, fileObjectId#, prompt, status'),
    ]),
    ('知识索引', [
        ('KnowledgeIndexJob', '资源处理任务', 'D07', 'id*, workspaceId#, fileObjectId#, status, extractor, chunkCount, errorMessage, startedAt, completedAt'),
        ('KnowledgeChunk', '知识片段', 'D08', 'id*, workspaceId#, fileObjectId#, chunkIndex, text, summary, metadataJson, tokenEstimate'),
        ('KnowledgeChunkTerm', '倒排词项', '—', 'chunkId*, term*, workspaceId, fileObjectId, termFrequency, fieldWeight'),
    ]),
    ('工作台与会话', [
        ('Workbench', '学习工作台', 'D09', 'id*, workspaceId#, learningGoalId#, name, title, description, stateJson, lastOpenedAt'),
        ('WorkbenchResource', '工作台资源绑定', 'D10', 'id*, workbenchId#, fileObjectId#, role, source, pinned, orderIndex'),
        ('Panel', '面板', 'D11', 'id*, workbenchId#, fileObjectId#, panelType, title, config, layoutInfo'),
        ('WorkbenchTableProperty', '列表属性', '—', 'id*, workspaceId#, name, type, source, visible, orderIndex, optionsJson'),
        ('WorkbenchTablePropertyValue', '列表属性值', '—', 'id*, workspaceId#, workbenchId#, propertyId#, valueJson'),
        ('ConversationSession', '课程会话', 'D12、D14–D18', 'id*, workspaceId#, workbenchId#, userId#, title, source, metadataJson'),
        ('ConversationMessage', '会话消息', 'D13、D18', 'id*, sessionId#, workspaceId#, workbenchId#, userId#, role, content, contentHash, metadataJson'),
        ('LearningRun', '运行', '—', 'id*, workspaceId#, workbenchId, goalId, intent, status, inputJson, resultJson, errorMessage'),
        ('LearningRunStep', '运行步骤', '—', 'id*, runId#, capability, status, inputJson, outputJson, errorMessage, startedAt, completedAt'),
    ]),
    ('制品与实践', [
        ('StudioArtifact', '生成制品', 'D19、D20', 'id*, workspaceId#, workbenchId#, fileObjectId#, artifactKey, templateId, templateVersion, status, title, structuredJson, renderedContent, sourceRefsJson, reviewJson, workflowTraceJson, parentArtifactId'),
        ('StudioRenderJob', '渲染任务', '—', 'id*, workspaceId#, workbenchId#, sourceFileObjectId#, outputFileObjectId#, artifactId, status, stage, progress, renderer, inputJson, outputJson, error'),
        ('FlashcardDeck', '卡片组', 'D41', 'id*, workspaceId#, workbenchId#, fileObjectId#, title, sourceRefsJson, settingsJson, generationRunId'),
        ('Flashcard', '记忆卡片', 'D23', 'id*, deckId#, workspaceId#, workbenchId#, front, back, concept, dueAt, stability, fsrsDifficulty, retrievability, state, reviewCount, lapseCount'),
        ('FlashcardReviewLog', '复习记录', 'D24', 'id*, cardId#, workspaceId#, rating, previousState, nextState, previousStability, nextStability, nextDueAt, reviewedAt'),
    ]),
    ('课程图谱（表名前缀 CourseKnowledge）', [
        ('CourseKnowledgeConcept', '课程概念', 'D26', 'id*, workspaceId#, conceptKey, title, description, aliasesJson, category, difficulty, status, evidenceJson, activationScore, lastActivatedAt'),
        ('CourseKnowledgeRelation', '概念关系', 'D27', 'id*, workspaceId#, fromConceptId#, toConceptId#, relationType, weight, confidence, source, evidenceJson'),
        ('CourseKnowledgeBinding', '概念来源绑定', 'D28', 'id*, workspaceId#, conceptId#, fileObjectId#, workbenchId#, goalId#, bindingType, targetType, targetId, role, strength'),
        ('CourseKnowledgeConceptTag', '概念标签', '—', 'id*, workspaceId#, conceptId#, label, normalizedLabel, state, rationale'),
        ('CourseKnowledgeExercise', '课程练习题', '—', 'id*, workspaceId#, fileObjectId#, exerciseKey, title, prompt, exerciseType, difficulty, answerJson, explanation, status'),
        ('CourseKnowledgeExerciseBinding', '练习与概念绑定', '—', 'id*, workspaceId#, exerciseId#, conceptId#, role, strength, confidence'),
        ('CourseKnowledgeMisconception', '常见误解', '—', 'id*, workspaceId#, conceptId#, misconceptionKey, title, repairHint, severity, confidence'),
        ('CourseKnowledgeActivation', '概念激活记录', '—', 'id*, workspaceId#, conceptId#, activationType, sourceType, sourceId, score, activatedAt'),
        ('CourseKnowledgeLearnerState', '概念学习状态', '—', 'id*, workspaceId#, conceptId#, stateScope, masteryEstimate, weaknessEstimate, readinessEstimate, sourceSignalIdsJson'),
        ('CourseKnowledgeGovernanceLog', '图谱治理日志', '—', 'id*, workspaceId#, action, targetType, targetId, beforeJson, afterJson, rationale'),
    ]),
]

P_REL = [
    ('学习事件', [
        ('LearningEvent', '学习事件', 'D29、D42', 'id*, workspaceId#, workbenchId#, goalId#, eventType, eventFamily, actor, objectType, objectId, sessionId, idempotencyKey, payloadJson, cognitiveSignalsJson, diagnosticFeaturesJson, qualityJson, confidence, observedAt'),
        ('LearningEventSchemaRegistry', '事件模式登记', '—', 'id*, workspaceId#, schemaKey, version, status, sourceFramework, eventFamiliesJson, schemaJson'),
        ('LearningEventSequencePattern', '事件序列模式', '—', 'id*, workspaceId#, workbenchId#, patternKey, patternType, eventIdsJson, windowStart, windowEnd, confidence'),
        ('LearningTrace', '学习轨迹摘要', '—', 'id*, workspaceId#, workbenchId#, goalId#, summary, masteryJson, nextActionsJson'),
    ]),
    ('学习状态', [
        ('LearnerStateCore', '学习状态', 'D34', 'id*, workspaceId#, userId#, scope, version, summary, governanceJson, currentPositionJson, lastEvidenceAt'),
        ('LearnerStateSignal', '状态信号', 'D34', 'id*, workspaceId#, learnerStateCoreId#, signalKey, layer, dimension, label, value, confidence, status, evidenceIdsJson, firstObservedAt, lastObservedAt'),
        ('LearnerObservation', '近期观察', 'D34', 'id*, workspaceId#, learnerStateCoreId#, observationKey, dimension, label, value, confidence, status, observedAt, expiresAt'),
        ('LearnerEvidence', '学习证据', 'D30', 'id*, workspaceId#, workbenchId#, evidenceType, sourceType, sourceId, actor, title, summary, payloadJson, confidence, observedAt'),
        ('LearnerStateTransition', '状态变更', '—', 'id*, workspaceId#, workbenchId#, learnerStateCoreId#, evidenceId#, status, proposedBy, targetDimension, operation, payloadJson, confidence, rationale, appliedVersion'),
        ('LearnerStateSnapshotVersion', '状态快照', 'D34', 'id*, workspaceId#, learnerStateCoreId#, version, snapshotJson, changedBy, changeReason, transitionIdsJson, evidenceIdsJson'),
    ]),
    ('画像与记忆', [
        ('LearnerProfileCandidate', '画像候选', 'D31', 'id*, workspaceId#, workbenchId#, candidateKey, dimension, type, title, description, polarity, status, confidence, evidenceIdsJson, sourcePipeline'),
        ('LearnerProfileEntity', '画像条目', 'D31', 'id*, workspaceId#, workbenchId#, entityKey, dimension, type, title, description, status, confidence, evidenceCount, evidenceIdsJson, recommendation, entityHash'),
        ('LearnerMemoryControl', '记忆治理', 'D33', 'id*, workspaceId#, workbenchId#, memoryKey, dimension, action, status, originalText, correctedText, reason, weightMultiplier, createdBy'),
        ('SavedMemory', '长期记忆', 'D32', 'id*, workspaceId#, workbenchId#, userId#, memoryKey, text, category, source, confidence, status, createdFromMessageId'),
        ('Profile', '用户偏好档案', '—', 'id*, userId#, workspaceId#, name, preferences'),
    ]),
    ('目标与计划', [
        ('LearningGoal', '学习目标', 'D35', 'id*, workspaceId#, title, goalText, skillsJson, weaknessesJson, mode, status'),
        ('LearningPlan', '学习计划', 'D36–D38', 'id*, workspaceId#, workbenchId#, goalId#, previousPlanId#, scope, status, version, objective, rationale, milestonesJson, stepsJson, evidenceJson, candidateResourcesJson, knowledgeGraphSnapshotJson, constraintScoresJson, revisionCount, nextStepId'),
    ]),
]


def relation_rows(groups):
    rows = []
    for g, tables in groups:
        rows.append(('__group__', g))
        for t, cn, d, attrs in tables:
            out = []
            for a in attrs.split(', '):
                if a.endswith('*'):
                    out.append(f'**{a[:-1]}**')
                elif a.endswith('#'):
                    out.append(a[:-1] + '#')
                else:
                    out.append(a)
            rows.append((t, cn + ('' if d == '—' else f'\n{d}'), '，'.join(out)))
    return rows


CONVENTIONS = [
    ('h2', '5.1  设计约定'),
    ('p', '数据库的逻辑设计由两人按同一套约定完成，全库共 50 张表，其中工作台子系统 33 张、规划子系统 17 张。'),
    ('ul', [
        '**主键**　统一为字符串 id，由应用生成，不含业务含义。倒排词项表是例外，以片段标识与词项作为联合主键。',
        '**归属**　业务表都含 workspaceId。它由父对象也能推出，属于有意的冗余，换来的好处是每个查询都能直接按课程过滤，访问控制不依赖连接。',
        '**业务唯一键**　用于防止重复写入，例如资源路径、概念键、事件的幂等键，并发时由数据库保证唯一。',
        '**JSON 列**　以 Json 结尾的列保存整体读写、结构随类型变化的内容。需要筛选、排序或连接的属性一律单独成列。',
        '**时间**　createdAt 与 updatedAt 由系统维护；observedAt、reviewedAt 等记录业务发生的时间，两者可以不同。',
        '**状态**　状态列为字符串，允许的取值由服务代码规定，见第 4 章各状态图。',
    ]),
    ('p', '关系模式用下列写法表示：**加粗**的属性是主键，带“#”的属性是外键。createdAt、updatedAt 和少量次要属性省略，完整定义见 schema.prisma。'),
]

NORMAL = [
    ('p', '**范式分析**　除 JSON 列外，各表的非主属性完全依赖于主键且不存在传递依赖，满足第三范式。有意保留的冗余有三类：workspaceId 等归属键，如上所述；{red}；快照类数据（{snap}），保存的是当时的内容，不随来源改变，不属于更新异常。'),
]


def normal_form(red, snap):
    return ('p', NORMAL[0][1].replace('{red}', red).replace('{snap}', snap))


DELETE = [
    ('Cascade 级联', '从属记录离开父对象就没有意义', 'AuthToken → User；Flashcard → FlashcardDeck；ConversationMessage → ConversationSession；图谱各表 → CourseKnowledgeConcept；状态信号、观察和快照 → LearnerStateCore'),
    ('SetNull 置空', '父对象删除后记录仍有价值', 'StudioArtifact → Workbench、FileSystemObject；ConversationSession → Workbench；LearnerStateTransition → LearnerEvidence'),
    ('由服务显式删除', '跨多个分支、需要按顺序处理', '删除课程空间、工作台和资源时，由服务在一个事务中按“先子后父”的顺序删除；LearningPlan 的 previousPlanId 先置空再删除'),
]


def delete_table():
    return ('table', 'delete', '外键的删除策略', ['策略', '适用情况', '主要外键'], DELETE, [3.0, 5.0, 8.8], {'compact': True, 'size': 9})


def dic(key, title, rows):
    return ('table', key, title, ['字段', '类型', '约束', '说明'], rows, [4.2, 1.6, 4.3, 6.7], {'compact': True, 'size': 9})
