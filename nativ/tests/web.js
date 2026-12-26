// Browser version against a native one: node tests/web.js <dir> [native program] [views.txt] [key=value ...]
// Checks that all shaders compile in WebGL, then renders the fixed views in Chromium (software renderer, needs Playwright) and natively, stores both as bmp in <dir> and prints how much they differ. Options such as q=0 w=640 h=400 count for all views.
// The real world: node tests/web.js <dir> [native program] real=<address of a server with a map> [views.txt] [key=value ...]   the lines of views.txt are those of --real in core/app.cpp. page=server opens the game that this server hands out, page=file (default) the one just built.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const args = process.argv.slice(2), take = k => { const i = args.findIndex(a => a.startsWith(k + '=')); return i < 0 ? '' : args.splice(i, 1)[0].slice(k.length + 1); }, real = take('real'), from = take('page');
const opt = args.filter(a => a.includes('=')), [dir, bin, list = path.join(__dirname, real ? 'views_real.txt' : 'views.txt')] = args.filter(a => !a.includes('=')), page = from === 'server' ? 'http://' + real.replace(/^\w+:\/\//, '') + '/spiel' : 'file://' + path.resolve(__dirname, '../build/web/Flugsimulator-Browser.html'); fs.mkdirSync(dir, { recursive: true });
const views = fs.readFileSync(list, 'utf8').trim().split('\n').map(l => l.trim().split(/\s+/)); let bad = 0;
const bmp = f => { const b = fs.readFileSync(f); return { w: b.readInt32LE(18), h: b.readInt32LE(22), d: b.subarray(54) }; };
function differ(a, b) { a = bmp(a); b = bmp(b); if (a.w !== b.w || a.h !== b.h) return 'different size'; let s = 0, n = 0; for (let i = 0; i < a.d.length; i += 4) { let m = 0; for (let k = 0; k < 3; k++) { const d = Math.abs(a.d[i + k] - b.d[i + k]); s += d; if (d > m) m = d; } n += m > 24; } return `on average ${(s / a.w / a.h / 3).toFixed(2)} of 255, ${(100 * n / a.w / a.h).toFixed(2)} % of the pixels by more than 24`; }
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const probe = () => { // WebGL 2 promises 32 texture units; a program that needs more would only fail on some graphics cards
    const P = WebGL2RenderingContext.prototype, a = P.activeTexture; P.activeTexture = function (u) { if (u >= 0x84C0 + 32) console.log('ERROR texture unit ' + (u - 0x84C0)); a.call(this, u); }; };
  const run = async (args, out, views) => {
    const c = await b.newContext(), p = await c.newPage(); let log = ''; p.on('console', m => { if (!/GPU stall|reserved outsideRenderPass|status of 404/.test(m.text())) /* 404: tiles beyond the edge of the map */ log += m.text() + '\n'; }); p.on('pageerror', e => log += 'ERROR ' + e.message + '\n');
    try {
      await p.addInitScript(probe); await p.addInitScript(([a, v]) => { Object.defineProperty(window, 'flugArgs', { get() { if (v) Module.FS.writeFile('/views', v); return a; } }); }, [args, views]); await p.goto(page); await p.waitForFunction(() => Module.done || !document.getElementById('msg').textContent.endsWith('…'), null, { timeout: 900000 }); await p.evaluate(() => Module.done);
      const get = (n, out) => p.evaluate(n => { let d; try { d = Module.FS.readFile(n); } catch { return ''; } let s = ''; for (let i = 0; i < d.length; i += 8192) s += String.fromCharCode(...d.subarray(i, i + 8192)); return btoa(s); }, n).then(s => { if (s) fs.writeFileSync(out, Buffer.from(s, 'base64')); });
      if (out) for (const [n, f] of typeof out === 'string' ? [['/o.bmp', out]] : out) await get(n, f);
    } catch (e) { log += 'ERROR ' + e.message.split('\n')[0] + '\n'; }
    await c.close(); if (/ERROR|Aborted|GL error [1-9]|WebGL: /.test(log)) bad++; return log.trim();
  };
  console.log(await run(['--check']));
  if (real) { // all places in one go, as the program does it
    const text = fs.readFileSync(list, 'utf8'), names = text.split('\n').map(l => l.trim().split(/\s+/).find(w => w && !w.includes('='))).filter(n => n && n[0] !== '#'), nat = path.join(dir, 'native'); console.log(await run(['--real', real, 'views=/views', 'out=', ...opt], names.map(n => ['/' + n + '.bmp', path.join(dir, n + '-web.bmp')]), text));
    if (bin) { fs.mkdirSync(nat, { recursive: true }); console.log(execFileSync(bin, ['--real', real, 'views=' + list, 'out=' + nat, ...opt], { encoding: 'utf8' }).trim()); }
    for (const n of names) { const o = path.join(dir, n + '-web.bmp'), q = path.join(nat, n + '.bmp'); if (!fs.existsSync(o)) { bad++; console.log(n + ': no picture'); } else if (bin) console.log(n + ': ' + differ(q, o)); }
    await b.close(); process.exit(bad ? 1 : 0);
  }
  for (const [n, ...a] of views) { const o = path.join(dir, n + '-web.bmp'), q = path.join(dir, n + '-native.bmp'), l = await run(['--shot', '/o.bmp', ...a, ...opt], o); console.log(l.replace('/o.bmp', n)); if (bin) { execFileSync(bin, ['--shot', q, ...a, ...opt]); if (fs.existsSync(o)) console.log('  ' + differ(q, o)); } }
  await b.close(); process.exit(bad ? 1 : 0);
})();
