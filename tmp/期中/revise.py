from pathlib import Path
p=Path(__file__).parent/'build.py'
s=p.read_text()
a=s.index('def case(x):');b=s.index('for start in range(0,27,2):',a)
s=s[:a]+'''# Each branch is classified by its business result, with mixed branches split.
branch={
 1:((1,),(0,)), 2:((0,1,2),(3,)),3:((0,),(1,2)),4:((),(0,1)),
 5:((1,),(0,2)),6:((2,),(0,1)),7:((2,),(0,1)),8:((2,),(0,1)),
 9:((0,1),(2,)),10:((0,1),(2,)),11:((0,1),(2,)),12:((0,1),(2,)),
 13:((),(0,1)),14:((0,2),(1,)),15:((1,),(0,)),16:((),(0,1)),
 17:((0,),(1,2)),18:((0,),(1,2)),19:((0,1),(2,)),20:((0,),(1,2)),
 21:((1,2),(0,)),22:((0,1),()),23:((0,1),(2,)),
 24:((0,1),(2,3)),25:((1,2),(0,)),26:((),(0,1,2)),27:((1,),(0,2))
}
extras={
 4:('学生取消删除时，系统保留原资源。','下载失败时，系统提示重试。'),
 13:('学生请求重新生成时，系统转入 UC12 并保留原件。','渲染失败或超时时，系统保留已保存的结构化内容，并提供独立的导出重试入口。'),
 15:('系统收到同一反馈时返回已有记录。','保存失败时提示学生重试。'),
 16:('学生可取消尚可终止的任务。查询或重试同一次运行时，系统复用已保存的执行结果与证据。',''),
 22:('系统收到相同提交标识时返回既有反馈。','网络中断时，系统提示按原反馈标识重试。')
}
def case(x):
    num=int(x['id'][2:])
    h('用例名称  '+x['id']+' '+x['name'],3)
    lead('用例简述',clean(x['goal']),True)
    lead('参与者',clean(x['actors'].rstrip('。')+'。'),True)
    lead('标准事件流',' '.join(f'{j}. {clean(s)}' for j,s in enumerate(x['steps'],1)),True)
    lead('前置事件流',clean(x['pre']+' '+x['trigger']+' '+x['inputs']),True)
    lead('后置事件流',clean(x['success']),True)
    alternate,exception=branch[num]
    extra_alt,extra_exc=extras.get(num,('',''))
    def sequence(indices,extra):
        items=[re.sub(r'^\\d+[a-z]\\s+','',x['alts'][i]) for i in indices]
        if extra:items.append(extra)
        return ' '.join(f'{j}. {clean(t)}' for j,t in enumerate(items,1))
    lead('备用事件流',sequence(alternate,extra_alt) or '按标准事件流处理。',True)
    lead('异常事件流',' '.join(filter(None,[sequence(exception,extra_exc),clean(x['failure'])])),True)
''' +s[b:]
s=s.replace("应{{", "应{{").replace('备用事件流\',sequence(alternate,extra_alt) or \'按标准事件流处理。','备用事件流\',sequence(alternate,extra_alt) or \'—')
s=s.replace("3:((", "3:((")
# Use concise, explicit labels for branches presented without original step tags.
s=s.replace("4:((),(0,1))", "4:((),(0,1))")
p.write_text(s)
