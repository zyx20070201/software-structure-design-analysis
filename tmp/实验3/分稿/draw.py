from pathlib import Path
from model import BASE, CLASSES, REL

source = (BASE/'draw.py').read_text()
exec(source[:source.index('# 1 resource identity')])
P = Path(__file__).resolve().parent / 'diagrams'
C, R = CLASSES, REL

s = view('entries', [['D37','D05'],['D09','D19']])
s.edge('R67')
s.edge('R74','B','T',pos=(205,245))
s.edge('R75','R.78','T.8',via=[(495,162),(495,238),(900,238)],pos=(677,235))
s.text(510,490,'打开时校验目标及课程；返回位置由计划版本和步骤共同确定',18)
s.save('entries')

s = view('receipt', [['D29','D42'],['D30','D34']])
s.edge('R77')
s.edge('R53','B','T',pos=(205,245))
s.edge('R55')
s.text(500,490,'同一事件复用回执；证据与有效状态依据核验结果更新',18)
s.save('receipt')

s = view('plan_basis', [['D36','D18'],['V02','V04']])
s.edge('R76')
s.edge('R28','B.25','T',via=[(707.5,235),(205,235)],pos=(400,231))
s.edge('R27','B.75','T',pos=(915,245))
s.text(500,490,'计划版本保留当时采用的课程证据；回查来源时核验当前权限',18)
s.save('plan_basis')

for profile, pairs in [
    ('work_services', [('S01','D18','获取限定范围证据'),('S02','D14','协调受控行动'),('S03','D20','生成、校验与保存')]),
    ('profile_services', [('S04','D30','提取与归并有效证据'),('S05','D36','生成、修订或回滚')]),
]:
    s = SVG(250*len(pairs)+10)
    for row, (service, target, label) in enumerate(pairs):
        s.node(service,0,row)
        s.node(target,1,row)
        a = s.port(service,'R')
        s.line([a,s.port(target,'L')],True,'open')
        s.text(500,a[1]-15,label,18,bg=True)
    s.save(profile)
