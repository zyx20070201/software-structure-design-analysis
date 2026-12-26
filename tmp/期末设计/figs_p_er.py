"""Logical data model of the profile & planning subsystem, one figure per table group."""
from lib import ER, place


def event():
    d = ER()
    d.t('LearningEvent', '学习事件', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', 'FK goalId String?', 'UK idempotencyKey String?', '- eventType / eventFamily', '- actor String', '- cognitiveSignalsJson Json', '- diagnosticFeaturesJson Json', '- qualityJson Json', '- confidence Float', '- observedAt DateTime'], key='e')
    d.t('LearnerEvidence', '学习证据', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', '- evidenceType String', '- sourceType / sourceId', '- title / summary String', '- payloadJson Json', '- confidence Float', '- observedAt DateTime'], key='v')
    d.t('LearningEventSequencePattern', '序列模式', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', 'UK (workspaceId, patternKey)', '- patternType String', '- eventIdsJson Json', '- windowStart DateTime', '- windowEnd DateTime', '- confidence Float'], key='p')
    d.t('LearningEventSchemaRegistry', '事件规格', ['PK id String', 'FK workspaceId String?', 'UK (schemaKey, version, ws)', '- status String', '- sourceFramework String'], key='r')
    d.t('Workspace', '课程空间', ['PK id String', '- name String'], key='w')
    d.t('LearningTrace', '学习轨迹', ['PK id String', 'FK workspaceId String', 'FK workbenchId / goalId', '- summary String', '- masteryJson Json', '- nextActionsJson Json'], key='t')
    place(d, [['p', 'e', 'v'], ['r', 'w', 't']], gap=62)
    d.link('e', 'p', 'many', 'zero_many', sides=('l', 'r'), fr=(None, .5), label='组成', dashed=True)
    d.link('e', 'v', 'zero_one', 'zero_one', sides=('r', 'l'), fr=(None, .5), label='镜像', dashed=True)
    d.link('w', 'r', 'zero_one', 'zero_many', sides=('l', 'r'), fr=(.5, None), label='覆盖')
    d.link('w', 't', 'one', 'zero_many', sides=('r', 'l'), fr=(.5, None), label='包含')
    d.link('w', 'e', 'one', 'zero_many', sides=('t', 'b'), fr=(.5, None), label='包含', label_off=(26, 0))
    d.legend()
    return d.render('p_er_event')


def state():
    d = ER()
    d.t('LearnerStateCore', '学习状态', ['PK id String', 'FK workspaceId String', 'FK userId String', 'UK (workspaceId, scope)', '- version Int', '- summary String', '- governanceJson Json', '- currentPositionJson Json', '- lastEvidenceAt DateTime?'], key='c')
    d.t('LearnerStateSignal', '状态信号', ['PK id String', 'FK learnerStateCoreId', 'UK (coreId, signalKey)', '- layer / dimension', '- label / value String', '- confidence Float', '- status String', '- evidenceIdsJson Json'], key='s')
    d.t('LearnerObservation', '近期观察', ['PK id String', 'FK learnerStateCoreId', 'UK (coreId, observationKey)', '- dimension / value', '- confidence Float', '- observedAt DateTime', '- expiresAt DateTime?'], key='o')
    d.t('SnapshotVersion', '状态快照', ['PK id String', 'FK learnerStateCoreId', 'UK (coreId, version)', '- snapshotJson Json', '- changedBy / changeReason', '- transitionIdsJson Json'], key='n')
    d.t('LearnerStateTransition', '状态变更', ['PK id String', 'FK learnerStateCoreId?', 'FK evidenceId String?', '- targetDimension String', '- operation / status', '- confidence Float', '- payloadJson Json', '- appliedVersion Int?'], key='t')
    d.t('LearnerEvidence', '学习证据', ['PK id String', '- evidenceType String', '- payloadJson Json', '- confidence Float'], key='v')
    place(d, [['s', 'c', 'o'], ['v', 't', 'n']], gap=66)
    d.link('c', 's', 'one', 'zero_many', sides=('l', 'r'), fr=(None, .5), label='包含')
    d.link('c', 'o', 'one', 'zero_many', sides=('r', 'l'), fr=(None, .5), label='保留')
    d.link('c', 't', 'zero_one', 'zero_many', sides=('b', 't'), fr=(.4, None), label='经由', label_off=(26, 0))
    d.link('c', 'n', 'one', 'zero_many', sides=('b', 't'), fr=(.9, .5), label='留存')
    d.link('v', 't', 'zero_one', 'zero_many', sides=('r', 'l'), fr=(.5, None), label='依据')
    d.legend()
    return d.render('p_er_state')


def profile():
    d = ER()
    d.t('LearnerProfileCandidate', '画像候选', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', 'UK (workspaceId, candidateKey)', '- dimension / type', '- title / description', '- polarity / status', '- confidence Float', '- evidenceIdsJson Json', '- sourcePipeline String'], key='c')
    d.t('LearnerProfileEntity', '画像条目', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', 'UK (workspaceId, entityKey)', '- dimension / type', '- title / description', '- confidence Float', '- evidenceCount Int', '- candidateKeysJson Json', '- resolutionSource String', '- entityHash String?'], key='e')
    d.t('LearnerMemoryControl', '记忆控制', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', '- memoryKey / dimension', '- action / status String', '- originalText String', '- correctedText String', '- reason String', '- weightMultiplier Float'], key='m')
    d.t('SavedMemory', '长期记忆', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', 'FK userId String', 'UK (workspaceId, memoryKey)', '- text / category', '- source / status', '- confidence Float'], key='s')
    d.t('Workspace', '课程空间', ['PK id String', '- name String'], key='w')
    d.t('Profile', '基础资料', ['PK id String', 'FK userId String', 'FK workspaceId String?', '- name String', '- preferences Json'], key='p')
    place(d, [['c', 'e', 'm'], ['s', 'w', 'p']], gap=64)
    d.link('c', 'e', 'many', 'zero_one', sides=('r', 'l'), fr=(.5, None), label='归并', dashed=True)
    d.link('m', 'e', 'zero_many', 'zero_one', sides=('l', 'r'), fr=(.5, None), label='约束', dashed=True)
    d.link('w', 's', 'one', 'zero_many', sides=('l', 'r'), fr=(.5, None), label='包含')
    d.link('w', 'p', 'zero_one', 'zero_many', sides=('r', 'l'), fr=(.5, None), label='包含')
    d.link('w', 'c', 'one', 'zero_many', sides=('t', 'b'), fr=(.12, .7), label='包含')
    d.link('w', 'e', 'one', 'zero_many', sides=('t', 'b'), fr=(.5, None))
    d.link('w', 'm', 'one', 'zero_many', sides=('t', 'b'), fr=(.88, .3), label='包含')
    d.legend()
    return d.render('p_er_profile')


def plan():
    d = ER()
    d.t('LearningGoal', '学习目标', ['PK id String', 'FK workspaceId String', '- title / goalText', '- skillsJson Json', '- weaknessesJson Json', '- mode / status String'], key='g')
    d.t('LearningPlan', '计划版本', ['PK id String', 'FK workspaceId String', 'FK workbenchId String?', 'FK goalId String?', 'FK previousPlanId String?', '- scope / status String', '- version Int', '- objective / rationale', '- stepsJson Json', '- milestonesJson Json', '- constraintScoresJson Json', '- knowledgeGraphSnapshotJson', '- nextStepId String?', '- revisionCount Int'], key='p')
    d.t('Workbench', '学习工作台', ['PK id String', 'FK learningGoalId String?', '- title String'], key='b')
    d.t('LearningPlanStep', '步骤（JSON 元素）', ['- id / title', '- type / status', '- targetSkills', '- prerequisites', '- resourceId', '- expectedEvidence'], key='s')
    d.t('PlanFeedback', '反馈（JSON 元素）', ['- id / stepId', '- category / note', '- rating', '- createdAt'], key='f')
    d.t('LearningTrace', '学习轨迹', ['PK id String', 'FK goalId String?', '- summary String', '- nextActionsJson Json'], key='t')
    place(d, [['g', 'p', 'b'], ['t', 's', 'f']], gap=62)
    N = d.nodes
    d.link('g', 'p', 'zero_one', 'zero_many', sides=('r', 'l'), fr=(.5, None), label='服务于')
    d.link('b', 'p', 'zero_one', 'zero_many', sides=('l', 'r'), fr=(.6, None), label='采用')
    n = N['p']
    d.link('p', 'p', 'zero_one', 'zero_many', sides=('r', 'r'), fr=(.55, .85), via=[(n.x + n.w + 46, n.y + .55 * n.h), (n.x + n.w + 46, n.y + .85 * n.h)], label='前一版本', label_at=(n.x + n.w + 82, n.y + .7 * n.h))
    d.link('g', 't', 'zero_one', 'zero_many', sides=('b', 't'), fr=(.5, None), label='留有')
    d.link('p', 's', 'one', 'zero_many', sides=('b', 't'), fr=(.5, None), label='内嵌', label_off=(26, 0), dashed=True)
    d.link('p', 'f', 'one', 'zero_many', sides=('b', 't'), fr=(.92, .5), label='内嵌', dashed=True)
    d.legend()
    return d.render('p_er_plan')


if __name__ == '__main__':
    import sys
    for f in [event, state, profile, plan]:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            print(f())
