"""Work-space subsystem: chapters 2, 3 (subsystem parts) and first half of chapter 4."""
from design_common import (design_basis, architecture_overall, contracts, deployment)

CH2 = [
    ('h1', '2  设计概述'),
    ('h2', '2.1  设计目标与范围'),
    ('p', '本报告在需求规格说明书的基础上，给出课程资源与智能学习工作台子系统的体系结构设计、详细设计和数据库逻辑设计。子系统覆盖 23 个用例，从学生登录、导入资料开始，到在工作台中提问、生成学习制品、完成练习，再到把活动结果交给规划子系统。'),
    ('p', '设计要解决四个主要问题：'),
    ('ul', [
        '**资料如何变成证据**　讲义、代码、网页和音视频格式各异，需要统一加工成带定位的知识片段，使问答、生成和图谱都能引用到原文的具体位置（C-W2 – C-W4）。',
        '**模型如何在可控范围内工作**　问答只能使用学生允许的资料，智能体的写入动作须经学生批准，生成内容须经审查后才能成为制品（C-W5 – C-W7）。',
        '**活动结果如何可信地保存**　练习、复习和代码运行的结果先作为事实保存，再交给规划侧分析，任何一侧失败都不影响另一侧（C-W8）。',
        '**课程结构如何形成**　从资料中抽取概念和先修关系，每一条都保留来源证据，供学习者浏览和规划侧排序（C-W9）。',
    ]),
]

MAPPING = [
    ('学习工作台页面、课程页、图谱页（边界类）', '前端页面与组件；接入层路由', 'WorkspaceShellPage、WorkbenchPage、/api/files、/api/studio 等'),
    ('任务协调、检索、解析等控制类', '业务服务类，每个控制类对应一个或几个服务', 'KnowledgeIndexingService、WorkspaceAgentV2Runtime、StudioV2Service'),
    ('D 类持久对象', '数据表，或表中的 JSON 文档', 'FileSystemObject、KnowledgeChunk、StudioArtifact'),
    ('V 类值对象', '内存中的值对象，或表中的 JSON 片段', 'V01 来源定位 → 片段的 locator；V02 资料范围 → WorkspaceAgentRuntimeContextControl；V03 生成规格 → StudioGenerationContext'),
    ('S 类协作服务', '控制整个流程的服务类', 'S01 → KnowledgeSearchService；S02 → WorkspaceAgentV2Runtime；S03 → StudioV2Service'),
    ('外部服务参与者', '网关类', 'AiModelProviderService、VectorStoreService、CodeExecutionService'),
    ('顺序图中的消息', '接口操作或服务的公开方法', 'search()、buildCapsule()、resumeApproval()'),
    ('状态图中的状态', '状态字段的取值与转移条件', 'KnowledgeIndexJob.status、StudioRenderJob.status'),
]

CH2_TAIL = [
    ('h2', '2.5  从需求模型到设计模型'),
    ('p', '需求阶段用边界类、控制类和实体类描述系统行为。设计阶段按{tab:mapping}的规则把它们转为可以实现的元素，编号保持不变，便于对照。'),
    ('table', 'mapping', '需求模型元素与设计元素的对应', ['需求模型元素', '设计元素', '本子系统示例'], MAPPING, [4.8, 5.4, 6.6], {'compact': True}),
    ('p', '有两处转换不是一一对应。其一，需求中的“资源修订”是独立对象，设计中只有笔记保留逐次修订（WorkbenchNoteRevision），其他资料以内容散列 sourceHash 区分版本，因为 PDF、视频等原件导入后不在平台内编辑。其二，需求中的“智能体任务、动作提议、审批决定”是三个对象，设计中合并为一份任务状态文档，保存在会话记录的元数据里，使一次任务的全部进展能够整体保存和恢复。'),
]

PKG_ROWS = [
    ('account', '账户与访问控制', '会话签名、口令散列、归属校验', '无'),
    ('resource', '资源目录与存储', '目录树、上传、预览、网页导入、笔记修订', 'knowledge（登记索引）'),
    ('knowledge', '知识索引与检索', '正文提取、切分、索引、混合检索', 'resource、media'),
    ('media', '媒体解析', '视频分析、录音笔记、资料结构理解', 'resource、knowledge'),
    ('workbench', '工作台现场', '现场状态、资源绑定、上下文组装', 'knowledge、media'),
    ('conversation', '课程会话', '会话与消息、课程问答', 'knowledge、resource'),
    ('agent', '智能体', '决策循环、工具执行、审批', 'studio、workbench、knowledge、graph、resource'),
    ('studio', '生成制品', '模板、生成、审查、保存、渲染', 'workbench、knowledge、practice、resource'),
    ('practice', '学习实践', '卡片复习、代码运行、判分', '规划侧 event、diagnosis'),
    ('graph', '课程知识图谱', '概念抽取、关系维护、先修推理', 'knowledge、workbench'),
]

COMPONENTS = [
    ('C-W1', '账户与访问控制', 'IAuthSession、IAccessGuard', 'IPrisma', 'UC01、UC02'),
    ('C-W2', '资源目录与存储', 'IResourceCatalog、IFileStorage', 'IIndexQueue、IPrisma', 'UC03、UC04'),
    ('C-W3', '知识索引与检索', 'IKnowledgeIndex、IKnowledgeSearch、IIndexQueue、IChunkStore', 'IFileStorage、IMediaAnalysis', 'UC05、UC25'),
    ('C-W4', '媒体解析', 'IMediaAnalysis', 'IResourceCatalog、IChunkStore、IJobQueue、IModelProvider', 'UC06'),
    ('C-W5', '工作台与上下文', 'IWorkbenchCatalog、IWorkbenchContext', 'IKnowledgeSearch、IMediaAnalysis、④', 'UC07 – UC09'),
    ('C-W6', '智能体运行时', '由接入层直接调用', 'IKnowledgeSearch、ICourseGraph、IStudioGeneration、IWorkbenchCatalog', 'UC10、UC11'),
    ('C-W7', '生成制品', 'IStudioGeneration', 'IWorkbenchContext、IFlashcardDeck、IResourceCatalog、④⑤', 'UC12、UC13、UC26'),
    ('C-W8', '学习实践', 'IFlashcardDeck', 'ICodeSandbox、IModelProvider、②', 'UC14 – UC16、UC27'),
    ('C-W9', '课程知识图谱', 'ICourseGraph', 'IKnowledgeIndex、IModelProvider', 'UC17、UC18、UC25'),
]

SUB = [
    ('h2', '3.5  本子系统的包与构件'),
    ('h3', '3.5.1  包结构'),
    ('p', '工作台子系统分为 10 个业务包，见{fig:w_packages}。图中每条依赖都注明了用途，虚线框表示规划子系统。为保持可读，图中只画主要依赖，完整依赖见{tab:w-pkg}。'),
    ('fig', 'w_packages', '课程资源与智能学习工作台子系统包图'),
    ('table', 'w-pkg', '子系统包说明与依赖', ['包', '职责', '主要内容', '依赖的业务包'], PKG_ROWS, [2.4, 3.0, 5.6, 5.8], {'compact': True, 'size': 9}),
    ('p', '各包按使用关系自上而下分为三组：conversation、agent、studio 直接面向学生的任务；graph、workbench、practice 提供某一类学习对象；knowledge、media、resource 负责资料本身。依赖大体由上指向下，有两处例外需要说明：'),
    ('ul', [
        '**resource 与 knowledge 互相依赖**　资料保存后要登记索引，索引时又要读取原件。前者只调用 enqueueFile 登记任务，不等待结果；后者只使用存储服务的读操作。两个方向的调用分处不同的时刻，不会形成调用环。',
        '**knowledge 与 media 互相依赖**　视频转写要写成片段，重建索引时又要取得已有的分析结果。两者通过片段存储和分析结果这两个窄接口交互。',
    ]),
    ('h3', '3.5.2  构件划分'),
    ('p', '{fig:w_components}是子系统构件图，9 个构件与包基本对应，其中工作台与课程会话合为 C-W5。C-W1 的两个接口由接入层使用，因此没有画出内部的使用者。各构件提供和需要的接口见{tab:w-comp}。'),
    ('table', 'w-comp', '构件与接口', ['编号', '构件', '提供的接口', '需要的接口', '实现的用例'], COMPONENTS, [1.4, 3.0, 4.4, 5.2, 2.8], {'long': True, 'compact': True, 'size': 9}),
    ('fig', 'w_components', '课程资源与智能学习工作台子系统构件图'),
    ('p', '构件按“变化的原因”划分：资料格式增加时只改 C-W2 和 C-W3，新增制品类型时只在 C-W7 注册模板和生成器，更换代码沙箱只影响 C-W8。C-W3 是被依赖最多的构件，因此它的检索接口只返回统一的命中结构，不暴露词法检索、向量检索等内部过程。'),
]

IFACES = [
    ('IAuthSession', 'authSessionService', 'create(userId)、resolve(cookie)、destroy(cookie)、destroyUserSessions(userId)'),
    ('IAccessGuard', 'auth、ownership（中间件）', 'requireAuth、requireWorkspaceAccess、requireWorkbenchAccess'),
    ('IResourceCatalog', 'FileSystemService', 'getFileTree、handleUploadedFile、createFolder、moveNode、copyNode、deleteNode、saveFileContent、saveGeneratedContent、listResources'),
    ('IFileStorage', 'LocalStorageService', 'saveUploadedFile、saveTextFile、readTextFile、getFileStream、deleteFile'),
    ('IIndexQueue', 'KnowledgeIndexQueueService', 'start()、enqueueFile(input)、stats()'),
    ('IKnowledgeIndex', 'KnowledgeIndexingService', 'indexFile、indexWorkspace(force)、getLatestStatus、listJobs'),
    ('IChunkStore', 'DocumentChunkStore', 'replaceFileChunks、listFileChunks、getChunkById、searchByTerms'),
    ('IKnowledgeSearch', 'KnowledgeSearchService', 'search(input): KnowledgeSearchResult[]'),
    ('IMediaAnalysis', 'VideoAnalysisService', 'getAnalysis、enqueueAnalysis、cancelAnalysis、indexStoredAnalysis'),
    ('IWorkbenchCatalog', 'WorkbenchService', 'listByWorkspace、getById、create、saveState、reorderResources、clone、delete'),
    ('IWorkbenchContext', 'WorkbenchContextService', 'buildCapsule(request): { capsule, policy, promptPreview, trace }'),
    ('IStudioGeneration', 'StudioV2Service', 'listTemplates、recommend、generate、listArtifacts'),
    ('IFlashcardDeck', 'FlashcardService', 'createDeck、getDeck、dueCards、reviewCard、explainCard'),
    ('ICodeSandbox', 'CodeExecutionService', 'supportedLanguages、run(input)、runTests(input)'),
    ('ICourseGraph', 'CourseKnowledgeGraphService 等', 'getGraph、upsertConcept、upsertRelation、bindConcept、getPrerequisiteGaps'),
    ('IModelProvider', 'AiModelProviderService', 'chat、chatStream、json、isConfigured'),
    ('IJobQueue', 'BackgroundJobService', 'register(type, handler)、enqueue、get、cancel'),
]

REST = [
    ('/auth', '6', 'POST register、login、logout；GET me；PUT profile、password', 'C-W1'),
    ('/workspaces', '6', '课程空间的查询、创建、修改、复制、删除', 'C-W1'),
    ('/files', '38', 'POST upload、import-url、discover-sources；GET tree、preview、content；PUT content；POST revisions/revert；视频分析的查询、重试与取消', 'C-W2、C-W4'),
    ('/workbenches', '10', '工作台增删改查、clone、move、resource-order；PUT :id/state 保存现场', 'C-W5'),
    ('/workbench-table', '6', '工作台列表的自定义属性与取值', 'C-W5'),
    ('/ai', '5', 'POST chat、chat/stream（SSE）；GET models；POST note-edit', 'C-W5'),
    ('/studio', '15', 'GET templates、artifacts；POST generate、judge-quiz、code-lab/run-tests；render-jobs 的提交、查询与重试', 'C-W7、C-W8'),
    ('/flashcards', '6', 'GET decks、due；POST cards/:id/review、cards/:id/explain', 'C-W8'),
    ('/audio-notes', '5', '录音的创建、分片上传、结束与分析结果', 'C-W4'),
    ('/learning（部分）', '—', 'knowledge/index、search、graph；terminal/chat/stream、terminal/approval；runs/:id；readiness', 'C-W3、C-W6、C-W9'),
]
E = 'E'


IFACE = [
    ('h2', '3.6  接口设计'),
    ('h3', '3.6.1  构件接口'),
    ('p', '构件图中的接口以 I 开头命名，是设计层面的契约。实现中没有单独声明 TypeScript interface，而是由服务类的公开方法直接承担，并以单例对象导出。{tab:w-ifaces}给出接口与实现类、操作的对应关系。'),
    ('table', 'w-ifaces', '构件接口与实现类', ['接口', '实现类', '主要操作'], IFACES, [3.2, 4.4, 9.2], {'long': True, 'compact': True, 'size': 9}),
    ('h3', '3.6.2  对外接口'),
    ('p', '前端经 HTTP 访问后端，统一前缀为 /api。请求与响应采用 JSON，文件上传采用 multipart/form-data，流式回答采用 SSE。{tab:w-rest}按路由组列出本子系统的接口。'),
    ('table', 'w-rest', '对外接口分组', ['路由组', '端点数', '主要操作', '构件'], REST, [2.8, 1.4, 9.8, 2.8], {'long': True, 'compact': True, 'size': 9}),
    ('p', '**SSE 事件**　工作台助手依次发送 meta（资料范围与来源）、若干 delta（增量文本）、可能的 replace（修正稿）和 done（完整回答与引用）；智能体任务发送 status、ui_event、approval_required 和 final。前端按事件类型更新界面，连接中断时以已保存的会话消息为准。'),
    ('h3', '3.6.3  跨子系统接口'),
] + contracts()

QUALITY = [
    ('W-NFR01 性能', '列表与现场读取只查数据库，不调用模型；为资源路径、片段、任务状态建立索引；长任务登记后立即返回。', 'C-W2、C-W3、C-W5、C-S1'),
    ('W-NFR02 访问控制与隐私', 'Cookie 携带签名的会话标识；中间件校验登录与归属；查询以 workspaceId 限定范围；向量检索附加课程过滤条件；上下文按策略裁剪后才发送给模型。', 'C-W1、C-W3、C-W5'),
    ('W-NFR03 执行隔离', '学生代码只在 Judge0 容器中运行，限制源码长度、输入长度、时间和用例数；渲染放在带超时的子进程中。', 'C-W8、C-W7'),
    ('W-NFR04 可恢复与可追溯', '索引和渲染任务状态入库；智能体每一步保存检查点；片段带定位，制品带来源、审查结论和运行轨迹；笔记保存逐次修订。', 'C-W3、C-W6、C-W7、C-W2'),
    ('W-NFR05 可运维', 'SystemHealthService 汇总各项能力；降级原因写入任务记录并返回前端；向量索引可由片段重建。', 'C-S1、C-W3'),
]

CH3_TAIL = [
    ('h2', '3.9  质量属性的实现'),
    ('p', '需求规格说明书提出的五项非功能需求由架构中的下列机制支持。'),
    ('table', 'w-quality', '非功能需求的设计措施', ['非功能需求', '设计措施', '相关构件'], QUALITY, [3.6, 10.0, 3.2], {'compact': True}),
    ('p', '性能需求中的 P95 响应时间须在固定设备上实测，本报告只给出设计措施，不给出未经测量的数值。'),
]

# ---------------------------------------------------------------- chapter 4
def classes(key, title, rows):
    return ('table', key, title, ['类', '类型', '职责与设计要点'], rows, [4.6, 2.0, 10.2], {'compact': True, 'size': 9})


W1 = [
    ('h1', '4  详细设计'),
    ('p', '本章按构件展开。每个构件先给出设计类图和类说明，再用顺序图、状态图或活动图说明关键过程，核心算法给出公式和伪代码。类图中只画出理解设计所需的属性和操作；标注“（C-W3）”等编号的类属于其他构件，仅表示协作关系。顺序图的生命线和个别数据类型较长时，省略 Learner、WorkspaceAgent 等公共前缀。'),
    ('h2', '4.1  C-W1 账户与访问控制'),
    ('p', '该构件负责确认“是谁在访问”和“能否访问这个课程”。{fig:w_cls_auth}中，authController 处理登录、注册和资料修改，authSessionService 签发和校验会话，auth 中间件在进入业务控制器之前完成拦截。各类的职责见{tab:w1-cls}。'),
    ('fig', 'w_cls_auth', '账户与访问控制类图'),
    classes('w1-cls', '账户与访问控制类说明', [
        ('authController', '控制', '处理注册、登录、退出、修改资料和口令。登录失败不区分账号不存在与口令错误，避免泄露账号是否存在。'),
        ('authSessionService', '控制', '会话保存在内存，默认有效期 7 天。Cookie 的值为“会话标识.签名”，签名采用 HMAC-SHA256。'),
        ('auth、ownership', '控制', 'requireAuth 从 Cookie 恢复用户；requireWorkspaceAccess 与 requireWorkbenchAccess 比较对象归属。'),
        ('rateLimit', '控制', '固定窗口计数：登录 10 分钟 10 次，注册 1 小时 5 次；超限返回 429 和 Retry-After。'),
        ('password', '工具', '用 scrypt 和 16 字节随机盐生成 64 字节散列，比较时使用耗时固定的比较函数。'),
        ('AppError', '工具', '携带状态码、错误码和可否展示的标志，由 errorHandler 统一转换为响应。'),
    ]),
    ('p', '登录与访问校验的过程见{fig:w_seq_login}。消息 1–3 先做限流计数，超限直接返回，不再查询数据库。消息 4–10 取出用户、比对口令，通过后建立会话并写入带签名的 Cookie；Cookie 设置 HttpOnly 与 SameSite=Lax，页面脚本读不到会话标识。消息 11–16 是之后每次访问的过程：中间件先还原会话，再查询课程空间的所有者，三种失败分别返回 401、404 和 403，只有全部通过才调用 next() 进入业务控制器。'),
    ('fig', 'w_seq_login', '登录与访问校验顺序图'),
    ('p', '**设计取舍**　会话放在内存里，省去一次数据库读写，但后端重启后所有用户需要重新登录。对单机部署的学习平台，这一代价可以接受；若以后部署多个后端实例，应把会话移到共享存储中。'),
]

W2 = [
    ('h2', '4.2  C-W2 资源目录与存储'),
    ('p', '该构件管理课程空间中的文件夹和文件。{fig:w_cls_resource}中，FileSystemService 维护目录树和元数据，LocalStorageService 保存原件，两者以 storageKey 关联。文件夹、资料、笔记和生成的制品文件都用同一张 FileSystemObject 表表示，以 nodeType、resourceType 和 origin 区分，因此移动、重命名、检索范围和绑定对它们一致适用。'),
    ('fig', 'w_cls_resource', '资源目录与存储类图'),
    classes('w2-cls', '资源目录与存储类说明', [
        ('FileSystemService', '控制', '目录树的唯一写入者。维护“同一课程内路径唯一”，移动或重命名文件夹时同步更新所有后代的路径。'),
        ('LocalStorageService', '网关', '生成存储文件名并读写 uploads 目录。业务侧只保存 storageKey，不接触磁盘路径。'),
        ('ResourceDiscoveryService', '网关', '调用网络搜索服务，返回候选网页，由学生勾选后才导入。'),
        ('WebSourceExtractionService', '网关', '抓取网页并提取正文，限制 8 MB 和 15 秒。'),
        ('DocumentPreviewService', '控制', '判断文件能否直接预览，办公文档经转换服务生成 PDF 副本。'),
        ('WorkbenchNoteRevision', '实体', '笔记的一次修改，保存修改前后的正文与散列、修改者和修订号。'),
    ]),
    ('h3', '4.2.1  资料上传'),
    ('p', '{fig:w_seq_upload}描述一次上传多个文件的过程。消息 1–2 校验登录、归属和参数；消息 3–12 对每个文件循环处理：先判定类别和目标文件夹，再检查路径是否已被占用，然后依次保存原件、建立资源节点、绑定工作台、登记索引。某个文件同名冲突时，消息 6 只把该文件记为失败，其余文件继续。消息 13 返回逐文件的结果，学生可以知道哪些成功、哪些需要改名。'),
    ('fig', 'w_seq_upload', '资料上传顺序图'),
    ('p', '原件先于数据库记录写入。若建立节点失败，磁盘上最多留下一个没有引用的文件，不会出现有记录却没有原件的资源。归入工作台或会话的文件在响应返回后再登记索引（消息 11），学生不必等待解析；直接导入课程空间的文件在本次请求内完成索引。'),
    ('h3', '4.2.2  笔记保存与修订'),
    ('p', '助手可以对笔记提出修改建议。从建议生成到学生接受之间，学生可能又编辑了笔记，因此接受建议时采用基于内容散列的乐观并发控制，见{alg:note}。前端提交生成建议时的内容散列，服务端与当前内容比较，不一致就返回 409 和当前内容，由学生决定如何合并，学生自己写的内容不会被旧建议覆盖。'),
    ('alg', 'note', '应用一次助手修改', r"""
\KwData{文件标识 \id{fileId}，新内容 \id{next}，生成建议时的散列 \id{baseHash}}
\KwResult{新的修订记录，或冲突信息}
$\id{current} \leftarrow$ 读取 \id{fileId} 的当前内容\;
\If{\id{baseHash} 已给出 \textbf{且} $\id{baseHash} \neq \fn{sha256}(\id{current})$}{
  \Return 409，附 \id{current} 及其散列\;
}
$n \leftarrow$ 该文件最大的修订号 $+1$\;
写入文件内容 \id{next}\;
新增修订记录 $(n,\ \id{current},\ \id{next},\ \text{两者的散列},\ \text{动作类型与摘要})$\;
登记该文件的索引任务\;
\Return 修订记录\;
"""),
    ('p', '回滚某次修订时，把该修订保存的“修改前”内容写回，并形成新的修订号，历史记录只增不减。学生自己在编辑器中的保存走 saveFileContent，直接写入并重建索引，不产生修订记录。'),
    ('h3', '4.2.3  删除与引用清理'),
    ('p', '删除文件夹时先收集所有后代，再在一个事务内依次删除知识片段、索引任务、工作台绑定、生成记录和节点本身，最后删除磁盘文件。事务只涉及数据库，磁盘删除放在事务提交之后：若磁盘删除失败，只会留下无引用的文件，数据库中的引用关系仍然一致。倒排词项表和向量库目前没有随删除清理，处理办法见 6.2 节。'),
]

W3 = [
    ('h2', '4.3  C-W3 知识索引与检索'),
    ('p', '该构件把资料变成可以检索和引用的片段，是问答、生成、图谱和规划共同的证据来源。{fig:w_cls_knowledge}左侧是建立索引的类，右侧是检索的类，两者经片段存储和向量库衔接。'),
    ('fig', 'w_cls_knowledge', '知识索引与检索类图'),
    classes('w3-cls', '知识索引与检索类说明', [
        ('KnowledgeIndexQueueService', '控制', '以数据库表为队列。每 2 秒领取一条任务，重启后把超过 30 分钟未更新的任务重新排队。'),
        ('KnowledgeIndexingService', '控制', '控制一次索引的各个阶段，记录耗时、来源散列和降级原因。'),
        ('DocumentTextExtractionService', '控制', '按文件类型提取正文与结构，PDF 保留页码，代码保留行号。'),
        ('KnowledgeChunkingService', '控制', '按内容类型选择切分策略，产生父片段与子片段。'),
        ('DocumentChunkStore', '实体管理', '片段和倒排词项的唯一写入者，提供按词项的候选查询。'),
        ('VectorStoreService', '网关', '访问 Qdrant。集合使用 1024 维余弦距离，每次查询都附加课程过滤条件。'),
        ('EmbeddingService', '网关', '调用 bge-m3 生成向量，调用 bge-reranker-v2-m3 重排，超时 30 秒，重试 2 次。'),
        ('KnowledgeSearchService', '控制', '混合检索，返回统一的命中结构，附得分构成与提示。'),
    ]),
    ('h3', '4.3.1  索引流程'),
    ('p', '索引采用管道结构：提取、切分、向量化、写入、核对，见{fig:w_seq_index}。消息 1–3 是队列部分：先处理遗留任务，再用带状态条件的更新领取任务，只有把状态从 queued 改为 running 的一方才能执行，避免重复处理。消息 4–5 比较来源散列，内容没有变化时直接沿用旧索引。消息 6–11 提取正文并写入片段和倒排词项。消息 12–14 写入向量；这一步失败时不影响已经写好的词法索引，任务以 degraded 结束，资料仍可用关键词检索。消息 15–16 核对片段数并记录结果。'),
    ('fig', 'w_seq_index', '资料索引顺序图'),
    ('p', '索引任务的状态见{fig:w_st_indexjob}。completed 与 degraded 都表示资料可以检索，区别在于有没有向量索引；skipped 表示内容未变；failed 时已清除本次产生的片段，不会留下不完整的索引。'),
    ('fig', 'w_st_indexjob', '索引任务状态图'),
    ('h3', '4.3.2  切分策略'),
    ('p', '片段太长会稀释检索得分，太短又缺少上下文，因此采用“小片段检索、大片段阅读”的两级结构：子片段用于匹配，命中后补上所属的父片段供模型阅读。不同内容的切分方式见{tab:chunking}。'),
    ('table', 'chunking', '切分策略', ['内容', '切分依据', '长度', '定位信息'], [
        ('Markdown 与正文', '标题层级树；每节一个父片段，节内按段落切成子片段', '父片段 ≤ 4200 字符，子片段 ≤ 1400 字符；不足 160 字符的标记为短片段', '标题路径、起止行、起止字符'),
        ('TypeScript、JavaScript', '语法树中的函数、类等声明', '以声明为单位', '符号名、起止行'),
        ('Python', '语法树中的函数与类', '以声明为单位', '符号名、起止行'),
        ('其他代码', '固定行数窗口', '120 行', '起止行'),
        ('视频与录音', '转写片段合并', '15 – 45 秒', '起止时间'),
    ], [3.0, 5.6, 4.8, 3.4], {'compact': True, 'size': 9}),
    ('p', '片段标识由课程、文件、类型和内容散列计算得到。内容相同则标识相同，重建索引后，原来的引用仍然能定位到对应片段。'),
    ('h3', '4.3.3  混合检索算法'),
    ('p', '检索结合词法和向量两路结果。词法检索对课程术语、函数名和公式符号准确，向量检索能找到表述不同但意思相近的内容。整体流程见{fig:w_ad_search}，泳道区分了三个类的工作。'),
    ('fig', 'w_ad_search', '混合检索活动图'),
    ('p', '**词法得分**　查询文本按中文 2–4 字组合与英文单词切成词项。对候选片段 $d$ 和查询 $q$，BM25 部分为'),
    ('eq', r"\mathrm{BM25}(q,d)=\sum_{t\in q}\mathrm{IDF}(t)\cdot\frac{f(t,d)\,(k_1+1)}{f(t,d)+k_1\left(1-b+b\,\dfrac{|d|}{\overline{|d|}}\right)},\qquad k_1=1.5,\ b=0.75", 'bm25'),
    ('p', '其中 $f(t,d)$ 是词项 $t$ 在片段中的出现次数，$|d|$ 是片段长度，$\\overline{|d|}$ 是平均长度。词法得分在 BM25 之外加入字段命中、整句命中和词频余弦相似度：'),
    ('eq', r"S_{\mathrm{lex}}=4\,\mathrm{BM25}+S_{\mathrm{field}}+S_{\mathrm{phrase}}+18\cos_{\mathrm{tf}}(q,d)", 'lex'),
    ('p', '**两路合并**　向量一路按余弦相似度 $\\mathrm{sim}$（截取到 0–1）计分，并附带不超过 10 分的词法得分。两路都加上新近程度加分 $B_{\\mathrm{time}}=\\max(0,\\,1.5-\\text{天数}/30)$ 和当前文件加分 $B_{\\mathrm{file}}$：'),
    ('eq', r"S_1=S_{\mathrm{lex}}+B_{\mathrm{time}}+B_{\mathrm{file}},\qquad S_2=24\,\mathrm{sim}+\min(S_{\mathrm{lex}},10)+B_{\mathrm{time}}+B_{\mathrm{file}}", 'two'),
    ('p', '同一片段在两路中都出现时得分相加，因此词语和语义都匹配的片段会明显靠前。合并后用最大边际相关（MMR）去除内容重复的片段：每次从剩余候选中选出'),
    ('eq', r"d^{*}=\arg\max_{d\in R\setminus S}\Bigl(\mathrm{score}(d)-5\max_{s\in S}\mathrm{overlap}(d,s)\Bigr)", 'mmr'),
    ('p', '其中 $S$ 是已选片段的集合，overlap 是两段文字相同词项所占的比例。完整过程见{alg:search}。'),
    ('alg', 'search', '混合检索', r"""
\KwData{课程 \id{w}，查询 \id{q}，文件范围 \id{F}，条数上限 $k$（默认 6，至多 20）}
\KwResult{至多 $k$ 条命中，附得分构成、定位与提示}
$T \leftarrow$ 对 \id{q} 分词；$V \leftarrow$ \id{w} 中属于 \id{F} 且可见的文件\;
$C \leftarrow$ 倒排索引中命中 $T$ 的片段，取 160 条\;
\If{$|C| < 12$}{$C \leftarrow C\ \cup$ 按更新时间扫描的 250 条片段\;}
$L \leftarrow$ 对 $C$ 按式 (\ref{eq:two}) 的 $S_1$ 计分，取前 40 条\;
\eIf{查询向量化与向量检索成功}{
  $E \leftarrow$ 相似片段前 40 条，按 $S_2$ 计分\;
}{
  $E \leftarrow \varnothing$；记录提示“向量检索不可用”\;
}
$M \leftarrow$ 按片段标识合并 $L$ 与 $E$，两路都命中时得分相加\;
$S \leftarrow$ 按式 (\ref{eq:mmr}) 从 $M$ 中选取 24 条\;
\ForEach{$d \in S$}{若 $d$ 为子片段，附上父片段正文与引文摘录\;}
\If{重排模型可用}{\ForEach{$d \in S$}{$\id{score}(d) \leftarrow \id{score}(d)+30\cdot\fn{rerank}(\id{q},d)$\;}}
\Return $S$ 按得分排序后的前 $k$ 条\;
"""),
    ('p', '**降级行为**　算法的每个增强环节都可以单独缺失：没有向量库时仍有词法结果，没有重排模型时沿用合并得分。缺失的环节写入结果的 warnings，界面据此提示“当前仅使用关键词检索”，不会让学生误以为资料里没有相关内容。'),
]

W4 = [
    ('h2', '4.4  C-W4 媒体解析'),
    ('p', '该构件处理视频、录音和较长的文档，把它们转为带时间或章节定位的结构。{fig:w_cls_media}中三个服务的写法一致：对外提供查询、排队和取消，内部的处理函数注册到 BackgroundJobService，结果写入资源的 metadataJson，并交给片段存储建立索引。'),
    ('fig', 'w_cls_media', '媒体解析类图'),
    classes('w4-cls', '媒体解析类说明', [
        ('VideoAnalysisService', '控制', '取字幕或转写、生成章节、抽取关键帧与文字识别、对齐课件，最后写入带时间的片段。'),
        ('AudioNoteService', '控制', '接收分片上传的录音，结束后转写并生成笔记。'),
        ('ResourceIntelligenceService', '控制', '分析文档的章节、要点和关键概念，供图谱抽取和资料页展示使用。'),
        ('VideoAnalysis', '实体', '分析结果文档，含 runId、状态、阶段、心跳时间、转写、章节和关键帧。'),
    ]),
    ('p', '视频分析的状态见{fig:w_st_video}。每次分析有独立的 runId，写回结果前先核对 runId 是否仍为当前值，被取消或被新任务取代的旧任务不能覆盖新结果。处理过程定时更新心跳；作业队列在内存中，后端重启会使作业丢失，查询时若发现心跳中断超过 90 秒且作业已不在运行，就把记录标为中断，学生可以重试。'),
    ('fig', 'w_st_video', '视频分析状态图'),
    ('p', '**分步降级**　字幕优先从视频来源获取，取不到再调用转写服务。章节分析成功而抽帧或文字识别失败时，结果仍以 ready 发布，阶段记为 degraded，学生可以使用转写与章节，只是没有关键帧。转写按 15–45 秒合并成片段，片段的定位为起止时间，点击引用可以跳转到对应时段。'),
]
