// Updates of the server from the release page, started with the button "Server" on the radar page. Everything is checked before a file is touched, and the old files are kept for undo().
// Only somebody who knows the admin password can use it: ADMIN_PASSWORD, or the one that is written into admin.txt at the first start.
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib'), crypto = require('crypto'), { execFileSync } = require('child_process');
const DIR = __dirname, KEEP = path.join(DIR, '.update'), RESTART = 75, STARTED = Date.now().toString(36) + crypto.randomBytes(4).toString('hex'), PACK = 'Flugsimulator-Server.json.gz', GAME = 'Flugsimulator-Browser.html';
const BASE = process.env.FLUG_UPDATE_URL || 'https://github.com/yniverz/flugsimulator/releases/latest/download/'; // another address only for tools/test_update.js
const git = (...a) => execFileSync('git', ['-C', DIR, ...a], { encoding: 'utf8', timeout: 120000, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, GIT_TERMINAL_PROMPT: '0' } }).trim();
const cloned = () => { try { git('ls-files', '--error-unmatch', 'server.js'); return true; } catch { return false; } }; // started from a clone of the repository: then git does the work
const version = () => { try { return +JSON.parse(fs.readFileSync(path.join(DIR, 'version.json'), 'utf8')).version || 0; } catch { } try { return cloned() ? +git('rev-list', '--count', 'HEAD') : 0; } catch { return 0; } };

async function get(name, max) {
  let r; try { r = await fetch(BASE + name, { signal: AbortSignal.timeout(120000), cache: 'no-store' }); } catch { throw new Error('Die Update-Seite ist nicht erreichbar.'); }
  if (!r.ok) throw new Error(r.status === 404 ? 'Auf der Update-Seite liegt noch keine Version für den Server.' : `Die Update-Seite antwortet mit ${r.status}.`); const b = Buffer.from(await r.arrayBuffer()); if (b.length > max) throw new Error('Die Datei ist größer als erlaubt.'); return b;
}
async function check() {
  const t = (await get('version.txt', 65536)).toString(), v = t.match(/^version (\d+)$/m), one = n => { const m = t.match(new RegExp('^file ' + n.replace(/\./g, '\\.') + ' (\\d+) ([0-9a-f]{64})$', 'm')); return m ? { size: +m[1], sha: m[2] } : { size: 0, sha: '' }; }; if (!v) throw new Error('Die Antwort der Update-Seite ist nicht lesbar.'); return { latest: +v[1], ...one(PACK), game: one(GAME) };
}
async function getGame() { // for a clone: the game for the browser is built, so git does not bring it
  const { game: g } = await check(); if (!g.size) return; const b = await get(GAME, 64 << 20); if (b.length !== g.size || crypto.createHash('sha256').update(b).digest('hex') !== g.sha) throw new Error('damaged file'); const f = path.join(DIR, 'game.html'); fs.writeFileSync(f + '.new', b); fs.renameSync(f + '.new', f);
}
function replace(files) { // names and contents have been checked
  const names = Object.keys(files), at = (...p) => path.join(...p), write = (p, d) => { fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, d); }, had = names.map(n => fs.existsSync(at(DIR, n)));
  try { for (const n of names) write(at(KEEP, 'new', n), files[n]); names.forEach((n, i) => { if (had[i]) write(at(KEEP, 'old', n), fs.readFileSync(at(DIR, n))); }); fs.writeFileSync(at(KEEP, 'undo.json'), JSON.stringify(names.map((n, i) => [n, had[i]]))); } catch (e) { throw new Error(`Der Server darf seinen Ordner nicht beschreiben: ${DIR} (${e.code || e.message})`); }
  try { for (const n of names) { fs.mkdirSync(path.dirname(at(DIR, n)), { recursive: true }); fs.renameSync(at(KEEP, 'new', n), at(DIR, n)); } } catch (e) { undo(); throw new Error(`Die Dateien lassen sich nicht ersetzen (${e.code || e.message}). Die alte Version ist unverändert.`); }
}
function undo() { // puts the files before the last update back
  try { for (const [n, had] of JSON.parse(fs.readFileSync(path.join(KEEP, 'undo.json'), 'utf8'))) if (had) fs.copyFileSync(path.join(KEEP, 'old', n), path.join(DIR, n)); else if (fs.existsSync(path.join(DIR, n))) fs.unlinkSync(path.join(DIR, n)); return true; } catch (e) { console.log('the old version cannot be put back:', e.message); return false; }
}
async function install() {
  if (cloned()) { try { git('pull', '--ff-only'); } catch (e) { throw new Error('git pull hat nicht geklappt: ' + String(e.stderr || e.message).trim().split('\n').pop()); } try { await getGame(); } catch (e) { console.log('the game for the browser was not renewed:', e.message); } return version(); }
  const c = await check(); if (!c.size) throw new Error('Diese Version enthält keinen Server.'); const b = await get(PACK, 64 << 20); if (b.length !== c.size || crypto.createHash('sha256').update(b).digest('hex') !== c.sha) throw new Error('Die geladene Datei ist beschädigt. Es wurde nichts verändert.');
  let p; try { p = JSON.parse(zlib.gunzipSync(b, { maxOutputLength: 128 << 20 })); } catch { throw new Error('Die geladene Datei ist nicht lesbar. Es wurde nichts verändert.'); }
  const files = {}; for (const [n, d] of Object.entries(p.files || {})) { if (!/^[\w-][\w.-]*(\/[\w-][\w.-]*)*$/.test(n) || typeof d !== 'string' || n === 'admin.txt') throw new Error('In der geladenen Datei steht ein ungültiger Name.'); files[n] = Buffer.from(d, 'base64'); } if (!files['server.js'] || !files['version.json']) throw new Error('Die geladene Datei ist unvollständig. Es wurde nichts verändert.');
  replace(files); return c.latest;
}

// ---------------------------------------------------------------- the button
function secret(log) {
  if (process.env.ADMIN_PASSWORD) return process.env.ADMIN_PASSWORD; const f = path.join(DIR, 'admin.txt'); try { const s = fs.readFileSync(f, 'utf8').trim(); if (s) return s; } catch { }
  const s = crypto.randomBytes(9).toString('base64url'); try { fs.writeFileSync(f, s + '\n', { mode: 0o600 }); log('admin password for updates in the browser:', f); return s; } catch { log('no updates in the browser: set ADMIN_PASSWORD, or let the server write into its folder'); return ''; }
}
function admin({ log, online, restart }) { // answers GET and POST of ".../admin"
  const pass = secret(log), own = version(), hash = s => crypto.createHash('sha256').update(s).digest(); let waiting = 0, busy = false, wrong = 0;
  const send = (r, code, o) => { r.writeHead(code, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' }); r.end(JSON.stringify(o)); };
  const body = q => new Promise((ok, no) => { let s = ''; q.setEncoding('utf8'); q.on('data', d => { if ((s += d).length > 4096) { q.destroy(); no(new Error('zu lang')); } }); q.on('end', () => ok(s)); q.on('error', no); });
  async function post(q, r) {
    if (!pass) return send(r, 403, { error: 'Auf dem Server ist kein Admin-Passwort eingerichtet.' }); if (waiting >= 5) return send(r, 429, { error: 'Zu viele Versuche. Bitte kurz warten.' }); let m; try { m = JSON.parse(await body(q)); } catch { return send(r, 400, { error: 'Unlesbare Anfrage.' }); }
    waiting++; try { const wait = Math.min(1000 * 2 ** Math.min(wrong, 4), 10000); if (!m || typeof m.password !== 'string' || !crypto.timingSafeEqual(hash(m.password), hash(pass))) { wrong++; log('wrong admin password'); await new Promise(f => setTimeout(f, wait)); return send(r, 403, { error: 'Falsches Admin-Passwort.' }); } wrong = 0; } finally { waiting--; }
    if (busy) return send(r, 409, { error: 'Ein Update läuft schon.' }); busy = true; try {
      if (m.do === 'check') { const c = await check(); return send(r, 200, { version: own, latest: c.latest, size: c.size, newer: c.latest > own }); }
      if (m.do === 'update') { log('update started in the browser'); const v = await install(); log('version', v, 'installed, starting again'); send(r, 200, { installed: v }); setTimeout(restart, 400); return; } send(r, 400, { error: 'Unbekannte Anfrage.' });
    } catch (e) { log('update failed:', e.message); send(r, 500, { error: e.message }); } finally { busy = false; }
  }
  return (q, r) => { let n; try { n = new URL(q.url, 'http://x').pathname.split('/').pop(); } catch { return false; } if (n !== 'admin') return false; if (q.method === 'GET') send(r, 200, { version: own, started: STARTED, ready: !!pass, online: online() }); else if (q.method === 'POST') post(q, r).catch(() => { if (!r.headersSent) send(r, 500, { error: 'Fehler im Server.' }); }); else send(r, 405, { error: 'Unbekannte Anfrage.' }); return true; };
}
module.exports = { RESTART, admin, undo, version };
