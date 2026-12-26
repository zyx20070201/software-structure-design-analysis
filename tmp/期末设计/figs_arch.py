"""Architecture figures shared by both reports, plus the package/component views of each subsystem."""
from lib import Arch, tw, INK


def context():
    a = Arch(900, 500)
    a.box('stu', 14, 150, 104, 60, '学生', ['浏览器'], stereo='«actor»')
    a.box('ops', 14, 350, 104, 60, '维护人员', ['终端'], stereo='«actor»')
    a.layer(262, 30, 400, 430, 'Synapse Link 智能学习辅助平台', key='sys', stereo='«system»')
    a.comp('w', 286, 74, 352, 130, '课程资源与智能学习工作台子系统',
           ['账户与课程、资源与索引、媒体解析、', '工作台与会话、智能体、生成制品、', '学习实践、课程知识图谱', '（朱业鑫）'], stereo='«subsystem»')
    a.comp('p', 286, 300, 352, 130, '学习画像与个性化规划子系统',
           ['学习记录与诊断、学习状态归并、', '画像与长期记忆治理、', '规划引擎与计划生命周期', '（于子强）'], stereo='«subsystem»')
    ext = [('llm', '大模型服务', '对话、结构化 JSON'), ('emb', '检索增强服务', '向量化、重排、向量库'), ('med', '媒体解析服务', '转写、字幕、关键帧'),
           ('ren', '渲染与转换服务', '演示、动画、文档预览'), ('exe', '代码执行服务', '隔离沙箱'), ('net', '网络资源服务', '搜索、网页正文')]
    for i, (k, t, s) in enumerate(ext):
        a.box(k, 735, 24 + i * 74, 152, 56, t, [s], stereo=None, dash='6 3')
    a.link('stu', 'w', 'HTTP / JSON\nSSE 事件流', sides=('r', 'l'), fr=(.35, None), arrow='both', label_at=(190, 148))
    a.link('stu', 'p', None, sides=('r', 'l'), fr=(.8, .3), arrow='both', mid=190)
    a.link('ops', 'sys', '部署脚本\n健康检查', sides=('r', 'l'), fr=(.6, None), arrow='end', label_at=(190, 412))
    a.link('w', 'p', '①②④⑤ 进程内调用\n③ 页面跳转', sides=('b', 't'), arrow='both', label_at=(545, 252))
    for i, (k, t, s) in enumerate(ext):
        a.link('sys', k, sides=('r', 'l'), fr=(None, .5), arrow='end')
    a.text(887, 484, '虚线框为外部服务，地址与密钥由环境变量配置', 11.5, anchor='end')
    return a.render('a_context')


def layers():
    a = Arch(900, 672)
    H = [('表示层', 20, 92), ('接入层', 140, 84), ('业务服务层', 252, 168), ('平台支撑层', 448, 96), ('数据层', 572, 84)]
    for k, (t, y, h) in enumerate(H):
        a.layer(20, y, 860, h, t, key=f'L{k}', side=True)
    for i, (t, r) in enumerate([('页面 pages', '课程、工作台、图谱、登录'), ('组件 components', '学习终端、编辑器、制品面板、画像与规划面板'),
                                ('状态 store', 'zustand：工作台、文件树、登录'), ('接口客户端 services', '学习、文件、工作台等 8 个')]):
        a.box(f'f{i}', 66 + i * 202, 32, 194, 68, t, [r])
    for i, (t, r) in enumerate([('中间件 middleware', '安全响应头、登录与归属校验、限流'), ('路由 routes', '11 组 REST 路由、SSE 输出'), ('控制器 controllers', '参数校验、上传处理、错误转换')]):
        a.box(f'r{i}', 66 + i * 270, 150, 262, 62, t, [r])
    a.layer(66, 262, 478, 148, '课程资源与智能学习工作台')
    a.layer(552, 262, 318, 148, '学习画像与个性化规划')
    w = ['账户与访问', '资源目录', '索引与检索', '媒体解析', '工作台现场', '课程会话', '智能体', '生成制品', '学习实践', '课程图谱']
    for i, t in enumerate(w):
        a.box(f'w{i}', 74 + (i % 5) * 93.5, 292 + (i // 5) * 58, 88, 50, t)
    p = ['学习事件', '诊断与追踪', '学习状态', '画像与记忆', '规划引擎', '计划生命周期']
    for i, t in enumerate(p):
        a.box(f'p{i}', 560 + (i % 3) * 102, 292 + (i // 3) * 58, 97, 50, t)
    for i, (t, r) in enumerate([('模型接入', '四类提供方统一调用'), ('后台作业', '并发 2、重试、取消'), ('运行记录', 'LearningRun / Step'), ('数据访问', 'Prisma、超时重试'), ('健康检查', '能力状态汇总')]):
        a.box(f's{i}', 66 + i * 162, 466, 154, 60, t, [r])
    a.cyl('db', 66, 582, 190, 64, 'SQLite（WAL）', ['50 张表'])
    a.cyl('fs', 268, 582, 170, 64, '文件存储', ['uploads 目录'])
    a.cyl('qd', 450, 582, 170, 64, 'Qdrant', ['1024 维片段向量'])
    a.box('ex', 632, 586, 238, 56, '外部服务', ['大模型、向量化、转写、沙箱、渲染、搜索'], dash='6 3')
    for k, l in enumerate(['HTTP / SSE', '«call»', '«use»', '«access»']):
        a.dep(f'L{k}', f'L{k+1}', None)
        a.text(462, (H[k][1] + H[k][2] + H[k + 1][1]) / 2, l, 11, anchor='start')
    return a.render('a_layers')


def packages():
    """Overall package diagram: every dependency carries its stereotype and purpose."""
    a = Arch(900, 850)
    a.pkg('fe', 150, 34, 600, 72, 'frontend（表示层）', outer=True)
    for i, (t, r) in enumerate([('pages', '页面'), ('components', '界面组件'), ('store', '界面状态'), ('services', '接口客户端')]):
        a.pkg(f'fe{i}', 164 + i * 147, 55, 130, 42, t, [r])
    a.pkg('api', 150, 176, 600, 72, 'access（接入层）', outer=True)
    for i, (t, r) in enumerate([('middleware', '校验、限流'), ('routes', '路由'), ('controllers', '控制器'), ('validators', '请求校验')]):
        a.pkg(f'api{i}', 164 + i * 147, 197, 130, 42, t, [r])
    a.pkg('W', 26, 340, 472, 206, 'learningspace（工作台子系统）', outer=True)
    ws = [('account', '账户与访问'), ('resource', '资源目录'), ('knowledge', '索引与检索'), ('media', '媒体解析'), ('workbench', '工作台现场'),
          ('conversation', '课程会话'), ('agent', '智能体'), ('studio', '生成制品'), ('practice', '学习实践'), ('graph', '课程图谱')]
    for i, (t, r) in enumerate(ws):
        a.pkg(f'w{i}', 38 + (i % 4) * 113, 366 + (i // 4) * 60, 104, 42, t, [r])
    a.pkg('P', 640, 340, 246, 206, 'learnerplanning（规划子系统）', outer=True)
    ps = [('event', '学习事件'), ('diagnosis', '诊断追踪'), ('state', '学习状态'), ('profile', '画像与记忆'), ('planning', '规划引擎'), ('plan', '计划生命周期')]
    for i, (t, r) in enumerate(ps):
        a.pkg(f'p{i}', 652 + (i % 2) * 116, 366 + (i // 2) * 60, 106, 42, t, [r])
    a.pkg('pf', 150, 640, 600, 72, 'platform（平台支撑层）', outer=True)
    for i, (t, r) in enumerate([('model', '模型接入'), ('job', '后台作业'), ('run', '运行记录'), ('config', '数据库与环境'), ('utils / types', '公共类型')]):
        a.pkg(f'pf{i}', 160 + i * 118, 661, 108, 42, t, [r])
    a.pkg('st', 150, 790, 270, 44, 'storage', ['LocalStorageService：原件与生成文件'], stereo=None)
    a.pkg('lib', 480, 790, 270, 44, '@prisma/client', ['ORM 与 SQLite 驱动'], stereo=None)
    a.dep('fe', 'api', '«access» REST 与 SSE', label_at=(450, 140))
    a.dep('api', 'W', '«use» 调用业务服务', fr=(.3, None), label_at=(330, 292))
    a.dep('api', 'P', '«use» 调用业务服务', sides=('r', 't'), fr=(.5, .92), label_at=(836, 270))
    a.dep('W', 'P', '«use» ② 活动记录\n④ 有效画像\n⑤ 计划候选', sides=('r', 'l'), fr=(.38, .38), label_at=(572, 384), off=(0, 0))
    a.dep('P', 'W', '«use» ① 课程证据\n先修关系、工作台', sides=('l', 'r'), fr=(.72, .72), label_at=(572, 514))
    a.dep('W', 'pf', '«use» 模型、作业、运行', fr=(.8, None), label_at=(404, 590))
    a.dep('P', 'pf', '«use» 模型、运行', fr=(.2, None), label_at=(689, 590))
    a.dep('api', 'pf', '«import» 数据库连接', sides=('b', 't'), fr=(.6, .6), via=[(510, 296), (516, 296), (516, 602), (546, 602)], label_at=(546, 600)) if False else None
    a.dep('pf', 'lib', '«import» 数据访问', fr=(None, .5), label_at=(615, 746))
    a.dep('W', 'st', '«access» 读写原件', sides=('b', 'l'), fr=(.12, .5), label_at=(83, 700))
    return a.render('a_packages')


def components():
    a = Arch(900, 850)
    a.comp('ui', 250, 16, 400, 66, '学习平台前端', ['React 单页应用：课程页、工作台、图谱页、画像与计划面板'])
    a.comp('gw', 250, 136, 400, 66, 'API 接入构件', ['路由、中间件与控制器；SSE 输出'])
    a.layer(16, 270, 522, 290, '课程资源与智能学习工作台子系统', key='W', stereo='«subsystem»')
    a.layer(672, 270, 212, 394, '画像与规划子系统', key='P', stereo='«subsystem»')
    a.comp('res', 28, 310, 124, 74, '资源与索引', ['目录、解析、检索'])
    a.comp('wb', 215, 310, 124, 74, '工作台与会话', ['现场、上下文'])
    a.comp('st', 402, 310, 124, 74, '生成制品', ['生成、审查、渲染'])
    a.comp('kg', 28, 460, 124, 74, '课程知识图谱', ['概念、先修、推理'])
    a.comp('ag', 215, 460, 124, 74, '智能体运行时', ['决策、工具、审批'])
    a.comp('pr', 402, 460, 124, 74, '学习实践', ['练习、卡片、代码'])
    a.comp('ls', 690, 310, 164, 74, '学习事件与状态', ['采集、诊断、归并'])
    a.comp('pf', 690, 440, 164, 74, '画像与记忆', ['条目、治理'])
    a.comp('pl', 690, 570, 164, 74, '规划与计划', ['路径、版本、反馈'])
    a.asm('ui', 'gw', 'IHttpApi（REST 接口、SSE 事件流）')
    a.asm('gw', 'W', 'IWorkspaceServices', fr=(.12, None), sides=('b', 't'), label_at=(228, 236))
    a.asm('gw', 'P', 'IPlanningServices', fr=(.5, .5), sides=('r', 't'), label_at=(842, 220))
    a.asm('ag', 'st', 'IStudioGeneration', sides=('t', 'b'), fr=(.8, .3), label_at=(400, 443), mid=419)
    a.asm('ag', 'res', 'ICourseEvidence', sides=('t', 'b'), fr=(.2, .7), label_at=(166, 443), mid=419)
    a.asm('ag', 'kg', None, sides=('l', 'r'))
    a.text(184, 519, 'ICourse', 10.5); a.text(184, 532, 'Graph', 10.5)
    a.asm('st', 'wb', None, sides=('l', 'r'))
    a.text(370, 327, 'IContext', 10.5)
    a.asm('wb', 'res', None, sides=('l', 'r'))
    a.text(184, 327, 'IEvidence', 10.5)
    a.asm('st', 'ls', '④ ILearnerContext', sides=('r', 'l'), fr=(.3, None), label_at=(604, 312))
    a.asm('pr', 'ls', '② ILearningRecord', sides=('r', 'l'), fr=(.3, .8), mid=640, label_at=(614, 462), t=.68)
    a.asm('st', 'pl', '⑤ IPlanCandidate', sides=('r', 'l'), fr=(.8, .3), mid=553, label_at=(614, 576), t=.75)
    a.asm('pl', 'kg', '① ICourseEvidence、ICourseGraph', sides=('l', 'b'), fr=(.8, .5), via=[(650, 629), (650, 600), (90, 600)], label_at=(440, 579))
    a.asm('pf', 'ls', None, sides=('t', 'b'))
    a.asm('pl', 'ls', None, sides=('r', 'r'), fr=(.5, .5), via=[(870, 607), (870, 347)])
    a.layer(16, 716, 868, 116, '平台支撑', key='S')
    a.comp('mo', 30, 744, 198, 74, '模型接入', ['IModelProvider'])
    a.comp('jb', 242, 744, 198, 74, '后台作业与运行记录', ['IJobQueue、IRunLog'])
    a.comp('da', 454, 744, 206, 74, '数据访问与文件存储', ['PrismaClient、IFileStorage'])
    a.comp('ex', 674, 744, 198, 74, '外部服务适配', ['检索、媒体、沙箱、渲染'])
    a.asm('W', 'S', 'IModelProvider、IJobQueue、IFileStorage', fr=(.5, None), label_at=(420, 650))
    a.asm('P', 'S', 'IModelProvider、IRunLog', fr=(.5, None), label_at=(692, 690))
    return a.render('a_components')


def deploy():
    a = Arch(900, 690)
    a.node3d('cl', 14, 40, 170, 120, '学生终端', '«device»')
    a.comp('br', 26, 74, 146, 72, '浏览器', ['React 单页应用'], stereo='«browser»')
    a.node3d('sv', 280, 40, 596, 414, '应用服务器', '«device»  Linux')
    a.node3d('nd1', 298, 88, 240, 96, '生产网关进程', '«process»')
    a.box('g1', 312, 118, 212, 54, 'production-gateway.mjs', ['静态文件与 /api 反向代理'], stereo='«artifact»', size=11)
    a.node3d('nd2', 298, 234, 240, 204, '后端进程（Node.js）', '«process»')
    a.box('b1', 312, 264, 212, 50, 'Express 应用', ['路由与业务服务'], stereo='«artifact»', size=11)
    a.box('b2', 312, 322, 212, 48, '后台作业与索引队列', ['与请求同进程，内存调度'], size=11)
    a.box('b3', 312, 378, 212, 48, '渲染子进程', ['Manim、HyperFrames'], size=11, dash='5 3')
    a.cyl('db', 612, 84, 112, 80, 'SQLite', ['dev.db（WAL）'])
    a.cyl('fs', 744, 84, 112, 80, '文件目录', ['uploads/'])
    a.node3d('dk', 612, 212, 246, 134, 'Docker 引擎', '«executionEnvironment»')
    a.box('j1', 624, 244, 104, 42, 'judge0-server', [], stereo='«container»', size=11)
    a.box('j2', 742, 244, 104, 42, 'judge0-worker', [], stereo='«container»', size=11)
    a.box('j3', 624, 294, 104, 42, 'postgres 13', [], stereo='«container»', size=11)
    a.box('j4', 742, 294, 104, 42, 'redis 6', [], stereo='«container»', size=11)
    a.node3d('as', 612, 390, 246, 48, '本地转写服务', '«process»')
    a.node3d('gp', 280, 530, 280, 140, '模型与检索服务主机', '«device»')
    a.box('e1', 294, 562, 122, 44, '向量化与重排', ['bge-m3 等'], size=11)
    a.box('e2', 424, 562, 122, 44, 'Qdrant', ['向量库'], size=11)
    a.box('e3', 294, 614, 122, 44, '视频分析服务', [], size=11)
    a.box('e4', 424, 614, 122, 44, '课程图谱抽取', [], size=11)
    a.node3d('cd', 612, 530, 246, 140, '第三方云服务', '«external»')
    a.box('c1', 626, 562, 104, 44, '大模型接口', [], size=11)
    a.box('c2', 740, 562, 104, 44, '网络搜索', [], size=11)
    a.box('c3', 626, 614, 104, 44, '演示文稿生成', [], size=11)
    a.box('c4', 740, 614, 104, 44, '文档转换', [], size=11)
    a.link('cl', 'nd1', 'HTTP :8080', sides=('r', 'l'), fr=(.6, None), label_at=(238, 100))
    a.link('nd1', 'nd2', 'HTTP 127.0.0.1:3001', label_at=(418, 206))
    a.link('nd2', 'db', '文件 I/O', sides=('r', 'l'), fr=(.12, .7), label_at=(576, 150), mid=572)
    a.link('nd2', 'fs', None, sides=('r', 'b'), fr=(.2, .5), via=[(590, 274.8), (590, 190), (800, 190)])
    a.link('nd2', 'dk', 'HTTP\n:2358', sides=('r', 'l'), fr=(.4, None), label_at=(582, 336))
    a.link('nd2', 'as', 'HTTP', sides=('r', 'l'), fr=(None, .5), label_at=(582, 404))
    a.link('nd2', 'gp', 'HTTP（环境变量配置地址）', sides=('b', 't'), fr=(.5, None), label_at=(418, 490))
    a.link('nd2', 'cd', 'HTTPS', sides=('b', 't'), fr=(.92, .4), mid=500, label_at=(640, 488))
    return a.render('a_deploy')


def runtime():
    a = Arch(900, 560)
    a.layer(16, 16, 868, 432, '后端进程（单个 Node.js 事件循环）', key='P', stereo='«process»')
    a.box('q', 34, 56, 236, 72, 'HTTP 请求处理', ['中间件 → 路由 → 业务服务', '普通请求返回 JSON，对话返回 SSE 流'], stereo='«异步任务»')
    a.box('job', 332, 56, 236, 72, 'BackgroundJobService', ['内存队列，最多 2 个作业并发', '失败后 3 秒重试，至多 3 次'], stereo='«作业队列»')
    a.box('idx', 630, 56, 236, 72, 'KnowledgeIndexQueueService', ['每 2 秒取一条，每次处理 1 条', '任务状态保存在数据库'], stereo='«轮询队列»')
    a.box('run', 34, 206, 236, 72, 'MclOrchestrator', ['计划生成：先登记运行，再异步执行', '各阶段写入 LearningRunStep'], stereo='«异步运行»')
    a.box('kg', 332, 206, 236, 72, 'CourseGraphBuildJobService', ['图谱构建进度保存在内存', '前端按作业号查询'], stereo='«异步运行»')
    a.box('ren', 630, 206, 236, 72, 'StudioRenderJobService', ['任务状态保存在数据库', '由子进程完成渲染'], stereo='«异步运行»')
    a.box('mem', 34, 356, 236, 72, '进程内状态', ['登录会话、限流计数、', '后台作业与图谱构建进度'], stereo='«内存»', dash='5 3')
    a.cyl('db', 332, 350, 236, 82, 'SQLite（WAL）', ['单连接写入，忙等待 30 秒', '连接超时按 150 ms×2ⁿ 重试'])
    a.box('sub', 630, 480, 236, 60, 'Manim / HyperFrames', ['超时后终止'], stereo='«子进程»')
    a.box('ext', 332, 480, 236, 60, '转写、视频分析、大模型', ['超时与中止信号控制'], stereo='«外部服务»', dash='6 3')
    a.link('q', 'job', 'enqueue()', sides=('r', 'l'), arrow='end', label_at=(301, 80), size=11)
    a.link('job', 'idx', '分析结果重建索引', sides=('r', 'l'), arrow=None, label_at=(598, 150), size=10.5) if False else None
    a.link('q', 'idx', 'enqueueFile()：登记索引任务', sides=('b', 'b'), fr=(.7, .3), via=[(199.2, 160), (700.8, 160)], arrow='end', label_at=(450, 160))
    a.link('q', 'run', 'startPlanningRun()', sides=('b', 't'), fr=(.3, None), arrow='end', label_at=(109, 180))
    a.link('q', 'kg', None, sides=('b', 't'), fr=(.85, .3), mid=184, arrow='end')
    a.link('q', 'ren', None, sides=('b', 't'), fr=(.85, .7), mid=184, arrow='end')
    a.text(505, 195, 'start()、enqueue()：立即返回作业号', 11)
    a.link('run', 'db', '运行与步骤', sides=('b', 't'), fr=(.8, .25), arrow='end', mid=318, label_at=(300, 306))
    a.link('kg', 'db', None, sides=('b', 't'), arrow='end')
    a.link('ren', 'db', None, sides=('b', 'r'), fr=(.3, .5), arrow='end')
    a.link('q', 'mem', None, sides=('l', 'l'), fr=(.5, .5), via=[(25, 92), (25, 392)], arrow='end')
    a.link('ren', 'sub', 'execFile()', sides=('b', 't'), arrow='end', fr=(.6, .6), label_at=(766, 400))
    a.link('job', 'ext', None, sides=('r', 'r'), fr=(.8, .5), via=[(599, 113.6), (599, 510)], arrow='end')
    return a.render('a_runtime')


if __name__ == '__main__':
    import sys
    fs = [context, layers, packages, components, deploy, runtime]
    for f in fs:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            print(f())
