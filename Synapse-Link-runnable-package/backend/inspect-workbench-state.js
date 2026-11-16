const { PrismaClient } = require('@prisma/client');

const prisma = new PrismaClient();
const workbenchId = process.argv[2];

async function main() {
  const workbench = await prisma.workbench.findUnique({
    where: { id: workbenchId },
    select: {
      id: true,
      title: true,
      workspaceId: true,
      stateJson: true,
      updatedAt: true
    }
  });

  if (!workbench) {
    console.log(JSON.stringify({ found: false }, null, 2));
    return;
  }

  const state = workbench.stateJson ? JSON.parse(workbench.stateJson) : {};
  const editors = Array.isArray(state.editors) ? state.editors : [];
  const referencedIds = Array.from(new Set(editors.map((editor) => editor && editor.resourceId).filter(Boolean)));
  const files = referencedIds.length
    ? await prisma.fileSystemObject.findMany({
        where: { id: { in: referencedIds } },
        select: {
          id: true,
          name: true,
          path: true,
          workspaceId: true,
          nodeType: true,
          fileCategory: true,
          resourceType: true,
          scope: true,
          ownerWorkbenchId: true
        }
      })
    : [];
  const bindings = await prisma.workbenchResource.findMany({
    where: { workbenchId },
    select: { fileObjectId: true, role: true }
  });

  console.log(JSON.stringify({
    found: true,
    workbench: {
      id: workbench.id,
      title: workbench.title,
      workspaceId: workbench.workspaceId,
      updatedAt: workbench.updatedAt
    },
    editorCount: editors.length,
    editors: editors.map((editor) => ({
      id: editor.id,
      type: editor.type,
      title: editor.title,
      resourceId: editor.resourceId,
      resourcePath: editor.resourcePath
    })),
    referencedIds,
    files,
    bindingCount: bindings.length,
    bindings: bindings.slice(0, 30)
  }, null, 2));
}

main()
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(() => prisma.$disconnect());
