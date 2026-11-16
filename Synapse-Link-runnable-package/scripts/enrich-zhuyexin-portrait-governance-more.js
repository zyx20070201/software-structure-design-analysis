const crypto = require('crypto');
const path = require('path');
const { PrismaClient } = require(path.join(process.cwd(), 'backend/node_modules/@prisma/client'));

const prisma = new PrismaClient();
const SOURCE = 'demo_longitudinal_portrait_governance_more';

const j = (value) => JSON.stringify(value ?? {});
const dt = (date, time) => new Date(`${date}T${time}+08:00`);
const sha = (value, len = 16) => crypto.createHash('sha1').update(String(value)).digest('hex').slice(0, len);
const memKey = (category, text) => `demo:governance:${category}:${sha(text)}`;

const memoryItems = [
  ['learningBackground', '用户通常在晚上 20:00-21:30 学习数据结构，适合安排一段主任务和一段复盘任务。', 0.87, '2026-06-18', '21:08:00'],
  ['learningBackground', '用户的课程 workspace 中已有课件、实验代码和复习计划，回答时优先引用这些上下文。', 0.85, '2026-06-19', '21:12:00'],
  ['learningBackground', '用户准备的是“数据结构与算法”课程演示/复习场景，关注考试题型和代码可实现性。', 0.89, '2026-06-21', '20:58:00'],
  ['learningGoal', '用户希望最后形成一份线性结构、树、图、查找、排序的总复习框架。', 0.9, '2026-06-22', '21:04:00'],
  ['learningGoal', '用户要求计划能落到每天可完成的小任务，而不是只有章节名称。', 0.91, '2026-06-27', '21:10:00'],
  ['learningGoal', '用户把“能讲清楚算法过程”和“能写出 C++ 实现”都视为掌握标准。', 0.88, '2026-07-01', '21:02:00'],
  ['knowledgeFoundation', '顺序表、链表、栈的概念掌握较稳，主要需要通过边界题巩固。', 0.83, '2026-06-23', '21:16:00'],
  ['knowledgeFoundation', '循环队列的空/满判断仍需要用图示和手算状态表辅助。', 0.86, '2026-06-24', '21:18:00'],
  ['knowledgeFoundation', '二叉树遍历能理解递归过程，但非递归模板需要更多填空练习。', 0.86, '2026-06-30', '21:14:00'],
  ['knowledgeFoundation', '哈夫曼树和哈夫曼编码需要保留每一步合并权值，用户不喜欢直接跳结果。', 0.84, '2026-07-01', '21:18:00'],
  ['knowledgeFoundation', '图结构部分仍是核心薄弱区，尤其是算法选择、visited 标记和复杂度。', 0.92, '2026-07-06', '21:16:00'],
  ['knowledgeFoundation', '查找与排序可以进入综合表格复习，但实现题仍要检查边界样例。', 0.85, '2026-07-10', '21:20:00'],
  ['cognitiveStyle', '用户遇到抽象算法时，会先要求“画过程”，再接受公式或代码。', 0.9, '2026-06-25', '21:04:00'],
  ['cognitiveStyle', '用户更适合从同一个小例子贯穿概念、手算过程、代码和题型。', 0.88, '2026-07-02', '21:08:00'],
  ['cognitiveStyle', '用户连续追问同一概念时，说明解释收益下降，应切换成小题或反例。', 0.86, '2026-07-03', '21:22:00'],
  ['cognitiveStyle', '用户能接受技术细节，但需要明确“为什么这么做”和“考试怎么考”。', 0.87, '2026-07-08', '21:06:00'],
  ['learningPreference', '默认使用 C++ 示例，必要时先给伪代码，再给完整函数。', 0.93, '2026-06-20', '21:06:00'],
  ['learningPreference', '用户喜欢对比表：适用场景、时间复杂度、空间复杂度、稳定性和常见坑。', 0.92, '2026-07-10', '21:06:00'],
  ['learningPreference', '复习资料请先压缩成高频考点，再展开例题，不要一上来长篇复述课件。', 0.9, '2026-07-12', '20:56:00'],
  ['learningPreference', '代码讲解要主动列最小测试集，包括空结构、单元素、重复元素、越界和逆序。', 0.91, '2026-07-11', '21:24:00'],
  ['errorPattern', '链表插入删除题中，用户容易遗漏头结点、尾指针和非法下标处理。', 0.86, '2026-06-20', '21:20:00'],
  ['errorPattern', '表达式求值如果步骤跳太快，用户会混淆操作数栈和运算符栈。', 0.8, '2026-06-22', '21:22:00'],
  ['errorPattern', 'KMP next 数组独立推导速度慢，容易把前后缀长度和下标更新混在一起。', 0.87, '2026-06-26', '21:18:00'],
  ['errorPattern', 'DFS/BFS 对同一张图的访问顺序容易混淆，需要固定邻接顺序再演示。', 0.84, '2026-07-03', '21:12:00'],
  ['errorPattern', 'Dijkstra 松弛过程容易漏“已确定集合”和“距离数组”的同步变化。', 0.83, '2026-07-06', '21:22:00'],
  ['errorPattern', 'AVL 旋转容易只记 LL/LR 名字，不会定位最小失衡子树。', 0.88, '2026-07-09', '21:18:00'],
  ['errorPattern', '快排 partition 容易在重复元素和左右指针交错时写错循环条件。', 0.91, '2026-07-11', '21:28:00'],
  ['learningRisk', '用户在图算法连续学习超过 40 分钟后，提问会变得更碎，说明认知负荷升高。', 0.82, '2026-07-07', '21:12:00'],
  ['learningRisk', '考前最后阶段如果继续新增章节，可能挤占错题复盘和短测时间。', 0.86, '2026-07-14', '21:16:00'],
  ['learningRisk', '用户看讲解时能跟上，但独立写代码仍可能依赖模板，需要逐步撤提示。', 0.84, '2026-07-11', '21:30:00'],
  ['metacognitiveStrategy', '用户会通过重建计划来调节复习节奏，系统应保留旧计划脉络并说明调整原因。', 0.84, '2026-07-13', '21:08:00'],
  ['metacognitiveStrategy', '用户适合每天结束时做一个“今天是否能独立讲/写”的自检。', 0.86, '2026-07-15', '21:06:00'],
  ['metacognitiveStrategy', '用户愿意把薄弱点显式加入待复习清单，说明错题驱动策略有效。', 0.87, '2026-07-15', '21:12:00'],
  ['supportNeed', '生成计划时请按“必做、推荐、有余力”分层，帮助用户控制复习范围。', 0.91, '2026-07-14', '21:20:00'],
  ['supportNeed', '图算法复习需要小步推进：概念选择表、手算过程、代码模板、2 道短测。', 0.9, '2026-07-08', '21:20:00'],
  ['supportNeed', '最后三天需要每天提供错题复盘、关键表格和 10 分钟短测。', 0.92, '2026-07-15', '21:24:00']
];

const eventItems = [
  ['2026-06-17', '20:08:00', 'workspace.opened', '打开“数据结构与算法”workspace，查看课程资料、知识图谱和已有笔记。', 'learning', '学习背景'],
  ['2026-06-17', '20:25:00', 'ai.chat_turn', '询问如何在一个月内复习数据结构，要求按周拆分目标和交付物。', 'planning', '学习目标'],
  ['2026-06-18', '20:02:00', 'resource.viewed', '阅读复杂度分析课件，并标记递归复杂度为需要补强。', 'learning', '知识基础'],
  ['2026-06-18', '20:34:00', 'ai.chat_turn', '要求用递归树推导复杂度，明确不想只套主定理。', 'learning', '认知风格'],
  ['2026-06-19', '20:11:00', 'note.created', '创建顺序表和链表对比笔记，记录插入、删除、查找复杂度。', 'learning', '学习偏好'],
  ['2026-06-20', '20:16:00', 'code.reviewed', '提交单链表插入删除代码，系统指出空表、头插和尾插分支不一致。', 'coding', '易错模式'],
  ['2026-06-21', '20:04:00', 'review.started', '轻量复习线性表错题，只要求系统列高频边界情况。', 'review', '元认知策略'],
  ['2026-06-22', '20:18:00', 'quiz.answer_submitted', '完成括号匹配短测，正确；表达式求值题要求补一步步栈状态。', 'assessment', '知识基础'],
  ['2026-06-22', '20:46:00', 'ai.chat_turn', '让系统把栈的应用场景按题型整理成表格。', 'learning', '学习偏好'],
  ['2026-06-23', '20:19:00', 'ai.chat_turn', '追问循环队列 front/rear 判空判满，并要求画 5 个连续入队出队状态。', 'learning', '易错模式'],
  ['2026-06-24', '20:37:00', 'quiz.answer_submitted', '循环队列边界题连续两次选错，系统记录为近期薄弱证据。', 'assessment', '学习风险'],
  ['2026-06-25', '20:09:00', 'resource.viewed', '打开串匹配章节，重点查看 KMP next 数组示例。', 'learning', '知识基础'],
  ['2026-06-25', '20:41:00', 'ai.chat_turn', '反馈 KMP 公式抽象，请求逐字符演示 i/j 回退。', 'learning', '认知风格'],
  ['2026-06-26', '20:28:00', 'exercise.completed', '完成 KMP 例题跟练，但独立推导 next 数组耗时偏长。', 'assessment', '支持需求'],
  ['2026-06-27', '20:12:00', 'learning_plan.updated', '把线性结构复习计划改成“概念表+边界题+代码模板”三段。', 'planning', '元认知策略'],
  ['2026-06-28', '19:56:00', 'resource.viewed', '进入树与二叉树 workbench，先浏览遍历和线索二叉树资料。', 'learning', '知识基础'],
  ['2026-06-29', '20:23:00', 'ai.chat_turn', '要求二叉树递归遍历和显式栈模拟逐行对应。', 'learning', '支持需求'],
  ['2026-06-30', '20:33:00', 'code.reviewed', '检查二叉树遍历代码，用户主动询问空树、叶节点和递归出口。', 'coding', '学习偏好'],
  ['2026-07-01', '20:08:00', 'ai.chat_turn', '学习哈夫曼树时要求保留完整合并过程、权值变化和编码表。', 'learning', '认知风格'],
  ['2026-07-02', '20:14:00', 'note.created', '整理邻接矩阵和邻接表对比，记录空间复杂度和适用图类型。', 'learning', '知识基础'],
  ['2026-07-03', '20:26:00', 'ai.chat_turn', '混淆 DFS 递归栈和 BFS 队列，要求同一张图跑两遍对比。', 'learning', '易错模式'],
  ['2026-07-04', '20:31:00', 'code.reviewed', '连通分量 DFS 代码漏 visited，系统建议进入节点时立即标记。', 'coding', '学习风险'],
  ['2026-07-05', '20:03:00', 'review.started', '周末只复盘图遍历错题，不新增章节，避免知识混杂。', 'review', '元认知策略'],
  ['2026-07-06', '20:11:00', 'ai.chat_turn', '要求区分 Dijkstra 与 Floyd 的输入条件、复杂度和题型。', 'learning', '知识基础'],
  ['2026-07-06', '20:52:00', 'quiz.answer_submitted', '最短路径手算题中漏一次松弛，系统提示同步更新 dist 数组。', 'assessment', '易错模式'],
  ['2026-07-07', '20:17:00', 'ai.chat_turn', '比较 Prim 与 Kruskal，用户对选边依据和连通性约束仍有疑问。', 'learning', '支持需求'],
  ['2026-07-07', '20:58:00', 'review.note_added', '记录图算法过载感受，请求后续拆成 20 分钟小任务。', 'review', '学习风险'],
  ['2026-07-08', '20:06:00', 'resource.viewed', '查看哈希表、二叉排序树和平衡树资料，准备进入查找专题。', 'learning', '知识基础'],
  ['2026-07-09', '20:18:00', 'ai.chat_turn', '要求画出 AVL LL/LR/RR/RL 四种旋转，并标出最小失衡子树。', 'learning', '易错模式'],
  ['2026-07-09', '20:54:00', 'exercise.completed', '完成 AVL 旋转判断练习，LR/RL 仍需看图确认。', 'assessment', '支持需求'],
  ['2026-07-10', '20:12:00', 'ai.generation', '生成排序算法复杂度、稳定性、空间复杂度和适用场景总表。', 'learning', '学习偏好'],
  ['2026-07-10', '20:48:00', 'note.created', '把排序总表保存为考前复习卡片，标注快排、堆排、归并的差异。', 'review', '元认知策略'],
  ['2026-07-11', '20:09:00', 'code.reviewed', '快排 partition 在重复元素上出错，系统建议补空数组、有序、逆序和全相等测试。', 'coding', '易错模式'],
  ['2026-07-11', '20:44:00', 'quiz.answer_submitted', '排序稳定性小测 8/10，错误集中在希尔排序和快速排序。', 'assessment', '知识基础'],
  ['2026-07-12', '20:10:00', 'review.started', '整理一周薄弱点：循环队列、KMP next、图遍历、最短路径、快排边界。', 'review', '元认知策略'],
  ['2026-07-13', '20:16:00', 'learning_plan.created', '创建 6 周数据结构掌握计划，要求阶段化安排和可检查产出。', 'planning', '学习目标'],
  ['2026-07-13', '20:49:00', 'learning_plan.updated', '把计划中图算法部分拆成 DFS/BFS、最短路径、最小生成树三个子专题。', 'planning', '支持需求'],
  ['2026-07-14', '20:21:00', 'learning_plan.created', '连续生成图算法、查找排序、C++ 实现三个专题计划。', 'planning', '元认知策略'],
  ['2026-07-14', '20:57:00', 'memory.saved', '用户确认“计划要标必做/推荐/有余力”应作为长期偏好保存。', 'memory', '支持需求'],
  ['2026-07-15', '20:12:00', 'review.started', '考前复盘时明确减少新内容，优先错题、小测和高频表格。', 'review', '学习风险'],
  ['2026-07-15', '20:42:00', 'quiz.answer_submitted', '图算法选择题 6/10，Dijkstra 与 Prim 的适用条件仍需强化。', 'assessment', '知识基础'],
  ['2026-07-15', '21:08:00', 'memory.saved', '用户确认最后三天需要每日错题复盘、关键表格和 10 分钟短测。', 'memory', '支持需求'],
  ['2026-07-16', '09:18:00', 'workspace.opened', '上午短暂查看画像页，确认系统已沉淀长期偏好、薄弱点和近期事件。', 'learning', '学习画像'],
  ['2026-07-16', '14:25:00', 'ai.chat_turn', '询问“现在最该补哪一块”，系统根据画像优先推荐图算法和快排边界。', 'planning', '学习画像'],
  ['2026-07-16', '20:18:00', 'profile.refreshed', '系统归并近 30 天学习行为，更新稳定画像、工作状态、长期记忆和近期事件。', 'learning', '学习画像']
];

async function setDates(table, id, date, time, fields) {
  const iso = dt(date, time).toISOString();
  await prisma.$executeRawUnsafe(
    `UPDATE "${table}" SET ${fields.map((field) => `"${field}" = ?`).join(', ')} WHERE "id" = ?`,
    ...fields.map(() => iso),
    id
  );
}

async function main() {
  const user = await prisma.user.findFirst({ where: { username: { contains: 'Zhuyexin' } } });
  if (!user) throw new Error('Zhuyexin user not found');
  const workspace = await prisma.workspace.findFirst({ where: { userId: user.id, name: { contains: '数据结构' } } });
  if (!workspace) throw new Error('数据结构 workspace not found');

  let memoryCount = 0;
  for (const [category, text, confidence, date, time] of memoryItems) {
    const memory = await prisma.savedMemory.upsert({
      where: { workspaceId_memoryKey: { workspaceId: workspace.id, memoryKey: memKey(category, text) } },
      create: {
        id: crypto.randomUUID(),
        workspaceId: workspace.id,
        userId: user.id,
        memoryKey: memKey(category, text),
        text,
        category,
        source: SOURCE,
        confidence,
        status: 'active',
        createdAt: dt(date, time),
        updatedAt: dt(date, time)
      },
      update: {
        text,
        category,
        source: SOURCE,
        confidence,
        status: 'active'
      }
    });
    await setDates('SavedMemory', memory.id, date, time, ['createdAt', 'updatedAt']);
    memoryCount += 1;
  }

  let eventCount = 0;
  for (let i = 0; i < eventItems.length; i += 1) {
    const [date, time, eventType, summary, family, dimension] = eventItems[i];
    const idempotencyKey = `${SOURCE}:event:${String(i + 1).padStart(2, '0')}:${eventType}`;
    const row = await prisma.learningEvent.upsert({
      where: { idempotencyKey },
      create: {
        id: crypto.randomUUID(),
        workspaceId: workspace.id,
        eventType: `demo.governance.${eventType}`,
        actor: eventType.startsWith('ai.') || eventType === 'profile.refreshed' ? 'agent' : 'user',
        schemaVersion: 'learning_event.v2',
        eventFamily: family,
        objectType: 'learner_portrait_governance_event',
        objectId: dimension,
        idempotencyKey,
        payloadJson: j({
          summary,
          object: { type: 'portrait_governance_event', title: dimension },
          interaction: { userText: summary, assistantText: `已记录为${dimension}画像证据。` },
          source: { component: SOURCE, syntheticDemo: true }
        }),
        metadataJson: j({ source: SOURCE, dimension }),
        cognitiveSignalsJson: j([{ label: dimension, confidence: 0.72 + Math.min(i / 200, 0.16) }]),
        diagnosticFeaturesJson: j({ schema: 'diagnostic_features.v1', eventFamily: family, dimension }),
        qualityJson: j({ synthetic: true, realism: '30_day_longitudinal_platform_usage' }),
        confidence: 0.7 + Math.min(i / 180, 0.2),
        observedAt: dt(date, time)
      },
      update: {
        payloadJson: j({
          summary,
          object: { type: 'portrait_governance_event', title: dimension },
          interaction: { userText: summary, assistantText: `已记录为${dimension}画像证据。` },
          source: { component: SOURCE, syntheticDemo: true }
        }),
        metadataJson: j({ source: SOURCE, dimension }),
        cognitiveSignalsJson: j([{ label: dimension, confidence: 0.72 + Math.min(i / 200, 0.16) }]),
        confidence: 0.7 + Math.min(i / 180, 0.2),
        observedAt: dt(date, time)
      }
    });
    await setDates('LearningEvent', row.id, date, time, ['createdAt', 'observedAt']);
    eventCount += 1;
  }

  console.log(JSON.stringify({
    user: user.username,
    workspace: workspace.name,
    memoryCount,
    eventCount,
    source: SOURCE
  }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
}).finally(async () => prisma.$disconnect());
