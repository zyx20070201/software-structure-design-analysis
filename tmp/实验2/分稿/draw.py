from model import CASES, HERE, WORK, PROFILE
from math import sqrt
import html

# Use the same symbols and font as the original experiment report.
source = (HERE.parent / 'draw.py').read_text()
exec(source[source.index('def esc(s):'):source.index('# Each association view')])
C = CASES
P = HERE / 'diagrams'
P.mkdir(exist_ok=True)

def uc_id(number):
    return f'UC{number:02}'

def view(key, title, numbers, primary='学生', support=(), actorless=()):
    height = max(420, len(numbers) * 108 + 115, len(support) * 116 + 60)
    s = SVG(1200, height)
    s.bound(title, 207, 16, 785, height - 32)
    ay = (height - 45) / 2
    s.actor(103, ay, primary)
    pos = {number: (600, 105 + i * (height - 165) / max(1, len(numbers) - 1))
           for i, number in enumerate(numbers)}
    if len(numbers) == 1:
        pos[numbers[0]] = (600, ay - 12)
    for number, (x, y) in pos.items():
        if number not in actorless:
            s.line([(126, ay - 12), (x - 228, y)])
    for i, (label, ids) in enumerate(support):
        y = 76 if len(support) > 1 else ay
        if len(support) > 1:
            y += i * (height - 188) / (len(support) - 1)
        s.actor(1090, y, label)
        for number in ids:
            x, target = pos[number]
            s.line([(x + 228, target), (1067, y - 12)])
    for number, (x, y) in pos.items():
        s.uc(uc_id(number), x, y, 228, 41)
    s.save(key)

for key, label, numbers, support in [
    ('resources', '账户与课程资源', (1, 2, 3, 4, 5, 6),
     [('网络资源|服务',(3,)),('检索增强|服务',(5,)),('音视频分析|服务',(6,)),('大模型|服务',(6,))]),
    ('desk', '学习现场与问答', (7, 8, 9, 28), [('大模型|服务',(9,))]),
    ('agent', '智能体与资源生成', (10, 11, 12, 13),
     [('大模型|服务',(10, 12)), ('渲染导出|服务',(13,))]),
    ('practice', '练习与实验', (14, 15, 16), [('大模型|服务',(14,)), ('代码执行|服务',(16,))]),
    ('graph', '课程知识图谱', (17, 18), [('大模型|服务',(17,))]),
]:
    view(key, f'Synapse Link 工作台子系统 · {label}', numbers, support=support)
view('maintenance', 'Synapse Link 工作台子系统 · 运行维护', (24,), '维护人员',
     [('外部能力|服务',(24,))])
view('profile', 'Synapse Link 画像与规划子系统 · 学习画像', (19, 20, 29),
     support=[('工作台|子系统', (29,))], actorless=(29,))
view('plan', 'Synapse Link 画像与规划子系统 · 学习计划', (21, 22, 23),
     support=[('大模型|服务', (21, 23))])

def includes(key, title, left, target, support=None):
    height = max(300, 163 + len(left)*116)
    s = SVG(1200, height)
    s.bound(title, 14, 17, 982 if support else 1172, height - 34)
    x_right = 775 if support else 884
    y_right = (height + 30) / 2
    rx_right = 194 if support else 225
    s.uc(uc_id(target), x_right, y_right, rx_right, 45)
    for number, y in zip(left, [y_right+(i-(len(left)-1)/2)*112 for i in range(len(left))]):
        x = 253 if support else 300
        s.uc(uc_id(number), x, y, 210, 41)
        x0 = x + 210
        x1 = x_right - rx_right
        if y == y_right:
            s.line([(x0, y), (x1, y)], True, True)
            s.text((x0+x1)/2, y-12, '«include»', 21)
        else:
            channel = x1-28
            offset = 26 if y>y_right else -26
            end = x_right - rx_right*sqrt(1-(offset/45)**2)
            elbow = channel if abs(y-y_right)<100 else channel-23
            s.line([(x0,y),(elbow,y),(elbow,y_right+offset),(end,y_right+offset)], True, True)
            s.text((x0+elbow)/2, y-11, '«include»', 21)
    if support:
        s.actor(1100,y_right+12,support)
        s.line([(x_right+rx_right,y_right),(1077,y_right)],False)
    s.save(key)

includes('work_evidence', 'Synapse Link 工作台子系统 · 课程资料证据复用', (9,12,17), 25, '检索增强|服务')
includes('work_feedback', 'Synapse Link 工作台子系统 · 活动记录复用', (14,15,16), 27)
includes('plan_evidence', 'Synapse Link 画像与规划子系统 · 课程资料证据复用', (21,), 25, '检索增强|服务')

s = SVG(1200, 420)
s.bound('Synapse Link 工作台子系统 · 写入审批与生成结果校验', 14, 18, 982, 384)
for number, x, y in [(10,260,135),(11,767,135),(12,260,328),(26,767,328)]:
    s.uc(uc_id(number), x,y,215,45)
s.line([(552,135),(475,135)],True,True)
s.text(514,120,'«extend»',22)
s.text(505,225,'扩展点 EP1  写入前检查',22)
s.text(505,261,'条件  本次准备写入且尚无有效授权',22)
s.line([(475,328),(552,328)],True,True)
s.text(514,313,'«include»',22)
s.actor(1100, 340, '渲染导出|服务')
s.line([(982,328), (1077,328)])
s.save('approval')
