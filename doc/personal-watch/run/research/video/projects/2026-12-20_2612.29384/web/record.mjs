// 逐帧录制（puppeteer-core + 系统 Chrome；页面里 window.setTime(t) 显式驱动）
// 用法:
//   node record.mjs --out ../out/frames --fps 30 --seconds 120
//   node record.mjs --times "1.5,6,14" --out ../out/preview      # 只导出若干时间点的预览帧
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const args = {};
for (let i = 2; i < process.argv.length; i += 2) {
  args[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
}
const OUT = path.resolve(__dirname, args.out || '../out/frames');
const FPS = Number(args.fps || 30);
const SECONDS = Number(args.seconds || 0);
const WIDTH = Number(args.width || 1920);
const HEIGHT = Number(args.height || 1080);
const TIMES = args.times ? args.times.split(',').map((x) => Number(x.trim())) : null;
const CHROME = args.chrome || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';

fs.mkdirSync(OUT, { recursive: true });

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript' };
const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  const f = path.join(__dirname, u === '/' ? 'index.html' : u);
  if (!f.startsWith(__dirname) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) {
    res.writeHead(404); res.end('404'); return;
  }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: 'new',
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars',
         '--force-color-profile=srgb', '--font-render-hinting=none'],
  defaultViewport: { width: WIDTH, height: HEIGHT, deviceScaleFactor: 1 },
});
const page = await browser.newPage();
page.on('console', (m) => console.log('[page]', m.text()));
page.on('pageerror', (e) => console.error('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: 'networkidle0' });
await page.waitForFunction('window.ready === true', { timeout: 30000 });
const total = await page.evaluate(() => window.totalSeconds);

if (TIMES) {
  // 预览模式：按时间点导出，文件名 t_<秒>_<序号>.png
  for (let i = 0; i < TIMES.length; i++) {
    const t = TIMES[i];
    await page.evaluate((tt) => window.setTime(tt), t);
    const file = path.join(OUT, `t_${String(t).replace('.', '_')}.png`);
    await page.screenshot({ path: file });
    console.log('[preview]', file);
  }
  await browser.close();
  server.close();
  process.exit(0);
}

const seconds = SECONDS > 0 ? SECONDS : total;
const totalFrames = Math.round(seconds * FPS);
const FROM = Number(args.from || 0);
const TO = Number(args.to || totalFrames);
const frames = Math.min(TO, totalFrames) - FROM;
console.log(`total=${total.toFixed(2)}s  record frames [${FROM}, ${FROM + frames}) @ ${FPS}fps (${WIDTH}x${HEIGHT})`);
const t0 = Date.now();
for (let i = FROM; i < FROM + frames; i++) {
  const t = i / FPS;
  await page.evaluate((tt) => window.setTime(tt), t);
  const file = path.join(OUT, `f_${String(i + 1).padStart(5, '0')}.png`);
  await page.screenshot({ path: file });
  if (i % 30 === 0) {
    const el = (Date.now() - t0) / 1000;
    process.stdout.write(`frame ${i + 1}/${FROM + frames}  ${el.toFixed(0)}s\r`);
  }
}
console.log(`\n[record] frames [${FROM}, ${FROM + frames}) -> ${OUT}  (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
await browser.close();
server.close();
