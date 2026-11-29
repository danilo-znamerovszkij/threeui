// node render_screens.cjs specs.json outdir [--jobs 3] [--w 540]
const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const [specFile, outDir] = process.argv.slice(2); const jobs = +(process.argv.includes('--jobs') ? process.argv[process.argv.indexOf('--jobs') + 1] : 3);
const w = +(process.argv.includes('--w') ? process.argv[process.argv.indexOf('--w') + 1] : 540);
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp' };
const specs = JSON.parse(fs.readFileSync(specFile)); fs.mkdirSync(outDir, { recursive: true });
const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(p).toLowerCase()] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
srv.listen(0, async () => {
  const port = srv.address().port; const b = await chromium.launch(); const queue = specs.filter(s => !fs.existsSync(path.join(outDir, s.id + '.jpg'))); let done = 0; const t0 = Date.now();
  await Promise.all([...Array(jobs)].map(async () => {
    const ctx = await b.newContext({ viewport: { width: 1080, height: 1920 } }); const page = await ctx.newPage();
    page.on('pageerror', e => console.error('[pageerror]', e.message));
    await page.goto(`http://localhost:${port}/tools/screens/screen.html`);
    const cdp = await ctx.newCDPSession(page);
    while (queue.length) { const s = queue.shift();
      try { await page.evaluate(s => window.render(s), s);
        const shot = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 84, clip: { x: 0, y: 0, width: 1080, height: 1920, scale: w / 1080 } });
        fs.writeFileSync(path.join(outDir, s.id + '.jpg'), Buffer.from(shot.data, 'base64')); done++;
        if (done % 50 === 0) console.log(done, 'screens', ((Date.now() - t0) / 1000).toFixed(0) + 's');
      } catch (e) { console.error('FAIL', s.id, e.message); } }
    await ctx.close(); }));
  await b.close(); srv.close(); console.log('done', done);
});
