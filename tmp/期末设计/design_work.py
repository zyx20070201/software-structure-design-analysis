from design_common import ZHU, YU, DATE, chapter_team, design_basis, architecture_overall, deployment, REFERENCES
import design_work_a as a, design_work_b as b, design_work_c as c

META = dict(id=ZHU[0], name=ZHU[1], mate=YU, scope='课程资源与智能学习工作台', date=DATE, doc_title='软件系统设计报告',
            summary='本子系统把课程资料加工成可定位、可检索的知识片段，在学习工作台中支持有依据的问答、须经学生批准的智能体任务和学习制品的生成，并保存练习、卡片复习与代码运行的真实结果。报告采用分层的模块化单体结构，将子系统划分为 9 个构件，给出构件接口、包图与构件图、设计类图、动态模型、主要算法和 33 张表的逻辑设计，并逐项核对了设计与需求、代码的对应关系。')


def build():
    blocks = (chapter_team() + a.CH2 + design_basis() + a.CH2_TAIL + architecture_overall() + a.SUB + a.IFACE + deployment() + a.CH3_TAIL
              + a.W1 + a.W2 + a.W3 + a.W4 + b.W5 + b.W6 + b.W7 + b.W8 + b.W9 + b.W10 + b.UI + c.CH5 + c.CH6 + REFERENCES)
    return META, blocks
