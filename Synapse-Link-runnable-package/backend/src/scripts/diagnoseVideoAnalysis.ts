import crypto from 'crypto';
import fs from 'fs/promises';
import os from 'os';
import path from 'path';
import { execFile } from 'child_process';

type ExecResult = { stdout: string; stderr: string };

const DEFAULT_WORKSPACE_ID = '9b3a858a-ce85-4309-92e1-4766fc386d31';
const DEFAULT_FILE_ID = '9198aafe-5161-4d08-84e4-3c4a083e8b64';

const args = process.argv.slice(2);

const getArg = (name: string, fallback?: string) => {
  const prefix = `--${name}=`;
  const inline = args.find((arg) => arg.startsWith(prefix));
  if (inline) return inline.slice(prefix.length);
  const index = args.indexOf(`--${name}`);
  if (index >= 0 && args[index + 1] && !args[index + 1].startsWith('--')) return args[index + 1];
  return fallback;
};

const hasFlag = (name: string) => args.includes(`--${name}`);

const workspaceId = getArg('workspace', DEFAULT_WORKSPACE_ID) || DEFAULT_WORKSPACE_ID;
const fileObjectId = getArg('file', DEFAULT_FILE_ID) || DEFAULT_FILE_ID;
const shouldRun = hasFlag('run');
const force = hasFlag('force');
const ocwUrl = getArg('ocw-url', '');
const transcriptUrl = getArg('transcript-url', '');
const skipProbe = hasFlag('skip-probe');
const poll = hasFlag('poll') || shouldRun;
const pollSeconds = Math.max(10, Number(getArg('poll-seconds', '240') || 240));
const pythonCommand = process.env.VIDEO_PYTHON_COMMAND || 'python3';

const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

const execFileAsync = (command: string, commandArgs: string[], timeout = 60000) =>
  new Promise<ExecResult>((resolve, reject) => {
    execFile(command, commandArgs, { timeout, maxBuffer: 24 * 1024 * 1024 }, (error, stdout, stderr) => {
      if (error) {
        reject(new Error(String(stderr || '').trim() || error.message));
        return;
      }
      resolve({ stdout: String(stdout || ''), stderr: String(stderr || '') });
    });
  });

const parseJsonObject = (value: unknown): Record<string, any> => {
  if (!value || typeof value !== 'string') return {};
  try {
    const parsed = JSON.parse(value);
    return parsed && typeof parsed === 'object' && !Array.isArray(parsed) ? parsed : {};
  } catch {
    return {};
  }
};

const normalizeVideoUrl = (sourceUrl?: string | null) => {
  if (!sourceUrl) return '';
  try {
    const parsed = new URL(/^https?:\/\//i.test(sourceUrl) ? sourceUrl : `https://${sourceUrl}`);
    const host = parsed.hostname.toLowerCase();
    if (host.includes('youtube.com') || host.includes('youtu.be')) {
      parsed.searchParams.delete('list');
      parsed.searchParams.delete('index');
      parsed.searchParams.delete('pp');
      parsed.searchParams.delete('start_radio');
    }
    return parsed.toString();
  } catch {
    return sourceUrl || '';
  }
};

const extractUrlFromMarkdown = (content?: string | null) => {
  const text = String(content || '');
  return /^URL:\s*(.+)$/mi.exec(text)?.[1]?.trim() || '';
};

const resolveSourceUrl = (file: any, metadata: Record<string, any>, content?: string | null) =>
  normalizeVideoUrl(
    metadata.sourceUrl ||
      metadata.url ||
      metadata.originalUrl ||
      metadata.webUrl ||
      extractUrlFromMarkdown(content) ||
      file.sourceUrl ||
      ''
  );

const redactUrl = (value: string) => {
  try {
    const url = new URL(value);
    if (url.username || url.password) {
      url.username = url.username ? '***' : '';
      url.password = url.password ? '***' : '';
    }
    return url.toString();
  } catch {
    return value.replace(/\/\/[^@]+@/, '//***@');
  }
};

const ytDlpBaseArgs = () => {
  const remoteComponents = (process.env.VIDEO_YTDLP_REMOTE_COMPONENTS || '').trim();
  const result = [
    '-m',
    'yt_dlp',
    '--force-ipv4',
    '--socket-timeout',
    '15',
    '--retries',
    '1',
    '--fragment-retries',
    '1',
    '--extractor-retries',
    '1'
  ];
  if (remoteComponents) result.push('--remote-components', remoteComponents);
  return result;
};

const ytDlpCookieArgs = () => {
  const cookiesFromBrowser = (process.env.VIDEO_YTDLP_COOKIES_FROM_BROWSER || '').trim();
  return cookiesFromBrowser ? ['--cookies-from-browser', cookiesFromBrowser] : [];
};

const pickCaptionTrack = (metadata: any) => {
  const pools = [
    { kind: 'manual', value: metadata?.subtitles },
    { kind: 'automatic', value: metadata?.automatic_captions }
  ];
  const languagePrefs = ['zh-Hans', 'zh-CN', 'zh', 'en'];

  for (const pool of pools) {
    if (!pool.value || typeof pool.value !== 'object') continue;
    const languages = Object.keys(pool.value);
    const ordered = [
      ...languagePrefs.filter((language) => languages.includes(language)),
      ...languages.filter((language) => !languagePrefs.includes(language))
    ];
    for (const language of ordered) {
      const tracks = Array.isArray(pool.value[language]) ? pool.value[language] : [];
      const track = tracks.find((item: any) => String(item?.ext || '').toLowerCase() === 'vtt') || tracks.find((item: any) => item?.url);
      if (track?.url) return { language, kind: pool.kind, url: track.url };
    }
  }

  return null;
};

const diagnoseYtDlp = async (sourceUrl: string) => {
  const startedAt = Date.now();
  try {
    const { stdout } = await execFileAsync(
      pythonCommand,
      [
        ...ytDlpBaseArgs(),
        ...ytDlpCookieArgs(),
        '--ignore-no-formats-error',
        '--no-playlist',
        '-J',
        '--skip-download',
        sourceUrl
      ],
      70000
    );
    const metadata = JSON.parse(stdout);
    const track = pickCaptionTrack(metadata);
    const manualLanguages = Object.keys(metadata?.subtitles || {});
    const automaticLanguages = Object.keys(metadata?.automatic_captions || {});
    return {
      ok: true,
      elapsedMs: Date.now() - startedAt,
      title: metadata?.title,
      duration: metadata?.duration,
      selectedCaption: track,
      manualLanguages: manualLanguages.slice(0, 12),
      automaticLanguages: automaticLanguages.slice(0, 12),
      metadata
    };
  } catch (error) {
    return {
      ok: false,
      elapsedMs: Date.now() - startedAt,
      error: error instanceof Error ? error.message : String(error)
    };
  }
};

const diagnoseCaptionDownload = async (sourceUrl: string, language: string) => {
  const tmpDir = await fs.mkdtemp(path.join(os.tmpdir(), `pp1-caption-diagnose-${crypto.randomBytes(3).toString('hex')}-`));
  const startedAt = Date.now();
  try {
    await execFileAsync(
      pythonCommand,
      [
        ...ytDlpBaseArgs(),
        ...ytDlpCookieArgs(),
        '--ignore-no-formats-error',
        '--no-playlist',
        '--skip-download',
        '--write-subs',
        '--write-auto-subs',
        '--sub-langs',
        [language, 'zh-Hans', 'zh-CN', 'zh', 'en.*'].filter(Boolean).join(','),
        '--sub-format',
        'vtt',
        '-o',
        path.join(tmpDir, 'caption.%(ext)s'),
        sourceUrl
      ],
      90000
    );
    const files = (await fs.readdir(tmpDir)).filter((file) => file.endsWith('.vtt')).sort();
    return {
      ok: files.length > 0,
      elapsedMs: Date.now() - startedAt,
      files,
      sampleBytes: files[0] ? (await fs.readFile(path.join(tmpDir, files[0]), 'utf-8')).slice(0, 300) : ''
    };
  } catch (error) {
    return {
      ok: false,
      elapsedMs: Date.now() - startedAt,
      error: error instanceof Error ? error.message : String(error)
    };
  } finally {
    await fs.rm(tmpDir, { recursive: true, force: true }).catch(() => undefined);
  }
};

const diagnoseRemote = async () => {
  const baseUrl = (process.env.VIDEO_ANALYSIS_BASE_URL || process.env.VIDEO_ANALYSIS_SERVICE_URL || '').replace(/\/$/, '');
  if (!baseUrl) return { configured: false };

  const startedAt = Date.now();
  try {
    const response = await fetch(`${baseUrl}/health`, {
      headers: process.env.VIDEO_ANALYSIS_API_KEY ? { Authorization: `Bearer ${process.env.VIDEO_ANALYSIS_API_KEY}` } : {},
      signal: AbortSignal.timeout(10000)
    });
    const text = await response.text();
    return {
      configured: true,
      url: redactUrl(baseUrl),
      ok: response.ok,
      status: response.status,
      elapsedMs: Date.now() - startedAt,
      body: text.slice(0, 500)
    };
  } catch (error) {
    return {
      configured: true,
      url: redactUrl(baseUrl),
      ok: false,
      elapsedMs: Date.now() - startedAt,
      error: error instanceof Error ? error.message : String(error)
    };
  }
};

const stripHtml = (value: string) =>
  value
    .replace(/<script[\s\S]*?<\/script>/gi, ' ')
    .replace(/<style[\s\S]*?<\/style>/gi, ' ')
    .replace(/<[^>]+>/g, ' ')
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/\s+/g, ' ')
    .trim();

const resolveOcwTranscriptUrl = async (pageUrl: string) => {
  const response = await fetch(pageUrl, { signal: AbortSignal.timeout(20000) });
  if (!response.ok) throw new Error(`OCW page request failed with ${response.status}`);
  const html = await response.text();
  const links = Array.from(html.matchAll(/<a\b[^>]*href=["']([^"']+\.pdf[^"']*)["'][^>]*>([\s\S]*?)<\/a>/gi))
    .map((match) => ({
      href: match[1].replace(/&amp;/g, '&'),
      label: stripHtml(match[2])
    }));
  const selected =
    links.find((link) => /transcript/i.test(link.label) || /transcript/i.test(link.href)) ||
    links.find((link) => /U1JYwHcFfso|binary.*trees|avl/i.test(link.href)) ||
    links[0];
  if (!selected) throw new Error('No PDF link found on OCW page');
  return new URL(selected.href, pageUrl).toString();
};

const sentenceChunks = (text: string, maxChars = 850) => {
  const sentences = text
    .replace(/\r/g, '\n')
    .replace(/\s+/g, ' ')
    .split(/(?<=[.!?])\s+/)
    .map((item) => item.trim())
    .filter((item) => item.length > 20);
  const chunks: string[] = [];
  let current = '';
  for (const sentence of sentences) {
    if (current && current.length + sentence.length > maxChars) {
      chunks.push(current.trim());
      current = '';
    }
    current = `${current} ${sentence}`.trim();
  }
  if (current) chunks.push(current.trim());
  return chunks;
};

const cleanTranscriptText = (value: string) => {
  const lines = value
    .replace(/\r/g, '\n')
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
    .filter((line) => !/^MIT OpenCourseWare$/i.test(line))
    .filter((line) => !/^https?:\/\//i.test(line))
    .filter((line) => !/^License:/i.test(line))
    .filter((line) => !/^The following content is provided under a Creative Commons license/i.test(line))
    .filter((line) => !/^Support for MIT OpenCourseWare/i.test(line))
    .filter((line) => !/^PROFESSOR:/i.test(line) || line.length > 16);

  return lines
    .join(' ')
    .replace(/\s+/g, ' ')
    .replace(/MIT OpenCourseWare\s*/gi, '')
    .trim();
};

const importOcwTranscript = async (input: {
  pageUrl?: string;
  pdfUrl?: string;
  title: string;
  sourceUrl: string;
  existingAnalysis: any;
}) => {
  const pdfUrl = input.pdfUrl || await resolveOcwTranscriptUrl(input.pageUrl || '');
  const response = await fetch(pdfUrl, { signal: AbortSignal.timeout(30000) });
  if (!response.ok) throw new Error(`Transcript PDF request failed with ${response.status}`);
  const pdfBuffer = Buffer.from(await response.arrayBuffer());
  const pdfParseModule = require('pdf-parse');
  const parsed =
    typeof pdfParseModule === 'function'
      ? await pdfParseModule(pdfBuffer)
      : await (async () => {
          const parser = new pdfParseModule.PDFParse({ data: pdfBuffer });
          try {
            return await parser.getText();
          } finally {
            await parser.destroy?.();
          }
        })();
  const text = cleanTranscriptText(parsed.text || '');
  if (text.length < 200) throw new Error('Transcript PDF did not contain enough extractable text');

  const chunks = sentenceChunks(text);
  const transcript = chunks.map((chunk, index) => ({
    id: `ocw-t${index + 1}`,
    start: index * 30,
    end: index * 30 + 30,
    text: chunk,
    source: 'manual'
  }));
  const chapterSize = Math.max(1, Math.ceil(transcript.length / 5));
  const chapters = Array.from({ length: Math.ceil(transcript.length / chapterSize) })
    .map((_, index) => {
      const chapterSegments = transcript.slice(index * chapterSize, (index + 1) * chapterSize);
      const first = chapterSegments[0];
      const last = chapterSegments[chapterSegments.length - 1] || first;
      const titleSeed = first?.text.split(/(?<=[.!?])\s+/)[0]?.replace(/^PROFESSOR:\s*/i, '').slice(0, 90) || `Transcript section ${index + 1}`;
      return {
        id: `ocw-c${index + 1}`,
        title: titleSeed,
        start: first?.start || index * chapterSize * 30,
        end: last?.end || (index + 1) * chapterSize * 30,
        summary: chapterSegments.map((segment) => segment.text).join(' ').slice(0, 260),
        keyPoints: [],
        evidenceSegments: chapterSegments.slice(0, 2).map((segment) => ({
          segmentId: segment.id,
          start: segment.start,
          end: segment.end,
          text: segment.text,
          source: segment.source
        })),
        confidence: 'medium',
        sourceRange: {
          start: first?.start || 0,
          end: last?.end || 0
        }
      };
    })
    .filter((chapter) => chapter.summary);

  const summary = text.slice(0, 700);
  return {
    version: 1,
    status: 'ready',
    provider: 'youtube',
    sourceUrl: input.sourceUrl,
    duration: transcript.length ? transcript[transcript.length - 1].end : undefined,
    title: input.title,
    summary,
    summaryEvidenceSegments: transcript.slice(0, 4).map((segment) => ({
      segmentId: segment.id,
      start: segment.start,
      end: segment.end,
      text: segment.text,
      source: segment.source
    })),
    summaryConfidence: 'medium',
    summarySourceRange: transcript.length ? { start: transcript[0].start, end: transcript[transcript.length - 1].end } : undefined,
    transcript,
    chapters,
    keyPoints: input.existingAnalysis?.keyPoints || [],
    slides: input.existingAnalysis?.slides || [],
    generatedAt: new Date().toISOString(),
    completedAt: new Date().toISOString(),
    warnings: [
      ...(Array.isArray(input.existingAnalysis?.warnings) ? input.existingAnalysis.warnings : []),
      `Imported transcript from MIT OCW PDF because YouTube caption extraction timed out on the server: ${pdfUrl}`
    ],
    tools: {
      ...(input.existingAnalysis?.tools || {}),
      captions: 'mit-ocw-transcript-pdf',
      transcriptPdf: pdfUrl
    },
    progress: {
      stage: 'completed',
      percent: 100,
      message: 'Video analysis completed from MIT OCW transcript PDF fallback.',
      heartbeatAt: new Date().toISOString(),
      canCancel: false,
      canRetry: false,
      stages: []
    }
  };
};

const printAnalysisSummary = (analysis: any) => ({
  status: analysis?.status,
  provider: analysis?.provider,
  sourceUrl: analysis?.sourceUrl,
  runId: analysis?.runId,
  error: analysis?.error,
  errorClass: analysis?.errorClass,
  progress: analysis?.progress
    ? {
        stage: analysis.progress.stage,
        percent: analysis.progress.percent,
        message: analysis.progress.message,
        jobId: analysis.progress.jobId,
        heartbeatAt: analysis.progress.heartbeatAt,
        canRetry: analysis.progress.canRetry
      }
    : null,
  counts: {
    transcript: Array.isArray(analysis?.transcript) ? analysis.transcript.length : 0,
    chapters: Array.isArray(analysis?.chapters) ? analysis.chapters.length : 0,
    keyPoints: Array.isArray(analysis?.keyPoints) ? analysis.keyPoints.length : 0,
    slides: Array.isArray(analysis?.slides) ? analysis.slides.length : 0
  },
  warnings: Array.isArray(analysis?.warnings) ? analysis.warnings.slice(-6) : []
});

async function main() {
  const { loadEnv } = require('../config/loadEnv') as typeof import('../config/loadEnv');
  loadEnv();
  const { configureHttpProxy } = require('../config/httpProxy') as typeof import('../config/httpProxy');
  configureHttpProxy();
  const { configureSqliteConnection } = require('../config/db') as typeof import('../config/db');
  const prisma = (require('../config/db') as typeof import('../config/db')).default;
  const { FileSystemService } = require('../services/fileSystemService') as typeof import('../services/fileSystemService');
  const { videoAnalysisService } = require('../services/videoAnalysisService') as typeof import('../services/videoAnalysisService');

  await configureSqliteConnection();

  const file = await prisma.fileSystemObject.findFirst({
    where: { id: fileObjectId, workspaceId },
    select: {
      id: true,
      name: true,
      path: true,
      workspaceId: true,
      fileCategory: true,
      resourceType: true,
      mimeType: true,
      metadataJson: true
    }
  });

  if (!file) throw new Error(`File not found: workspace=${workspaceId} file=${fileObjectId}`);

  let content = '';
  try {
    content = await FileSystemService.getFileContent(workspaceId, fileObjectId);
  } catch {
    content = '';
  }

  const metadata = parseJsonObject(file.metadataJson);
  const sourceUrl = resolveSourceUrl(file, metadata, content);
  const currentAnalysis = await videoAnalysisService.getAnalysis(workspaceId, fileObjectId);

  console.log('== Video resource ==');
  console.log(JSON.stringify({
    workspaceId,
    fileObjectId,
    name: file.name,
    path: file.path,
    fileCategory: file.fileCategory,
    resourceType: file.resourceType,
    mimeType: file.mimeType,
    sourceUrl
  }, null, 2));

  console.log('\n== Current analysis ==');
  console.log(JSON.stringify(printAnalysisSummary(currentAnalysis), null, 2));

  console.log('\n== Runtime config ==');
  console.log(JSON.stringify({
    VIDEO_ANALYSIS_PROVIDER: process.env.VIDEO_ANALYSIS_PROVIDER || 'local',
    VIDEO_ANALYSIS_BASE_URL: redactUrl((process.env.VIDEO_ANALYSIS_BASE_URL || process.env.VIDEO_ANALYSIS_SERVICE_URL || '').replace(/\/$/, '')),
    VIDEO_YTDLP_COOKIES_FROM_BROWSER: process.env.VIDEO_YTDLP_COOKIES_FROM_BROWSER ? '<set>' : '<empty>',
    VIDEO_YTDLP_REMOTE_COMPONENTS: process.env.VIDEO_YTDLP_REMOTE_COMPONENTS || '<empty>',
    HTTP_PROXY: process.env.HTTP_PROXY ? redactUrl(process.env.HTTP_PROXY) : '<empty>',
    HTTPS_PROXY: process.env.HTTPS_PROXY ? redactUrl(process.env.HTTPS_PROXY) : '<empty>',
    BACKEND_HTTP_PROXY: process.env.BACKEND_HTTP_PROXY ? redactUrl(process.env.BACKEND_HTTP_PROXY) : '<empty>'
  }, null, 2));

  const remote = await diagnoseRemote();
  console.log('\n== Remote AutoDL health ==');
  console.log(JSON.stringify(remote, null, 2));

  if (sourceUrl && !skipProbe) {
    console.log('\n== yt-dlp metadata/caption-track probe ==');
    const ytDlp = await diagnoseYtDlp(sourceUrl);
    const { metadata: _metadata, ...ytDlpSummary } = ytDlp as any;
    console.log(JSON.stringify(ytDlpSummary, null, 2));

    if (ytDlp.ok && (ytDlp as any).selectedCaption?.language) {
      console.log('\n== yt-dlp caption download probe ==');
      const caption = await diagnoseCaptionDownload(sourceUrl, (ytDlp as any).selectedCaption.language);
      console.log(JSON.stringify(caption, null, 2));
    }
  } else if (sourceUrl && skipProbe) {
    console.log('\n== yt-dlp metadata/caption-track probe ==');
    console.log(JSON.stringify({ skipped: true }, null, 2));
  }

  if (ocwUrl || transcriptUrl) {
    console.log('\n== Import OCW transcript fallback ==');
    const nextAnalysis = await importOcwTranscript({
      pageUrl: ocwUrl || undefined,
      pdfUrl: transcriptUrl || undefined,
      title: file.name,
      sourceUrl,
      existingAnalysis: currentAnalysis
    });
    const nextMetadata = {
      ...metadata,
      videoAnalysis: nextAnalysis
    };
    await prisma.fileSystemObject.update({
      where: { id: fileObjectId },
      data: {
        metadataJson: JSON.stringify(nextMetadata)
      }
    });
    await videoAnalysisService.indexStoredAnalysis(workspaceId, fileObjectId, 'ocw-transcript-fallback-import');
    console.log(JSON.stringify(printAnalysisSummary(nextAnalysis), null, 2));
  }

  if (shouldRun) {
    console.log('\n== Enqueue analysis ==');
    videoAnalysisService.registerBackgroundJobs();
    const queued = await videoAnalysisService.enqueueAnalysis(workspaceId, fileObjectId, {
      force,
      preserveManualEdits: false
    });
    console.log(JSON.stringify(printAnalysisSummary(queued), null, 2));
  }

  if (poll) {
    console.log('\n== Poll analysis ==');
    const deadline = Date.now() + pollSeconds * 1000;
    let lastStage = '';
    while (Date.now() < deadline) {
      const analysis = await videoAnalysisService.getAnalysis(workspaceId, fileObjectId);
      const summary = printAnalysisSummary(analysis);
      const line = `${new Date().toISOString()} status=${summary.status} stage=${summary.progress?.stage || '-'} transcript=${summary.counts.transcript} slides=${summary.counts.slides}`;
      if (line !== lastStage) {
        console.log(line);
        lastStage = line;
      }
      if (!['queued', 'processing'].includes(String(summary.status))) {
        console.log(JSON.stringify(summary, null, 2));
        break;
      }
      await sleep(5000);
    }
  }
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
