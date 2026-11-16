import http from 'node:http';
import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const rootDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const staticDir = path.join(rootDir, 'frontend', 'dist');
const host = process.env.GATEWAY_HOST || '0.0.0.0';
const port = Number(process.env.GATEWAY_PORT || 8080);
const backendHost = process.env.BACKEND_HOST || '127.0.0.1';
const backendPort = Number(process.env.BACKEND_PORT || 3001);

const contentTypes = new Map([
  ['.css', 'text/css; charset=utf-8'],
  ['.html', 'text/html; charset=utf-8'],
  ['.ico', 'image/x-icon'],
  ['.js', 'text/javascript; charset=utf-8'],
  ['.mjs', 'text/javascript; charset=utf-8'],
  ['.json', 'application/json; charset=utf-8'],
  ['.map', 'application/json; charset=utf-8'],
  ['.png', 'image/png'],
  ['.svg', 'image/svg+xml'],
  ['.ttf', 'font/ttf'],
  ['.webp', 'image/webp'],
  ['.woff', 'font/woff'],
  ['.woff2', 'font/woff2']
]);

const setSecurityHeaders = (res) => {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('X-Frame-Options', 'DENY');
  res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
};

const proxyApi = (req, res) => {
  const forwardedFor = [req.headers['x-forwarded-for'], req.socket.remoteAddress]
    .filter(Boolean)
    .join(', ');
  const upstream = http.request(
    {
      host: backendHost,
      port: backendPort,
      method: req.method,
      path: req.url,
      headers: {
        ...req.headers,
        host: `${backendHost}:${backendPort}`,
        'x-forwarded-for': forwardedFor,
        'x-forwarded-host': req.headers.host || '',
        'x-forwarded-proto': req.headers['x-forwarded-proto'] || 'http'
      }
    },
    (upstreamRes) => {
      res.writeHead(upstreamRes.statusCode || 502, upstreamRes.headers);
      upstreamRes.pipe(res);
    }
  );

  upstream.on('error', (error) => {
    if (!res.headersSent) {
      res.writeHead(502, { 'Content-Type': 'application/json; charset=utf-8' });
    }
    res.end(JSON.stringify({ error: 'Backend unavailable', detail: error.message }));
  });
  req.pipe(upstream);
};

const sendFile = async (req, res, filename) => {
  const fileStat = await stat(filename);
  if (!fileStat.isFile()) throw new Error('Not a file');
  setSecurityHeaders(res);
  res.writeHead(200, {
    'Content-Type': contentTypes.get(path.extname(filename).toLowerCase()) || 'application/octet-stream',
    'Content-Length': fileStat.size,
    'Cache-Control': filename.endsWith('index.html') ? 'no-cache' : 'public, max-age=31536000, immutable'
  });
  if (req.method === 'HEAD') {
    res.end();
    return;
  }
  createReadStream(filename).pipe(res);
};

const server = http.createServer(async (req, res) => {
  if ((req.url || '').startsWith('/api/') || req.url === '/health') {
    proxyApi(req, res);
    return;
  }

  if (req.method !== 'GET' && req.method !== 'HEAD') {
    res.writeHead(405, { Allow: 'GET, HEAD' });
    res.end('Method Not Allowed');
    return;
  }

  let pathname = '/';
  try {
    pathname = decodeURIComponent(new URL(req.url || '/', 'http://localhost').pathname);
    const relativePath = pathname.replace(/^\/+/, '');
    const candidate = path.resolve(staticDir, relativePath || 'index.html');
    if (!candidate.startsWith(`${staticDir}${path.sep}`) && candidate !== path.join(staticDir, 'index.html')) {
      throw new Error('Invalid path');
    }
    await sendFile(req, res, candidate);
  } catch {
    // A missing hashed asset must be a real 404. Returning index.html here
    // produces a module MIME error and leaves the browser on a blank screen.
    if (pathname.startsWith('/assets/') || path.extname(pathname)) {
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('Not Found');
      return;
    }
    try {
      await sendFile(req, res, path.join(staticDir, 'index.html'));
    } catch {
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('Not Found');
    }
  }
});

server.requestTimeout = 15 * 60 * 1000;
server.headersTimeout = 65 * 1000;
server.listen(port, host, () => {
  console.log(`Production gateway listening on http://${host}:${port}`);
});
