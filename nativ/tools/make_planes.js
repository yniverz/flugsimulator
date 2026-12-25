// Writes the files of the Cessna and the A320 once from the untouched original: cockpits by recording every call, shapes from the formulas of aircraft.js and a320model.js.
// After that the text files are the source and may be edited by hand. Usage: node make_planes.js <workspace root> <out dir>
const patches = require('./patches.js'), fs = require('fs'), vm = require('vm'), Q0 = process.argv[2] + '/quellcode/', out = process.argv[3];
const html = fs.readFileSync(Q0 + 'index.html', 'utf8'), files = [...html.matchAll(/<script src="([^"]+)">/g)].map(m => m[1]).filter(f => !/main\.js|audio\.js/.test(f));
const g2d = () => new Proxy({ canvas: {} }, { get: (t, k) => k in t ? t[k] : () => ({ addColorStop() { } }), set: (t, k, v) => (t[k] = v, true) });
const ctx = { console, performance, window: {}, navigator: {}, document: { createElement: () => ({ getContext: g2d, style: {} }), getElementById: () => null }, Math, setTimeout }; ctx.globalThis = ctx; vm.createContext(ctx);
vm.runInContext(files.map(f => patches.apply(f.replace(/^.*\//, ''), fs.readFileSync(Q0 + f, 'utf8')).replace(/^'use strict';/, '')).join('\n;\n') + '\n;globalThis.__X={MB,Plate,LAMPS,buildCockpit172,buildCockpit320,V,Q,smooth,lerp,clamp};', ctx);
const { MB, Plate, LAMPS, buildCockpit172, buildCockpit320 } = ctx.__X; require('./record_cockpit.js')(MB, Plate); const rec = require('./record_cockpit.js');
const DEG = Math.PI / 180, lerp = (a, b, t) => a + (b - a) * t, clamp = (x, a, b) => Math.max(a, Math.min(b, x)), f = x => String(+(+x).toFixed(9)), R = (...a) => '  ' + a.map(f).join(' ');
const head = (t) => t.trim().split('\n').map(l => l.replace(/^ {4}/, '')).join('\n') + '\n';
// ---------------------------------------------------------------- Cessna 172
{ const o = [], P = (...a) => o.push(...a), wy = x => .985 + Math.abs(x) * Math.tan(1.73 * DEG), chord = x => Math.abs(x) < 2.55 ? 1.63 : lerp(1.63, 1.12, (Math.abs(x) - 2.55) / 2.95), S = x => [x, wy(x), -.47 + (1.63 - chord(x)) * .27, chord(x), .12, .02, 1.5 - 3 * Math.abs(x) / 5.5];
  const K = [[-2.20, -.02, .30, .22, .26, 2.6], [-2.12, -.02, .39, .29, .33, 2.8], [-1.90, -.02, .47, .355, .40, 3], [-1.50, -.02, .525, .40, .47, 3.1], [-1.06, -.02, .55, .435, .52, 3.2], [-.98, -.02, .555, .50, .53, 3.2], [-.40, -.02, .57, .935, .54, 3.6], [-.25, -.02, .57, .96, .54, 3.8], [.40, -.02, .57, .96, .54, 3.8], [1.15, 0, .53, .93, .50, 3.6], [1.35, .02, .50, .86, .47, 3.2], [2.15, .06, .37, .52, .37, 2.6], [2.6, .08, .315, .42, .31, 2.4], [3.6, .13, .20, .27, .22, 2.2], [4.6, .17, .105, .15, .13, 2.1], [5.15, .18, .055, .10, .09, 2], [5.3, .18, .02, .05, .04, 2]];
  P('part body', '# z, half width, top, bottom, height of the widest point, roundness (2 = ellipse)', 'hull H 0 seg=48 crease=.3 step=.09 soft=.05,-1.3,5 caps=1'); for (const k of K) P(R(k[0], k[2], k[1] + k[3], k[1] - k[4], k[1], k[5]));
  P('tube 4', R(.22, -.45, -1.55, .03), R(.24, -.60, -1.45, .03), '# distance from the centre, height, leading edge, chord, thickness, camber, twist', 'wing W', R(...S(0)), R(...S(2.55)), R(...S(5.5)), 'skin W -.57 .57 2 0 1 1', 'both', 'skin W .57 2.55 4 0 .70 1', 'skin W 2.55 5.18 6 0 .74 1', 'foils 1 0 1'); const T = [0, .04, .14, .32], tt = [.12, .105, .07, .02]; [5.18, 5.36, 5.46, 5.5].forEach((x, i) => { const s = S(x); s[2] += T[i] * s[3] * .5; s[3] *= 1 - T[i]; s[4] = tt[i]; P(R(...s)); });
  P('tube 1 seg=10 asp=2.3', R(.55, -.42, -.05, .032), R((.55 + 2.62) / 2, (-.42 + 1.03) / 2, (-.05 + .12) / 2, .032), R(2.62, 1.03, .12, .032), 'tube 1 asp=1.6', R(.42, -.50, .30, .042), R(.80, -.72, .31, .036), R(1.18, -1.06, .32, .03), 'tube 12/13', R(5.47, wy(5.5), .06, .03), R(5.55, wy(5.5), .07, .03), 'end');
  P('box 14 -1.95 1.0 -.485 .24 .09 .03', 'tube 4 seg=6', R(-3.6, wy(3.6) - .16, .05, .012), R(-3.6, wy(3.6) - .16, -.28, .012), 'tube 4 seg=6', R(-3.6, wy(3.6) - .16, .05, .012), R(-3.6, wy(3.6) - .03, .1, .012), 'tube 3 seg=5', R(0, 1.05, .9, .008), R(0, 1.34, 1.15, .008), 'tube 3 seg=5', R(.2, 1.05, .9, .008), R(.2, 1.3, 1.1, .008));
  P('wing T', R(0, .30, 4.30, 1.18, .09, 0, 0), R(1.7, .30, 4.55, .80, .09, 0, 0), 'skin T -1.70 1.70 6 0 .62 1', '# height, x, leading edge, chord, thickness, camber, twist', 'fin F', R(.22, 0, 3.98, 1.32, .085, 0, 0), R(1.64, 0, 4.86, .72, .085, 0, 0), 'skin F .22 1.64 5 0 .64 2', 'foils 2 0 1 upright=1', R(0, .22, 2.9, 1.6, .03), R(0, .52, 4.0, .5, .05), 'tube 12', R(0, 1.63, 5.2, .035), R(0, 1.72, 5.2, .035));
  P('both', 'part flap%', 'skin W .60 2.52 3 .705 1 1 nose=.05', 'part ail%', 'skin W 2.58 5.14 4 .745 1 1 nose=.05', 'end', 'part plug # dark filling inside the slots of the rudders', 'skin T -1.66 1.66 6 .56 .70 3 thin=.72', 'skin F .25 1.60 4 .58 .71 3 thin=.72', 'both', 'skin W 2.62 5.10 4 .68 .79 3 thin=.78', 'skin W .62 2.50 3 .64 .74 3 thin=.78', 'end', 'part elev', 'skin T -1.70 -.10 3 .63 1 1 nose=.06', 'skin T .10 1.70 3 .63 1 1 nose=.06', 'part rud', 'skin F .20 1.64 4 .65 1 2 nose=.06');
  P('part prop', 'lathe 2 seg=20 crease=.45 caps=1'); for (let i = 0; i <= 8; i++) { const k = i / 8; P(R(-2.22 - k * .30, .155 * Math.sqrt(1 - k * k * .995))); } P('prop 11 .952 -2.32 2', 'part disc', 'quad 20 uv=1', R(-.96, -.96, -2.33), R(.96, -.96, -2.33), R(.96, .96, -2.33), R(-.96, .96, -2.33));
  const fair = (y, z, w) => { P('rings 1 seg=16 floor=-.55'); for (let i = 0; i <= 12; i++) { const k = i / 12, r = Math.max(Math.pow(Math.sin(Math.min(k * 1.9, 1.57)), .7) * (k > .5 ? Math.cos((k - .5) * 2.9) : 1), .03); P(R(z - .30 + k * .78, w === .125 ? 1.27 : 0, y + .05, w * r, .19 * r)); } };
  P('part noseG', 'wheel 0 -1.12 -1.35 .18 .13'); fair(-1.08, -1.35, .11); P('tube 4 seg=10', R(0, -.45, -1.30, .035), R(0, -.92, -1.34, .035), 'part noseW', 'wheel 0 -1.12 -1.35 .18 .13', 'both', 'part gear%', 'wheel 1.27 -1.105 .32 .195 .15'); fair(-1.06, .32, .125); P('end');
  const ay = f(.985 + 3.8 * .0302 + .02), ck = rec.record(buildCockpit172, null, LAMPS);
  fs.writeFileSync(out + '/c172.flugzeug', fs.readFileSync(__dirname + '/head_c172.txt', 'utf8') + '\n[shape]\n' + o.join('\n') + `

[move]
move body
move plug
move flapL T 0 -.02 .12 flap R 0 1.02 .70 1 0 0 flap
move flapR T 0 -.02 .12 flap R 0 1.02 .70 1 0 0 flap
both
move ail% R 3.8 ${ay} .62 1 .03 0 ail% 17.5d
end
move elev R 0 .30 5.045 1 0 0 ele
move rud R 0 .9 5.02 0 1 .28 rud
move prop R 0 0 0 0 0 1 prop -1
move noseG T 0 1 0 comp0 T 0 -.05 0 one R 0 0 -1.33 0 1 0 steer1 -15d
move gearL T 0 1 0 comp1 T 0 -.06 0 one
move gearR T 0 1 0 comp2 T 0 -.06 0 one

[cockpit]
${ck}
curve taxi nose 0 -1 .5 1
move cabin
move yokeL T 0 0 .09 yokep R -.26 -.015 0 0 0 1 yoker -1.1
move yokeR T 0 0 .09 yokep R .26 -.015 0 0 0 1 yoker -1.1
move thr T 0 0 .03 one T 0 0 -.06 throttle
move mix T 0 0 .045 engoff
move carb
move flapLv T 0 -.0193333333333 0 flapstep
move trimW H trimW trim 9
move key H key key -1d
move ped
move mAlt H mAlt one -9d
move mBat H mBat one -9d
move rBcn H rBcn beacon 9d
move rLnd H rLnd land 9d
move rTax H rTax taxi 9d
move rNav H rNav nav 9d
move rStb H rStb strobe 9d
move rPit H rPit one 9d
`); }
// ---------------------------------------------------------------- Airbus A320
{ const o = [], P = (...a) => o.push(...a), wLe = x => -4.02 + (x - 1.98) * .522, wCh = x => x < 6.4 ? lerp(6.07, 3.84, (x - 1.98) / 4.42) : lerp(3.84, 1.5, (x - 6.4) / 10.65), wY = x => -1.12 + (x - 1.98) * .089, wS = x => [x, wY(x), wLe(x), wCh(x), lerp(.145, .105, clamp((x - 2) / 8, 0, 1)), .018, 2.6 - 3.4 * x / 17];
  const KA = [[-16.72, .03, -.34, -.40, -.37], [-16.66, .22, -.14, -.60, -.37], [-16.45, .47, .12, -.84, -.35], [-16.1, .74, .40, -1.06, -.32], [-15.6, 1.02, .70, -1.26, -.25], [-15.1, 1.24, .94, -1.40, -.17], [-14.75, 1.37, 1.12, -1.47, -.11], [-14.3, 1.51, 1.50, -1.54, -.03], [-13.8, 1.64, 1.84, -1.59, .06], [-13.2, 1.76, 2.11, -1.63, .16], [-12.4, 1.87, 2.31, -1.66, .27], [-11.4, 1.95, 2.42, -1.67, .36], [-10.2, 1.975, 2.47, -1.67, .40], [8.6, 1.975, 2.47, -1.67, .40], [10.2, 1.94, 2.47, -1.52, .46], [12, 1.80, 2.46, -1.12, .62], [14, 1.52, 2.43, -.52, .90], [16, 1.17, 2.37, .12, 1.20], [18, .76, 2.27, .80, 1.50], [19.6, .44, 2.16, 1.32, 1.73], [20.6, .24, 2.06, 1.62, 1.84], [20.85, .17, 2.0, 1.68, 1.84]];
  P('part body', '# z, half width, top, bottom, height of the widest point', 'hull H 30 seg=56 crease=.3 curve=cubic step=.16,.8,-12,8'); KA.forEach(k => P(R(...k))); P('tube 3 seg=12', R(0, 1.84, 20.80, .13), R(0, 1.85, 20.95, .13), '# belly fairing: name, material, z from, to, height, half width, half height', 'bulge B 31 -6.2 5.6 -1.12 2.12 .78 crease=.2', '# distance from the centre, height, leading edge, chord, thickness, camber, twist', 'wing W'); [1.6, 2, 6.4, 10, 17.05].forEach(x => P(R(...wS(x))));
  P('wing T', R(.3, 1.25 + .3 * .105, 14.9, 3.9, .10, 0, 0), R(6.22, 1.25 + 6.22 * .105, 18.55, 1.35, .10, 0, 0), 'fin F', R(2.1, 0, 11.9, 5.9, .105, 0, 0), R(8.3, 0, 17.35, 1.95, .105, 0, 0), 'both', 'skin W 1.6 6.4 5 .07 .74 31', 'skin W 6.4 13.0 7 .07 .74 31', 'skin W 13.0 16.3 4 .07 .73 31', 'skin W 16.3 17.05 1 0 1 31', '# sharklet: x, height, leading edge, chord, thickness, upright 0 to 1', 'wingtip 32');
  for (let i = 0; i <= 8; i++) { const k = i / 8, h = 2.45 * Math.pow(k, 1.25), x = 17.05 + .62 * Math.sin(Math.min(k * 2.4, 1) * 1.57) + k * .22; P(R(x, wY(17.05) + h, wLe(17.05) + .02 + k * k * 1.15 + k * .75, lerp(1.5, .52, Math.pow(k, .8)), .09, clamp(i / 4, 0, 1))); }
  P('loft 31 at=5.75,0,0 caps=3 crease=.7 # pylon'); for (let i = 0; i <= 10; i++) { const k = i / 10, z = lerp(-4.75, 1.6, k), top = z < -1.6 ? lerp(-.62, wY(5.75) + .06, clamp((z + 4.75) / 3.15, 0, 1)) : wY(5.75) - .02, bot = lerp(-1.0, -1.02, k), w = .17 * Math.sin(Math.PI * clamp(k * .96 + .03, 0, 1)) + .01; P(R(-w, bot, z, w, bot, z, w, top, z, 0, top + .05, z, -w, top, z)); }
  for (const x of [4.2, 7.9, 10.6]) { const z0 = wLe(x) + wCh(x) * .52; P(`rings 31 at=${f(x)},${f(wY(x) - .20)},0 seg=10 # flap track`); for (let i = 0; i <= 10; i++) { const k = i / 10, r = .19 * Math.pow(Math.sin(Math.PI * clamp(k, .01, .99)), .6); P(R(z0 + k * 2.5, 0, -.06 * k, r * .62, r)); } }
  P('tube 12/13', R(17.15, .30, 4.13, .07), R(17.32, .33, 4.20, .07), 'end', 'both', 'skin T .3 6.22 6 0 .70 31', 'end', 'skin F 2.1 8.3 8 0 .70 35', 'foils 30 0 1 upright=1', R(0, 2.2, 9.7, 5, .03), R(0, 2.95, 12.55, 1.5, .05)); for (const z of [-8.5, 3.2]) P('foils 1 0 1 upright=1', R(0, 2.44, z, .42, .12), R(0, 2.80, z + .22, .2, .1)); P('tube 12', R(0, 2.45, -.8, .09), R(0, 2.56, -.8, .09), 'tube 12', R(0, -1.9, -.3, .09), R(0, -2.0, -.3, .09));
  P('both', 'part fl1%', 'skin W 2.05 6.36 4 .715 1 31 nose=.05', 'hinge fl1% W 2.05 6.36 .72', 'part fl2%', 'skin W 6.44 12.95 6 .715 1 31 nose=.05', 'hinge fl2% W 6.44 12.95 .72', 'part ail%', 'skin W 13.05 16.26 4 .74 1 31 nose=.05', 'hinge ail% W 13.05 16.26 .74', 'part sl%', 'skin W 2.5 4.9 3 0 .125 34', 'skin W 6.55 16.2 8 0 .15 34', 'hinge sl% W 2.5 16.2 .10', 'part sp%', 'spoilers W .60 .73 36', '  3.1 6.2', '  6.6 8.6', '  8.66 10.6', '  10.66 12.7', 'hinge sp% W 3.1 12.7 .60 top=7.5', 'part el%', 'skin T .55 6.18 5 .71 1 31 nose=.06', 'hinge el% T .55 6.18 .715');
  const EZ = z => z < -2.58 ? -5.53 + (z + 5.70) * 1.0833 : -2.15 + (z + 2.58) * .9, L = (m, ...r) => { P(`lathe ${m} at=5.75,-1.72,0`); r.forEach(([z, q]) => P(R(EZ(z), q))); };
  P('part eng%'); L(4, [-5.60, .93], [-5.68, .96], [-5.70, 1.0], [-5.66, 1.05], [-5.50, 1.115]); L(33, [-5.50, 1.115], [-5.1, 1.18], [-4.4, 1.215], [-3.75, 1.21]); L(37, [-5.60, .93], [-5.3, .885], [-4.7, .875]); L(3, [-4.62, .875], [-4.55, .3]); L(4, [-2.9, .62], [-2.2, .60], [-1.5, .47], [-1.25, .42]); L(3, [-1.26, .42], [-1.7, .40]); L(4, [-1.9, .30], [-1.3, .24], [-.8, .06], [-.75, .005]); L(3, [-2.62, .96], [-2.95, .62]); P('part rev%'); L(33, [-3.74, 1.21], [-3.1, 1.13], [-2.58, 1.0]); L(3, [-2.58, 1.0], [-2.6, .96], [-3.6, 1.0]);
  P('part fan%', '# blades: radius, angle and z of the leading edge, angle and z of the trailing edge', 'fan 38 36', '  .27 0 -.10 .15 .06', '  .86 .10 -.04 .31 .10', 'lathe 39 seg=24 crease=.45', '  -.52 .004', '  -.44 .09', '  -.28 .19', '  -.08 .28', 'uvxy');
  P('part mg%', 'tube 1 seg=12', R(3.8, -.95, .95, .13), R(3.8, -2.95, 1, .13), 'tube 4 seg=12', R(3.8, -2.2, 1, .085), R(3.8, -3.08, 1, .085), 'tube 1', R(3.8, -1.9, 1, .06), R(2.3, -1.2, 1, .06), 'tube 4 seg=6', R(3.8, -2.5, 1.18, .035), R(3.8, -2.85, 1.32, .035), R(3.8, -3.0, 1.1, .035), 'tube 4 at=3.8,0,0', R(-.42, -3.08, 1, .08), R(.42, -3.08, 1, .08), 'box 31 4.24 -1.90 .92 .03 1.46 .86'); for (const y of [-1.45, -2.3]) P('tube 4 seg=6', R(3.8, y, .98, .025), R(4.23, y, .95, .025)); P('part mw%', 'wheel -.46 -3.08 1 .58 .42 at=3.8,0,0', 'wheel .46 -3.08 1 .58 .42 at=3.8,0,0', 'end');
  P('part plug # dark filling inside the slots of the rudders', 'skin F 2.62 8.20 6 .64 .77 3 thin=.74', 'both', 'skin T .60 6.12 5 .64 .77 3 thin=.74', 'skin W 13.1 16.2 4 .68 .79 3 thin=.78', 'end', 'part rud', 'skin F 2.55 8.25 6 .71 1 35 nose=.06', 'hinge rud F 2.55 8.25 .715');
  P('part ng', 'tube 1 seg=12', R(0, -1.3, -11.5, .10), R(0, -2.8, -11.64, .10), 'tube 4 seg=10', R(0, -2.4, -11.6, .065), R(0, -3.24, -11.64, .065), 'tube 1', R(0, -2.3, -11.6, .045), R(0, -1.6, -10.6, .045), 'box 14 0 -2.05 -11.78 .34 .16 .08', 'tube 4', R(-.3, -3.24, -11.64, .05), R(.3, -3.24, -11.64, .05), 'part nw', 'wheel -.25 -3.24 -11.64 .38 .22', 'wheel .25 -3.24 -11.64 .38 .22');
  P('both', '# gear doors follow the hull, dark bays sit just below it: x from, to, z from, to, distance, material, thickness', 'part dm%', 'door B .07 1.93 .12 1.95 .022 31 .05', 'part holeM%', 'door B .09 1.90 .16 1.91 .012 3 0', 'part dF%', 'door H .012 .46 -14.05 -11.95 .016 31 .03', 'part holeF%', 'door H 0 .44 -14.0 -11.95 .008 3 0', 'part dA%', 'door H .012 .40 -11.92 -10.95 .016 31 .03', 'part holeA%', 'door H 0 .38 -11.95 -10.98 .008 3 0', 'end');
  const fair = (x, z) => { const k = clamp((z + 6.2) / 11.8, .001, .999), r = Math.pow(Math.sin(Math.PI * k), .45), c = Math.pow(clamp(Math.abs(x) / (2.12 * r), 0, 1), 1 / .62); return -1.14 - Math.pow(Math.sqrt(Math.max(1 - c * c, 0)), .62) * .78 * r; };
  const hullAt = z => { const n = KA.length; let i = 0; while (i < n - 2 && z > KA[i + 1][0]) i++; const a = KA[Math.max(i - 1, 0)], b = KA[i], c = KA[i + 1], d = KA[Math.min(i + 2, n - 1)], h = c[0] - b[0], t = clamp((z - b[0]) / h, 0, 1), t2 = t * t, t3 = t2 * t, m = (p, q) => p * q <= 0 ? 0 : 2 * p * q / (p + q); return [1, 2, 3, 4].map(k => { const v = b[k], s = (c[k] - v) / h, m0 = i ? m((v - a[k]) / (b[0] - a[0]), s) : s, m1 = i < n - 2 ? m(s, (d[k] - c[k]) / (d[0] - c[0])) : s; return (2 * t3 - 3 * t2 + 1) * v + (t3 - 2 * t2 + t) * h * m0 + (3 * t2 - 2 * t3) * c[k] + (t3 - t2) * h * m1; }); }, nose = (x, z) => { const q = hullAt(z); return q[3] - (q[3] - q[2]) * Math.sqrt(Math.max(1 - (x / q[0]) ** 2, 0)); };
  const yM = f(fair(.07, 1) - .02), yF = f(nose(.46, -13) - .016), yA = f(nose(.40, -11.4) - .016), mg = 'T 0 1 0 comp% R 3.8 -.98 1 0 0 1 swing -88.5d', ng = 'T 0 1 0 comp0 R 0 -1.4 -11.5 1 0 0 swing 100d R 0 0 -11.6 0 1 0 steer -1';
  for (const k in LAMPS) delete LAMPS[k]; const ck = rec.record(buildCockpit320, 'mittel', LAMPS, [2640, 3380].map(a => `grille ${a + 150 * 1.45} ${3480 + 270 * 1.45} ${74 * 1.45}`).join('\n')), sw = (k, c = k) => `move s_${k} H s_${k} ${c} 22d`;
  fs.writeFileSync(out + '/a320.flugzeug', fs.readFileSync(__dirname + '/head_a320.txt', 'utf8') + '\n[shape]\n' + o.join('\n') + `

[move]
curve slat flapdeg 0 0 10 18 15 22 20 22 35 27
curve out flapdeg 0 0 20 1
curve droop flapdeg 1 0 1.0001 1
move body
move plug
both
move fl1% T 0 -.10 .62 out T 0 -.10 0 flap H fl1% flap
move fl2% T 0 -.10 .48 out T 0 -.10 0 flap H fl2% flap
move ail% H ail% ail% 22d H ail% droop 5d
move sl% T 0 -.42 -.75 slat 1d H sl% slat -.8d
move sp% H sp% brake -22d H sp% ground -48d H sp% rsp% -20d
move el% H el% ele
move eng%
move rev% T 0 0 .52 rev
move fan% T 5.75 -1.72 -4.468 one R 0 0 0 0 0 1 fan%
move dm% R .07 ${yM} 0 0 0 1 doors -84d
move holeM% ? doors .01
move dF% R .46 ${yF} 0 0 0 1 doors 86d
move holeF% ? doors .01
move dA% R .40 ${yA} 0 0 0 1 stay 84d
move holeA% ? stay .01
move mg% ! swing .999 ${mg}
move mw% ! swing .999 ${mg} R 3.8 -3.08 1 1 0 0 wheel% -1
end
move ng ! swing .999 ${ng}
move nw ! swing .999 ${ng} R 0 -3.24 -11.64 1 0 0 wheel0 -1
move rud H rud rud

[cockpit]
${ck}
# windscreen panes of the right side (corners: lower inner, lower outer, upper outer, upper inner), the left side is mirrored; rain runs down on them
pane .030 .985 -15.17 .915 .945 -14.985 .675 1.725 -14.43 .030 1.765 -14.525
pane 1.005 .940 -14.90 1.345 .940 -14.20 1.065 1.700 -13.985 .775 1.725 -14.345
pane 1.380 .945 -14.07 1.425 1.03 -13.56 1.165 1.625 -13.56 1.105 1.695 -13.865
wiper .09 -.035 1.36 .17 .80
move cabin
move stkL P stkL 0 0 1 stickx -.30 P stkL 1 0 0 sticky .28
move stkR
move tilL P tilL 0 1 0 tiller -1.2
move tilR P tilR 0 1 0 tiller -1.2
both
move lev% H lev% one 6d H lev% lever -.8d
move trim% H trim% trimi -38
move kMode% H kMode% ndmode -1d
move kRng% H kRng% one 95d H kRng% ndrange -38d
end
move sbLev V ped sbtravel V pedN armed .007
move flLev V ped flapstep .01437
move grLev V gear gearlv .021
move prk H prk park -90d
move mst0 P mst0 1 0 0 engsw 17d
move mst1 P mst1 1 0 0 engsw 17d
${[sw('strobe'), sw('beacon'), sw('wing'), sw('nav'), sw('rto'), sw('land'), sw('land2', 'land'), sw('nose'), sw('ice', 'one'), sw('dome'), sw('ann'), sw('belts'), sw('smoke')].join('\n')}
move s_emer
move wipR H wipR wipe 1.36
move wipL H wipL wipe 1.36
move kflood H kflood flood -1d
move kinteg H kinteg integ -1d
move kSpd H kSpd selspd -7.2d
move kHdg H kHdg selhdg -7.2d
move kAlt H kAlt selalt -15d
move kVs
move pedL
move pedR
`); }
