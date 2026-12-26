// The real world: one file made by map/build_map.py, given out in small tiles over HTTP. The game asks for ".../map/<id>/<name of the tile>"; the id is made from the contents, so a tile never changes and may be kept.
// Tiles: n_<x>_<z> near (10.24 km), f_<x>_<z> far (81.92 km), v_<x>_<z> roads and houses (5.12 km), o overview, airports. Their contents are described in map/build_map.py.
'use strict';
const fs = require('fs'), zlib = require('zlib'), OPEN = { 'access-control-allow-origin': '*' }; // the game in the browser may come from another server or from the disk; tiles are public and the same for everybody
module.exports = function open(file, log) {
  const fd = fs.openSync(file, 'r'), read = (at, n) => { const b = Buffer.alloc(n); let k = 0; while (k < n) { const r = fs.readSync(fd, b, k, n - k, at + k); if (!r) throw new Error('the file is too short'); k += r; } return b; };
  const h = read(0, 24); if (h.toString('latin1', 0, 11) !== 'FLUGKARTE1\n') throw new Error('this is not a map file'); const info = JSON.parse(zlib.gunzipSync(read(Number(h.readBigUInt64LE(11)), h.readUInt32LE(19)))), tiles = new Map(Object.entries(info.tiles)); delete info.tiles;
  if (info.format !== 1) throw new Error('this map needs a newer server'); log(`map ${info.name}: ${tiles.size} tiles, ${(fs.fstatSync(fd).size / 1e6).toFixed(0)} MB, built ${info.built}`); const count = { tiles: 0, bytes: 0 };
  const text = key => { const t = tiles.get(key); return t ? zlib.inflateSync(read(...t)).toString('utf8') : ''; };
  return {
    info, count, text, tile: key => { const t = tiles.get(key); return t ? read(...t) : null; },
    http(q, r) {
      const m = /\/map\/([0-9a-f]{16})\/([a-z]+(?:_-?\d{1,4}_-?\d{1,4})?)$/.exec((q.url || '').split('?')[0]); if (!m || q.method !== 'GET') return false; const t = m[1] === info.id && tiles.get(m[2]);
      if (!t) { r.writeHead(404, { ...OPEN, 'content-type': 'text/plain', 'cache-control': 'no-store' }); r.end('no such tile\n'); return true; }
      const b = Buffer.allocUnsafe(t[1]); fs.read(fd, b, 0, t[1], t[0], (e, n) => { if (e || n !== t[1]) { r.writeHead(500, OPEN); return r.end(); } count.tiles++; count.bytes += n; r.writeHead(200, { ...OPEN, 'content-type': 'application/octet-stream', 'content-length': n, 'cache-control': 'public, max-age=31536000, immutable' }); r.end(b); }); return true;
    },
  };
};
