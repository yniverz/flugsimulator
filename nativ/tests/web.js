// Browser version against a native one: node tests/web.js <dir> [native program] [views.txt] [key=value ...]
// Checks that all shaders compile in WebGL, then renders the fixed views in Chromium (software renderer, needs Playwright) and natively, stores both as bmp in <dir> and prints how much they differ. Options such as q=0 w=640 h=400 count for all views.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const [dir, bin, list = path.join(__dirname, 'views.txt'), ...opt] = process.argv.slice(2), page = 'file://' + path.resolve(__dirname, '../build/web/Flugsimulator-Browser.html'); fs.mkdirSync(dir, { recursive: true });
const views = fs.readFileSync(list, 'utf8').trim().split('\n').map(l => l.trim().split(/\s+/)); let bad = 0;
const bmp = f => { const b = fs.readFileSync(f); return { w: b.readInt32LE(18), h: b.readInt32LE(22), d: b.subarray(54) }; };
function differ(a, b) { a = bmp(a); b = bmp(b); if (a.w !== b.w || a.h !== b.h) return 'different size'; let s = 0, n = 0; for (let i = 0; i < a.d.length; i += 4) { let m = 0; for (let k = 0; k < 3; k++) { const d = Math.abs(a.d[i + k] - b.d[i + k]); s += d; if (d > m) m = d; } n += m > 24; } return `on average ${(s / a.w / a.h / 3).toFixed(2)} of 255, ${(100 * n / a.w / a.h).toFixed(2)} % of the pixels by more than 24`; }
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const run = async (args, out) => {
    const c = await b.newContext(), p = await c.newPage(); let log = ''; p.on('console', m => { if (!/GPU stall/.test(m.text())) log += m.text() + '\n'; }); p.on('pageerror', e => log += 'ERROR ' + e.message + '\n');
    try {
      await p.addInitScript(a => { window.flugArgs = a; }, args); await p.goto(page); await p.waitForFunction(() => Module.done || !document.getElementById('msg').textContent.endsWith('…'), null, { timeout: 180000 }); await p.evaluate(() => Module.done);
      if (out) fs.writeFileSync(out, Buffer.from(await p.evaluate(() => { const d = Module.FS.readFile('/o.bmp'); let s = ''; for (let i = 0; i < d.length; i += 8192) s += String.fromCharCode(...d.subarray(i, i + 8192)); return btoa(s); }), 'base64'));
    } catch (e) { log += 'ERROR ' + e.message.split('\n')[0] + '\n'; }
    await c.close(); if (/ERROR|Aborted|GL error [1-9]|WebGL: /.test(log)) bad++; return log.trim();
  };
  console.log(await run(['--check']));
  for (const [n, ...a] of views) { const o = path.join(dir, n + '-web.bmp'), q = path.join(dir, n + '-native.bmp'), l = await run(['--shot', '/o.bmp', ...a, ...opt], o); console.log(l.replace('/o.bmp', n)); if (bin) { execFileSync(bin, ['--shot', q, ...a, ...opt]); if (fs.existsSync(o)) console.log('  ' + differ(q, o)); } }
  await b.close(); process.exit(bad ? 1 : 0);
})();
