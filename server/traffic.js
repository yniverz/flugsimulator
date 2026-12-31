// The planes of the computer: flown here, on the server, all the time, also when nobody is connected.
// traffic.wasm is the traffic of the game itself (nativ/core/airtraffic.cpp) compiled to WebAssembly by "make server" in nativ/. heights.bin is the land, 512 x 512 cells, from "flugsimulator --heights".
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib');
const code = new WebAssembly.Module(fs.readFileSync(path.join(__dirname, 'traffic.wasm'))), land = zlib.gunzipSync(fs.readFileSync(path.join(__dirname, 'heights.bin')));
const TYPE = { c172: 0, a320: 1, b748: 2 }, typeOf = i => !i ? 0 : !i[2] && i[0] in TYPE ? TYPE[i[0]] : !i[3] ? 0 : i[4] > 55 ? 2 : 1; // an own plane counts as the built-in one that is most like it

function load(log) { // the few calls to the system that the program makes
  let x; const mem = () => new DataView(x.memory.buffer), no = () => 8; const wasi = {
    fd_write(fd, v, n, out) { const m = mem(); let s = '', all = 0; for (let i = 0; i < n; i++) { const p = m.getUint32(v + i * 8, true), l = m.getUint32(v + i * 8 + 4, true); s += Buffer.from(x.memory.buffer, p, l).toString(); all += l; } m.setUint32(out, all, true); if (s.trim()) log('traffic:', s.trim()); return 0; },
    random_get(p, n) { require('crypto').randomFillSync(new Uint8Array(x.memory.buffer, p, n)); return 0; }, clock_time_get(id, q, p) { mem().setBigUint64(p, process.hrtime.bigint(), true); return 0; }, proc_exit(c) { throw new Error('the program ended with ' + c); },
    environ_sizes_get(a, b) { mem().setUint32(a, 0, true); mem().setUint32(b, 0, true); return 0; }, environ_get: () => 0, args_sizes_get(a, b) { mem().setUint32(a, 0, true); mem().setUint32(b, 0, true); return 0; }, args_get: () => 0,
  };
  const imports = {}; for (const i of WebAssembly.Module.imports(code)) (imports[i.module] = imports[i.module] || {})[i.name] = wasi[i.name] || no;
  x = new WebAssembly.Instance(code, imports).exports; x._initialize(); new Uint8Array(x.memory.buffer, x.memory_grid(), land.length).set(land); x.begin(); return x;
}

module.exports.load = load;
module.exports.start = function traffic({ world, now, log }) {
  let x = load(log), last = now(), failed = 0; const known = new Map(); // player -> its last state, for a new start
  const settings = () => x.world(world.wind, world.wdir, world.turb, world.ai, Math.random() * 1e6); settings();
  // a mistake in there must not stop the server: it is written down and the planes start again
  const safe = f => (...a) => { try { return f(...a); } catch (e) { log('the traffic failed and starts again:', e.stack); if (Date.now() - failed < 10000) { x = null; log('twice in a short time: no planes of the computer any more until the server is restarted'); return null; } failed = Date.now(); x = load(log); settings(); return null; } }, run = f => { const g = safe(f); return (...a) => x ? g(...a) : null; };
  return {
    settings: run(settings), leave: run(id => x.leave(id)), hit: run(id => x.hit(id)),
    player: run((id, info, state) => { new Uint8Array(x.memory.buffer, x.memory_io(), state.length).set(state); x.player(id, typeOf(info), state.length, now()); }),
    step: run(() => { const t = now(), dt = Math.min((t - last) / 1000, 2); last = t; if (dt > 0) x.step(dt, t); }), // after a longer sleep of the machine the planes simply go on
    message: run(() => Buffer.from(new Uint8Array(x.memory.buffer, x.memory_io(), x.message(last)))), // message A; copied, because the memory is used again. With the time of the last step: that is when the planes were where the message says, and up to 33 ms later would be 8 m in fast flight, another number each time
  };
};
