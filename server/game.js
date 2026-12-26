// Hands out the game for the browser at ".../spiel", the target of the button on the radar page: one file, built by "make web" in nativ/. The releases contain it as game.html; in a clone of the repository the one just built is used if there is no game.html.
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib'), crypto = require('crypto');
const FROM = process.env.FLUG_GAME ? [process.env.FLUG_GAME] /* only for tools/test_radar.js */ : [path.join(__dirname, 'game.html'), path.join(__dirname, '../nativ/build/web/Flugsimulator-Browser.html')], MARK = '<meta name="flug-server" content="">';
// Everything the page needs is inside it; it only talks to game servers, and the player may type in another one than this: ws for the game, http for the tiles of its map
const HEAD = { 'content-type': 'text/html; charset=utf-8', 'x-content-type-options': 'nosniff', 'referrer-policy': 'no-referrer', 'cache-control': 'no-cache', vary: 'accept-encoding', 'content-security-policy': "default-src 'none'; script-src 'unsafe-inline' 'wasm-unsafe-eval'; style-src 'unsafe-inline'; img-src data:; connect-src 'self' data: ws: wss: http: https:; base-uri 'none'; form-action 'none'; frame-ancestors 'self'" };

module.exports = function game({ log, join }) { // null: there is no game to hand out
  const f = FROM.find(p => fs.existsSync(p)); if (!f) { log('no game for the browser: game.html is missing'); return null; }
  const s = fs.readFileSync(f, 'utf8'); if (!s.includes(MARK)) { log('no game for the browser:', f, 'does not fit to this server'); return null; }
  const d = Buffer.from(s.replace(MARK, `<meta name="flug-server" content="."${join ? ' data-join' : ''}>`)), z = zlib.gzipSync(d, { level: 9 }), tag = '"' + crypto.createHash('sha1').update(d).digest('hex').slice(0, 16) + '"'; // ".": the game server has the address of the page, without its last part; data-join: connect at once
  return (q, r) => { // true: answered
    if (q.method !== 'GET' && q.method !== 'HEAD') return false; let n; try { n = new URL(q.url, 'http://x').pathname.split('/').pop(); } catch { return false; } if (n !== 'spiel') return false;
    const h = { ...HEAD, etag: tag }; if (q.headers['if-none-match'] === tag) { r.writeHead(304, h); r.end(); return true; }
    const zip = /\bgzip\b/.test(q.headers['accept-encoding'] || ''), b = zip ? z : d; if (zip) h['content-encoding'] = 'gzip'; h['content-length'] = b.length; r.writeHead(200, h); r.end(q.method === 'HEAD' ? undefined : b); return true;
  };
};
