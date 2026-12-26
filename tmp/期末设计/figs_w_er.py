"""Logical data model of the workbench subsystem, one figure per table group."""
from lib import ER, place


def account():
    d = ER()
    d.t('User', '用户', ['PK id String', 'UK username String', 'UK email String?', '- password String', '- createdAt DateTime'], key='u')
    d.t('AuthToken', '一次性令牌（预留）', ['PK id String', 'FK userId String', 'UK tokenHash String', '- type String', '- expiresAt DateTime', '- consumedAt DateTime?'], key='t')
    d.t('Workspace', '课程空间', ['PK id String', 'FK userId String', '- name String', '- description String?', '- major String?'], key='w')
    d.t('FileSystemObject', '资源节点', ['PK id String', 'FK workspaceId String', 'FK parentId String?', 'FK ownerWorkbenchId String?', 'UK (workspaceId, path)', '- nodeType / resourceType', '- scope / origin String', '- storageKey String?', '- metadataJson Json'], key='f')
    d.t('WorkbenchNoteRevision', '笔记修订', ['PK id String', 'FK fileObjectId String', 'FK workbenchId String?', 'UK (fileObjectId, revisionNumber)', '- actionType / actor String', '- baseContentHash String?', '- beforeHash / afterHash String', '- afterContent String'], key='r')
    d.t('GeneratedResource', '生成资源登记', ['PK id String', 'FK fileObjectId String?', '- prompt String?', '- status String'], key='g')
    place(d, [['t', 'u', 'w'], ['r', 'f', 'g']], gap=64)
    d.link('u', 't', 'one', 'zero_many', sides=('l', 'r'), fr=(.5, None), label='签发')
    d.link('u', 'w', 'one', 'zero_many', sides=('r', 'l'), fr=(.5, None), label='拥有')
    d.link('w', 'f', 'one', 'zero_many', sides=('b', 't'), fr=(.4, .75), label='包含')
    d.link('f', 'r', 'one', 'zero_many', sides=('l', 'r'), fr=(.45, None), label='留有')
    d.link('f', 'g', 'zero_one', 'zero_many', sides=('r', 'l'), fr=(None, .5), label='登记')
    n = d.nodes['f']
    d.link('f', 'f', 'zero_one', 'zero_many', sides=('t', 't'), fr=(.12, .42), via=[(n.x + .12 * n.w, n.y - 32), (n.x + .42 * n.w, n.y - 32)], label='父节点', label_at=(n.x + .27 * n.w, n.y - 42))
    d.legend()
    return d.render('w_er_account')


def knowledge():
    d = ER()
    d.t('FileSystemObject', '资源节点', ['PK id String', 'FK workspaceId String', '- storageKey String?', '- metadataJson Json'], key='f')
    d.t('KnowledgeIndexJob', '索引任务', ['PK id String', 'FK workspaceId String', 'FK fileObjectId String', '- status String', '- extractor String?', '- chunkCount Int', '- errorMessage Json?', '- startedAt / completedAt'], key='j')
    d.t('KnowledgeChunk', '知识片段', ['PK id String', 'FK workspaceId String', 'FK fileObjectId String', 'UK (fileObjectId, chunkIndex)', '- text / summary String', '- metadataJson Json', '- tokenEstimate Int'], key='c')
    d.t('KnowledgeChunkTerm', '倒排词项', ['PK (chunkId, term)', '- chunkId String', '- workspaceId String', '- fileObjectId String', '- termFrequency Int', '- fieldWeight Float'], key='t')
    d.t('Qdrant 向量点', 'workspace_knowledge_chunks', ['PK id UUID', '- vector Float[1024]', '- payload.chunkId', '- payload.workspaceId', '- payload.fileObjectId'], logical=True, key='q')
    place(d, [['j', 'f'], ['t', 'c', 'q']], gap=60)
    d.link('f', 'j', 'one', 'zero_many', sides=('l', 'r'), fr=(.5, None), label='处理')
    d.link('f', 'c', 'one', 'zero_many', sides=('b', 't'), fr=(.25, .8), label='切分为')
    d.link('c', 't', 'one', 'zero_many', sides=('l', 'r'), fr=(.5, None), label='建立词项', dashed=True)
    d.link('c', 'q', 'one', 'zero_one', sides=('r', 'l'), fr=(.5, None), label='对应', dashed=True)
    d.legend()
    return d.render('w_er_knowledge')


def workbench():
    d = ER()
    d.t('Workspace', '课程空间', ['PK id String', '- name String'], key='w')
    d.t('Workbench', '学习工作台', ['PK id String', 'FK workspaceId String', 'FK learningGoalId String?', '- name / title String', '- rootPath String?', '- stateJson Json?', '- lastOpenedAt DateTime?'], key='b')
    d.t('WorkbenchResource', '资源绑定', ['PK id String', 'FK workbenchId String', 'FK fileObjectId String', 'UK (workbenchId, fileObjectId, role)', '- pinned Boolean', '- orderIndex Int'], key='r')
    d.t('WorkbenchTableProperty', '自定义列', ['PK id String', 'FK workspaceId String', 'UK (workspaceId, name)', '- type / source String', '- optionsJson Json'], key='p')
    d.t('WorkbenchTablePropertyValue', '列取值', ['PK id String', 'FK workbenchId String', 'FK propertyId String', 'UK (workbenchId, propertyId)', '- valueJson Json'], key='v')
    d.t('ConversationSession', '会话', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', 'FK userId String', '- title / source String', '- metadataJson Json'], key='s')
    d.t('ConversationMessage', '消息', ['PK id String', 'FK sessionId String', 'UK (sessionId, contentHash)', '- role String', '- content String', '- metadataJson Json'], key='m')
    d.t('FileSystemObject', '资源节点', ['PK id String', '- name / path String'], key='f')
    place(d, [['p', 'w', 'f'], ['v', 'b', 'r'], ['s', 'm']], gap=56)
    d.nodes['s'].x = d.nodes['b'].cx - d.nodes['s'].w / 2
    d.link('w', 'p', 'one', 'zero_many', sides=('l', 'r'), fr=(.6, None), label='定义')
    d.link('w', 'b', 'one', 'zero_many', sides=('b', 't'), fr=(.5, None), label='包含')
    d.link('p', 'v', 'one', 'zero_many', sides=('b', 't'), fr=(.5, None), label='取值', label_off=(26, 0))
    d.link('b', 'v', 'one', 'zero_many', sides=('l', 'r'), fr=(.55, None))
    d.link('b', 'r', 'one', 'zero_many', sides=('r', 'l'), fr=(.55, None), label='绑定')
    d.link('f', 'r', 'one', 'zero_many', sides=('b', 't'), fr=(.5, None), label='被引用')
    d.link('b', 's', 'zero_one', 'zero_many', sides=('b', 't'), fr=(None, .5), label='产生', label_off=(26, 0))
    d.link('s', 'm', 'one', 'zero_many', sides=('r', 'l'), fr=(.5, None), label='包含')
    d.legend()
    return d.render('w_er_workbench')


def studio():
    d = ER()
    d.t('LearningRun', '运行', ['PK id String', 'FK workspaceId String', '- intent / status String', '- inputJson / resultJson', '- errorMessage String?'], key='n')
    d.t('LearningRunStep', '运行步骤', ['PK id String', 'FK runId String', '- capability String', '- status String', '- inputJson / outputJson'], key='p')
    d.t('StudioArtifact', '制品版本', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', 'FK fileObjectId String?', '- runId / parentArtifactId', 'UK (workspaceId, artifactKey)', '- templateId / version String', '- status String', '- structuredJson Json', '- reviewJson Json', '- workflowTraceJson Json'], key='a')
    d.t('StudioRenderJob', '渲染任务', ['PK id String', 'FK workspaceId String', '- artifactId String?', 'FK sourceFileObjectId String?', 'FK outputFileObjectId String?', '- status / stage String', '- progress Int', '- logsJson Json'], key='j')
    d.t('FileSystemObject', '资源节点', ['PK id String', '- path String', '- origin = ai'], key='f')
    d.t('FlashcardDeck', '卡片组', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', 'FK fileObjectId String?', '- generationRunId String?', '- sourceRefsJson Json'], key='d')
    d.t('Flashcard', '记忆卡片', ['PK id String', 'FK deckId String', '- front / back / concept', '- state String', '- dueAt DateTime', '- stability Float', '- fsrsDifficulty Float', '- reviewCount / lapseCount'], key='c')
    d.t('FlashcardReviewLog', '复习记录', ['PK id String', 'FK cardId String', '- rating String', '- previousState / nextState', '- nextDueAt DateTime', '- previousStability Float', '- nextStability Float', '- reviewedAt DateTime'], key='l')
    place(d, [['p', 'n', 'f'], ['j', 'a'], ['d', 'c', 'l']], gap=56)
    d.nodes['a'].x = 480
    d.link('n', 'p', 'one', 'zero_many', sides=('l', 'r'), fr=(.5, None), label='包含')
    d.link('n', 'a', 'zero_one', 'zero_many', sides=('b', 't'), fr=(.8, None), label='产出', dashed=True, label_off=(26, 0))
    d.link('f', 'a', 'zero_one', 'zero_many', sides=('b', 't'), fr=(.5, .85), label='存为文件')
    d.link('a', 'j', 'zero_one', 'zero_many', sides=('l', 'r'), fr=(.5, None), label='触发', dashed=True)
    n = d.nodes['a']
    d.link('a', 'a', 'zero_one', 'zero_many', sides=('r', 'r'), fr=(.55, .85), via=[(n.x + n.w + 44, n.y + .55 * n.h), (n.x + n.w + 44, n.y + .85 * n.h)], label='父版本', label_at=(n.x + n.w + 72, n.y + .7 * n.h), dashed=True)
    d.link('d', 'c', 'one', 'zero_many', sides=('r', 'l'), fr=(.5, None), label='包含')
    d.link('c', 'l', 'one', 'zero_many', sides=('r', 'l'), fr=(.5, None), label='留有')
    d.legend()
    return d.render('w_er_studio')


def graph():
    d = ER()
    d.t('Concept', '课程概念', ['PK id String', 'FK workspaceId String', 'UK (workspaceId, conceptKey)', '- title / category String', '- aliasesJson Json', '- difficulty Float', '- status String', '- activationScore Float', '- lastActivatedAt DateTime?'], key='c')
    d.t('Relation', '概念关系', ['PK id String', 'FK fromConceptId String', 'FK toConceptId String', '- relationType String', 'UK (workspaceId, from, to, type)', '- weight / confidence Float', '- evidenceJson Json'], key='r')
    d.t('Binding', '来源绑定', ['PK id String', 'FK conceptId String', 'FK fileObjectId String?', '- targetType / targetId', '- role String', 'UK (ws, concept, target, role)', '- strength / confidence', '- evidenceJson Json'], key='b')
    d.t('Exercise', '课程练习', ['PK id String', 'FK fileObjectId String?', 'UK (workspaceId, exerciseKey)', '- prompt / exerciseType', '- answerJson Json', '- explanation String'], key='e')
    d.t('ExerciseBinding', '练习与概念', ['PK id String', 'FK exerciseId String', 'FK conceptId String', 'UK (ws, exercise, concept, role)', '- strength Float'], key='x')
    d.t('LearnerState', '概念学习状态', ['PK id String', 'FK conceptId String', 'UK (ws, concept, stateScope)', '- masteryEstimate Float', '- weaknessEstimate Float', '- readinessEstimate Float'], key='l')
    d.t('Misconception', '常见误解', ['PK id String', 'FK conceptId String', 'UK (ws, concept, key)', '- title / repairHint String', '- severity Float'], key='m')
    d.t('Activation', '激活记录', ['PK id String', 'FK conceptId String', '- activationType String', '- sourceType / sourceId', '- score Float'], key='a')
    d.t('ConceptTag', '概念标签', ['PK id String', 'FK conceptId String', 'UK (ws, concept, label)', '- state String'], key='t')
    place(d, [['r', 't', 'b'], ['l', 'c', 'a'], ['m', 'x', 'e']], gap=58, top=44)
    d.c.text(450, 18, '本图表名省略共同前缀 CourseKnowledge，如 Concept 即 CourseKnowledgeConcept', 12)
    d.link('c', 'r', 'one', 'zero_many', sides=('t', 'b'), fr=(.12, .5), label='起点、终点')
    d.link('c', 't', 'one', 'zero_many', sides=('t', 'b'), fr=(.5, None), label='标注', label_off=(26, 0))
    d.link('c', 'b', 'one', 'zero_many', sides=('t', 'b'), fr=(.88, .5), label='来源')
    d.link('c', 'l', 'one', 'zero_many', sides=('l', 'r'), fr=(.55, None), label='对应')
    d.link('c', 'a', 'one', 'zero_many', sides=('r', 'l'), fr=(.55, None), label='激活')
    d.link('c', 'm', 'one', 'zero_many', sides=('b', 't'), fr=(.12, .5), label='易错')
    d.link('c', 'x', 'one', 'zero_many', sides=('b', 't'), fr=(.5, None), label='考查', label_off=(26, 0))
    d.link('e', 'x', 'one', 'zero_many', sides=('l', 'r'), fr=(.5, None))
    d.legend()
    return d.render('w_er_graph')


if __name__ == '__main__':
    import sys
    for f in [account, knowledge, workbench, studio, graph]:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            print(f())
