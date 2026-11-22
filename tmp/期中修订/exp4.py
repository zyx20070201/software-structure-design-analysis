"""实验四 动态建模分析: the dynamic-model chapter of each SRS, published as a stand-alone report."""
from pathlib import Path
import sys

from build_tex import TexReport, esc, compile_doc, HERE
import content_work
import content_profile

TITLE = '实验四　动态建模分析'


def lift(dynamic):
    """Chapter 6 of the SRS -> sections 2-4 of the report (6.1 -> 2, 6.1.1 -> 2.1)."""
    out = []
    for b in dynamic:
        if b[0] == 'h1':
            continue
        if b[0] == 'h2':
            out.append(('h1', b[1]))
        elif b[0] == 'h3':
            out.append(('h2', b[1]))
        else:
            out.append(b)
    # the chapter's opening paragraph is replaced by section 1 of the report
    first = next(i for i, b in enumerate(out) if b[0] == 'h1')
    return out[first:]


def after(blocks, title, extra):
    """Insert extra blocks after the opening paragraph of the section whose title contains `title`."""
    i = next(i for i, b in enumerate(blocks) if b[0] == 'h1' and title in b[1])
    return blocks[:i + 2] + extra + blocks[i + 2:]


def catalogue(rows):
    return ('table', 'models', '动态模型与用例、领域对象的对应', ['动态模型', '类型', '对应用例', '涉及的领域对象'],
            rows, [5.0, 1.5, 3.0, 7.3], {'compact': True, 'size': 9})


def summary(rows):
    return [
        ('h1', '5  动态模型与用例、领域对象的对应'),
        ('p', '{tab:models}按图汇总各动态模型对应的用例和涉及的领域对象。用例编号与实验二一致，领域对象（D）、值对象（V）和领域服务（S）的编号与实验三一致。时序图中的消息参数与保存对象、活动图中的业务数据都能在实验三的类图中找到对应的类；状态图中的状态对应领域类的状态属性，触发转换的事件对应用例中的参与者操作或系统事件。'),
        catalogue(rows),
    ]


# ------------------------------------------------------------------------------- workbench
WORK_ROWS = [
    ('{fig:w_sd_import} 导入资料与解析索引', '时序图', 'UC03、UC05', 'D02 课程空间、D05 学习资源、D06 资源修订、D07 资源处理任务、D08 知识片段'),
    ('{fig:w_sd_qa} 课程问答与证据获取', '时序图', 'UC09、UC25', 'D12 课程会话、D13 会话消息、D18 证据集合、V02 资料范围、V04 证据条目、D31 画像条目（有效画像）、S01 课程证据获取'),
    ('{fig:w_sd_agent} 智能体任务与写入审批', '时序图', 'UC10、UC11', 'D14 智能体任务、D15 动作提议、D16 审批决定、D17 执行记录、D18 证据集合、V02 资料范围、S02 智能体行动协调'),
    ('{fig:w_sd_generate} 生成学习资源并校验保存', '时序图', 'UC12、UC25、UC26', 'D18 证据集合、D19 生成制品、D20 制品版本、V03 生成规格、D31 画像条目（有效画像）、S01 课程证据获取、S03 学习资源生成'),
    ('{fig:w_sd_practice} 完成练习并交付活动记录', '时序图', 'UC14、UC27、UC29', 'D20 制品版本、D21 练习作答、D22 题目作答项、D29 学习事件、D42 学习记录接收回执'),
    ('{fig:w_sd_entry} 从计划打开推荐资源', '时序图', 'UC22、UC28', 'D37 计划步骤、D05 学习资源、D09 学习工作台、D19 生成制品、D29 学习事件'),
    ('{fig:w_ad_import} 导入、处理与索引发布', '活动图', 'UC03、UC05、UC06', 'D05 学习资源、D06 资源修订、D07 资源处理任务、D08 知识片段、V01 来源定位'),
    ('{fig:w_ad_workbench} 工作台建立与现场恢复', '活动图', 'UC07、UC08', 'D05 学习资源、D09 学习工作台、D10 资源绑定、D11 面板、V06 面板布局'),
    ('{fig:w_ad_agent} 智能体任务循环与写入审批', '活动图', 'UC10、UC11', 'D14 智能体任务、D15 动作提议、D16 审批决定、D17 执行记录、V02 资料范围'),
    ('{fig:w_ad_generate} 生成、校验与保存制品', '活动图', 'UC12、UC26', 'D18 证据集合、D19 生成制品、D20 制品版本、V03 生成规格'),
    ('{fig:w_ad_code} 代码实验运行', '活动图', 'UC16、UC27', 'D20 制品版本、D25 代码运行、D29 学习事件'),
    ('{fig:w_ad_restore} 数据恢复与校验', '活动图', 'UC24', 'D40 备份快照、V07 备份清单项'),
    ('{fig:w_st_job} 资源处理任务', '状态图', 'UC05、UC06', 'D07 资源处理任务（阶段状态）'),
    ('{fig:w_st_action} 动作提议', '状态图', 'UC10、UC11', 'D15 动作提议，状态由 D16 审批决定和 D17 执行记录确定'),
    ('{fig:w_st_artifact} 制品版本', '状态图', 'UC12、UC13、UC26', 'D20 制品版本（审查结果、渲染状态）'),
]

WORK_INTRO = [
    ('h1', '1  建模依据与范围'),
    ('p', '本报告在实验二用例建模和实验三静态领域建模的基础上，对 Synapse Link 课程资源与智能学习工作台子系统进行动态建模。该子系统以课程为单位组织学生的学习资料与学习现场：把讲义、网页、代码和音视频加工成可定位、可检索的课程内容，在学习工作台中提供有依据的问答、经学生授权的智能体任务和可反复使用的学习制品，并把练习、卡片复习和代码实验的真实结果作为学习活动记录提供给学习画像与个性化规划子系统。'),
    ('p', '动态模型与前序模型的对应方式如下：时序图依据用例规约的正常、备选和异常事件流确定消息次序，备选和异常事件流对应图中的 opt、alt 和 loop 片段；消息所传递和保存的数据都是实验三中的领域对象或值对象。活动图用于判断分支多、参与者交替或含失败补救的流程，判断条件取自用例规约中的分支条件。状态图描述领域类中带有状态属性的对象，例如资源处理任务（D07）的阶段状态和制品版本（D20）的渲染状态，状态之间的转换由用例中的参与者操作或系统事件触发。'),
    ('p', '本子系统共有 23 个用例。动态模型选取涉及外部服务、跨子系统交接、学生授权和失败恢复的场景，共 6 幅时序图、6 幅活动图和 3 幅状态图，覆盖其中 17 个用例，以及另一子系统的 UC22 和 UC29 两个交接用例。每幅图对应的用例与领域对象汇总在第 5 节的{tab:models}中。'),
    ('p', '其余 6 个用例未单独绘制动态模型。UC01 登录与维护账户、UC02 管理课程空间和 UC04 组织与维护课程资料都是学生与系统之间的单次维护操作，不涉及外部服务和长期状态，交互次序已在用例规约中完整给出。UC15 开展记忆卡片复习与 UC14 完成练习的模式相同，都是先保存反馈事实，再经 UC27 交付活动记录（见{fig:w_sd_practice}）。UC17 构建与更新课程知识图谱与 UC05 一样，作为可查询的后台任务运行，并通过 UC25 取得来源片段。UC18 探索与维护知识概念则以查询和标注为主。'),
]

WORK_STATE_NOTE = [
    ('p', '本子系统选取三个生命周期较长、状态会影响后续操作的对象。资源处理任务的状态决定资料是否可以检索；动作提议的状态决定智能体的写入能否执行；制品版本的状态决定生成资源能否打开和导出。三者的状态分别记录在实验三领域类的“阶段状态”“审批决定与执行记录”“审查结果与渲染状态”中。'),
]


def build_work():
    meta = dict(content_work.META, doc_title=TITLE, dynamic_all=True)
    body = after(lift(content_work.DYNAMIC), '状态图', WORK_STATE_NOTE)
    return meta, WORK_INTRO + body + summary(WORK_ROWS)


# ------------------------------------------------------------------------------- profile
PROFILE_ROWS = [
    ('{fig:p_sd_receive} 学习记录接收与画像更新', '时序图', 'UC29、UC19', 'D29 学习事件、D42 学习记录接收回执、D30 学习者证据、D34 课程学习状态、D31 画像条目、D33 记忆治理记录、S04 学习状态归并'),
    ('{fig:p_sd_govern} 查看与治理画像', '时序图', 'UC19、UC20', 'D31 画像条目、D32 长期记忆、D33 记忆治理记录、S04 学习状态归并'),
    ('{fig:p_sd_plan} 生成个性化学习计划', '时序图', 'UC21、UC25', 'D35 学习计划、D36 计划版本、D37 计划步骤、V05 学习约束、D18 证据集合、D27 概念关系（先修）、D31 画像条目、D34 课程学习状态、S05 学习计划治理'),
    ('{fig:p_sd_track} 跟踪计划步骤并反馈', '时序图', 'UC22、UC28、UC29', 'D36 计划版本、D37 计划步骤、D38 步骤反馈、D29 学习事件'),
    ('{fig:p_sd_revise} 修订与回滚学习计划', '时序图', 'UC23', 'D35 学习计划、D36 计划版本、D37 计划步骤、D38 步骤反馈、S05 学习计划治理'),
    ('{fig:p_ad_receive} 学习记录接收与证据判定', '活动图', 'UC29', 'D29 学习事件、D42 学习记录接收回执、D30 学习者证据、D34 课程学习状态、D31 画像条目'),
    ('{fig:p_ad_govern} 画像治理', '活动图', 'UC20', 'D31 画像条目、D32 长期记忆、D33 记忆治理记录'),
    ('{fig:p_ad_plan} 生成个性化学习计划', '活动图', 'UC21', 'D35 学习计划、D36 计划版本、D37 计划步骤、V05 学习约束、D18 证据集合'),
    ('{fig:p_ad_revise} 计划修订与版本切换', '活动图', 'UC23', 'D35 学习计划、D36 计划版本、D37 计划步骤、D38 步骤反馈'),
    ('{fig:p_st_profile} 画像条目', '状态图', 'UC19、UC20、UC29', 'D31 画像条目（状态与置信度）'),
    ('{fig:p_st_step} 计划步骤', '状态图', 'UC22', 'D37 计划步骤，状态由 D38 步骤反馈推进'),
    ('{fig:p_st_version} 计划版本', '状态图', 'UC21、UC23', 'D36 计划版本（版本状态）'),
    ('{fig:p_st_receipt} 学习记录接收回执', '状态图', 'UC29', 'D42 学习记录接收回执（处理状态）'),
]

PROFILE_INTRO = [
    ('h1', '1  建模依据与范围'),
    ('p', '本报告在实验二用例建模和实验三静态领域建模的基础上，对 Synapse Link 学习画像与个性化规划子系统进行动态建模。该子系统接收工作台保存的学习事实，判定其证据价值，形成学生可以查验、可以纠正的学习画像与长期记忆；再依据课程资料、概念先修关系、有效画像和学生给出的约束生成分步的个性化学习计划，跟踪学生对每一步的真实反馈，并支持计划的修订与回滚。'),
    ('p', '动态模型与前序模型的对应方式如下：时序图依据用例规约的正常、备选和异常事件流确定消息次序，备选和异常事件流对应图中的 opt 和 alt 片段；消息所传递和保存的数据都是实验三中的领域对象或值对象。活动图用于判断分支多、参与者交替或含失败补救的流程，判断条件取自用例规约中的分支条件。状态图描述领域类中带有状态属性的对象，例如计划版本（D36）的版本状态和学习记录接收回执（D42）的处理状态，状态之间的转换由学生操作或系统事件触发。'),
    ('p', '本子系统共有 6 个用例（UC19–UC23、UC29），另复用工作台提供的 UC25 获取课程证据。动态模型共有 5 幅时序图、4 幅活动图和 4 幅状态图，覆盖全部用例，并包括与工作台交接的 UC25 和 UC28。每幅图对应的用例与领域对象汇总在第 5 节的{tab:models}中。'),
]

PROFILE_STATE_NOTE = [
    ('p', '本子系统选取四个状态会影响后续处理的对象：画像条目的状态决定它能否用于个性化；计划步骤的状态反映学生的真实进度；计划版本的状态决定哪一版计划正在生效；接收回执的状态决定一条学习记录是否需要重新处理。前三者分别对应实验三领域类中的“状态与置信度”、步骤反馈和“版本状态”，回执对应“处理状态”。'),
]


def build_profile():
    meta = dict(content_profile.META, doc_title=TITLE, dynamic_all=True)
    body = after(lift(content_profile.DYNAMIC), '状态图', PROFILE_STATE_NOTE)
    return meta, PROFILE_INTRO + body + summary(PROFILE_ROWS)


class Exp4Report(TexReport):
    """Same body as the SRS, with the plain title block used by the earlier lab reports."""

    def cover(self):
        m = self.meta
        self.w(r'\begin{center}')
        self.w(r'{\heiti\bfseries\zihao{2} ' + esc(TITLE) + r'\par}')
        self.w(r'\vspace{2.2ex}')
        self.w(r'{\heiti\zihao{4} Synapse Link 智能学习辅助平台\quad ' + esc(m['scope']) + r'子系统\par}')
        self.w(r'\vspace{1.4ex}')
        self.w(r'{\zihao{-4} ' + m['id'] + r'\quad ' + esc(m['name']) + r'\par}')
        self.w(r'\end{center}')
        self.w(r'\vspace{1.5ex}')


class Mod:
    def __init__(self, fn):
        self.build = fn


if __name__ == '__main__':
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'tex_exp4'
    outdir.mkdir(parents=True, exist_ok=True)
    for fn in (build_work, build_profile):
        print(*compile_doc(Mod(fn), outdir, suffix='实验4', report=Exp4Report))
