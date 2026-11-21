from diagram import ERDiagram, draw_legend, tw, SUB, INK, GREY, BLUE, TEAL, VIOLET
from tables import T, er_fields


def tb(d, name, x, y, w=250, only=None, brief=False):
    return d.table(name, x, y, name, T[name]['cn'], er_fields(name, only, brief), w=w, logical=T[name]['logical'])


def legend(d, y, logical=True, extra=True):
    c = d.c
    x = 30
    for kind, text in [('one', '恰好一个'), ('zero_one', '零或一个'), ('zero_many', '零或多个'), ('one_many', '一或多个')]:
        pts = [(x, y), (x + 40, y)]
        c.path(pts, stroke='#5F7690', sw=1.4)
        d._card([(x + 40, y), (x, y)], True, kind)
        c.text(x + 48, y, text, 11.5, SUB, anchor='start')
        x += 48 + tw(text, 11.5) + 26
    if logical:
        c.rect(x, y - 7, 22, 14, fill='#F3F5F7', stroke=GREY, sw=1.3, r=2, dash='4 2')
        c.text(x + 28, y, '逻辑结构（现以 JSON 字段承载）', 11.5, SUB, anchor='start')
        x += 28 + tw('逻辑结构（现以 JSON 字段承载）', 11.5) + 26
    if extra:
        c.text(x, y, '※ 本说明书新增字段', 11.5, SUB, anchor='start')


X3 = (20, 333, 646)
W3 = 234


# ----------------------------------------------------------------- workbench
def er_w_account():
    d = ERDiagram(900, 520)
    tb(d, 'User', X3[0], 30, W3)
    tb(d, 'Workspace', X3[0], 210, W3)
    tb(d, 'FileSystemObject', X3[1], 120, 280)
    tb(d, 'Workbench', 660, 30, 220, brief=True)
    d.link('User', 'Workspace', 'one', 'zero_many', ('b', 't'))
    d.link('Workspace', 'FileSystemObject', 'one', 'zero_many', ('r', 'l'), fr=(.3, None))
    d.link('Workbench', 'FileSystemObject', 'zero_one', 'zero_many', ('b', 'r'), fr=(.5, .3), label='ownerWorkbenchId')
    d.link('FileSystemObject', 'FileSystemObject', 'zero_one', 'zero_many', ('r', 'r'), fr=(.75, .9),
           via=[(660, 120 + .75 * 236), (660, 120 + .9 * 236)], label='parentId', label_at=(705, 120 + .82 * 236))
    legend(d, 495)
    return d.render('w_er_account')


def er_w_processing():
    d = ERDiagram(900, 450)
    tb(d, 'FileSystemObject', X3[0], 30, W3, only=['id', 'workspaceId', 'metadataJson'])
    tb(d, 'ResourceRevision', X3[0], 210, W3)
    tb(d, 'KnowledgeIndexJob', X3[1] + 10, 30, 260)
    tb(d, 'KnowledgeChunk', 630, 160, 255)
    d.link('FileSystemObject', 'ResourceRevision', 'one', 'one_many', ('b', 't'), dashed=True)
    d.link('FileSystemObject', 'KnowledgeIndexJob', 'one', 'zero_many', ('r', 'l'), fr=(.35, None))
    d.link('ResourceRevision', 'KnowledgeIndexJob', 'one', 'zero_many', ('r', 'l'), fr=(.35, None), dashed=True)
    d.link('FileSystemObject', 'KnowledgeChunk', 'one', 'zero_many', ('t', 't'), fr=(.6, .5),
           via=[(20 + .6 * W3, 15), (757, 15)], label='fileObjectId', label_at=(470, 15))
    d.link('ResourceRevision', 'KnowledgeChunk', 'one', 'zero_many', ('b', 'b'), fr=(.6, .5), dashed=True,
           via=[(20 + .6 * W3, 405), (757, 405)], label='修订指纹（metadataJson）', label_at=(470, 405))
    legend(d, 432)
    return d.render('w_er_processing')


def er_w_workbench():
    d = ERDiagram(900, 700)
    tb(d, 'Workspace', X3[0], 30, W3, brief=True)
    tb(d, 'Workbench', X3[1], 30, W3)
    tb(d, 'WorkbenchResource', X3[2], 30, W3)
    tb(d, 'ConversationSession', X3[0], 250, W3)
    tb(d, 'Panel', X3[1], 330, W3)
    tb(d, 'FileSystemObject', X3[2], 330, W3, brief=True)
    tb(d, 'ConversationMessage', X3[0], 480, W3)
    d.link('Workspace', 'Workbench', 'one', 'zero_many', ('r', 'l'), fr=(.5, None))
    d.link('Workbench', 'WorkbenchResource', 'one', 'zero_many', ('r', 'l'), fr=(.5, None))
    d.link('WorkbenchResource', 'FileSystemObject', 'zero_many', 'one', ('b', 't'))
    d.link('Workbench', 'Panel', 'one', 'zero_many', ('b', 't'), fr=(.6, .6))
    d.link('Panel', 'FileSystemObject', 'zero_many', 'zero_one', ('r', 'l'), fr=(.45, None))
    d.link('Workspace', 'ConversationSession', 'one', 'zero_many', ('b', 't'), fr=(.3, .3))
    d.link('Workbench', 'ConversationSession', 'zero_one', 'zero_many', ('b', 't'), fr=(.2, .75),
           via=[(330 + .2 * W3, 225), (20 + .75 * W3, 225)], label='workbenchId（可空）', label_at=(290, 225))
    d.link('ConversationSession', 'ConversationMessage', 'one', 'zero_many', ('b', 't'))
    legend(d, 680, logical=False, extra=False)
    return d.render('w_er_workbench')


def er_w_agent():
    d = ERDiagram(900, 610)
    tb(d, 'ConversationSession', X3[0], 30, W3, only=['id', 'workspaceId', 'workbenchId', 'metadataJson'])
    tb(d, 'AgentTask', X3[1], 30, W3)
    tb(d, 'EvidenceItem', X3[2], 30, W3)
    tb(d, 'ActionProposal', X3[1], 260, W3)
    tb(d, 'ToolCallRecord', X3[2], 260, W3)
    tb(d, 'ApprovalDecision', X3[1], 455, W3)
    d.link('ConversationSession', 'AgentTask', 'one', 'zero_many', ('r', 'l'), fr=(.5, None), dashed=True)
    d.link('AgentTask', 'EvidenceItem', 'one', 'zero_many', ('r', 'l'), fr=(.4, None), dashed=True)
    d.link('AgentTask', 'ActionProposal', 'one', 'zero_many', ('b', 't'), dashed=True)
    d.link('AgentTask', 'ToolCallRecord', 'one', 'zero_many', ('r', 't'), fr=(.85, .5), dashed=True)
    d.link('ActionProposal', 'ToolCallRecord', 'zero_one', 'zero_one', ('r', 'l'), fr=(.45, None), dashed=True)
    d.link('ActionProposal', 'ApprovalDecision', 'one', 'zero_one', ('b', 't'), dashed=True)
    d.c.rect(20, 260, 245, 150, fill='#FFFBEA', stroke='#C9B26A', sw=1.1, r=3)
    for i, s in enumerate(['以上五个结构作为智能体任务检查点', '整体序列化在 ConversationSession', '.metadataJson 中保存，键之间的', '约束由检查点读写逻辑保证；', '学生离开页面后可按检查点标识恢复']):
        d.c.text(32, 282 + i * 24, s, 12, '#5C4B12', anchor='start')
    legend(d, 590)
    return d.render('w_er_agent')


def er_w_artifact():
    d = ERDiagram(900, 420)
    tb(d, 'Workspace', X3[0], 30, W3, brief=True)
    tb(d, 'Workbench', X3[0], 200, W3, brief=True)
    tb(d, 'StudioArtifact', X3[1], 30, 270)
    tb(d, 'FileSystemObject', 660, 200, 225, brief=True)
    d.link('Workspace', 'StudioArtifact', 'one', 'zero_many', ('r', 'l'), fr=(.5, None))
    d.link('Workbench', 'StudioArtifact', 'zero_one', 'zero_many', ('r', 'l'), fr=(.5, None))
    d.link('StudioArtifact', 'FileSystemObject', 'zero_many', 'zero_one', ('r', 'l'), fr=(.72, None))
    d.link('StudioArtifact', 'StudioArtifact', 'zero_one', 'zero_many', ('r', 'r'), fr=(.18, .34),
           via=[(645, 30 + .18 * 272), (645, 30 + .34 * 272)], label='parentArtifactId', label_at=(735, 30 + .26 * 272))
    legend(d, 400, logical=False, extra=False)
    return d.render('w_er_artifact')


def er_w_practice():
    d = ERDiagram(900, 720)
    tb(d, 'QuizAttempt', X3[0], 30, W3)
    tb(d, 'StudioArtifact', X3[0], 245, W3, brief=True)
    tb(d, 'CodeRun', X3[0], 440, W3)
    tb(d, 'FlashcardDeck', X3[1], 30, W3)
    tb(d, 'Flashcard', X3[1], 240, W3)
    tb(d, 'FlashcardReviewLog', X3[1], 450, W3)
    tb(d, 'LearningEvent', X3[2], 200, W3)
    d.link('StudioArtifact', 'QuizAttempt', 'one', 'zero_many', ('t', 'b'), dashed=True)
    d.link('StudioArtifact', 'CodeRun', 'one', 'zero_many', ('b', 't'), dashed=True)
    d.link('StudioArtifact', 'FlashcardDeck', 'zero_one', 'zero_many', ('r', 'l'), fr=(.3, .75), mid=290, dashed=True)
    d.link('FlashcardDeck', 'Flashcard', 'one', 'zero_many', ('b', 't'))
    d.link('Flashcard', 'FlashcardReviewLog', 'one', 'zero_many', ('b', 't'))
    d.link('QuizAttempt', 'LearningEvent', 'zero_one', 'zero_one', ('t', 't'), fr=(.5, .5), via=[(137, 14), (763, 14)], dashed=True,
           label='来源对象 objectType / objectId', label_at=(450, 14))
    d.link('FlashcardReviewLog', 'LearningEvent', 'zero_one', 'zero_one', ('r', 'l'), fr=(.4, .82), mid=606, dashed=True)
    d.link('CodeRun', 'LearningEvent', 'zero_one', 'zero_one', ('b', 'b'), fr=(.5, .5), via=[(137, 680), (763, 680)], dashed=True,
           label='实际结果写入 payloadJson', label_at=(450, 680))
    legend(d, 703)
    return d.render('w_er_practice')


def er_w_graph():
    d = ERDiagram(900, 520)
    tb(d, 'Workspace', X3[0], 30, W3, brief=True)
    tb(d, 'CourseKnowledgeConceptTag', X3[0], 200, W3)
    tb(d, 'CourseKnowledgeConcept', X3[1], 30, W3)
    tb(d, 'CourseKnowledgeRelation', X3[2], 30, W3)
    tb(d, 'CourseKnowledgeBinding', X3[1], 285, W3)
    tb(d, 'FileSystemObject', X3[2], 330, W3, brief=True)
    d.link('Workspace', 'CourseKnowledgeConcept', 'one', 'zero_many', ('r', 'l'), fr=(.5, None))
    d.link('CourseKnowledgeConcept', 'CourseKnowledgeConceptTag', 'one', 'zero_many', ('l', 'r'), fr=(.8, None))
    d.link('CourseKnowledgeConcept', 'CourseKnowledgeRelation', 'one', 'zero_many', ('r', 'l'), fr=(.3, None), label='from')
    d.link('CourseKnowledgeConcept', 'CourseKnowledgeRelation', 'one', 'zero_many', ('r', 'l'), fr=(.62, None), label='to')
    d.link('CourseKnowledgeConcept', 'CourseKnowledgeBinding', 'one', 'zero_many', ('b', 't'))
    d.link('CourseKnowledgeBinding', 'FileSystemObject', 'zero_many', 'zero_one', ('r', 'l'), fr=(.5, None))
    legend(d, 500, logical=False, extra=False)
    return d.render('w_er_graph')


def er_w_ops():
    d = ERDiagram(900, 230)
    tb(d, 'ServiceCapability', X3[0], 30, W3)
    tb(d, 'BackupSnapshot', X3[1], 30, W3)
    tb(d, 'BackupManifestItem', X3[2], 30, W3)
    d.link('BackupSnapshot', 'BackupManifestItem', 'one', 'one_many', ('r', 'l'), fr=(.5, None))
    legend(d, 210, extra=False)
    return d.render('w_er_ops')


# ----------------------------------------------------------------- profile & planning
def er_p_receipt():
    d = ERDiagram(900, 330)
    tb(d, 'Workspace', X3[0], 30, W3, brief=True)
    tb(d, 'LearningEvent', X3[1], 30, W3)
    tb(d, 'LearningRecordReceipt', X3[2], 30, W3)
    d.link('Workspace', 'LearningEvent', 'one', 'zero_many', ('r', 'l'), fr=(.5, None))
    d.link('LearningEvent', 'LearningRecordReceipt', 'one', 'zero_one', ('r', 'l'), fr=(.3, None), dashed=True)
    legend(d, 310)
    return d.render('p_er_receipt')


def er_p_state():
    d = ERDiagram(900, 520)
    tb(d, 'LearningEvent', X3[0], 30, W3, brief=True)
    tb(d, 'LearnerEvidence', X3[0], 205, W3)
    tb(d, 'LearnerStateCore', X3[1], 30, W3)
    tb(d, 'LearnerStateSnapshotVersion', X3[2], 30, W3)
    tb(d, 'LearnerObservation', X3[1], 260, W3)
    d.link('LearningEvent', 'LearnerEvidence', 'zero_one', 'zero_many', ('b', 't'), dashed=True, label='sourceType + sourceId', label_at=(205, 182))
    d.link('LearnerStateCore', 'LearnerStateSnapshotVersion', 'one', 'zero_many', ('r', 'l'), fr=(.35, None))
    d.link('LearnerStateCore', 'LearnerObservation', 'one', 'zero_many', ('b', 't'))
    d.link('LearnerEvidence', 'LearnerObservation', 'zero_many', 'zero_many', ('r', 'l'), fr=(.6, None), dashed=True)
    legend(d, 500, extra=False)
    return d.render('p_er_state')


def er_p_profile():
    d = ERDiagram(900, 495)
    tb(d, 'LearnerProfileCandidate', X3[0], 30, W3)
    tb(d, 'LearnerProfileEntity', X3[1], 30, W3)
    tb(d, 'LearnerMemoryControl', X3[2], 30, W3)
    tb(d, 'SavedMemory', X3[1], 260, W3)
    d.link('LearnerProfileCandidate', 'LearnerProfileEntity', 'zero_many', 'zero_one', ('r', 'l'), fr=(.4, None), dashed=True)
    d.link('LearnerMemoryControl', 'LearnerProfileEntity', 'zero_many', 'zero_one', ('l', 'r'), fr=(.4, None), dashed=True)
    d.link('LearnerMemoryControl', 'SavedMemory', 'zero_many', 'zero_one', ('b', 'r'), fr=(.5, .3), dashed=True, label='memoryKey')
    legend(d, 478)
    return d.render('p_er_profile')


def er_p_plan():
    d = ERDiagram(900, 650)
    tb(d, 'LearningGoal', X3[0], 30, 205)
    tb(d, 'LearningPlan', X3[1], 30, W3)
    tb(d, 'Workbench', X3[2], 30, W3, brief=True)
    tb(d, 'PlanStep', X3[1], 330 + 30, W3)
    tb(d, 'StepFeedback', X3[2], 330 + 30, W3)
    tb(d, 'LearningEvent', X3[0], 360, W3, brief=True)
    d.link('LearningGoal', 'LearningPlan', 'one', 'one_many', ('r', 'l'), fr=(.25, None), label='goalId', label_at=(278, 52))
    d.link('LearningGoal', 'LearningPlan', 'zero_one', 'one', ('r', 'l'), fr=(.8, None), label='currentPlanId※', label_at=(278, 148))
    d.link('LearningPlan', 'Workbench', 'zero_many', 'zero_one', ('r', 'l'), fr=(.2, None))
    d.link('LearningPlan', 'LearningPlan', 'zero_one', 'zero_many', ('r', 'r'), fr=(.45, .6),
           via=[(615, 30 + .45 * 254), (615, 30 + .6 * 254)], label='previousPlanId', label_at=(640, 30 + .38 * 254))
    d.link('LearningPlan', 'PlanStep', 'one', 'one_many', ('b', 't'), dashed=True)
    d.link('PlanStep', 'StepFeedback', 'one', 'zero_many', ('r', 'l'), fr=(.35, None), dashed=True)
    d.link('StepFeedback', 'LearningEvent', 'zero_one', 'zero_one', ('b', 'b'), via=[(763, 600), (137, 600)], dashed=True,
           label='以反馈标识作幂等键交付', label_at=(450, 600))
    legend(d, 630)
    return d.render('p_er_plan')


WORK = [er_w_account, er_w_processing, er_w_workbench, er_w_agent, er_w_artifact, er_w_practice, er_w_graph, er_w_ops]
PROFILE = [er_p_receipt, er_p_state, er_p_profile, er_p_plan]

if __name__ == '__main__':
    import sys
    names = sys.argv[1:]
    for f in WORK + PROFILE:
        if not names or f.__name__ in names:
            print(f())
