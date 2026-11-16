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

async function main() {
  const workspace = await prisma.workspace.findUnique({
    where: { id: WORKSPACE_ID },
    include: {
      workbenches: {
        orderBy: [{ updatedAt: 'desc' }, { createdAt: 'desc' }],
        take: 20
      }
    }
  });
  if (!workspace) throw new Error(`Workspace not found: ${WORKSPACE_ID}`);
  const workbench = workspace.workbenches[0];
  if (!workbench) throw new Error(`No workbench found for workspace: ${WORKSPACE_ID}`);

  const before = {
    workspace: workspace.name,
    targetWorkbench: { id: workbench.id, title: workbench.title },
    memoriesGlobal: await prisma.savedMemory.count({
      where: { workspaceId: WORKSPACE_ID, source: { in: DEMO_SOURCES } }
    }),
    memoriesTargetWorkbench: await prisma.savedMemory.count({
      where: { workspaceId: WORKSPACE_ID, workbenchId: workbench.id, source: { in: DEMO_SOURCES } }
    }),
    eventsGlobal: await prisma.learningEvent.count({
      where: { workspaceId: WORKSPACE_ID, metadataJson: { contains: 'demo_longitudinal_portrait' } }
    }),
    eventsTargetWorkbench: await prisma.learningEvent.count({
      where: { workspaceId: WORKSPACE_ID, workbenchId: workbench.id, metadataJson: { contains: 'demo_longitudinal_portrait' } }
    })
  };

  const memoryUpdate = await prisma.savedMemory.updateMany({
    where: {
      workspaceId: WORKSPACE_ID,
      source: { in: DEMO_SOURCES },
      OR: [{ workbenchId: null }, { workbenchId: { not: workbench.id } }]
    },
    data: { workbenchId: workbench.id }
  });

  const eventUpdate = await prisma.learningEvent.updateMany({
    where: {
      workspaceId: WORKSPACE_ID,
      metadataJson: { contains: 'demo_longitudinal_portrait' },
      OR: [{ workbenchId: null }, { workbenchId: { not: workbench.id } }]
    },
    data: { workbenchId: workbench.id }
  });

  const evidenceUpdate = await prisma.learnerEvidence.updateMany({
    where: {
      workspaceId: WORKSPACE_ID,
      AND: [
        {
          OR: [
            { sourceType: { in: DEMO_SOURCES } },
            { payloadJson: { contains: 'demo_longitudinal_portrait' } }
          ]
        },
        {
          OR: [{ workbenchId: null }, { workbenchId: { not: workbench.id } }]
        }
      ]
    },
    data: { workbenchId: workbench.id }
  }).catch(() => ({ count: 0 }));

  const after = {
    memoriesTargetWorkbench: await prisma.savedMemory.count({
      where: { workspaceId: WORKSPACE_ID, workbenchId: workbench.id, source: { in: DEMO_SOURCES } }
    }),
    eventsTargetWorkbench: await prisma.learningEvent.count({
      where: { workspaceId: WORKSPACE_ID, workbenchId: workbench.id, metadataJson: { contains: 'demo_longitudinal_portrait' } }
    })
  };

  console.log(JSON.stringify({
    before,
    updated: {
      memories: memoryUpdate.count,
      events: eventUpdate.count,
      evidence: evidenceUpdate.count
    },
    after
  }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
}).finally(async () => prisma.$disconnect());
