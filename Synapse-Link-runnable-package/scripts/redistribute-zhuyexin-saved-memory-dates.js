const path = require('path');
const { PrismaClient } = require(path.join(process.cwd(), 'backend/node_modules/@prisma/client'));

const prisma = new PrismaClient();

const WORKSPACE_ID = '9b3a858a-ce85-4309-92e1-4766fc386d31';
const DEMO_SOURCES = [
  'demo_longitudinal_portrait_seed',
  'demo_longitudinal_portrait_seed_v2',
  'demo_longitudinal_portrait_rich_events',
  'demo_longitudinal_portrait_governance_more'
];

const dates = [
  '2026-06-17', '2026-06-18', '2026-06-19', '2026-06-20', '2026-06-21',
  '2026-06-22', '2026-06-23', '2026-06-24', '2026-06-25', '2026-06-26',
  '2026-06-27', '2026-06-28', '2026-06-29', '2026-06-30', '2026-07-01',
  '2026-07-02', '2026-07-03', '2026-07-04', '2026-07-05', '2026-07-06',
  '2026-07-07', '2026-07-08', '2026-07-09', '2026-07-10', '2026-07-11',
  '2026-07-12', '2026-07-13', '2026-07-14', '2026-07-15', '2026-07-16'
];

const times = ['20:08:00', '20:24:00', '20:42:00', '21:06:00'];
const dimensionOrder = [
  'learningBackground',
  'learningGoal',
  'knowledgeFoundation',
  'cognitiveStyle',
  'learningPreference',
  'errorPattern',
  'learningRisk',
  'metacognitiveStrategy',
  'supportNeed',
  'reviewPlanning',
  'preference',
  'background',
  'note'
];

const dt = (date, time) => new Date(`${date}T${time}+08:00`).toISOString();

async function setMemoryDates(id, iso) {
  await prisma.$executeRawUnsafe(
    'UPDATE "SavedMemory" SET "createdAt" = ?, "updatedAt" = ? WHERE "id" = ?',
    iso,
    iso,
    id
  );
}

async function main() {
  const workspace = await prisma.workspace.findUnique({
    where: { id: WORKSPACE_ID },
    include: {
      workbenches: {
        orderBy: [{ updatedAt: 'desc' }, { createdAt: 'desc' }],
        take: 1
      }
    }
  });
  if (!workspace?.workbenches?.[0]) throw new Error(`No workbench found for workspace ${WORKSPACE_ID}`);
  const workbench = workspace.workbenches[0];
  const memories = await prisma.savedMemory.findMany({
    where: {
      workspaceId: WORKSPACE_ID,
      workbenchId: workbench.id,
      source: { in: DEMO_SOURCES },
      status: 'active'
    },
    orderBy: [{ category: 'asc' }, { text: 'asc' }]
  });

  const sorted = [...memories].sort((left, right) => {
    const leftRank = dimensionOrder.indexOf(left.category || '');
    const rightRank = dimensionOrder.indexOf(right.category || '');
    const categoryRank = (leftRank < 0 ? 999 : leftRank) - (rightRank < 0 ? 999 : rightRank);
    if (categoryRank !== 0) return categoryRank;
    return String(left.text || '').localeCompare(String(right.text || ''), 'zh-CN');
  });

  const beforeByDay = {};
  for (const memory of sorted) {
    const day = memory.updatedAt.toISOString().slice(0, 10);
    beforeByDay[day] = (beforeByDay[day] || 0) + 1;
  }

  for (let i = 0; i < sorted.length; i += 1) {
    const date = dates[Math.floor(i * dates.length / Math.max(1, sorted.length))];
    const time = times[i % times.length];
    await setMemoryDates(sorted[i].id, dt(date, time));
  }

  const after = await prisma.savedMemory.findMany({
    where: {
      workspaceId: WORKSPACE_ID,
      workbenchId: workbench.id,
      source: { in: DEMO_SOURCES },
      status: 'active'
    },
    select: { updatedAt: true }
  });
  const afterByDay = {};
  for (const memory of after) {
    const day = memory.updatedAt.toISOString().slice(0, 10);
    afterByDay[day] = (afterByDay[day] || 0) + 1;
  }

  console.log(JSON.stringify({
    target: { workspaceId: WORKSPACE_ID, workbenchId: workbench.id, workbenchTitle: workbench.title },
    updated: sorted.length,
    beforeByDay,
    afterByDay
  }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
}).finally(async () => prisma.$disconnect());
