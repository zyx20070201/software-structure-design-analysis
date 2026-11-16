const http = require('http');
const path = require('path');
const { PrismaClient } = require(path.join(process.cwd(), 'backend/node_modules/@prisma/client'));

const WORKSPACE_ID = '9b3a858a-ce85-4309-92e1-4766fc386d31';
const prisma = new PrismaClient();

function get(path) {
  return new Promise((resolve, reject) => {
    http.get(`http://127.0.0.1:3001${path}`, (res) => {
      let body = '';
      res.on('data', (chunk) => {
        body += chunk;
      });
      res.on('end', () => {
        try {
          resolve(JSON.parse(body));
        } catch (error) {
          reject(new Error(body.slice(0, 300)));
        }
      });
    }).on('error', reject);
  });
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
  const workbench = workspace?.workbenches?.[0];
  if (!workbench) throw new Error(`No workbench found for workspace ${WORKSPACE_ID}`);
  const query = `workspaceId=${encodeURIComponent(WORKSPACE_ID)}&workbenchId=${encodeURIComponent(workbench.id)}`;
  const [memories, events, profileView] = await Promise.all([
    get(`/api/learning/saved-memories?${query}&limit=80`),
    get(`/api/learning/events?${query}&limit=80`),
    get(`/api/learning/learner-state/profile-view?${query}&limit=50`)
  ]);
  console.log(JSON.stringify({
    workbenchId: workbench.id,
    workbenchTitle: workbench.title,
    savedMemories: memories.memories?.length || 0,
    events: events.events?.length || 0,
    profileView: {
      memoryCount: profileView.profileView?.overview?.memoryCount,
      eventCount: profileView.profileView?.overview?.eventCount,
      savedMemory: profileView.profileView?.savedMemory?.length || 0,
      recentEvents: profileView.profileView?.recentEvents?.length || 0
    },
    samples: {
      memory: memories.memories?.[0] ? {
        category: memories.memories[0].category,
        text: memories.memories[0].text,
        workbenchId: memories.memories[0].workbenchId
      } : null,
      event: events.events?.[0] ? {
        eventType: events.events[0].eventType,
        summary: events.events[0].payload?.summary,
        workbenchId: events.events[0].workbenchId
      } : null
    }
  }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
}).finally(async () => prisma.$disconnect());
