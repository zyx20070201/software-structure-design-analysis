from design_common import ZHU, YU, DATE, chapter_team, design_basis, architecture_overall, deployment, REFERENCES, REF_P
import design_profile_a as a, design_profile_b as b, design_profile_c as c

META = dict(id=YU[0], name=YU[1], mate=ZHU, scope='学习画像与个性化规划', date=DATE, doc_title='软件系统设计报告',
            summary='本子系统接收学习活动，判定证据并估计概念掌握程度，形成学生可以查看和纠正的学习画像，再结合课程资料与先修关系生成、执行和修订学习计划。报告采用分层的模块化单体结构，将子系统划分为 6 个构件，给出构件接口、包图与构件图、设计类图、动态模型，说明混合知识追踪、多源最短路与束搜索等主要算法，完成 17 张表的逻辑设计，并逐项核对了设计与需求、代码的对应关系。')


def build():
    blocks = (chapter_team() + a.CH2 + design_basis() + a.CH2_TAIL + architecture_overall() + a.SUB + a.IFACE + deployment() + a.CH3_TAIL
              + b.P1 + b.P2 + b.P3 + b.P4 + c.P5 + c.P6 + c.P7 + c.UI + c.CH5 + c.CH6 + REFERENCES[:6] + REF_P)
    return META, blocks
