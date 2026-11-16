require('ts-node/register');

const { workbenchService } = require('./src/services/workbenchService');
const prisma = require('./src/config/db').default;

const workbenchId = process.argv[2];

async function main() {
  const groups = await workbenchService.getResourceGroups(workbenchId);
  const bindings = await prisma.workbenchResource.findMany({
    where: { workbenchId },
    select: { fileObjectId: true, role: true, orderIndex: true },
    orderBy: [{ orderIndex: 'asc' }, { updatedAt: 'desc' }]
  });

  console.log(JSON.stringify({
    groups: {
      sources: groups?.sources?.length || 0,
      files: groups?.files?.length || 0,
      generated: groups?.generated?.length || 0
    },
    bindings
  }, null, 2));
}

main()
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(() => prisma.$disconnect());
