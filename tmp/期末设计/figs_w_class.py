"""Design class diagrams of the workbench subsystem. Names and signatures follow the code."""
from lib import Tech, place


def auth():
    d = Tech()
    d.c_('ctl', 'authController', '账户接口', [], ['+ register(req, res): Promise<void>', '+ login(req, res): Promise<void>', '+ updateUserPassword(req, res)', '+ logout(req, res): void'], 'control')
    d.c_('mw', 'auth（middleware）', '登录与归属守卫', [], ['+ requireAuth(req, res, next)', '+ requireWorkspaceAccess(req, res, next)', '+ requireWorkbenchAccess(req, res, next)', '+ setAuthCookie(res, sid, expiresAt)'], 'boundary')
    d.c_('rl', 'rateLimit', '固定窗口限流', ['- buckets: Map<string, Bucket>'], ['+ createRateLimit(options)', '　　: RequestHandler'], 'boundary')
    d.c_('ses', 'authSessionService', '会话签发与校验', ['- sessions: Map<string, SessionRecord>', '- cookieName: string', '- ttlMs: number = 7 天'],
         ['+ create(userId): SessionRecord', '+ resolve(cookie): SessionRecord | null', '+ destroy(cookie): boolean', '+ destroyUserSessions(userId): void', '- sign(value): string'])
    d.c_('rec', 'SessionRecord', '会话记录', ['+ id: string', '+ userId: string', '+ createdAt: number', '+ expiresAt: number'], [], 'type')
    d.c_('pwd', 'password（utils）', '口令散列', ['- SCRYPT_KEYLEN = 64'], ['+ hashPassword(pw): string', '+ verifyPassword(pw, stored)', '　　: boolean'], 'util')
    d.c_('usr', 'User', 'D01 用户', ['+ id: string', '+ username: string', '+ email: string?', '+ password: string'], [], 'entity')
    d.c_('ws', 'Workspace', 'D02 课程空间', ['+ id: string', '+ userId: string', '+ name: string', '+ major: string?'], [], 'entity')
    d.c_('err', 'AppError', '业务错误', ['+ statusCode: number', '+ code: string', '+ expose: boolean'], [], 'type')
    place(d, [['rl', 'ctl', 'mw'], ['pwd', 'ses', 'rec'], ['usr', 'ws', 'err']], gap=58)
    d.rel('ctl', 'rl', 'dep', ('l', 'r'), '前置', fr=(.5, None))
    d.rel('ctl', 'ses', 'dep', ('b', 't'), '签发、销毁', fr=(None, .3))
    d.rel('mw', 'ses', 'dep', ('b', 't'), '校验会话', fr=(.3, .85), mid=None)
    d.rel('ctl', 'pwd', 'dep', ('b', 't'), '散列与比对', fr=(.15, .5))
    d.rel('ses', 'rec', 'comp', ('r', 'l'), am='1', bm='0..*', fr=(.4, None))
    d.rel('usr', 'ws', 'comp', ('r', 'l'), '拥有', am='1', bm='0..*')
    d.rel('mw', 'err', 'dep', ('r', 'r'), '401 / 403 / 404', fr=(.6, .5), via=[(893, d.nodes['mw'].y + .6 * d.nodes['mw'].h), (893, d.nodes['err'].y + .5 * d.nodes['err'].h)], label_at=(842, d.nodes['err'].y - 26))
    d.rel('ses', 'usr', 'ref', ('b', 't'), 'userId', fr=(.2, .7))
    return d.render('w_cls_auth')


def resource():
    d = Tech()
    d.c_('ctl', 'fileController', '资源接口', [], ['+ uploadFile(req, res)', '+ importWebSource(req, res)', '+ discoverWebSources(req, res)', '+ getVideoAnalysis(req, res)'], 'control')
    d.c_('fs', 'FileSystemService', '资源目录管理', [],
         ['+ getFileTree(workspaceId, options?): Node[]', '+ createFolder(dto) / createFile(dto): Node', '+ handleUploadedFile(ws, file, parent?, opt?)', '+ moveNode(dto) / renameNode(dto): Node',
          '+ copyNode(dto): Node', '+ deleteNode(ws, id): Promise<void>', '+ saveFileContent(ws, id, content): Node', '+ applyWorkbenchNoteRevision(input)', '+ revertWorkbenchNoteRevision(input)', '+ saveGeneratedContent(dto): Node'])
    d.c_('ls', 'LocalStorageService', '原件存取', ['- UPLOAD_DIR: string'],
         ['+ saveUploadedFile(tmp): StoredFile', '+ saveTextFile(text, key?)', '+ saveBuffer(buf, key?)', '+ copyStoredFile(key): StoredFile', '+ readTextFile(key): string', '+ deleteFile(key): void'], 'gateway')
    d.c_('dis', 'ResourceDiscoveryService', '网络资料搜索', [], ['+ discover(input): DiscoveryResult'])
    d.c_('web', 'WebSourceExtractionService', '网页正文提取', [], ['+ extract(input): ExtractedWebSource', '+ crawl(input): CrawledWebSource'])
    d.c_('pre', 'DocumentPreviewService', '文档预览', [], ['+ getPreviewInfo(ws, id): PreviewInfo', '+ resolvePreviewPath(ws, id)'])
    d.c_('fo', 'FileSystemObject', 'D03 资源节点', ['+ id: string', '+ path: string', '+ nodeType: file | folder', '+ resourceType: string', '+ origin: string', '+ storageKey: string?', '+ metadataJson: Json'], [], 'entity')
    d.c_('rev', 'WorkbenchNoteRevision', 'D06 资源修订（笔记）', ['+ revisionNumber: number', '+ actionType: string', '+ baseContentHash: string', '+ beforeContentHash / afterContentHash: string', '+ afterContent: string'], [], 'entity')
    d.c_('iq', 'KnowledgeIndexQueueService', '索引排队（C-W3）', [], ['+ enqueueFile(input): Job'], 'svc')
    place(d, [['dis', 'ctl', 'web'], ['ls', 'fs', 'pre'], ['fo', 'rev', 'iq']], gap=56)
    d.rel('ctl', 'dis', 'dep', ('l', 'r'), fr=(.45, None))
    d.rel('ctl', 'web', 'dep', ('r', 'l'), fr=(.45, None))
    d.rel('ctl', 'fs', 'dep', ('b', 't'), '目录操作', fr=(.5, None))
    d.rel('fs', 'ls', 'dep', ('l', 'r'), '读写', fr=(.35, None), label_off=(0, -2))
    d.rel('ctl', 'pre', 'dep', ('b', 't'), '预览', fr=(.9, .5))
    d.rel('fs', 'fo', 'dep', ('b', 't'), '持久化', fr=(.12, .6))
    d.rel('fo', 'rev', 'comp', ('r', 'l'), am='1', bm='0..*', fr=(.55, None))
    d.rel('fs', 'iq', 'dep', ('b', 't'), '内容变更后登记', fr=(.9, .5))
    n = d.nodes['fo']
    d.rel('fo', 'fo', 'agg', ('b', 'b'), 'parentId', fr=(.3, .7), via=[(n.x + .3 * n.w, n.y + n.h + 20), (n.x + .7 * n.w, n.y + n.h + 20)], bm='0..*', label_at=(n.cx + 78, n.y + n.h + 21))
    d.c.h += 22
    return d.render('w_cls_resource')


def knowledge():
    d = Tech()
    d.c_('q', 'KnowledgeIndexQueueService', '数据库任务队列', ['- running: number = 0', '- draining: boolean = false'], ['+ start(): void', '+ enqueueFile(input): Job', '- drain(): Promise<void>', '- requeueStaleJobs(): void'])
    d.c_('ix', 'KnowledgeIndexingService', '索引流程控制', [], ['+ indexFile(input): IndexResult', '+ processQueuedJob(jobId): void', '+ getLatestStatus(ws, fileId)', '+ indexWorkspace(ws): void'], w=262)
    d.c_('se', 'KnowledgeSearchService', '混合检索', [], ['+ search(input)', '　　: KnowledgeSearchResult[]'])
    d.c_('ex', 'DocumentTextExtractionService', '正文与结构提取', [], ['+ extract(file): ExtractedText', '+ extractChunks(file)', '　　: StructuredDocumentChunk[]'])
    d.c_('ch', 'KnowledgeChunkingService', '片段切分', [], ['+ indexFile(input): Chunk[]', '- splitMarkdown(content)', '- splitCode(content, ext?)', '- splitPlainText(content)'])
    d.c_('cs', 'DocumentChunkStore', '片段与倒排索引', [], ['+ replaceFileChunks(input)', '+ searchByTerms(input): Hit[]', '+ searchableChunks(input)', '+ getChunkById(input)'], 'repo')
    d.c_('vs', 'VectorStoreService', '向量库访问', ['- collectionReady: boolean'], ['+ ensureCollection(): void', '+ replaceFileChunks(input)', '+ search(input)', '　　: VectorSearchResult[]'], 'gateway')
    d.c_('em', 'EmbeddingService', '向量化与重排', [], ['+ embed(text): number[]', '+ embedBatch(texts)', '+ rerank(query, docs)', '　　: {index, score}[]'], 'gateway')
    d.c_('jb', 'KnowledgeIndexJob', 'D07 资源处理任务', ['+ status: string', '+ extractor: string?', '+ chunkCount: number'], [], 'entity')
    d.c_('kc', 'KnowledgeChunk', 'D08 知识片段', ['+ chunkIndex: number', '+ text: string', '+ metadataJson: Json'], [], 'entity')
    d.c_('kt', 'KnowledgeChunkTerm', '倒排词项', ['+ term: string', '+ termFrequency: number', '+ fieldWeight: number'], [], 'entity')
    d.c_('re', 'KnowledgeSearchResult', '检索命中', ['+ chunkId / fileId: string', '+ content: string', '+ score: number', '+ scoreBreakdown: Json'], [], 'type')
    place(d, [['q', 'ix', 'ex'], ['ch', 'cs', 'se'], ['jb', 'vs', 'em'], ['kc', 'kt', 're']], gap=54)
    N = d.nodes
    d.rel('q', 'ix', 'dep', ('r', 'l'), '执行', fr=(.5, None))
    d.rel('ix', 'ex', 'dep', ('r', 'l'), '提取', fr=(.4, None))
    d.rel('ix', 'ch', 'dep', ('b', 't'), '切分', fr=(.03, .7), mid=N['q'].y + N['q'].h + 28, label_off=(30, 0))
    d.rel('ix', 'cs', 'dep', ('b', 't'), '核对片段数', fr=(.5, None))
    d.rel('ch', 'cs', 'dep', ('r', 'l'), '写入', fr=(.62, None), label_off=(-14, 0))
    d.rel('ix', 'vs', 'dep', ('b', 'l'), '写入向量', fr=(.12, .3), label_at=(N['ix'].x + .12 * N['ix'].w, N['cs'].y - 12))
    d.rel('se', 'cs', 'dep', ('l', 'r'), '词法候选', fr=(.5, None))
    d.rel('se', 'vs', 'dep', ('b', 't'), '向量候选', fr=(.1, .8))
    d.rel('se', 'em', 'dep', ('b', 't'), '重排', fr=(.6, None))
    d.rel('vs', 'em', 'dep', ('r', 'l'), '向量化', fr=(.4, None))
    xg = N['ch'].x + N['ch'].w + 14
    d.rel('q', 'jb', 'dep', ('l', 'l'), fr=(.6, .5), via=[(5, N['q'].y + .6 * N['q'].h), (5, N['jb'].cy)])
    d.rel('cs', 'kc', 'dep', ('b', 'r'), fr=(.12, .35), via=[(N['cs'].x + .12 * N['cs'].w, N['cs'].y + N['cs'].h + 16), (296, N['cs'].y + N['cs'].h + 16), (296, N['kc'].y + .35 * N['kc'].h)], label='持久化', label_at=(296, N['vs'].y + 70))
    d.rel('kc', 'kt', 'comp', ('r', 'l'), am='1', bm='0..*', fr=(.75, None))
    d.rel('se', 're', 'dep', ('r', 'r'), fr=(.5, .5), via=[(895, N['se'].cy), (895, N['re'].cy)])
    return d.render('w_cls_knowledge')


def media():
    d = Tech()
    d.c_('va', 'VideoAnalysisService', '视频分析', ['- activeRunIds: Set<string>'], ['+ registerBackgroundJobs(): void', '+ enqueueAnalysis(ws, fileId, opt?)', '+ cancelAnalysis(ws, fileId)', '+ getAnalysis(ws, fileId)', '+ saveManualRevision(ws, id, patch)', '+ indexStoredAnalysis(ws, id, reason?)'])
    d.c_('an', 'AudioNoteService', '录音笔记', [], ['+ createRecording(input)', '+ appendChunk(input)', '+ finishRecording(input)', '+ processAudioNote(ws, id, provider)', '+ getAnalysis(ws, fileId)'])
    d.c_('ri', 'ResourceIntelligenceService', '资料结构理解', [], ['+ getAnalysis(ws, fileId)', '+ enqueueAnalysis(ws, fileId, opt?)', '+ analyze(ws, fileId, opt?)', '　　: ResourceIntelligence'])
    d.c_('bj', 'BackgroundJobService', '后台作业（C-S1）', ['- queue: JobEntry[]', '- records: Map<string, JobRecord>', '- running: number'], ['+ register(type, handler): void', '+ enqueue(type, payload, opt?)', '+ cancel(id): JobRecord'])
    d.c_('vr', 'VideoAnalysis', '分析结果', ['+ status: string', '+ progress: Progress', '+ transcript: Segment[]', '+ chapters: VideoChapter[]', '+ slides: SlideFrame[]', '+ runId: string'], [], 'type')
    d.c_('cs', 'DocumentChunkStore', '片段存储（C-W3）', [], ['+ replaceFileChunks(input)'], 'repo')
    d.c_('fo', 'FileSystemObject', 'D05 学习资源', ['+ metadataJson.videoAnalysis', '+ metadataJson.audioNote', '+ metadataJson.resourceIntelligence'], [], 'entity')
    d.c_('asr', '转写服务', 'faster-whisper / FunASR', [], ['+ transcribe(audio): Segment[]'], 'ext')
    d.c_('llm', 'AiModelProviderService', '模型接入（C-S1）', [], ['+ json(params): {data, model}'])
    place(d, [['va', 'an', 'ri'], ['vr', 'bj', 'llm'], ['cs', 'fo', 'asr']], gap=62)
    N = d.nodes
    d.rel('va', 'bj', 'dep', ('b', 't'), '入队 video.analyze', fr=(.85, .2), label_off=(0, 0))
    d.rel('an', 'bj', 'dep', ('b', 't'), '入队', fr=(.5, None))
    d.rel('va', 'vr', 'dep', ('b', 't'), '产生', fr=(.3, None))
    d.rel('ri', 'llm', 'dep', ('b', 't'), '结构化抽取', fr=(None, .5))
    d.rel('vr', 'fo', 'dep', ('b', 't'), '保存在元数据', fr=(.75, .2))
    d.rel('va', 'cs', 'dep', ('l', 'l'), fr=(.7, .5), via=[(5, N['va'].y + .7 * N['va'].h), (5, N['cs'].cy)], label='写入片段', label_at=(34, N['vr'].y + N['vr'].h + 24))
    xr = N['bj'].x + N['bj'].w + 22
    d.rel('an', 'asr', 'dep', ('r', 't'), fr=(.75, .2), via=[(xr, N['an'].y + .75 * N['an'].h), (xr, N['asr'].y - 26), (N['asr'].x + .2 * N['asr'].w, N['asr'].y - 26)], label='转写', label_at=(xr, N['bj'].cy + 40))
    return d.render('w_cls_media')


def workbench():
    d = Tech()
    d.c_('wbs', 'WorkbenchService', '工作台现场管理', [], ['+ listByWorkspace(ws): Summary[]', '+ getById(id, markOpened?): Record', '+ create(ws, payload): Record', '+ saveState(id, state): Record', '+ clone(id, payload?) / move(id, ws)', '+ reorderResources(id, ids)', '+ delete(id): boolean'])
    d.c_('rep', 'WorkbenchRepository', '工作台仓储', ['- legacyMigrationDone: boolean'], ['+ findById(id): Record | null', '+ save(record): Record', '+ delete(id): boolean'], 'repo')
    d.c_('ctx', 'WorkbenchContextService', '上下文组装', ['- policyEngine: ContextPolicyEngine'], ['+ buildCapsule(input)', '　　: {capsule, policy, trace}'])
    d.c_('pol', 'ContextPolicyEngine', '上下文策略', [], ['+ decide(input)', '　　: ContextPolicyDecision'])
    d.c_('st', 'WorkbenchState', '现场状态', ['+ editors: EditorState[]', '+ activeEditorId: string?', '+ editorLayout: LayoutNode?', '+ aiAssistant / aiStudio: Json'], [], 'type')
    d.c_('wb', 'Workbench', 'D09 学习工作台', ['+ id / workspaceId: string', '+ name: string', '+ stateJson: Json', '+ lastOpenedAt: Date?'], [], 'entity')
    d.c_('wr', 'WorkbenchResource', 'D10 资源绑定', ['+ role: string', '+ pinned: boolean', '+ orderIndex: number'], [], 'entity')
    d.c_('cap', 'ContextCapsule', 'V02 / V04 上下文胶囊', ['+ selection / viewport', '+ activeFile: FileContext?', '+ retrievedChunks: Chunk[]', '+ citations: Citation[]', '+ warnings: string[]'], [], 'type')
    d.c_('dec', 'ContextPolicyDecision', '策略决定', ['+ intent: string', '+ ragScope: string', '+ maxRetrievedChunks: number', '+ requiredLayers: string[]'], [], 'type')
    d.c_('ks', 'KnowledgeSearchService', '检索（C-W3）', [], ['+ search(input): Result[]'])
    d.c_('ch', 'ConversationHistoryService', '课程会话', [], ['+ saveTurn(input)', '+ retrieve(input)', '+ listTerminalSessions(input)'])
    d.c_('cm', 'ConversationSession', 'D12 / D13 会话与消息', ['+ id / userId: string', '+ source: string', '+ metadataJson: Json', '+ messages: Message[0..*]'], [], 'entity')
    place(d, [['wbs', 'ctx', 'pol'], ['rep', 'ks', 'dec'], ['st', 'wb', 'cap'], ['ch', 'cm', 'wr']], gap=54)
    N = d.nodes
    d.rel('wbs', 'rep', 'dep', ('b', 't'), '读写记录', fr=(None, .5))
    d.rel('ctx', 'pol', 'comp', ('r', 'l'), '决定层次与范围', am='1', bm='1', fr=(.5, None), label_off=(0, -4))
    d.rel('ctx', 'ks', 'dep', ('b', 't'), '范围内检索', fr=(.5, None))
    d.rel('pol', 'dec', 'dep', ('b', 't'), '产生', fr=(None, .5))
    d.rel('ctx', 'cap', 'dep', ('b', 'l'), '产生', fr=(.92, .4), label_at=(N['ks'].x + N['ks'].w + 26, N['dec'].cy + 34)) 
    d.rel('rep', 'st', 'dep', ('b', 't'), '序列化', fr=(None, .5))
    d.rel('wb', 'st', 'comp', ('l', 'r'), am='1', bm='1', fr=(.5, None))
    d.rel('rep', 'wb', 'dep', ('b', 't'), '持久化', fr=(.85, .3))
    d.rel('wb', 'wr', 'comp', ('b', 't'), am='1', bm='0..*', fr=(.8, .5))
    d.rel('wb', 'cm', 'assoc', ('b', 't'), am='0..1', bm='0..*', fr=(.4, None))
    d.rel('ch', 'cm', 'dep', ('r', 'l'), '持久化', fr=(.5, None))
    return d.render('w_cls_workbench')


def agent():
    d = Tech()
    d.c_('rt', 'WorkspaceAgentV2Runtime', '任务推进', ['- loopGuard: LoopGuard'], ['+ run(input): RunResult', '+ streamRun(input): AsyncGenerator', '+ resumeApproval(input, decision)', '- drive(state): AsyncGenerator', '- deliveryGateObservation(state)', '- pendingApprovalFromDecision(…)', '- composeFinalAnswer(state)'], 'control')
    d.c_('st', 'WorkspaceAgentV2StateStore', '检查点存取', [], ['+ save(state): void', '+ load(input): State | null'], 'repo')
    d.c_('md', 'modelDecision', '决策生成', [], ['+ decideNextStep(state)', '　　: Decision', '+ fallbackDecision(state)', '+ deliveryPlannerDecision(state)'], 'util')
    d.c_('s', 'WorkspaceAgentV2State', 'D14 智能体任务', ['+ checkpointThreadId: string', '+ contextControl: ContextControl', '+ stepCount / maxSteps: number', '+ stopReason: string?', '+ pendingApproval: Pending?', '+ finalReply: string?'], [], 'entity')
    d.c_('lg', 'WorkspaceAgentV2LoopGuard', '重复调用守卫', ['- softRepeatThreshold = 3', '- hardRepeatThreshold = 5'], ['+ inspect(state, decision)', '　　: LoopGuardResult'])
    d.c_('te', 'toolExecutor', '工具执行管道', [], ['+ executeDecisionTool(', '　　state, decision,', '　　{approved?})', '　　: {call, observation}'], 'util')
    d.c_('cc', 'RuntimeContextControl', 'V02 资料范围与控制', ['+ agentMode: AgentMode', '+ toolAvailability', '+ toolPolicy: Map', '+ acquisitionConstraints', '+ deliveryContract', '+ contextBudget'], [], 'type')
    d.c_('ob', 'Decision / Observation', 'D17 执行记录', ['+ type: tool_call | ask_user | final', '+ tool / input', '+ status: string', '+ evidenceIds: string[]', '+ artifactRefs: Ref[]'], [], 'type')
    d.c_('reg', 'WorkspaceAgentToolRegistry', '工具注册表', ['- tools: Map<string, Tool>'], ['+ register(tool): void', '+ get(name): Tool', '+ available(ctx): Tool[]', '+ manifest(ctx): Manifest[]'])
    d.c_('pa', 'PendingApproval', 'D15 动作提议', ['+ id: string', '+ tool / input', '+ reason: string', '+ risk: low | medium | high'], [], 'entity')
    d.c_('rd', 'readTools', '12 个读取类工具', [], ['+ execute(input, ctx)'], 'util')
    d.c_('sd', 'sideEffectTools', '8 个写入类工具', [], ['+ execute(input, ctx)'], 'util')
    d.c_('td', 'ToolDefinition', '工具契约', ['+ name / inputSchema', '+ risk: Risk', '+ sideEffect: boolean', '+ requiresApproval: boolean'], ['+ execute(input, ctx)', '　　: ToolResult'], 'iface')
    place(d, [[('st', 34), 'rt', 'md'], [('s', 34), 'lg', 'te'], [('cc', 34), 'ob', 'reg'], [('pa', 34), 'rd', 'sd', 'td']], gap=54)
    N = d.nodes
    d.rel('rt', 'st', 'dep', ('l', 'r'), '存取', fr=(.45, None))
    d.rel('rt', 'md', 'dep', ('r', 'l'), '请求决策', fr=(.45, None))
    d.rel('rt', 'lg', 'comp', ('b', 't'), am='1', bm='1', fr=(None, .5))
    d.rel('rt', 'te', 'dep', ('b', 't'), '执行工具', fr=(.92, .5))
    d.rel('st', 's', 'dep', ('b', 't'), '保存、恢复', fr=(.5, None))
    d.rel('s', 'cc', 'comp', ('b', 't'), am='1', bm='1', fr=(.5, None))
    d.rel('s', 'ob', 'comp', ('b', 't'), am='1', bm='0..*', fr=(.88, .25))
    d.rel('s', 'pa', 'comp', ('l', 'l'), am='1', bm='0..1', fr=(.6, .5), via=[(12, N['s'].y + .6 * N['s'].h), (12, N['pa'].cy)])
    d.rel('te', 'reg', 'dep', ('b', 't'), '查找', fr=(None, .5))
    d.rel('te', 'ob', 'dep', ('b', 't'), '产生', fr=(.12, .85))
    d.rel('reg', 'td', 'agg', ('b', 't'), am='1', bm='0..*', fr=(.6, None))
    y = N['td'].y + N['td'].h
    d.rel('sd', 'td', 'gen', ('r', 'l'), fr=(.5, None))
    d.rel('rd', 'td', 'gen', ('b', 'b'), fr=(.5, .5), via=[(N['rd'].cx, y + 16), (N['td'].cx, y + 16)])
    d.c.h += 14
    return d.render('w_cls_agent')


def studio():
    d = Tech()
    d.c_('sv', 'StudioV2Service', '生成流程控制', [], ['+ listTemplates(goal?): Template[]', '+ recommend(input)', '+ generate(input): GenerateResult', '+ listArtifacts(input): Artifact[]'], 'control')
    d.c_('tr', 'studioTemplateRegistry', '制品模板表', ['- templates: Template[23]'], ['+ list(goal?) / listGoals()', '+ get(templateId): Template'], 'util')
    d.c_('rc', 'StudioRecommendationService', '制品推荐', [], ['+ recommend(input)', '　　: Recommendation[]'])
    d.c_('wf', 'StudioWorkflowRunner', '步骤执行与留痕', [], ['+ step(ctx, agent, title,', '　　input, action, summarize): T', '+ generate(ctx)', '　　: {generated, review}'])
    d.c_('gc', 'StudioGenerationContext', 'V03 生成规格与上下文', ['+ input: GenerateInput', '+ template: Template', '+ capsule: ContextCapsule', '+ learnerContext: AgentContext?', '+ trace: TraceItem[]'], [], 'type')
    d.c_('gr', 'studioGeneratorRegistry', '生成器注册表', ['- fallbackByGenerator: Record'], ['+ generate(ctx): GeneratorResult', '+ review(ctx, result)', '　　: ReviewResult'], 'util')
    d.c_('sa', 'StructuredArtifact', '结构化制品', ['+ schemaVersion: string', '+ kind: ArtifactKind', '+ payload: TPayload', '+ sourceRefs: SourceRef[]'], [], 'type')
    d.c_('ra', 'reviewAgent', '质量审查', [], ['+ reviewStudioArtifact(ctx,', '　　artifact, warnings)', '　　: ReviewResult'], 'util')
    d.c_('g', 'StudioGeneratorKind', '八类生成策略', ['text | structure', 'assessment | memory', 'code_lab | multimodal', 'planning | review'], [], 'enum')
    d.c_('rp', 'StudioArtifactRepository', '制品仓储', [], ['+ save(input): StudioArtifact', '+ list(input): StudioArtifact[]'], 'repo')
    d.c_('rj', 'StudioRenderJobService', '渲染任务', [], ['+ capabilities(): Capability[]', '+ enqueue(input): RenderJob', '+ get(input) / list(input)', '+ run(id): void'])
    d.c_('fs', 'FileSystemService', '资源目录（C-W2）', [], ['+ saveGeneratedContent(dto)'])
    d.c_('ar', 'StudioArtifact', 'D19 / D20 制品版本', ['+ artifactKey: string', '+ status: string', '+ structuredJson: Json', '+ reviewJson: Json', '+ parentArtifactId: string?'], [], 'entity')
    d.c_('jo', 'StudioRenderJob', '渲染任务记录', ['+ status / stage: string', '+ progress: number', '+ framework: string?', '+ outputFileObjectId: string?'], [], 'entity')
    place(d, [['tr', 'sv', 'rc'], ['gc', 'wf', 'gr'], ['sa', 'ra', 'g'], ['rp', 'fs', 'rj'], ['ar', 'jo']], gap=54)
    N = d.nodes
    d.nodes['jo'].x = N['rj'].cx - N['jo'].w / 2
    d.nodes['ar'].x = N['rp'].cx - N['ar'].w / 2
    d.rel('sv', 'tr', 'dep', ('l', 'r'), '取模板', fr=(.5, None))
    d.rel('sv', 'rc', 'dep', ('r', 'l'), '推荐', fr=(.5, None))
    d.rel('sv', 'wf', 'dep', ('b', 't'), '逐步执行', fr=(.5, None))
    d.rel('sv', 'gc', 'dep', ('b', 't'), '建立', fr=(.12, .5))
    d.rel('wf', 'gc', 'dep', ('l', 'r'), '写入留痕', fr=(.4, None))
    d.rel('wf', 'gr', 'dep', ('r', 'l'), '生成', fr=(.4, None))
    d.rel('gr', 'g', 'dep', ('b', 't'), '按类别选择', fr=(None, .5))
    d.rel('gr', 'ra', 'dep', ('b', 't'), '审查', fr=(.12, .7))
    d.rel('ra', 'sa', 'dep', ('l', 'r'), '检查', fr=(.6, None))
    d.rel('gc', 'sa', 'dep', ('b', 't'), '规范化为', fr=(.4, None))
    xl = 4
    ys = N['sv'].y + N['sv'].h - 5
    d.rel('sv', 'rp', 'dep', ('l', 'l'), fr=((ys - N['sv'].y) / N['sv'].h, .5), via=[(4, ys), (4, N['rp'].cy)], label='保存版本', label_at=(46, ys + 17))
    xm = N['wf'].x + N['wf'].w + 14
    d.rel('sv', 'fs', 'dep', ('b', 't'), fr=(.8, .5), via=[(N['sv'].x + .8 * N['sv'].w, N['sv'].y + N['sv'].h + 20), (xm, N['sv'].y + N['sv'].h + 20), (xm, N['ra'].y - 20), (N['ra'].x + N['ra'].w + 14, N['ra'].y - 20), (N['ra'].x + N['ra'].w + 14, N['fs'].y - 24), (N['fs'].cx, N['fs'].y - 24)], label='写入目录', label_at=(N['ra'].x + N['ra'].w + 14, N['ra'].y + N['ra'].h + 18))
    d.rel('sv', 'rj', 'dep', ('r', 'r'), fr=(.8, .5), via=[(896, N['sv'].y + .8 * N['sv'].h), (896, N['rj'].cy)], label='提交渲染', label_at=(800, N['sv'].y + .8 * N['sv'].h + 4))
    d.rel('rp', 'ar', 'dep', ('b', 't'), '持久化', fr=(.5, None))
    d.rel('rj', 'jo', 'dep', ('b', 't'), '持久化', fr=(.5, None))
    d.rel('ar', 'jo', 'assoc', ('r', 'l'), '触发', am='1', bm='0..*', fr=(.5, None))
    return d.render('w_cls_studio')


def practice():
    d = Tech()
    d.c_('fc', 'FlashcardService', '卡片复习', [], ['+ createDeck(input): Deck', '+ listDecks(ws, wb?): Deck[]', '+ dueCards(ws, input): Card[]', '+ reviewCard(input): ReviewResult', '+ explainCard(input)', '- nextReviewState(card, rating, at)'])
    d.c_('ce', 'CodeExecutionService', '代码运行', [], ['+ supportedLanguages()', '+ run(input): ExecutionResult', '+ runTests(input): TestRunResult', '- normalizeLanguage(lang)'])
    d.c_('qq', 'QuizQualityService', '练习质量检查', [], ['+ review(payload, capsule)', '　　: {quiz, report}'])
    d.c_('dk', 'FlashcardDeck', 'D41 卡片组', ['+ title: string', '+ sourceRefsJson: Json', '+ generationRunId: string?'], [], 'entity')
    d.c_('cd', 'Flashcard', 'D23 记忆卡片', ['+ state: CardState', '+ dueAt: Date', '+ stability: number', '+ fsrsDifficulty: number', '+ reviewCount / lapseCount'], [], 'entity')
    d.c_('lg', 'FlashcardReviewLog', 'D24 卡片复习记录', ['+ rating: Rating', '+ previousState / nextState', '+ nextDueAt: Date', '+ nextStability: number'], [], 'entity')
    d.c_('er', 'CodeExecutionResult', 'D25 代码运行', ['+ status: {id, success}', '+ stdout / stderr: string', '+ compileOutput: string', '+ time / memory'], [], 'type')
    d.c_('tr', 'CodeExecutionTestRunResult', '用例运行结果', ['+ status: passed | failed | error', '+ passedCount / totalCount', '+ results: CaseResult[]'], [], 'type')
    d.c_('as', 'AiStudioService', '练习判分与题目辅导', [], ['+ judgeQuizAnswer(input)', '　　: Judgement', '+ assistQuizQuestion(input)'])
    d.c_('j0', 'Judge0', '隔离沙箱', [], ['+ POST /submissions?wait=true'], 'ext')
    d.c_('ev', 'LearningEventCollectionService', '② 学习记录（C-P1）', [], ['+ collect(input): LearningEvent'], 'other')
    place(d, [['fc', 'ce'], ['dk', 'cd', 'er'], ['ev', 'lg', 'tr'], ['as', 'qq', 'j0']], gap=54)
    N = d.nodes
    d.rel('fc', 'dk', 'dep', ('b', 't'), '持久化', fr=(.4, .6))
    d.rel('fc', 'cd', 'dep', ('b', 't'), '更新调度', fr=(.85, .3), mid=None)
    d.rel('dk', 'cd', 'comp', ('r', 'l'), am='1', bm='0..*', fr=(.6, None))
    d.rel('cd', 'lg', 'comp', ('b', 't'), am='1', bm='0..*', fr=(.5, None))
    d.rel('fc', 'ev', 'dep', ('l', 'l'), fr=(.6, .5), via=[(5, N['fc'].y + .6 * N['fc'].h), (5, N['ev'].cy)], label='交付复习结果', label_at=(48, N['ev'].y - 16))
    d.rel('ce', 'er', 'dep', ('b', 't'), '返回', fr=(None, .5))
    d.rel('tr', 'er', 'comp', ('t', 'b'), am='1', bm='1..12', fr=(.5, .5))
    d.rel('ce', 'j0', 'dep', ('r', 'r'), fr=(.5, .5), via=[(896, N['ce'].cy), (896, N['j0'].cy)], label='提交执行', label_at=(858, N['ce'].y + N['ce'].h + 30))
    d.rel('as', 'qq', 'dep', ('r', 'l'), '题目检查', fr=(.5, None))
    d.rel('as', 'ev', 'dep', ('t', 'b'), 'quiz.answer_submitted', fr=(.4, None))
    return d.render('w_cls_practice')


def graph():
    d = Tech()
    d.c_('bj', 'CourseGraphBuildJobService', '图谱构建任务', ['- jobs: Map<string, BuildJob>'], ['+ start(input): BuildJob', '+ get(jobId): BuildJob', '+ list(ws, limit?): BuildJob[]'])
    d.c_('bs', 'CourseGraphBuildService', '构建流程控制', [], ['+ build(input, options?)', '　　: BuildReport'], 'control')
    d.c_('ex', 'AiCourseKnowledgeGraph-', 'ExtractionService 概念抽取', [], ['+ extract(input): Extraction', '- canonicalize(input)', '- review(input)'], w=236)
    d.c_('kg', 'CourseKnowledgeGraphService', '图谱读写', [], ['+ upsertConcept(input): Concept', '+ upsertRelation(input): Relation', '+ bindConcept(input): Binding', '+ activateConcept(input)', '+ updateLearnerConceptState(input)', '+ ingestResourceFile(input)', '+ getGraph(input): GraphView'])
    d.c_('rs', 'CourseKnowledgeReasoningService', '先修推理', [], ['+ getPrerequisiteGaps(input)', '+ expandWeakNeighborhood(input)', '+ recommendRemediationPath(input)', '+ estimateConceptReadiness(input)'])
    d.c_('ev', 'CourseKnowledgeEvolutionService', '图谱维护', [], ['+ applyActivationDecay(input)', '+ markDuplicateConcepts(input)', '+ archivePollutedConcepts(input)', '+ govern(input)'])
    d.c_('co', 'CourseKnowledgeConcept', 'D26 课程概念', ['+ conceptKey / title: string', '+ aliasesJson: Json', '+ difficulty: number', '+ status: string', '+ activationScore: number'], [], 'entity')
    d.c_('re', 'CourseKnowledgeRelation', 'D27 概念关系', ['+ fromConceptId: string', '+ toConceptId: string', '+ relationType: string', '+ weight / confidence: number'], [], 'entity')
    d.c_('bi', 'CourseKnowledgeBinding', 'D28 概念来源绑定', ['+ targetType / targetId', '+ role: string', '+ strength / confidence', '+ evidenceJson: Json'], [], 'entity')
    d.c_('ls', 'CourseKnowledgeLearnerState', '概念学习状态', ['+ masteryEstimate: number', '+ weaknessEstimate: number', '+ readinessEstimate: number'], [], 'entity')
    d.c_('mi', 'CourseKnowledgeMisconception', '常见误解', ['+ title: string', '+ repairHint: string', '+ severity: number'], [], 'entity')
    d.c_('ce', 'CourseKnowledgeExercise', '课程练习题', ['+ prompt: string', '+ exerciseType: string', '+ answerJson: Json'], [], 'entity')
    place(d, [['bj', 'bs', 'ex'], ['kg'], ['ev', 'rs'], ['re', 'co', 'bi'], ['ls', 'mi', 'ce']], gap=52, gaps=[52, 14, 52, 52])
    d.nodes['kg'].x = 450 - d.nodes['kg'].w / 2
    N = d.nodes
    d.rel('bj', 'bs', 'dep', ('r', 'l'), '异步执行', fr=(.5, None))
    d.rel('bs', 'kg', 'dep', ('b', 't'), '逐个资料写入图谱', fr=(.5, None))
    d.rel('kg', 'ex', 'dep', ('t', 'b'), '抽取与审查', fr=(.9, .5))
    d.rel('ev', 'co', 'dep', ('b', 't'), '衰减、合并、归档', fr=(.5, .15))
    d.rel('rs', 'co', 'dep', ('b', 't'), '读取', fr=(.5, .85))
    d.rel('kg', 'co', 'dep', ('b', 't'), '持久化', fr=(.5, None))
    d.rel('co', 're', 'comp', ('l', 'r'), am='1', bm='0..*', fr=(.55, None))
    d.rel('co', 'bi', 'comp', ('r', 'l'), am='1', bm='0..*', fr=(.55, None))
    d.rel('co', 'mi', 'comp', ('b', 't'), am='1', bm='0..*', fr=(.5, None))
    d.rel('co', 'ls', 'comp', ('b', 't'), am='1', bm='0..*', fr=(.15, .5))
    d.rel('co', 'ce', 'assoc', ('b', 't'), am='0..*', bm='0..*', fr=(.85, .5))
    return d.render('w_cls_graph')


def platform():
    d = Tech()
    d.c_('mp', 'AiModelProviderService', '模型接入门面', [], ['+ chat(messages, opt?): ChatResult', '+ chatStream(messages, opt?)', '　　: AsyncGenerator<string>', '+ json<T>(params): {data, model}', '+ isConfigured(opt?): boolean', '+ health(opt?): Health'])
    d.c_('bj', 'BackgroundJobService', '后台作业', ['- handlers: Map<string, Handler>', '- queue: JobEntry[]', '- running: number'], ['+ register(type, handler): void', '+ enqueue(type, payload, opt?)', '+ cancel(id): JobRecord', '+ stats(): QueueStats'])
    d.c_('lr', 'LearningRunService', '运行留痕', [], ['+ startRun(input): LearningRun', '+ startStep(runId, capability)', '+ completeStep(stepId, output?)', '+ failStep(stepId, error)', '+ completeRun(runId, result?)', '+ failRun(runId, error)'])
    d.c_('po', 'ProviderChatOptions', '调用选项', ['+ provider: ProviderId?', '+ useCase: UseCase?', '+ timeoutMs: number?', '+ signal: AbortSignal?'], [], 'type')
    d.c_('jr', 'JobRecord', '作业记录', ['+ id / type: string', '+ status: JobStatus', '+ attempts: number', '+ maxAttempts: number', '+ lastError: string?'], [], 'type')
    d.c_('ru', 'LearningRun', '运行', ['+ intent: string', '+ status: string', '+ resultJson: Json'], [], 'entity')
    d.c_('sh', 'SystemHealthService', '能力检查', [], ['+ check(): HealthReport'])
    d.c_('db', 'db（config）', '数据库连接', ['- busy_timeout = 30000'], ['+ configureSqliteConnection()', '+ withPrismaRetry(op, opt?): T'], 'gateway')
    d.c_('rs', 'LearningRunStep', '运行步骤', ['+ capability: string', '+ status: string', '+ outputJson: Json'], [], 'entity')
    place(d, [['mp', 'bj', 'lr'], ['po', 'jr', 'ru'], ['sh', 'db', 'rs']], gap=54)
    N = d.nodes
    d.rel('mp', 'po', 'dep', ('b', 't'), '参数', fr=(None, .5))
    d.rel('bj', 'jr', 'comp', ('b', 't'), am='1', bm='0..*', fr=(None, .5))
    d.rel('lr', 'ru', 'dep', ('b', 't'), '持久化', fr=(None, .5))
    d.rel('ru', 'rs', 'comp', ('b', 't'), am='1', bm='0..*', fr=(.5, None))
    d.rel('sh', 'db', 'dep', ('r', 'l'), 'SELECT 1', fr=(.55, None))
    d.rel('sh', 'mp', 'dep', ('l', 'l'), fr=(.5, .5), via=[(5, N['sh'].cy), (5, N['mp'].cy)], label='health()', label_at=(36, N['sh'].y - 24))
    return d.render('w_cls_platform')


if __name__ == '__main__':
    import sys
    fs = [auth, resource, knowledge, media, workbench, agent, studio, practice, graph, platform]
    for f in fs:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            print(f())
