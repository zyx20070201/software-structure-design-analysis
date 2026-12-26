"""Chapters shared by both design reports: teamwork, constraints, overall architecture, contracts."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / '期中修订'))
from content_common import ZHU, YU  # noqa: E402

DATE = '2026 年 12 月'

HANDOFF = [
    ('① 课程证据', '规划 → 工作台', 'ICourseEvidence', '按资料范围检索片段、读取图谱、查询先修缺口。结果带资料标识、片段标识与定位。', '规划侧捕获异常并按空结果继续，在计划中标明资料缺口。'),
    ('② 活动记录', '工作台 → 规划', 'ILearningRecord', '作答、复习、代码运行、问答等已保存的事实，附原标识与实际结果。', '工作台先保存事实再交付；交付失败只记日志，不回滚原结果。'),
    ('③ 推荐入口', '规划 → 工作台', '页面路由', '工作台标识与 resourceId。', '工作台打开前校验归属；资源失效时停留在工作台并提示。'),
    ('④ 有效画像', '工作台 → 规划', 'ILearnerContext', '面向讲解、出题、生成等用途裁剪过的学习上下文，已套用学生的更正、降权和删除。', '取不到时使用缺省上下文，问答与生成照常进行。'),
    ('⑤ 计划候选', '工作台 → 规划', 'IPlanCandidate', '学习目标、目标概念、概念数上限；返回计划候选与规划轨迹。', '生成失败时当前计划不变。'),
]


def chapter_team():
    return [
        ('h1', '1  小组分工与协作'),
        ('h2', '1.1  成员与分工'),
        ('p', 'Synapse Link 是面向高校学生的智能学习辅助平台，支持“整理课程资料、在学习现场理解与练习、根据学习表现调整后续安排”这一学习闭环。小组沿用需求阶段的划分，把平台分为两个子系统，每人完成一个子系统的架构设计、详细设计和数据库逻辑设计。平台的总体架构、公共构件和跨子系统接口由两人共同确定，在两份报告中保持一致，分工见{tab:team}。'),
        ('table', 'team', '小组成员与分工', ['成员', '负责子系统', '负责的设计内容', '构件与数据表'], [
            (f'{ZHU[1]}\n{ZHU[0]}', '课程资源与智能学习工作台', '账户与访问控制，资源目录与存储，知识索引与检索，音视频解析，工作台与上下文，智能体运行时，生成制品，学习实践，课程知识图谱。对应用例 UC01–UC18、UC24–UC28。', 'C-W1 – C-W9\n33 张表'),
            (f'{YU[1]}\n{YU[0]}', '学习画像与个性化规划', '学习事件采集，诊断与知识追踪，学习状态，画像与记忆治理，规划引擎，计划生命周期。对应用例 UC19–UC23、UC29。', 'C-P1 – C-P6\n17 张表'),
            ('两人共同', '平台整体', '体系结构风格与分层，总体包图和构件图，跨子系统接口①–⑤，平台支撑构件，部署与并发方案，全库的键、外键与删除策略约定。', 'C-S1\n全库 50 张表'),
        ], [2.4, 3.0, 8.4, 3.0]),
        ('h2', '1.2  子系统协作'),
        ('p', '{fig:boundary}是需求阶段确定的功能分区与协作路径。设计阶段把其中五条交接路径落实为接口：四条是后端进程内的服务调用，第③条是前端页面路由。每条路径由提供方定义数据格式，由使用方处理失败，见{tab:handoff}。'),
        ('fig', 'boundary', '平台分工与核心协作路径'),
        ('table', 'handoff', '跨子系统交接的设计落实', ['路径', '调用方向', '接口', '传递的数据', '失败处理'], HANDOFF, [2.2, 2.4, 2.8, 5.0, 4.6], {'compact': True, 'size': 9}),
        ('p', '这里的“调用方向”是代码中的依赖方向，与需求阶段描述的数据流向不一定相同。例如课程证据由工作台流向规划侧，但由规划侧主动调用检索与图谱服务取得。'),
        ('h2', '1.3  共同设计约定'),
        ('ul', [
            '**编号**　沿用需求阶段的用例（UC）、领域对象（D、V、S）和需求编号（W-FR、P-FR 等）。设计阶段新增构件编号 C-W1 – C-W9、C-P1 – C-P6 和公共构件 C-S1。',
            '**写入归属**　每张表有一个负责构件，由它规定结构和写入规则。跨子系统的业务写入必须经对方的服务完成，例如概念学习状态表 CourseKnowledgeLearnerState 随课程图谱归工作台侧，其中的掌握、薄弱与就绪估计由规划侧计算后经图谱接口写入。只有删除课程空间或工作台时，由删除流程直接清理两侧的从属记录。',
            '**归属键**　所有业务表都带课程空间标识 workspaceId，跨子系统调用必须传入该标识，查询条件必须包含它。',
            '**实现依据**　平台已经开发完成，两份报告由实现反推设计，类名、方法名、阈值和表结构以代码为准。凡是需求要求而当前实现没有做到的内容，以“※”标明为设计补充，并在 6.2 节集中列出，不与已实现的内容混写。',
        ]),
    ]


CONSTRAINTS = [
    ('运行环境', '单台 Linux 服务器部署主应用；向量化、视频分析等计算量大的服务可放在另一台主机，通过环境变量配置地址。', '后端采用单进程模块化结构；外部能力一律经网关类访问。'),
    ('技术栈', '前端 React 19、TypeScript、Vite；后端 Node.js、Express 5、TypeScript；Prisma 5 与 SQLite；Qdrant 向量库。', '前后端共用 TypeScript 的类型写法；表结构以 Prisma 模型描述。'),
    ('数据规模', '个人学习场景，同一课程的资源元数据不超过 1000 条（需求中的性能前提）。', '选用嵌入式数据库；写操作经单连接串行化。'),
    ('外部服务', '大模型、转写、沙箱、渲染等服务的可用性和响应时间不受本系统控制。', '所有外部调用设超时；失败时降级或保留中间结果。'),
    ('模型输出', '大模型的输出不稳定，可能缺字段、超出范围或编造来源。', '模型只产生候选，由程序校验结构和范围后才写库。'),
]

PRINCIPLES = [
    ('事实先于推断', '学生的作答、复习和资料原件先落库，再触发分析。分析失败时事实仍在，可以重做。'),
    ('单一写入者', '学习状态、计划、制品等核心数据各有唯一的写入构件，其他构件只能提议或读取，避免多处修改造成不一致。'),
    ('写操作可确认', '智能体的写入动作须经学生批准，计划修改先给出建议，由学生确认后写入。'),
    ('可降级', '向量检索、重排、模型润色等增强能力不可用时，退回词法检索、规则结果或缺省上下文，并告诉学生当前结果的局限。'),
    ('可回查', '检索结果带来源定位，状态变更带证据标识和版本快照，生成与规划过程保留运行步骤。'),
]

EXTERNAL = [
    ('大模型服务', '对话、流式回答、结构化 JSON 输出', 'AiModelProviderService', 'HTTPS；deepseek、openai、gemini、claude 四类提供方', '按用途选择模型；未配置时返回规则结果或明确提示'),
    ('检索增强服务', '文本向量化、重排、向量存取', 'EmbeddingService、VectorStoreService', 'HTTP；bge-m3、bge-reranker-v2-m3、Qdrant', '退回词法检索，结果中附提示'),
    ('媒体解析服务', '语音转写、字幕与关键帧、章节分析', 'VideoAnalysisService、AudioNoteService', 'HTTP 或本地进程；faster-whisper、FunASR', '保留原件与已得到的转写，任务可重试'),
    ('渲染与转换服务', '演示文稿、动画、办公文档预览', 'StudioRenderJobService、CloudConvertService', 'HTTPS 或子进程；Presenton、Manim、HyperFrames', '保留源文件，仅渲染状态记为失败'),
    ('代码执行服务', '在容器中编译运行学生代码', 'CodeExecutionService', 'HTTP；Judge0', '返回 502 与原因，不影响编辑器中的代码'),
    ('网络资源服务', '网页搜索与正文提取', 'ResourceDiscoveryService、WebSourceExtractionService', 'HTTPS；Exa、Tavily、直接抓取', '搜索为空或抓取失败时提示，不创建资源'),
]


def design_basis():
    """2.2 - 2.4, shared."""
    return [
        ('h2', '2.2  设计约束'),
        ('table', 'constraints', '设计约束及其影响', ['方面', '约束', '对设计的影响'], CONSTRAINTS, [2.0, 7.8, 7.0], {'compact': True}),
        ('h2', '2.3  设计原则'),
        ('p', '两个子系统遵守同样的五条原则，后文的构件划分和流程设计都可以对应到其中一条或几条。'),
        ('table', 'principles', '设计原则', ['原则', '含义'], PRINCIPLES, [2.8, 14.0], {'compact': True}),
        ('h2', '2.4  环境模型'),
        ('p', '{fig:a_context}给出系统与外部环境的边界。学生通过浏览器使用平台，普通操作采用 HTTP 与 JSON，问答和智能体任务采用 SSE 事件流逐段返回。维护人员通过部署脚本和健康检查接口运行平台。六类外部服务画成虚线框，它们不属于本系统，对应需求阶段的外部参与者。'),
        ('fig', 'a_context', '系统环境模型'),
        ('p', '外部服务只能由{tab:external}中列出的网关类访问，业务代码不直接拼接外部地址。更换服务商或服务停用时，改动限制在网关类内部。'),
        ('table', 'external', '外部服务与访问方式', ['外部服务', '提供的能力', '访问它的类', '协议与实现', '不可用时的处理'], EXTERNAL, [2.4, 3.3, 3.9, 3.9, 3.6], {'compact': True, 'size': 9}),
    ]


STYLES = [
    ('分层的模块化单体（选用）', '一个后端进程，内部按层和业务包划分。跨包调用是函数调用，可以共用数据库事务。', '部署简单；一次写入可在同一事务内完成；适合两人小组维护。', '构件间没有进程隔离，需要靠包依赖规则约束；单进程内的计算任务会占用事件循环。'),
    ('微服务', '每个子系统或构件独立部署，经网络协作。', '可独立扩容和发布。', '学习状态、计划和图谱之间写入关联多，需要分布式事务或补偿；个人学习场景没有相应的负载。'),
    ('以消息为中心的事件驱动', '活动、诊断、画像经消息中间件串联。', '生产者与消费者完全解耦。', '需要额外部署中间件；学生作答后希望很快看到状态变化，异步链路过长。'),
    ('前后端一体渲染', '服务端直接输出页面。', '首屏简单。', '工作台有大量编辑器、拖拽与流式输出，交互状态主要在浏览器端，不适合。'),
]

LOCAL_STYLES = [
    ('管道与过滤器', '资料索引、视频分析、画像生成、计划生成', '处理过程有固定的阶段顺序，每个阶段的输入输出明确，可以单独记录耗时、失败和降级结果。'),
    ('仓库', '课程图谱、学习状态', '多个构件围绕同一份数据协作，经唯一的写入服务读写，数据本身带证据和版本。'),
    ('解释器（决策循环）', '智能体运行时', '每一步由模型给出决策，由程序检查并执行工具，观察结果再进入下一步，步骤数不能预先确定。'),
    ('事件通知', '学习活动 → 诊断 → 学习状态', '活动保存后触发诊断。触发在进程内完成，以数据库中的事件表作为事实依据，不依赖消息中间件。'),
]

LAYERS = [
    ('表示层', '页面、界面组件、界面状态、接口客户端', '只经接口客户端访问后端；界面状态不作为业务数据的最终依据。'),
    ('接入层', '安全响应头、登录与归属校验、限流；11 组路由；参数校验与错误转换', '不含业务规则；把请求转为服务调用，把结果和异常转为统一的响应。'),
    ('业务服务层', '两个子系统的 16 个业务包', '承载全部业务规则；子系统之间只走①②④⑤对应的接口。'),
    ('平台支撑层', '模型接入、后台作业、运行记录、数据访问、健康检查', '不了解业务含义；不反向调用业务服务，业务处理函数以注册方式传入。'),
    ('数据层', 'SQLite、文件目录、Qdrant 与外部服务', '数据库保存事实，向量库只保存可重建的索引。'),
]

PKG_DEPS = [
    ('frontend → access', '«access»', '通过 REST 与 SSE 访问后端，两侧没有代码依赖，仅共享数据格式。'),
    ('access → learningspace、learnerplanning', '«use»', '路由和控制器调用业务服务。账户与课程空间的简单增删改由控制器直接访问数据库，其余业务规则都放在服务中。'),
    ('learningspace → learnerplanning', '«use»', '交付活动记录②，读取学习上下文④，请求计划候选⑤。'),
    ('learnerplanning → learningspace', '«use»', '检索课程证据①、读取先修关系、为计划绑定或创建工作台。'),
    ('两个子系统 → platform', '«use»', '调用模型、提交后台作业、登记运行步骤、取得数据库连接。'),
    ('learningspace → storage', '«access»', '读写原件和生成文件，路径由存储服务生成，业务侧只保存 storageKey。'),
    ('platform → @prisma/client', '«import»', '引入数据访问库，类型随 Prisma 模型生成。'),
]


def architecture_overall():
    return [
        ('h1', '3  体系结构设计'),
        ('h2', '3.1  体系结构风格的选择'),
        ('p', '候选方案的比较见{tab:styles}。平台面向个人学习，并发量小，但一次学习活动会依次影响事件、诊断、学习状态和课程图谱，写入之间的关联多。因此选择**分层的模块化单体**：整个后端是一个进程，按层组织，业务服务层再按子系统和业务包划分。计算量大或需要隔离的能力（代码执行、向量化、转写）放在进程之外，以外部服务的形式接入。'),
        ('table', 'styles', '候选体系结构比较', ['方案', '结构', '优点', '对本平台的不足'], STYLES, [3.2, 4.4, 4.0, 5.2], {'compact': True, 'size': 9}),
        ('p', '总体风格之下，个别构件的处理过程有自己的特点，采用了不同的局部风格，见{tab:local-styles}。'),
        ('table', 'local-styles', '局部采用的体系结构风格', ['风格', '用在哪里', '选用理由'], LOCAL_STYLES, [3.0, 5.0, 8.8], {'compact': True}),
        ('h2', '3.2  分层结构'),
        ('p', '系统分为五层，见{fig:a_layers}。上层只依赖相邻的下层，图中虚线箭头标出依赖方向和调用方式；各层的职责与约束见{tab:layers}。'),
        ('fig', 'a_layers', '系统分层结构'),
        ('table', 'layers', '各层职责与约束', ['层', '包含内容', '职责边界'], LAYERS, [2.2, 6.6, 8.0], {'compact': True}),
        ('h2', '3.3  包结构与依赖关系'),
        ('p', '{fig:a_packages}是全系统的包图。包之间的每条依赖都标注了构造型和用途：«use» 表示调用对方的服务，«access» 表示经协议或文件系统访问，«import» 表示引入代码库。依赖的具体含义见{tab:pkg-deps}。'),
        ('fig', 'a_packages', '系统总体包图'),
        ('table', 'pkg-deps', '顶层包之间的依赖', ['依赖', '构造型', '用途'], PKG_DEPS, [5.6, 2.0, 9.2], {'compact': True}),
        ('p', '两个子系统包之间存在双向依赖，这是学习闭环决定的：活动影响画像，画像又影响下一次活动。设计上把双向依赖限制在五个接口之内，并要求运行时的调用链不成环：交付活动记录②时，规划侧只写入自己的状态、更新图谱中的概念估计，不会反过来调用问答、生成或实践构件。'),
        ('p', '实现中的包是按服务文件的职责归并得到的逻辑包，业务服务目前集中放在 backend/src/services 目录下，其中智能体、制品和规划的部分代码已有独立子目录。'),
        ('h2', '3.4  平台构件图'),
        ('p', '{fig:a_components}从运行时协作的角度给出主要构件及其接口。圆形表示提供的接口，半圆表示需要的接口，两者相接表示装配关系。前端只依赖 IHttpApi；API 接入构件把请求分派给两个子系统；子系统之间以①②④⑤四个接口相连；所有外部能力都经平台支撑构件和网关类取得。'),
        ('fig', 'a_components', '平台构件图'),
    ]


CONTRACTS_CODE = r"""
// (*①*) ICourseEvidence: (*工作台侧提供，规划侧使用*)
knowledgeSearchService.search(input: {
  workspaceId: string; query: string; fileIds?: string[];
  limit?: number; requireDiversity?: boolean; candidateLimit?: number;
}): Promise<KnowledgeSearchResult[]>;   // chunkId, fileObjectId, score, metadata ...
courseKnowledgeReasoningService.getPrerequisiteGaps(input: {
  workspaceId: string; conceptIds?: string[];
}): Promise<{ targetConcept; prerequisite; readiness; weakness; relationWeight; gapScore }[]>;

// (*②*) ILearningRecord: (*规划侧提供，工作台侧使用*)
learningEventCollectionService.collect(input: {
  workspaceId: string; workbenchId?: string; goalId?: string; eventType: LearningEventType;
  object?: { type; id; title };
  interaction?: { messageId; userText; hintUsed; answerCorrect; score; ... };
  source?: { component; route; clientEventId }; confidence?: number; observedAt?: Date;
}): Promise<LearningEvent>;

// (*④*) ILearnerContext: (*规划侧提供，工作台侧使用*)
learnerStateContextAdapter.build(input: {
  workspaceId: string; workbenchId?: string; goalId?: string; tokenBudget?: number;
  audience?: 'general' | 'tutor' | 'planner' | 'quiz' | 'flashcard' | 'studio' | 'reflection';
}): Promise<{ summary; promptContext; learningSignals; guardrails; provenance }>;

// (*⑤*) IPlanCandidate: (*规划侧提供，工作台侧使用*)
knowledgeGraphPlanningAgentService.plan(input: {
  workspaceId: string; workbenchId?: string; goalId?: string;
  objective?: string; targetConcepts?: string[]; maxConcepts?: number;
}): Promise<LearningPlan & { planningTrace }>;
"""

CONTRACT_RULES = [
    ('①', 'workspaceId 必填；fileIds 给出时只在这些资料中检索。', '返回按得分排序的片段或缺口，可以为空；不抛出“无结果”异常。', '只读，可重复调用。'),
    ('②', '事实已保存；workspaceId 与 eventType 必填；有原消息或客户端标识时必须传入。', '返回事件记录；相同标识再次交付返回原事件。', '以 idempotencyKey 去重。镜像、序列识别和诊断失败不影响返回。'),
    ('③', '工作台与资源属于当前用户。', '打开工作台并定位到资源；步骤进度不变。', '只改变前端位置。'),
    ('④', 'workspaceId 必填；audience 决定裁剪方式。', '返回摘要、提示文本、分类信号、使用约束和来源版本；默认按 1600 的长度预算截断提示文本。', '首次调用时会为课程建立空的学习状态，除此之外只读。'),
    ('⑤', '课程空间存在；没有给出目标时取当前学习目标。', '返回候选计划，状态与版本字段齐全，但**尚未保存**。', '保存由计划生命周期构件单独完成。目标概念在图谱中不存在时会补建概念。'),
]


def contracts():
    return [
        ('p', '清单{lst:contracts}给出四个进程内接口的签名，第③条是页面路由，以查询参数 resourceId 指定要打开的资料。前置条件、返回约定和重复调用的行为见{tab:contract-rules}。'.replace('清单{lst', '{lst')),
        ('code', 'contracts', '跨子系统接口签名（省略部分可选字段）', CONTRACTS_CODE),
        ('table', 'contract-rules', '跨子系统接口约定', ['接口', '前置条件', '后置条件', '副作用与重复调用'], CONTRACT_RULES, [1.2, 5.2, 5.6, 4.8], {'compact': True, 'size': 9}),
    ]


NODES = [
    ('学生终端', '浏览器，加载前端单页应用', '—'),
    ('生产网关进程', '提供前端静态文件；把 /api 与 /health 转发到后端；检查静态路径不越界，后端不可达时返回 502', '对外 8080 端口'),
    ('后端进程', 'Express 应用、业务服务、后台作业与索引队列，启动渲染子进程', '仅监听本机 3001 端口'),
    ('SQLite 与文件目录', '与后端同机，经文件系统访问；备份时两者必须取自同一时刻', '本机文件'),
    ('Docker 引擎', 'Judge0 的服务与工作容器，及其 PostgreSQL、Redis', '本机 2358 端口'),
    ('模型与检索服务主机', '向量化与重排、Qdrant、视频分析、课程图谱抽取', '地址由环境变量配置'),
    ('第三方云服务', '大模型、网络搜索、演示文稿生成、文档转换', 'HTTPS 与密钥'),
]


def deployment():
    return [
        ('h2', '3.7  部署设计'),
        ('p', '部署结构见{fig:a_deploy}，各节点承担的内容见{tab:nodes}。学生只能访问生产网关，后端端口不对外开放。学生提交的代码只在 Docker 容器中运行，不进入后端进程。'),
        ('fig', 'a_deploy', '系统部署图'),
        ('table', 'nodes', '部署节点', ['节点', '承担的内容', '访问方式'], NODES, [3.6, 9.4, 3.8], {'compact': True}),
        ('p', '所有服务地址、密钥和超时时间都由环境变量给出，不写入代码或数据库。前端与后端经同一网关访问，浏览器中的登录 Cookie 因此属于同源请求。'),
        ('h2', '3.8  进程与并发设计'),
        ('p', '后端是单个 Node.js 进程，请求处理、作业和队列都在同一个事件循环中交替执行，见{fig:a_runtime}。长任务不在请求内等待，而是登记后立即返回标识，由前端查询进度。'),
        ('fig', 'a_runtime', '后端进程内的并发结构'),
        ('table', 'async', '异步执行方式', ['机制', '用于', '并发与重试', '状态保存在', '进程重启后'], [
            ('BackgroundJobService', '视频分析、录音转写、资料结构理解', '最多 2 个并行；失败 3 s 后重试，默认至多 3 次', '内存；结果写入资源元数据', '作业丢失，心跳超时后标为中断，可手动重试'),
            ('KnowledgeIndexQueueService', '资料索引', '每 2 s 轮询，逐条处理', '数据库', '超过 30 min 未更新的任务重新排队'),
            ('StudioRenderJobService', '制品渲染', '创建后异步执行，子进程超时终止', '数据库', '未完成的任务需手动重试'),
            ('MclOrchestrator', '计划生成', '每个请求一个异步运行', '数据库（运行与步骤）', '运行停留在 running，需重新发起'),
            ('CourseGraphBuildJobService', '课程图谱构建', '按文件顺序处理', '内存', '进度丢失，已写入的概念保留'),
        ], [4.2, 3.2, 3.9, 2.9, 3.4], {'compact': True, 'size': 9}),
        ('p', 'SQLite 采用 WAL 模式，读操作不阻塞写操作。连接数限制为 1，写操作在连接上排队，忙等待上限为 30 秒；连接超时由 withPrismaRetry 重试 4 次，等待时间从 150 毫秒起逐次加倍。需要保持一致的多表写入放在同一个事务中，事务内不调用模型或网络服务，避免长时间占用连接。'),
    ]


PLATFORM = [
    ('AiModelProviderService', '模型接入门面。按 useCase（对话、规划、图谱抽取等）选择提供方和模型，统一超时、流式输出和 JSON 结构化输出。', 'chat、chatStream、json、isConfigured、health'),
    ('BackgroundJobService', '内存作业队列。启动时由各业务服务注册处理函数，运行中按标识去重、重试和取消。', 'register、enqueue、get、cancel、stats'),
    ('LearningRunService', '记录一次长过程的输入、每个步骤的状态与摘要、最终结果，供前端显示进度和事后回查。', 'startRun、startStep、completeStep、failStep、completeRun、failRun'),
    ('SystemHealthService', '检查数据库、模型、向量化、重排、向量库和作业队列，给出当前检索方式：完整、仅向量或仅关键词。', 'check'),
    ('db（config）', '数据库连接、SQLite 参数、启动时的补充建表语句和超时重试。', 'prisma、configureSqliteConnection、withPrismaRetry'),
]


def platform_component(section, fig=False):
    out = [
        ('h2', f'{section}  C-S1 平台支撑构件'),
        ('p', '平台支撑构件由两个子系统共用，类图见{fig:w_cls_platform}，各类的职责见{tab:platform}。'),
        ('fig', 'w_cls_platform', '平台支撑构件类图'),
        ('table', 'platform', '平台支撑类说明', ['类', '职责', '主要操作'], PLATFORM, [4.2, 7.8, 4.8], {'compact': True, 'size': 9}),
        ('p', 'AiModelProviderService 采用**外观模式**，把四类提供方的请求格式差异隐藏在统一操作之后。BackgroundJobService 采用**命令与注册表**的组合：作业只携带类型名和参数，处理函数由业务服务在启动时注册，因此平台支撑层不依赖业务包。'),
    ]
    return out


ERRORS = [
    ('400', '参数缺失或格式不符', '指出缺少的字段'),
    ('401', '未登录、会话过期、口令不符（INVALID_CREDENTIALS）', '回到登录页'),
    ('403', '对象存在但不属于当前用户', '提示无权访问，不返回对象内容'),
    ('404', '对象不存在', '提示对象已不存在'),
    ('409', '同名冲突，或笔记的基准内容已变化', '返回当前内容，由学生选择合并或另存'),
    ('429', '登录或注册过于频繁', '按 Retry-After 提示等待时间'),
    ('502', '代码沙箱等外部服务不可用', '说明受影响的功能，保留学生输入'),
    ('500', '未预期的异常', '统一提示，详细信息只写入服务器日志'),
]


def errors_table():
    return ('table', 'errors', '错误码约定', ['状态码', '含义', '界面处理'], ERRORS, [1.8, 8.0, 7.0], {'compact': True})


REFERENCES = [
    ('h1', '参考资料'),
    ('c', '[1] 课程材料：《期末要求》《软件系统分析与设计课程实践要求》及“系统设计”部分课件。'),
    ('c', '[2] 朱业鑫、于子强：Synapse Link 两个子系统的《软件需求规格说明书》（期中作业）。'),
    ('c', '[3] 朱业鑫、于子强：Synapse Link 两个子系统的实验一至实验四报告。'),
    ('c', '[4] Synapse-Link 项目可运行包：前后端源代码与 Prisma 数据模型文件。'),
    ('c', '[5] Erich Gamma 等：《设计模式：可复用面向对象软件的基础》，机械工业出版社。'),
    ('c', '[6] Robertson S., Zaragoza H.: The Probabilistic Relevance Framework: BM25 and Beyond. Foundations and Trends in Information Retrieval, 2009.'),
    ('c', '[7] Carbonell J., Goldstein J.: The Use of MMR, Diversity-Based Reranking for Reordering Documents and Producing Summaries. SIGIR, 1998.'),
]
REF_P = [
    ('c', '[6] Corbett A. T., Anderson J. R.: Knowledge Tracing: Modeling the Acquisition of Procedural Knowledge. User Modeling and User-Adapted Interaction, 1994.'),
    ('c', '[7] Pavlik P. I., Cen H., Koedinger K. R.: Performance Factors Analysis – A New Alternative to Knowledge Tracing. AIED, 2009.'),
    ('c', '[8] Kahn A. B.: Topological Sorting of Large Networks. Communications of the ACM, 1962.'),
]
