// Render episode dirs to MP4: node render.cjs [--scale 0.6667] [--jobs 3] [--stills t1,t2] dir1 dir2 ...
// Each dir holds episode.json + audio.wav (from build.py). Output: dir/video.mp4
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const args = process.argv.slice(2);
let PLAYER = 'player.html';
let scale = 1, jobs = 3, stills = null, crf = 20;
const dirs = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--scale') scale = parseFloat(args[++i]);
  else if (args[i] === '--jobs') jobs = parseInt(args[++i]);
  else if (args[i] === '--stills') stills = args[++i].split(',').map(Number);
  else if (args[i] === '--crf') crf = parseInt(args[++i]);
  else if (args[i] === '--player') PLAYER = args[++i];
  else dirs.push(path.resolve(args[i]));
}

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp' };
function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, resp) => {
      const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { resp.writeHead(404); return resp.end(); }
      resp.writeHead(200, { 'Content-Type': MIME[path.extname(p).toLowerCase()] || 'application/octet-stream' });
      fs.createReadStream(p).pipe(resp);
    });
    srv.listen(0, () => res(srv));
  });
}

async function renderOne(browser, port, dir) {
  const ep = JSON.parse(fs.readFileSync(path.join(dir, 'episode.json'), 'utf8'));
  const ctx = await browser.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  page.on('pageerror', e => console.error('[pageerror]', dir, e.message));
  page.on('console', m => { if (m.type() === 'error') console.error('[console]', dir, m.text()); });
  await page.goto(`http://localhost:${port}/src/${PLAYER}`);
  await page.evaluate(ep => window.setup(ep), ep);
  const cdp = await ctx.newCDPSession(page);
  const shot = async () => Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 92, optimizeForSpeed: true, clip: { x: 0, y: 0, width: 1080, height: 1920, scale } })).data, 'base64');
  if (stills) {
    for (const t of stills) {
      await page.evaluate(t => window.renderAt(t), t);
      fs.writeFileSync(path.join(dir, `still_${t.toFixed(2)}.jpg`), await shot());
    }
    await ctx.close();
    return;
  }
  const fps = ep.fps || 30, n = Math.round(ep.duration * fps);
  const W = Math.round(1080 * scale / 2) * 2, H = Math.round(1920 * scale / 2) * 2;
  const out = path.join(dir, 'video.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-i', path.join(dir, 'audio.wav'), '-vf', `scale=${W}:${H}:flags=lanczos,format=yuv420p`, '-c:v', 'libx264', '-preset', 'medium',
    '-crf', String(crf), '-profile:v', 'high', '-movflags', '+faststart', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '160k', '-shortest', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => window.renderAt(t), i / fps);
    const buf = await shot();
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  // poster
  await page.evaluate(t => window.renderAt(t), ep.segments[0].t0 + (ep.segments[0].marks ? ep.segments[0].marks.reveal + 1.2 : 1));
  fs.writeFileSync(path.join(dir, 'poster.jpg'), await shot());
  await ctx.close();
  console.log(`done ${path.basename(dir)} ${n} frames in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
}

(async () => {
  const srv = await serve();
  const port = srv.address().port;
  const browser = await chromium.launch({ args: ['--disable-web-security', '--font-render-hinting=none'] });
  const queue = dirs.slice();
  await Promise.all([...Array(Math.min(jobs, queue.length))].map(async () => {
    while (queue.length) {
      const d = queue.shift();
      try { await renderOne(browser, port, d); } catch (e) { console.error('FAILED', d, e); }
    }
  }));
  await browser.close();
  srv.close();
})();
