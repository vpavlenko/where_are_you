import { createReadStream } from 'node:fs';
import { readFile, readdir, realpath, stat } from 'node:fs/promises';
import { createServer } from 'node:http';
import { extname, resolve, sep } from 'node:path';
import { pipeline } from 'node:stream/promises';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const reader = resolve(root, 'dist');
const companion = resolve(root, 'companion/site');
const output = resolve(root, 'output');
const port = Number(process.env.PORT ?? 5173);
const mime = {
  '.css': 'text/css; charset=utf-8',
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json',
  '.mp3': 'audio/mpeg',
  '.pdf': 'application/pdf',
  '.svg': 'image/svg+xml',
  '.webp': 'image/webp',
  '.woff': 'font/woff',
};

async function findSongs() {
  const files = await readdir(output, { withFileTypes: true }).catch(error => {
    if (error.code === 'ENOENT') return [];
    throw error;
  });
  const names = files.filter(file => file.isFile()).map(file => file.name);
  return [
    { title: 'Я на солнышке лежу', url: '/songs/ya-na-solnyshke-lezhu.mp3',
      file: names.find(name => name === 'ya-na-solnyshke-lezhu.mp3') },
    { title: 'жвачка', url: '/songs/zhvachka.mp3',
      file: names.find(name => name.endsWith(' [t-QCaEA_N6k].mp3')) },
  ].filter(song => song.file);
}

function songSection(songs, isCompanion) {
  const links = songs.map(({ title, url }) => isCompanion
    ? `<a class="file-link" href="${url}"><span class="label" lang="ru">${title}</span><span class="details">MP3 ↗</span></a>`
    : `<li><a href="${url}" lang="ru">${title}</a></li>`).join('');
  return isCompanion
    ? `<section id="songs"><div class="section-heading"><h2>Songs</h2></div><div class="booklet-downloads">${links}</div></section>`
    : `<section id="songs"><h2>Songs</h2><ul style="list-style:none;padding:0;display:grid;gap:.5rem">${links}</ul></section>`;
}

async function staticFile(directory, relativePath) {
  const candidate = resolve(directory, '.' + relativePath);
  if (!candidate.startsWith(directory + sep)) return;
  const file = await realpath(candidate);
  if (file.startsWith(directory + sep) && (await stat(file)).isFile()) return file;
}

function byteRange(header, size) {
  const match = /^bytes=(\d*)-(\d*)$/.exec(header);
  if (!match || (!match[1] && !match[2])) return;
  const start = match[1] ? Number(match[1]) : Math.max(0, size - Number(match[2]));
  const end = match[1] && match[2] ? Math.min(size - 1, Number(match[2])) : size - 1;
  if (start <= end && start < size) return { start, end };
}

async function serve(request, response) {
  const method = request.method;
  if (method !== 'GET' && method !== 'HEAD') {
    response.writeHead(405, { Allow: 'GET, HEAD' }).end();
    return;
  }

  const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
  if (pathname === '/reader') {
    response.writeHead(302, { Location: '/reader/' }).end();
    return;
  }

  const hasCompanion = await stat(resolve(companion, 'index.html')).then(
    item => item.isFile(),
    error => { if (error.code === 'ENOENT') return false; throw error; },
  );
  const readerRoute = pathname.startsWith('/reader/');
  const isCompanion = hasCompanion && !readerRoute;
  const directory = isCompanion ? companion : reader;
  const relativePath = readerRoute ? pathname.slice('/reader'.length) : pathname;
  const isHome = relativePath === '/' || relativePath === '/index.html';
  const songRoute = pathname.startsWith('/songs/');
  const songs = isHome || songRoute ? await findSongs() : [];
  const song = songs.find(item => item.url === pathname);
  const file = songRoute
    ? song && resolve(output, song.file)
    : await staticFile(directory, isHome ? '/index.html' : relativePath);
  if (!file) {
    response.writeHead(404).end();
    return;
  }

  const headers = {
    'Content-Type': mime[extname(file)] ?? 'application/octet-stream',
    'Cache-Control': 'no-store',
  };
  if (isHome && songs.length) {
    const source = await readFile(file, 'utf8');
    const marker = isCompanion ? '</main>' : '</footer>';
    const html = source.replace(marker, songSection(songs, isCompanion) + marker);
    headers['Content-Length'] = Buffer.byteLength(html);
    response.writeHead(200, headers).end(method === 'HEAD' ? undefined : html);
    return;
  }

  const { size } = await stat(file);
  headers['Accept-Ranges'] = 'bytes';
  const range = request.headers.range && byteRange(request.headers.range, size);
  if (request.headers.range && !range) {
    response.writeHead(416, { ...headers, 'Content-Range': `bytes */${size}` }).end();
    return;
  }
  if (range) {
    headers['Content-Range'] = `bytes ${range.start}-${range.end}/${size}`;
  }
  headers['Content-Length'] = range ? range.end - range.start + 1 : size;
  response.writeHead(range ? 206 : 200, headers);
  if (method === 'HEAD') {
    response.end();
    return;
  }
  await pipeline(createReadStream(file, range || undefined), response);
}

const server = createServer((request, response) => {
  serve(request, response).catch(error => {
    if (response.headersSent || response.destroyed) return;
    if (['ENOENT', 'ENOTDIR'].includes(error.code)) response.writeHead(404).end();
    else if (error instanceof URIError) response.writeHead(400).end();
    else {
      console.error(error);
      response.writeHead(500).end();
    }
  });
});

server.listen(port, '127.0.0.1', () => {
  console.log(`http://127.0.0.1:${server.address().port}/`);
});
