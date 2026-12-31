// Unpacks the files of the weather service: GRIB2 with CCSDS compression (model) and HDF5 in a tar (radar). Only what these files need, checked against ecCodes and h5py.
'use strict';
const zlib = require('zlib');

// CCSDS 121.0-B, the lossless compression of GRIB template 5.42; unsigned samples with preprocessing
function aec(d, bits, J, rsi, flags, count) {
  if (bits < 1 || bits > 24 || !(flags & 8) || flags & 1) throw new Error(`packing with ${bits} bits and flags ${flags} is unknown`); const out = new Uint32Array(count), idl = flags & 16 && bits <= 4 ? bits <= 2 ? 1 : 2 : bits > 16 ? 5 : bits > 8 ? 4 : 3, last = (1 << idl) - 1, max = 2 ** bits - 1; let p = 0, w = 0, n = 0, o = 0; // w: the next n bits
  const get = k => { let v = 0; while (k > 0) { if (!n) { if (p >= d.length) throw new Error('packed data end too early'); w = d[p++]; n = 8; } const t = Math.min(k, n); v = v * (1 << t) + ((w >> (n - t)) & ((1 << t) - 1)); n -= t; k -= t; } return v; };
  const zeros = () => { let v = 0; for (;;) { if (!n) { if (p >= d.length) throw new Error('packed data end too early'); w = d[p++]; n = 8; } const m = w & ((1 << n) - 1); if (!m) { v += n; n = 0; continue; } const h = 31 - Math.clz32(m); v += n - 1 - h; n = h; return v; } };
  const S = new Uint32Array(J * rsi);
  while (o < count) { let b = 0, i = 0; while (b < rsi && o + i < count) {
      const ref = b ? 0 : 1, id = get(idl), to = (b + 1) * J;
      if (id === last) { while (i < to) S[i++] = get(bits); b++; continue; }
      if (id) { const k = id - 1, from = i + ref; if (ref) S[i++] = get(bits); for (let q = from; q < to; q++) S[q] = zeros(); if (k) for (let q = from; q < to; q++) S[q] = S[q] * 2 ** k + get(k); i = to; b++; continue; }
      const second = get(1); if (ref) S[i++] = get(bits);
      if (second) { let q = ref; while (q < J) { const m = zeros(), s = Math.floor((Math.sqrt(8 * m + 1) - 1) / 2), e = m - s * (s + 1) / 2; if (!(q & 1)) { S[i++] = s - e; q++; } S[i++] = e; q++; } b++; continue; }
      let z = zeros() + 1; if (z === 5) z = Math.min(rsi - b, 64 - b % 64); else if (z > 5) z--; const e = Math.min(rsi, b + z) * J; while (i < e) S[i++] = 0; b += z; }
    let x = S[0]; const m = Math.min(i, count - o); out[o] = x; for (let q = 1; q < m; q++) { const v = S[q], t = Math.min(x, max - x); x = v <= 2 * t ? v & 1 ? x - (v + 1) / 2 : x + v / 2 : t === x ? v : max - v; out[o + q] = x; } o += m; if (flags & 32) n = 0; }
  return out;
}
function grib(b) { // -> the values of the first message, NaN where there are none
  if (b.toString('latin1', 0, 4) !== 'GRIB' || b[7] !== 2) throw new Error('not a GRIB2 file'); let p = 16, R = 0, E = 0, D = 0, bits = 0, tpl = -1, nv = 0, n = 0, map = null, J = 0, rsi = 0, flags = 0, vals = null; const s16 = o => { const v = b.readUInt16BE(o); return v & 32768 ? -(v & 32767) : v; };
  while (b.toString('latin1', p, p + 4) !== '7777') { const l = b.readUInt32BE(p), s = b[p + 4]; if (l < 5 || p + l > b.length) throw new Error('GRIB file is cut off');
    if (s === 3) n = b.readUInt32BE(p + 6); else if (s === 5) { nv = b.readUInt32BE(p + 5); tpl = b.readUInt16BE(p + 9); R = b.readFloatBE(p + 11); E = s16(p + 15); D = s16(p + 17); bits = b[p + 19]; if (tpl === 42) { flags = b[p + 21]; J = b[p + 22]; rsi = b.readUInt16BE(p + 23); } else if (tpl) throw new Error('GRIB packing 5.' + tpl + ' is unknown'); }
    else if (s === 6) { if (b[p + 5] === 0) map = b.subarray(p + 6, p + l); else if (b[p + 5] !== 255) throw new Error('GRIB bitmap is unknown'); }
    else if (s === 7) { const d = b.subarray(p + 5, p + l), x = bits ? tpl === 42 ? aec(d, bits, J, rsi, flags, nv) : simple(d, bits, nv) : null, f = 2 ** E, q = 10 ** -D; vals = new Float32Array(nv); for (let i = 0; i < nv; i++) vals[i] = (R + (x ? x[i] : 0) * f) * q; break; } p += l; }
  if (!vals) throw new Error('GRIB file without values'); if (!map) return vals; const v = new Float32Array(n).fill(NaN); for (let i = 0, k = 0; i < n; i++) if (map[i >> 3] & (128 >> (i & 7))) v[i] = vals[k++]; return v;
}
function simple(d, bits, n) { const o = new Uint32Array(n); let w = 0, k = 0, p = 0; for (let i = 0; i < n; i++) { let v = 0, r = bits; while (r) { if (!k) { w = d[p++]; k = 8; } const t = Math.min(r, k); v = v * (1 << t) + ((w >> (k - t)) & ((1 << t) - 1)); k -= t; r -= t; } o[i] = v; } return o; }

function tar(b) { const o = []; for (let p = 0; p + 512 <= b.length && b[p];) { const n = parseInt(b.toString('latin1', p + 124, p + 136), 8), name = b.toString('latin1', p, p + 100).replace(/\0.*$/s, ''); if (!(n >= 0) || p + 512 + n > b.length) break; o.push({ name, data: b.subarray(p + 512, p + 512 + n) }); p += 512 + ((n + 511) & ~511); } return o; } // a file that was only loaded in part: what is complete
function radar(b) { // 1200 rows of 1100 values of 4 bytes, from north to south, in one compressed piece. Instead of reading the structure of HDF5 the piece is looked for by its size -> mm in 5 minutes, NaN: no radar there
  if (b.toString('latin1', 1, 4) !== 'HDF') throw new Error('not an HDF5 file'); const n = 1200 * 1100, want = n * 4; for (let p = b.indexOf(0x78); p >= 0; p = b.indexOf(0x78, p + 1)) { if (((b[p] << 8) | b[p + 1]) % 31 || b[p + 1] & 32) continue; let d; try { d = zlib.inflateSync(b.subarray(p), { maxOutputLength: want }); } catch { continue; } if (d.length !== want) continue; const v = new Float32Array(n); for (let i = 0; i < n; i++) { const q = d.readUInt32LE(i * 4); v[i] = q === 4294967295 ? NaN : q ? (q - 1) * .001 : 0; } return v; } throw new Error('no radar picture found');
}
module.exports = { grib, tar, radar };
