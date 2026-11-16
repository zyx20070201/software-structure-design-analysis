import crypto from 'crypto';
import fs from 'fs/promises';
import prisma, { configureSqliteConnection } from '../config/db';

type TopicSpec = {
  key: string;
  title: string;
  mode: 'chat' | 'new_agentic';
  source: 'terminal_chat' | 'terminal_v2';
  workbenchPattern: RegExp;
  filePattern: RegExp;
  preferredFilePattern?: RegExp;
  positiveTerms: string[];
  requiredChunkTerms?: string[];
  negativeTerms?: string[];
  date: string;
  userTurns: string[];
  assistantReply: string;
  followUps: string[];
};

type SourceFile = {
  id: string;
  name: string;
  path: string;
  ownerWorkbenchId: string | null;
  extension: string | null;
  mimeType: string | null;
  content: string | null;
  knowledgeChunks: Array<{
    id: string;
    chunkIndex: number;
    text: string;
    summary: string | null;
    metadataJson: string;
  }>;
};

type SourceChunk = SourceFile['knowledgeChunks'][number];

type ScoredSource = SourceFile & {
  selectedChunk: SourceChunk;
  relevanceScore: number;
  relevanceReasons: string[];
};

const workspaceUser = process.env.DEMO_USERNAME || 'Zhuyexin';
const workspaceNameKeyword = process.env.DEMO_WORKSPACE_KEYWORD || '数据结构';
const sampleLimit = Math.min(Math.max(Number(process.env.SAMPLE_LIMIT || 5), 3), 5);
const outputPath = process.env.OUTPUT_PATH || '';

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

const isoAt = (date: string, minutes: number) => new Date(`${date}T20:${String(10 + minutes).padStart(2, '0')}:00.000+08:00`);

const hashMessage = (sessionId: string, role: string, content: string, index: number) =>
  crypto.createHash('sha256').update(`${sessionId}:${role}:${content}:${index}`).digest('hex');

const topicSpecs: TopicSpec[] = [
  {
    key: 'linked-list',
    title: '链表边界条件',
    mode: 'chat',
    source: 'terminal_chat',
    workbenchPattern: /线性表|链表/,
    filePattern: /链表|LinkedList|单链表|多项式链表/,
    preferredFilePattern: /单链表|LinkedList|链表/,
    positiveTerms: ['链表', '单链表', 'Linked List', 'Node', 'next', '插入', '删除', '前驱', '头节点', '空链表', '指针'],
    requiredChunkTerms: ['Node', 'next', '链表', '删除', '插入'],
    negativeTerms: ['排序', '图', '队列', '二叉树', 'KMP'],
    date: '2026-06-20',
    userTurns: [
      '结合课程资料讲一下，单链表按位置插入和删除为什么容易在头节点这里出错？用 C++ 说。',
      '我经常在删除第一个节点和空链表这里错，能把边界条件单独列出来吗？'
    ],
    assistantReply: [
      '结合已选资料，单链表插入/删除的核心不是“改几根指针”，而是先稳定住位置语义：你要找的是待操作节点的前驱节点。这样删除第一个真实节点时，如果没有虚拟头节点，前驱就不存在，代码会被迫单独分支。',
      '',
      '我建议实验和考试手写都采用 dummy head：',
      '',
      '```cpp',
      'struct Node { int data; Node* next; };',
      '',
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
      '检查清单：空链表时 `dummy->next == nullptr`；删除第 0 个元素时 `prev` 仍然是 dummy；位置越界时不能解引用空指针；删除后要释放节点。'
    ].join('\n'),
    followUps: ['dummy head 会不会影响链表长度计算？', '插入第 0 个位置怎么写？', '帮我出两道链表边界题。']
  },
  {
    key: 'circular-queue',
    title: '循环队列判空判满',
    mode: 'chat',
    source: 'terminal_chat',
    workbenchPattern: /栈|队列/,
    filePattern: /队列|循环队列|Queue/,
    preferredFilePattern: /循环队列|队列|Queue/,
    positiveTerms: ['循环队列', '队列', 'Queue', 'front', 'rear', '队空', '队满', '取模', '入队', '出队'],
    requiredChunkTerms: ['front', 'rear', '队空', '队满', '循环队列', 'Queue'],
    negativeTerms: ['优先队列', 'priority', '二叉树', '排序', '链表'],
    date: '2026-06-23',
    userTurns: [
      '根据队列资料解释一下，循环队列 front 和 rear 到底怎么判空判满？',
      '为什么要浪费一个位置？不用浪费可以吗？'
    ],
    assistantReply: [
      '循环队列最容易混的点是：`front` 和 `rear` 必须先约定语义。课程里最常见、也最稳的写法是牺牲一个数组位置：`front` 指向队头元素，`rear` 指向下一个可插入位置。',
      '',
      '- 队空：`front == rear`',
      '- 队满：`(rear + 1) % capacity == front`',
      '- 入队：先写 `data[rear] = x`，再 `rear = (rear + 1) % capacity`',
      '- 出队：先读 `data[front]`，再 `front = (front + 1) % capacity`',
      '',
      '为什么牺牲一格？因为如果不牺牲，队空和队满都可能表现为 `front == rear`，必须额外用 `size` 或 `tag` 区分。考试里只要题目没有特别要求“不浪费空间”，牺牲一格方案最不容易写错。',
      '',
      '你可以这样自查：每次写循环队列题，先在纸上写一句“rear 指向下一个空位”，再推公式。'
    ].join('\n'),
    followUps: ['给我一个容量 5 的 front/rear 推演。', '用 size 版本怎么写？', '循环队列考试常见坑有哪些？']
  },
  {
    key: 'binary-tree',
    title: '非递归中序遍历',
    mode: 'chat',
    source: 'terminal_chat',
    workbenchPattern: /二叉树|树/,
    filePattern: /二叉树|BinaryTree|树与二叉树|树 -/,
    preferredFilePattern: /二叉树|BinaryTree|遍历|树与二叉树/,
    positiveTerms: ['二叉树', 'Binary Tree', '遍历', '中序', '非递归', '栈', '左子树', '右子树', 'root', 'TreeNode'],
    requiredChunkTerms: ['二叉树', '遍历', '中序', 'Binary Tree', 'TreeNode'],
    negativeTerms: ['AVL', '哈希', '排序', '图', '队列'],
    date: '2026-06-29',
    userTurns: [
      '结合二叉树资料讲一下，非递归中序遍历为什么是一路向左入栈？',
      '为什么 while 条件是 cur || !st.empty()，不是只看 cur？'
    ],
    assistantReply: [
      '中序遍历的顺序是“左子树 -> 根 -> 右子树”。非递归写法里的栈，本质是在保存“已经路过但还不能访问的根节点”。所以算法先一路向左，把沿途节点压栈；当左边走到底后，弹出栈顶访问它，再转向它的右子树。',
      '',
      '核心模板是：',
      '',
      '```cpp',
      'vector<int> inorder(TreeNode* root) {',
      '    vector<int> ans;',
      '    stack<TreeNode*> st;',
      '    TreeNode* cur = root;',
      '    while (cur || !st.empty()) {',
      '        while (cur) {',
      '            st.push(cur);',
      '            cur = cur->left;',
      '        }',
      '        cur = st.top(); st.pop();',
      '        ans.push_back(cur->val);',
      '        cur = cur->right;',
      '    }',
      '    return ans;',
      '}',
      '```',
      '',
      '`cur` 为空只说明当前这条左路走完了，但栈里还存着祖先节点；如果 while 只看 `cur`，会在第一次走到最左空指针时提前退出。'
    ].join('\n'),
    followUps: ['前序非递归为什么要先压右孩子？', '后序非递归怎么写更好记？', '帮我出一棵树练遍历序列。']
  },
  {
    key: 'graph-shortest-path',
    title: 'Dijkstra 与 Floyd',
    mode: 'chat',
    source: 'terminal_chat',
    workbenchPattern: /最短路径|生成树|图/,
    filePattern: /图|Graphs|最短路径|Graph/,
    preferredFilePattern: /图|Graphs|最短路径|Graph/,
    positiveTerms: ['图', 'Graph', '最短路径', 'Dijkstra', 'Floyd', 'dist', '松弛', '路径', '权值', '邻接'],
    requiredChunkTerms: ['Dijkstra', 'Floyd', '最短路径', '路径', 'dist', '图'],
    negativeTerms: ['排序', '链表', '队列', '二叉树', '哈希'],
    date: '2026-07-06',
    userTurns: [
      '结合图的资料帮我区分 Dijkstra 和 Floyd，考试里怎么判断用哪个？',
      '松弛操作到底是什么意思？'
    ],
    assistantReply: [
      '这两个算法都求最短路径，但问题规模不同：Dijkstra 解决“一个源点到其他点”的单源最短路径，通常要求边权非负；Floyd 解决“任意两点之间”的多源最短路径，适合顶点数不大、需要整张距离表的题。',
      '',
      '| 算法 | 适合问题 | 权值限制 | 常见复杂度 |',
      '| --- | --- | --- | --- |',
      '| Dijkstra | 单源到各点 | 非负权 | O(n^2) 或堆优化 O((n+e)logn) |',
      '| Floyd | 任意两点 | 可有负边但不能有负环 | O(n^3) |',
      '',
      '松弛操作可以理解成：如果经过一个中转点能让路径更短，就更新答案。公式是 `dist[v] > dist[u] + w(u, v)` 时，令 `dist[v] = dist[u] + w(u, v)`。',
      '',
      '考试判断口诀：看到“某个点到其他点”优先想 Dijkstra；看到“所有点对之间”或给邻接矩阵让你更新，优先想 Floyd。'
    ].join('\n'),
    followUps: ['有负权边为什么 Dijkstra 不稳？', 'Floyd 的三层循环顺序怎么记？', 'Prim 和 Dijkstra 看起来像，怎么区分？']
  },
  {
    key: 'sorting-stability',
    title: '排序稳定性对比',
    mode: 'new_agentic',
    source: 'terminal_v2',
    workbenchPattern: /排序/,
    filePattern: /排序|Sorting|sort/,
    preferredFilePattern: /排序|Sorting|sort/,
    positiveTerms: ['排序', 'Sorting', '稳定', '稳定性', '快速排序', '归并排序', '堆排序', '插入排序', '时间复杂度', '空间复杂度'],
    requiredChunkTerms: ['稳定', '稳定性', '排序', 'Sorting', '快速排序', '归并排序', '堆排序'],
    negativeTerms: ['图', '二叉树', '队列', '链表', '哈希'],
    date: '2026-07-10',
    userTurns: [
      '帮我根据排序资料整理一个考前总表，重点是复杂度、稳定性和适用场景。',
      '把稳定性相关的题单独列出来，我总是忘。'
    ],
    assistantReply: [
      '我按当前排序资料整理了一份考前速查版。你最需要盯住三组对比：',
      '',
      '| 算法 | 平均时间 | 最坏时间 | 空间 | 稳定性 | 适用提醒 |',
      '| --- | --- | --- | --- | --- | --- |',
      '| 插入排序 | O(n^2) | O(n^2) | O(1) | 稳定 | 小规模或基本有序 |',
      '| 快速排序 | O(nlogn) | O(n^2) | O(logn) | 不稳定 | 平均快，注意 pivot 和重复元素 |',
      '| 归并排序 | O(nlogn) | O(nlogn) | O(n) | 稳定 | 适合稳定排序和链表归并 |',
      '| 堆排序 | O(nlogn) | O(nlogn) | O(1) | 不稳定 | 空间省，但过程不稳定 |',
      '',
      '稳定性判断只看一件事：相等关键字排序后相对顺序是否保持。比如两个成绩同为 90 的学生，如果排序后原来在前的学生仍在前，这就是稳定。',
      '',
      '我建议你考前用 5 分钟背这句：插冒归通常稳定，选快堆通常不稳定；稳定性服务于多关键字排序。'
    ].join('\n'),
    followUps: ['快排为什么通常不稳定？', '给我 5 道稳定性判断题。', '堆排序向下调整再讲一遍。']
  }
];

const citationIndexFromEvidenceId = (id: string) => Number(id.replace(/\D/g, '')) || 1;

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

const termHits = (value: string, terms: string[] = []) => {
  const normalized = value.toLowerCase();
  return terms.filter((term) => normalized.includes(term.toLowerCase()));
};

const looksLikeLowInformationChunk = (chunk: SourceChunk) => {
  const text = `${chunk.summary || ''}\n${chunk.text || ''}`.trim();
  if (text.length < 24) return true;
  if (/^source type:\s*website/i.test(text) && !/(算法|结构|队列|链表|二叉树|排序|图|Dijkstra|Floyd|front|rear|Node|next)/i.test(text)) return true;
  if (/^(数据结构与程序设计|Chapter .*|课后作业)\s*[\s\S]{0,120}$/i.test(text) && text.length < 140) return true;
  return false;
};

const scoreChunk = (file: SourceFile, chunk: SourceChunk, spec: TopicSpec) => {
  const fileText = `${file.name} ${file.path}`;
  const chunkText = `${chunk.summary || ''}\n${chunk.text || ''}`;
  const whole = `${fileText}\n${chunkText}`;
  const positiveHits = termHits(whole, spec.positiveTerms);
  const requiredHits = termHits(chunkText, spec.requiredChunkTerms || []);
  const negativeHits = termHits(whole, spec.negativeTerms || []);
  const codeSignals = termHits(chunkText, ['struct', 'class', 'template', 'void', 'int ', 'Node', 'TreeNode', 'front', 'rear', 'dist', 'while', 'for ']);
  const locator = parseJson(chunk.metadataJson, {})?.locator || {};

  let score = 0;
  const reasons: string[] = [];
  if (spec.filePattern.test(fileText)) {
    score += 8;
    reasons.push('filePattern');
  }
  if (spec.preferredFilePattern?.test(fileText)) {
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

const bestChunkForFile = (file: SourceFile, spec: TopicSpec) => {
  const scored = file.knowledgeChunks
    .map((chunk) => ({ chunk, ...scoreChunk(file, chunk, spec) }))
    .sort((left, right) => right.score - left.score);
  return scored[0] || null;
};

const toEvidence = (file: ScoredSource, index: number) => {
  const chunk = file.selectedChunk;
  const metadata = parseJson(chunk?.metadataJson, {});
  const locator = compactLocator(metadata.locator || {
    chunkIndex: chunk?.chunkIndex,
    fileId: file.id
  });
  const id = `${index + 1}`;
  const content = clip(chunk?.text || file.content || file.name, 1800);
  return {
    id,
    kind: 'workspace_source',
    title: file.name,
    summary: clip(chunk?.summary || content, 360),
    content,
    source: `[${id}] ${file.name}`,
    score: Number((18 - index * 1.7).toFixed(2)),
    metadata: {
      path: file.path,
      rank: index + 1,
      retrievalMode: 'focused',
      retrievalPipeline: 'dry_run_demo_weighted_chunk_pick',
      sourceScope: file.ownerWorkbenchId ? 'workbench' : 'workspace',
      fileObjectId: file.id,
      chunkId: chunk?.id,
      chunkIndex: chunk?.chunkIndex,
      relevanceScore: file.relevanceScore,
      relevanceReasons: file.relevanceReasons,
      locator,
      citationIndex: citationIndexFromEvidenceId(id),
      supportSnippets: [{
        text: content,
        score: file.relevanceScore,
        title: `Content ${index + 1}`,
        locator
      }]
    }
  };
};

const matchScore = (file: SourceFile, spec: TopicSpec) => {
  const value = `${file.name} ${file.path}`;
  let score = 0;
  if (spec.filePattern.test(value)) score += 10;
  if (spec.preferredFilePattern?.test(value)) score += 5;
  score += termHits(value, spec.positiveTerms).length * 1.5;
  score -= termHits(value, spec.negativeTerms || []).length * 2;
  score += Math.min(file.knowledgeChunks.length, 12) * 0.4;
  if (file.extension === 'pdf') score += 1.5;
  if (file.extension === 'md') score += 1;
  return score;
};

const findWorkbench = async (workspaceId: string, pattern: RegExp) => {
  const workbenches = await prisma.workbench.findMany({
    where: { workspaceId },
    select: { id: true, title: true, name: true, rootPath: true },
    orderBy: { updatedAt: 'desc' }
  });
  return workbenches.find((item) => pattern.test(`${item.title} ${item.name} ${item.rootPath || ''}`)) || null;
};

const findSourceFiles = async (workspaceId: string, spec: TopicSpec): Promise<ScoredSource[]> => {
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
      const fileScore = matchScore(file, spec);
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
      const requiredHits = termHits(`${item.selectedChunk.summary || ''}\n${item.selectedChunk.text || ''}`, spec.requiredChunkTerms || []);
      return !spec.requiredChunkTerms?.length || requiredHits.length > 0 || spec.filePattern.test(`${item.file.name} ${item.file.path}`);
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
  const extensionCounts = new Map<string, number>();
  for (const item of ranked) {
    const normalizedName = item.name.toLowerCase().replace(/\s*\(\d+\)(?=\.)/, '');
    const contentKey = normalizeContentKey(item.selectedChunk.text);
    const extension = item.extension || 'unknown';
    const extensionCount = extensionCounts.get(extension) || 0;
    if (seenNames.has(normalizedName)) continue;
    if (seenContentKeys.has(contentKey)) continue;
    if (selected.length >= 2 && extensionCount >= 2) continue;
    selected.push(item);
    seenNames.add(normalizedName);
    seenContentKeys.add(contentKey);
    extensionCounts.set(extension, extensionCount + 1);
    if (selected.length >= 3) break;
  }

  return selected;
};

const buildSessionPreview = async (workspace: { id: string; name: string; userId: string }, spec: TopicSpec, index: number) => {
  const workbench = await findWorkbench(workspace.id, spec.workbenchPattern);
  const files = await findSourceFiles(workspace.id, spec);
  const evidence = files.map(toEvidence);
  const selectedSources = files.map((file) => ({
    fileId: file.id,
    mode: 'focused' as const,
    name: file.name,
    path: file.path
  }));
  const sessionId = `dry-run-${spec.key}-${crypto.randomUUID()}`;
  const createdAt = isoAt(spec.date, index * 7);
  const messages = [
    ...spec.userTurns.map((content, turnIndex) => ({
      role: 'user' as const,
      content,
      createdAt: isoAt(spec.date, index * 7 + turnIndex * 3).toISOString(),
      metadataJson: JSON.stringify({
        summary: clip(content, 420),
        searchText: `user: ${content}`,
        semanticReady: false,
        embeddingQueued: true,
        embeddingVersion: 'conversation-search-v2',
        terminalMessage: { role: 'user', content }
      })
    })),
    {
      role: 'assistant' as const,
      content: spec.assistantReply,
      createdAt: isoAt(spec.date, index * 7 + spec.userTurns.length * 3).toISOString(),
      metadataJson: JSON.stringify({
        summary: clip(spec.assistantReply, 420),
        searchText: `assistant: ${spec.assistantReply}`,
        semanticReady: false,
        embeddingQueued: true,
        embeddingVersion: 'conversation-search-v2',
        terminalMessage: {
          role: 'assistant',
          content: spec.assistantReply,
          mode: spec.mode,
          evidence,
          followUps: spec.followUps,
          askUserToSave: null,
          ...(spec.mode === 'new_agentic'
            ? {
                agentEvents: [
                  {
                    id: `${spec.key}-retrieve`,
                    kind: 'tool',
                    status: 'completed',
                    node: 'KnowledgeSearch',
                    summary: `检索 ${files.length} 个排序相关 source`,
                    at: isoAt(spec.date, index * 7 + 1).toISOString()
                  },
                  {
                    id: `${spec.key}-synthesize`,
                    kind: 'say',
                    status: 'completed',
                    node: 'FinalAnswer',
                    content: '已根据排序资料整理复杂度与稳定性速查表。',
                    at: isoAt(spec.date, index * 7 + 4).toISOString()
                  }
                ],
                executedActions: [{
                  id: `${spec.key}-note`,
                  type: 'note_summarized',
                  title: '排序算法考前速查表',
                  status: 'completed',
                  evidenceIds: evidence.map((item) => item.id)
                }]
              }
            : {})
        }
      })
    }
  ].map((message, messageIndex) => ({
    ...message,
    contentHash: hashMessage(sessionId, message.role, message.content, messageIndex)
  }));

  return {
    session: {
      id: sessionId,
      title: spec.title,
      source: spec.source,
      mode: spec.mode,
      workspaceId: workspace.id,
      workspaceName: workspace.name,
      workbenchId: workbench?.id || null,
      workbenchTitle: workbench?.title || workbench?.name || null,
      userId: workspace.userId,
      createdAt: createdAt.toISOString(),
      updatedAt: isoAt(spec.date, index * 7 + spec.userTurns.length * 3 + 2).toISOString(),
      metadataJson: JSON.stringify({
        mode: spec.mode,
        terminalPersisted: true,
        updatedFrom: 'dry_run_demo_preview',
        selectedSources: selectedSources.map(({ fileId, mode }) => ({ fileId, mode })),
        chatFiles: [],
        status: 'completed',
        dryRun: true
      })
    },
    selectedSources,
    evidencePreview: evidence.map((item) => ({
      id: item.id,
      title: item.title,
      source: item.source,
      summary: item.summary,
      metadata: {
        path: item.metadata.path,
        retrievalMode: item.metadata.retrievalMode,
        chunkId: item.metadata.chunkId,
        chunkIndex: item.metadata.chunkIndex,
        relevanceScore: item.metadata.relevanceScore,
        relevanceReasons: item.metadata.relevanceReasons,
        locator: item.metadata.locator
      }
    })),
    messages
  };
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

  const samples = [];
  for (let index = 0; index < sampleLimit; index += 1) {
    samples.push(await buildSessionPreview(workspace, topicSpecs[index], index));
  }

  const output = {
    dryRun: true,
    generatedAt: new Date().toISOString(),
    note: 'This script only reads real FileSystemObject and KnowledgeChunk rows. It does not write ConversationSession or ConversationMessage.',
    target: {
      user,
      workspace
    },
    counts: {
      sessions: samples.length,
      messages: samples.reduce((sum, sample) => sum + sample.messages.length, 0),
      evidenceCards: samples.reduce((sum, sample) => sum + sample.evidencePreview.length, 0)
    },
    samples
  };

  const json = JSON.stringify(output, null, 2);
  if (outputPath) {
    await fs.writeFile(outputPath, `${json}\n`, 'utf8');
    console.log(`Wrote dry-run sample JSON to ${outputPath}`);
  } else {
    console.log(json);
  }
};

main()
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
