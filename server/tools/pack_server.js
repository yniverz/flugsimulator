#!/usr/bin/env node
// Packs the server for the button "Server" on the radar page: one file with all others in it. node pack_server.js <version> <folder for the result>
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib'), DIR = path.join(__dirname, '..'), [v, out] = process.argv.slice(2);
if (!/^\d+$/.test(v || '') || !out) { console.log('node pack_server.js <version> <folder>'); process.exit(1); }
const SKIP = new Set(['tools', '.update', 'admin.txt', 'version.json', 'traffic.src']), files = {};
(function walk(d) { for (const e of fs.readdirSync(path.join(DIR, d), { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : 1)) { const n = d ? d + '/' + e.name : e.name; if (SKIP.has(n) || e.name.startsWith('.') || /\.karte(\.neu)?$|^__pycache__$/.test(e.name) || n === 'map/cache') continue; if (e.isDirectory()) walk(n); else files[n] = fs.readFileSync(path.join(DIR, n)).toString('base64'); } })('');
files['version.json'] = Buffer.from(JSON.stringify({ version: +v }) + '\n').toString('base64');
const b = zlib.gzipSync(JSON.stringify({ version: +v, files }), { level: 9 }); fs.writeFileSync(path.join(out, 'Flugsimulator-Server.json.gz'), b); console.log(`server ${v}: ${Object.keys(files).length} files, ${b.length} bytes`);
