// Fingerprint of the sources that server/traffic.wasm is built from. node tools/server_sum.js <traffic.src> [write] file...
// "make server" writes it, "make server-check" compares it, so a change of the traffic without a new traffic.wasm is noticed.
'use strict';
const fs = require('fs'), h = require('crypto').createHash('sha256'), [out, ...rest] = process.argv.slice(2), write = rest[0] === 'write';
for (const f of rest.slice(write ? 1 : 0)) h.update(fs.readFileSync(f)); const sum = h.digest('hex');
if (write) fs.writeFileSync(out, sum + '\n');
else if (fs.existsSync(out) && fs.readFileSync(out, 'utf8').trim() === sum) console.log('server: traffic.wasm is up to date');
else { console.log('server: traffic.wasm is older than the traffic of the game, run "make server"'); process.exitCode = 1; }
