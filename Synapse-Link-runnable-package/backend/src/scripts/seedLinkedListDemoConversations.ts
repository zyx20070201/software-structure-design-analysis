import crypto from 'crypto';
import prisma, { configureSqliteConnection } from '../config/db';

type SourceChunk = {
  id: string;
  chunkIndex: number;
  text: string;
  summary: string | null;
  metadataJson: string;
};

type SourceFile = {
  id: string;
  name: string;
  path: string;
  ownerWorkbenchId: string | null;
  extension: string | null;
  mimeType: string | null;
  content: string | null;
  knowledgeChunks: SourceChunk[];
};

type ScoredSource = SourceFile & {
  selectedChunk: SourceChunk;
  relevanceScore: number;
  relevanceReasons: string[];
};

type LinkedListQuestionSpec = {
  key: string;
  title: string;
  date: string;
  minuteOffset: number;
  userQuestion: string;
  assistantReply: string;
  followUps: string[];
  positiveTerms: string[];
  requiredChunkTerms: string[];
};

const seedTag = process.env.SEED_TAG || 'demo_linked_list_chat_v1';
const workspaceUser = process.env.DEMO_USERNAME || 'Zhuyexin';
const workspaceNameKeyword = process.env.DEMO_WORKSPACE_KEYWORD || '数据结构';
const replaceExisting = process.env.REPLACE_EXISTING === 'true';

const clip = (value: string | null | undefined, maxLength = 900) => {
  const text = String(value || '').trim();
  return text.length > maxLength ? `${text.slice(0, maxLength)}...` : text;
};

const normalizeContentKey = (value: string | null | undefined) =>
  String(value || '').replace(/\s+/g, ' ').trim().slice(0, 420);

const parseJson = (value: string | null | undefined, fallback: Record<string, any> = {}) => {
  try {
    const parsed = JSON.parse(value || '{}');
    return parsed && typeof parsed === 'object' && !Array.isArray(parsed) ? parsed : fallback;
  } catch {
    return fallback;
  }
};

const isoAt = (date: string, minuteOffset: number) =>
  new Date(`${date}T20:${String(10 + minuteOffset).padStart(2, '0')}:00.000+08:00`);

const hashMessage = (sessionId: string, role: string, content: string, index: number) =>
  crypto.createHash('sha256').update(`${sessionId}:${role}:${content}:${index}`).digest('hex');

const termHits = (value: string, terms: string[] = []) => {
  const normalized = value.toLowerCase();
  return terms.filter((term) => normalized.includes(term.toLowerCase()));
};

const compactLocator = (locator: any) => {
  if (!locator || typeof locator !== 'object') return locator;
  return {
    page: locator.page,
    pageStart: locator.pageStart,
    pageEnd: locator.pageEnd,
    lineStart: locator.lineStart,
    lineEnd: locator.lineEnd,
    blockId: locator.blockId,
    blockIndex: locator.blockIndex,
    headingPath: locator.headingPath,
    paragraphIndex: locator.paragraphIndex,
    chunkIndex: locator.chunkIndex,
    charStart: locator.charStart,
    charEnd: locator.charEnd
  };
};

const looksLikeLowInformationChunk = (chunk: SourceChunk) => {
  const text = `${chunk.summary || ''}\n${chunk.text || ''}`.trim();
  if (text.length < 24) return true;
  if (/^source type:\s*website/i.test(text) && !/(链表|Linked|Node|next|插入|删除|反转|多项式|头节点|指针)/i.test(text)) return true;
  if (/^(数据结构与程序设计|Chapter .*|课后作业)\s*[\s\S]{0,120}$/i.test(text) && text.length < 140) return true;
  return false;
};

const linkedListQuestions: LinkedListQuestionSpec[] = [
  {
    key: 'dummy-head-delete',
    title: '链表删除边界条件',
    date: '2026-06-20',
    minuteOffset: 0,
    userQuestion: '结合课程资料讲一下，单链表按位置删除为什么容易在头节点这里出错？用 C++ 说。',
    assistantReply: [
      '单链表删除最容易错在“删除第一个真实节点”这个边界：普通节点都有前驱，但头节点没有前驱。如果代码一开始就写 `prev->next`，空链表或删除第 0 个位置时就很容易空指针。',
      '',
      '课程资料里链表节点通常由 `data + next` 组成，所以删除的本质是找到待删节点的前驱，然后改一根 `next` 指针。为了统一边界，我建议实验和考试都用 dummy head：',
      '',
      '```cpp',
      'bool erase(Node* dummy, int pos) {',
      '    if (!dummy || pos < 0) return false;',
      '    Node* prev = dummy;',
      '    for (int i = 0; i < pos && prev->next; ++i) prev = prev->next;',
      '    if (!prev->next) return false;',
      '    Node* victim = prev->next;',
      '    prev->next = victim->next;',
      '    delete victim;',
      '    return true;',
      '}',
      '```',
      '',
      '你每次写删除题都检查四件事：空链表、删除第一个节点、位置越界、删除后是否释放节点。'
    ].join('\n'),
    followUps: ['dummy head 会不会影响链表长度？', '按位置插入怎么统一边界？', '帮我出两道链表删除边界题。'],
    positiveTerms: ['单链表', '链表', 'Node', 'next', '删除', '头节点', '前驱', '空链表', '指针'],
    requiredChunkTerms: ['Node', 'next', '链表', '删除']
  },
  {
    key: 'sequential-vs-linked',
    title: '顺序表和链表选择',
    date: '2026-06-20',
    minuteOffset: 12,
    userQuestion: '顺序表和链表我能背定义，但题目里怎么判断该用哪个？结合资料帮我整理一下。',
    assistantReply: [
      '判断顺序表还是链表，不要只背“链表插删快”。更稳的判断维度是：是否需要随机访问、是否频繁在中间插删、是否已经拿到了待操作位置。',
      '',
      '| 对比点 | 顺序表 | 链表 |',
      '| --- | --- | --- |',
      '| 存储 | 连续空间 | 节点离散，通过指针连接 |',
      '| 按下标访问 | O(1) | O(n) |',
      '| 已知位置插删 | 移动元素，O(n) | 改指针，O(1) |',
      '| 查找第 i 个位置 | O(1) | O(n) |',
      '| 空间开销 | 无额外指针 | 每个节点有 next 指针 |',
      '',
      '所以考试里如果强调“频繁按下标访问”，优先顺序表；如果强调“频繁插入删除且位置已知”，链表更合适。注意：如果还要先查找位置，链表整体仍可能是 O(n)。'
    ].join('\n'),
    followUps: ['链表插删为什么不一定总是 O(1)？', '顺序表扩容复杂度怎么算？', '把这个压缩成 5 句考前记忆。'],
    positiveTerms: ['顺序表', '链表', 'Linked List', '插入', '删除', '访问', '查找', '复杂度', '指针'],
    requiredChunkTerms: ['链表', 'Linked List', '插入', '删除']
  },
  {
    key: 'reverse-three-pointers',
    title: '单链表反转三指针',
    date: '2026-06-21',
    minuteOffset: 0,
    userQuestion: '单链表反转我看过很多遍，但自己写的时候 next 指针老是断。能用三个指针一步一步讲吗？',
    assistantReply: [
      '单链表反转的关键是：在改 `cur->next` 之前，必须先保存原来的下一个节点，否则后半段链表就丢了。',
      '',
      '三个指针的语义固定下来就不容易断：',
      '',
      '- `prev`：已经反转好的前一段头部',
      '- `cur`：当前要处理的节点',
      '- `nxt`：保存原链表里 `cur` 后面的节点',
      '',
      '```cpp',
      'Node* reverse(Node* head) {',
      '    Node* prev = nullptr;',
      '    Node* cur = head;',
      '    while (cur) {',
      '        Node* nxt = cur->next;',
      '        cur->next = prev;',
      '        prev = cur;',
      '        cur = nxt;',
      '    }',
      '    return prev;',
      '}',
      '```',
      '',
      '空链表时 `cur == nullptr`，循环不进，返回 `nullptr`；单节点时循环一次后返回这个节点，也成立。你只要记住第一步必须保存 `nxt`。'
    ].join('\n'),
    followUps: ['递归反转链表怎么理解？', '两个一组反转链表怎么写？', '帮我画 1->2->3 的指针变化表。'],
    positiveTerms: ['链表', '单链表', 'Node', 'next', '反转', 'reverse', '指针', 'head', 'prev', 'cur'],
    requiredChunkTerms: ['Node', 'next', '链表', 'reverse', '指针']
  },
  {
    key: 'polynomial-list',
    title: '多项式链表合并',
    date: '2026-06-21',
    minuteOffset: 14,
    userQuestion: '多项式用链表表示时，相加为什么要按指数合并？这个实验应该怎么想？',
    assistantReply: [
      '多项式链表通常让每个节点保存“系数 coef + 指数 exp + next”。相加时不是简单把两个链表接起来，而是按指数把同类项合并。',
      '',
      '思路很像归并两个有序链表：假设两个多项式都按指数降序排列，分别用 `p` 和 `q` 扫描。',
      '',
      '1. 如果 `p->exp > q->exp`，说明 p 这一项没有同类项，直接加入结果。',
      '2. 如果 `p->exp < q->exp`，加入 q 这一项。',
      '3. 如果指数相等，系数相加；如果结果系数不是 0，再加入结果链表。',
      '',
      '这个实验的易错点是：指数相等时两个指针都要后移；系数抵消为 0 时不要生成节点；尾部剩余项要整体接上或逐项复制。'
    ].join('\n'),
    followUps: ['多项式链表为什么适合稀疏多项式？', '给我写一个合并伪代码。', '系数为 0 的节点要不要保留？'],
    positiveTerms: ['多项式', '链表', '指数', '系数', '合并', '相加', '结点', 'next', '指针'],
    requiredChunkTerms: ['多项式', '链表', '系数', '指数']
  },
  {
    key: 'linked-list-tests',
    title: '单链表实验测试用例',
    date: '2026-06-22',
    minuteOffset: 0,
    userQuestion: '我要做单链表实验验收，帮我根据实验资料列一组测试用例，重点卡边界。',
    assistantReply: [
      '单链表实验验收不要只测正常插入删除，最好专门准备边界用例。你可以按这 6 组检查：',
      '',
      '1. 空链表删除：期望返回失败，不崩溃。',
      '2. 空链表插入第 0 位：插入成功，链表长度变 1。',
      '3. 删除第一个节点：头指针或 dummy 后继正确更新。',
      '4. 删除最后一个节点：尾部 `next` 变为 `nullptr`。',
      '5. 位置越界插入/删除：返回失败，链表原样不变。',
      '6. 连续插入再反转：检查节点没有丢失，顺序完全反过来。',
      '',
      '如果验收老师看代码，建议你在每个操作前后打印链表，并额外打印 length。这样边界问题会很明显。'
    ].join('\n'),
    followUps: ['帮我把测试用例写成输入输出格式。', '怎么检查有没有内存泄漏？', '链表实验报告怎么写易错点？'],
    positiveTerms: ['实验', '单链表', '链表', '插入', '删除', '测试', '边界', '空链表', '头节点'],
    requiredChunkTerms: ['实验', '单链表', '链表', '插入', '删除']
  }
];

const negativeTerms = ['图', '排序', '队列', '二叉树', 'KMP', '哈希', 'AVL'];

const filePattern = /链表|LinkedList|Linked List|单链表|多项式链表|多项式表示/;
const preferredFilePattern = /单链表|LinkedList|Linked List|链表|多项式链表|多项式表示/;
const workbenchPattern = /线性表|链表/;

const scoreChunk = (file: SourceFile, chunk: SourceChunk, spec: LinkedListQuestionSpec) => {
  const fileText = `${file.name} ${file.path}`;
  const chunkText = `${chunk.summary || ''}\n${chunk.text || ''}`;
  const whole = `${fileText}\n${chunkText}`;
  const positiveHits = termHits(whole, spec.positiveTerms);
  const requiredHits = termHits(chunkText, spec.requiredChunkTerms);
  const negativeHits = termHits(whole, negativeTerms);
  const codeSignals = termHits(chunkText, ['struct', 'class', 'template', 'void', 'int ', 'Node', 'next', 'while', 'for ']);
  const locator = parseJson(chunk.metadataJson, {})?.locator || {};

  let score = 0;
  const reasons: string[] = [];
  if (filePattern.test(fileText)) {
    score += 8;
    reasons.push('filePattern');
  }
  if (preferredFilePattern.test(fileText)) {
    score += 5;
    reasons.push('preferredFile');
  }
  if (requiredHits.length) {
    score += requiredHits.length * 4;
    reasons.push(`required:${requiredHits.slice(0, 5).join(',')}`);
  }
  if (positiveHits.length) {
    score += positiveHits.length * 1.8;
    reasons.push(`terms:${positiveHits.slice(0, 6).join(',')}`);
  }
  if (codeSignals.length) {
    score += Math.min(codeSignals.length, 4) * 1.2;
    reasons.push(`code:${codeSignals.slice(0, 4).join(',')}`);
  }
  if (file.extension === 'md') score += 1.2;
  if (file.extension === 'pdf') score += 0.8;
  if (typeof locator.page === 'number' && locator.page > 1) score += 0.8;
  if (chunkText.length >= 120) score += 1.2;
  if (chunkText.length >= 260) score += 0.8;

  if (looksLikeLowInformationChunk(chunk)) {
    score -= 8;
    reasons.push('penalty:low_info');
  }
  if (negativeHits.length) {
    score -= negativeHits.length * 2.2;
    reasons.push(`penalty:${negativeHits.slice(0, 4).join(',')}`);
  }

  return {
    score: Number(score.toFixed(3)),
    reasons
  };
};

const bestChunkForFile = (file: SourceFile, spec: LinkedListQuestionSpec) => {
  const scored = file.knowledgeChunks
    .map((chunk) => ({ chunk, ...scoreChunk(file, chunk, spec) }))
    .sort((left, right) => right.score - left.score);
  return scored[0] || null;
};

const matchFileScore = (file: SourceFile, spec: LinkedListQuestionSpec) => {
  const value = `${file.name} ${file.path}`;
  let score = 0;
  if (filePattern.test(value)) score += 10;
  if (preferredFilePattern.test(value)) score += 5;
  score += termHits(value, spec.positiveTerms).length * 1.5;
  score -= termHits(value, negativeTerms).length * 2;
  score += Math.min(file.knowledgeChunks.length, 12) * 0.4;
  if (file.extension === 'pdf') score += 1.5;
  if (file.extension === 'md') score += 1;
  return score;
};

const findWorkbench = async (workspaceId: string) => {
  const workbenches = await prisma.workbench.findMany({
    where: { workspaceId },
    select: { id: true, title: true, name: true, rootPath: true },
    orderBy: { updatedAt: 'desc' }
  });
  return workbenches.find((item) => workbenchPattern.test(`${item.title} ${item.name} ${item.rootPath || ''}`)) || null;
};

const findSources = async (workspaceId: string, spec: LinkedListQuestionSpec): Promise<ScoredSource[]> => {
  const files = await prisma.fileSystemObject.findMany({
    where: {
      workspaceId,
      nodeType: 'file',
      scope: { not: 'chat' },
      knowledgeChunks: { some: {} }
    },
    select: {
      id: true,
      name: true,
      path: true,
      ownerWorkbenchId: true,
      extension: true,
      mimeType: true,
      content: true,
      knowledgeChunks: {
        select: {
          id: true,
          chunkIndex: true,
          text: true,
          summary: true,
          metadataJson: true
        },
        orderBy: { chunkIndex: 'asc' },
        take: 24
      }
    },
    take: 900
  });

  const ranked = (files as SourceFile[])
    .map((file) => {
      const best = bestChunkForFile(file, spec);
      const fileScore = matchFileScore(file, spec);
      return {
        file,
        selectedChunk: best?.chunk,
        score: fileScore + (best?.score || 0),
        reasons: [...(best?.reasons || []), `fileScore:${fileScore.toFixed(1)}`]
      };
    })
    .filter((item): item is { file: SourceFile; selectedChunk: SourceChunk; score: number; reasons: string[] } =>
      Boolean(item.selectedChunk) && item.score >= 14
    )
    .filter((item) => {
      const requiredHits = termHits(`${item.selectedChunk.summary || ''}\n${item.selectedChunk.text || ''}`, spec.requiredChunkTerms);
      return requiredHits.length > 0 || filePattern.test(`${item.file.name} ${item.file.path}`);
    })
    .sort((left, right) => right.score - left.score)
    .map((item) => ({
      ...item.file,
      selectedChunk: item.selectedChunk,
      relevanceScore: Number(item.score.toFixed(3)),
      relevanceReasons: item.reasons
    }));

  const selected: ScoredSource[] = [];
  const seenNames = new Set<string>();
  const seenContentKeys = new Set<string>();
  for (const item of ranked) {
    const normalizedName = item.name.toLowerCase().replace(/\s*\(\d+\)(?=\.)/, '');
    const contentKey = normalizeContentKey(item.selectedChunk.text);
    if (seenNames.has(normalizedName)) continue;
    if (seenContentKeys.has(contentKey)) continue;
    selected.push(item);
    seenNames.add(normalizedName);
    seenContentKeys.add(contentKey);
    if (selected.length >= 3) break;
  }
  return selected;
};

const toEvidence = (file: ScoredSource, index: number) => {
  const chunk = file.selectedChunk;
  const metadata = parseJson(chunk.metadataJson, {});
  const locator = compactLocator(metadata.locator || {
    chunkIndex: chunk.chunkIndex,
    fileId: file.id
  });
  const id = `${index + 1}`;
  const content = clip(chunk.text || file.content || file.name, 1800);
  return {
    id,
    kind: 'workspace_source',
    title: file.name,
    summary: clip(chunk.summary || content, 360),
    content,
    source: `[${id}] ${file.name}`,
    score: Number((18 - index * 1.7).toFixed(2)),
    metadata: {
      path: file.path,
      rank: index + 1,
      retrievalMode: 'focused',
      retrievalPipeline: 'seed_linked_list_weighted_chunk_pick',
      sourceScope: file.ownerWorkbenchId ? 'workbench' : 'workspace',
      fileObjectId: file.id,
      chunkId: chunk.id,
      chunkIndex: chunk.chunkIndex,
      relevanceScore: file.relevanceScore,
      relevanceReasons: file.relevanceReasons,
      locator,
      citationIndex: index + 1,
      supportSnippets: [{
        text: content,
        score: file.relevanceScore,
        title: `Content ${index + 1}`,
        locator
      }]
    }
  };
};

const createSession = async (input: {
  workspace: { id: string; name: string; userId: string };
  workbenchId: string | null;
  spec: LinkedListQuestionSpec;
  sources: ScoredSource[];
}) => {
  const sessionId = `seed-${seedTag}-${input.spec.key}-${crypto.randomUUID()}`;
  const createdAt = isoAt(input.spec.date, input.spec.minuteOffset);
  const assistantAt = isoAt(input.spec.date, input.spec.minuteOffset + 4);
  const evidence = input.sources.map(toEvidence);
  const selectedSources = input.sources.map((source) => ({ fileId: source.id, mode: 'focused' as const }));

  await prisma.conversationSession.create({
    data: {
      id: sessionId,
      workspaceId: input.workspace.id,
      workbenchId: input.workbenchId,
      userId: input.workspace.userId,
      title: input.spec.title,
      source: 'terminal_chat',
      createdAt,
      updatedAt: assistantAt,
      metadataJson: JSON.stringify({
        mode: 'chat',
        seedTag,
        selectedSources,
        chatFiles: [],
        status: 'completed',
        terminalPersisted: true,
        updatedFrom: 'seed_linked_list_demo'
      })
    }
  });

  const userMetadata = {
    summary: clip(input.spec.userQuestion, 420),
    searchText: `user: ${input.spec.userQuestion}`,
    semanticReady: false,
    embeddingQueued: true,
    embeddingVersion: 'conversation-search-v2',
    terminalMessage: {
      role: 'user',
      content: input.spec.userQuestion
    },
    seedTag
  };
  const assistantMetadata = {
    summary: clip(input.spec.assistantReply, 420),
    searchText: `assistant: ${input.spec.assistantReply}`,
    semanticReady: false,
    embeddingQueued: true,
    embeddingVersion: 'conversation-search-v2',
    terminalMessage: {
      role: 'assistant',
      content: input.spec.assistantReply,
      mode: 'chat',
      evidence,
      followUps: input.spec.followUps,
      askUserToSave: null
    },
    seedTag
  };

  await prisma.conversationMessage.createMany({
    data: [
      {
        id: crypto.randomUUID(),
        sessionId,
        workspaceId: input.workspace.id,
        workbenchId: input.workbenchId,
        userId: input.workspace.userId,
        role: 'user',
        content: input.spec.userQuestion,
        contentHash: hashMessage(sessionId, 'user', input.spec.userQuestion, 0),
        metadataJson: JSON.stringify(userMetadata),
        createdAt
      },
      {
        id: crypto.randomUUID(),
        sessionId,
        workspaceId: input.workspace.id,
        workbenchId: input.workbenchId,
        userId: input.workspace.userId,
        role: 'assistant',
        content: input.spec.assistantReply,
        contentHash: hashMessage(sessionId, 'assistant', input.spec.assistantReply, 1),
        metadataJson: JSON.stringify(assistantMetadata),
        createdAt: assistantAt
      }
    ]
  });

  return {
    sessionId,
    title: input.spec.title,
    selectedSources: input.sources.map((source) => ({
      id: source.id,
      name: source.name,
      path: source.path,
      chunkIndex: source.selectedChunk.chunkIndex,
      relevanceScore: source.relevanceScore
    }))
  };
};

const removeExistingSeed = async (workspaceId: string) => {
  const sessions = await prisma.conversationSession.findMany({
    where: {
      workspaceId,
      metadataJson: { contains: seedTag }
    },
    select: { id: true }
  });
  const sessionIds = sessions.map((session) => session.id);
  if (!sessionIds.length) return 0;
  await prisma.conversationMessage.deleteMany({ where: { sessionId: { in: sessionIds } } });
  await prisma.conversationSession.deleteMany({ where: { id: { in: sessionIds } } });
  return sessionIds.length;
};

const main = async () => {
  await configureSqliteConnection();
  const user = await prisma.user.findFirst({
    where: { username: workspaceUser },
    select: { id: true, username: true, email: true }
  });
  if (!user) throw new Error(`User not found: ${workspaceUser}`);

  const workspace = await prisma.workspace.findFirst({
    where: {
      userId: user.id,
      name: { contains: workspaceNameKeyword }
    },
    select: { id: true, name: true, userId: true }
  });
  if (!workspace) throw new Error(`Workspace containing "${workspaceNameKeyword}" not found for ${workspaceUser}`);

  const existing = await prisma.conversationSession.count({
    where: {
      workspaceId: workspace.id,
      metadataJson: { contains: seedTag }
    }
  });
  if (existing > 0 && !replaceExisting) {
    throw new Error(`Seed tag ${seedTag} already exists with ${existing} sessions. Set REPLACE_EXISTING=true to replace it.`);
  }
  const removed = replaceExisting ? await removeExistingSeed(workspace.id) : 0;
  const workbench = await findWorkbench(workspace.id);
  const created = [];
  for (const spec of linkedListQuestions) {
    const sources = await findSources(workspace.id, spec);
    if (!sources.length) throw new Error(`No sources found for ${spec.key}`);
    created.push(await createSession({
      workspace,
      workbenchId: workbench?.id || null,
      spec,
      sources
    }));
  }

  console.log(JSON.stringify({
    ok: true,
    seedTag,
    removed,
    target: { user, workspace, workbench },
    createdCount: created.length,
    messageCount: created.length * 2,
    created
  }, null, 2));
};

main()
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
