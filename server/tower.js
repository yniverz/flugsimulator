// The tower over the real world: who lands and starts when at an airfield, and times on the runway for the players. The planes of the computer in flights.js ask it before they use a runway; the invented world has its own (AirTraffic::tower).
// A slot is the time at which a player touches down or begins to roll. It is not a fixed appointment: who is ready earlier goes earlier when there is a gap, who is late gets a new time (three times, then it lapses).
// Runway by the wind at the airfield, distances by the wake of the plane in front, one runway for two that cross. Small airfields without a controller have only "Info": the same order, but nobody is cleared, the pilot decides.
'use strict';
const KT = .514444, NM = 1852, KIND = { NONE: 0, LAND: 1, START: 2 }, ST = { GIVEN: 0, CLEAR: 1, DONE: 2, GONE: 3 }; // ST as Slot::St in nativ/core/airtraffic.h
const SAY = { NONE: 0, TAXI: 1, HOLD: 2, LINEUP: 3, START: 4, APPROACH: 5, LAND: 6, AROUND: 7, CANCEL: 8 }; // what the controller says; texts in nativ/core/tower.cpp
const EARLY = 20, LATE_L = 75, LATE_S = 60, MOVES = 3, LINE = 25; // seconds: a start may be cleared this much before its time; a slot lapses this long after it; from leaving the holding point until it rolls
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, wrap = a => { a = (a + Math.PI) % (2 * Math.PI); return a < 0 ? a + Math.PI : a - Math.PI; };
const catOf = kg => kg >= 136000 ? 2 : kg > 7000 ? 1 : 0; // wake category of ICAO: light, medium, heavy

// Seconds from movement a to movement b behind it. Both: { R: { r, e }, land, cat, v: approach speed, jet }
// Wake, landing: ICAO Doc 4444 by time, medium behind heavy 2 minutes, light behind medium or heavy 3; heavy behind heavy 4 NM. Starting: light or medium behind heavy and light behind medium 2 minutes. Without wake the runway itself counts: the one in front has to be off it
function wake(a, b) { if (a.land !== b.land) return 0; if (a.land) return a.cat === 2 && b.cat === 2 ? 4 * NM / Math.max(b.v, 60) : a.cat > b.cat ? b.cat ? 120 : 180 : 0; return a.cat === 2 && b.cat === 2 ? 90 : a.cat > b.cat ? 120 : 0; }
const related = (r, q) => r === q || r.cross.includes(q) ? 2 : r.near.includes(q) ? 1 : 0; // 2: one runway for the tower; 1: parallel and closer than 760 m, only the wake counts
function gap(a, b) {
  const k = related(a.R.r, b.R.r); if (!k) return 0; if (k === 1) return wake(a, b);
  const t = a.land ? b.land ? 85 + (a.jet !== b.jet ? 45 : 0) : a.jet ? 70 : 80 : b.land ? a.jet ? 80 : 65 : a.jet ? 65 : 50; return Math.max(t, wake(a, b), a.R.r === b.R.r && a.R.e !== b.R.e ? 150 : 0); // against each other: the first has to be far away
}
function prepare(F) { // parallel runways whose wakes reach each other
  for (const a of F) for (const r of a.runs) r.near = a.runs.filter(q => { if (q === r || r.cross.includes(q)) return false; const d = Math.abs(wrap(q.h - r.h)); if (Math.min(d, Math.PI - d) > .26) return false; const mx = (q.p[0][0] + q.p[1][0] - r.p[0][0] - r.p[1][0]) / 2, mz = (q.p[0][1] + q.p[1][1] - r.p[0][1] - r.p[1][1]) / 2; return Math.abs(mx * Math.cos(r.h) + mz * Math.sin(r.h)) < 760; });
}

module.exports = function tower({ F, P, bots, players, clients, now, ends, uv, way, coming, windAt, rules, gateOf }) {
  prepare(F); const by = new Map(F.map(a => [a.id, a])), slots = new Map(), told = new Map(), lists = new Map(); // slots: player -> slot; lists: airfield -> its movements, made anew twice a second
  const catT = T => T.size > 60 ? 2 : T.jet ? 1 : 0, live = s => s.st <= ST.CLEAR, sec = t => (t - now()) / 1000;
  const moveOf = (b, R, land, at, st) => ({ id: b.id, name: b.call + ' · ' + b.T.code.toUpperCase(), R, land, at, st, cat: catT(b.T), v: b.T.vApp, jet: b.T.jet }), mine = s => ({ id: 1000 + s.who, name: s.name, R: s.R, land: s.land, at: s.at, st: s.st === ST.CLEAR ? 2 : 1, cat: s.cat, v: s.v, jet: s.jet, slot: s });
  // ---------------------------------------------------------------- how long it takes
  function eta(b) { // seconds until a plane of the computer touches down, with the speeds of ROUTE and FINAL in flights.js
    const T = b.T, slow = d => d / T.vApp + (T.jet && d > 9000 ? (d - 9000) / T.vApp * (1 / 1.3 - 1) : 0); if (b.ph === P.FINAL) return slow(Math.max(-uv(b.R, b.x, b.z)[0], 0) + 250);
    let d = 0, x = b.x, z = b.z; for (const w of b.wp) { d += Math.hypot(w[0] - x, w[1] - z); x = w[0]; z = w[1]; } const g = gateOf(b) + (T.jet ? 0 : 1500), top = b.R.r.e[b.R.e] + g * .0524; let t = slow(g + 250);
    for (let k = 0; k < d; k += 1000) { const l = Math.min(1000, d - k), y = Math.min(b.alt, top + k * (T.jet ? .045 : .05)); t += l / (k < (T.jet ? 16000 : 5000) ? T.vApp * (T.jet ? 1.45 : 1.25) : y > 3000 ? T.vClimb + (T.vCruise - T.vClimb) * clamp((y - 3000) / 6000, 0, 1) : T.vClimb); } return t;
  }
  function rollIn(b, a) { // seconds until a plane of the computer begins to roll, if nobody is in the way
    const T = b.T, taxi = m => Math.max(m, 0) / T.taxi * 1.2; switch (b.ph) {
      case P.LINEUP: return Math.max(b.path.len - b.s, 0) / (T.taxi * .8) + 4; case P.TAKEOFF: return b.t; case P.HOLD: return LINE; case P.TAXIOUT: return taxi(b.path.len - b.s - b.hold_) + Math.max(b.wait || 0, 0) + LINE;
      case P.PUSH: { let l = 0; for (let i = 1; i < b.after.length; i++) l += Math.hypot(b.after[i][0] - b.after[i - 1][0], b.after[i][1] - b.after[i - 1][1]); return (b.path.len - b.s) / 1.5 + 25 + taxi(l) + LINE; } default: return Math.max(b.t, 0) + (T.jet ? 75 : 0) + [100, 200, 420][a.size] + LINE;
    }
  }
  const lined = (R, p, most) => { const [u, v] = uv(R, p.x, p.z); return u < 0 && u > -most && Math.abs(v) < 150 - u * .2 && Math.abs(wrap(p.h - R.h)) < .7; }; // on the way in to this end
  const onStrip = (a, p, m = 3) => p.air ? null : a.runs.find(r => { const [u, v] = uv({ r, e: 0, h: r.h }, p.x, p.z); return u > -30 && u < r.len + 30 && Math.abs(v) < r.w / 2 + m; }) || null;
  function reach(s, p) { // seconds a player needs to the runway
    if (!s.land) { if (onStrip(s.a, p) === s.R.r) { const left = s.R.r.len - uv(s.R, p.x, p.z)[0]; return left > s.need * .8 ? 0 : 60; } const [u, v] = uv(s.R, p.x, p.z); if (Math.abs(v) < 160 && u > -150 && u < 600) return (Math.abs(v) + Math.max(u - Math.max(s.R.r.len - s.need, 60), 0)) / (s.jet ? 8 : 6) + (s.jet ? 10 : 8); /* close to its beginning already */ if (!s.route || Math.hypot(s.route.x - p.x, s.route.z - p.z) > 60) s.route = { x: p.x, z: p.z, d: taxi(s, p) }; return Math.max(s.route.d - Math.hypot(s.route.x - p.x, s.route.z - p.z), 0) / (s.jet ? 8 : 6) + 10; }
    const [u, v] = uv(s.R, p.x, p.z), V = clamp(p.v, s.v, s.v * 1.5), down = Math.max(p.y - s.a.elev - 900, 0) / (s.jet ? 9 : 4.5); if (lined(s.R, p, 40000)) return Math.max(-u / V, down); const g = s.jet ? 9000 : 2500, d = Math.hypot(u + g, v), far = Math.max(d - 40000, 0); return Math.max((d - far + g) / V + far / Math.max(p.v, V) + (u > -g ? 45 : 15), down);
  }
  function taxi(s, p) { // metres along the taxiways to the beginning of the runway
    const { a, R } = s, k = a.runs.indexOf(R.r), start = R.e ? R.r.len : 0; let n0 = -1, d0 = 1e9; for (const [i, n] of a.N.entries()) { const d = Math.hypot(n.x - p.x, n.z - p.z); if (d < d0) { d0 = d; n0 = i; } } const straight = Math.hypot(R.r.p[R.e][0] - p.x, R.r.p[R.e][1] - p.z) * 1.3; if (n0 < 0 || d0 > 400) return straight;
    let best = 1e9; for (const n of a.N) if (n.r === k) best = Math.min(best, Math.abs(n.u - start)); const l = way(a, n0, n => a.N[n].r === k && Math.abs(a.N[n].u - start) <= best + 60, 5); if (!l) return straight; let d = d0; for (let i = 1; i < l.length; i++) d += Math.hypot(a.N[l[i]].x - a.N[l[i - 1]].x, a.N[l[i]].z - a.N[l[i - 1]].z); return d;
  }
  // ---------------------------------------------------------------- the order at one airfield
  function place(l, x, t) { // the first free time from t on
    for (let n = 0; n < 200; n++) { let c = 0; for (const m of l) { if (m.id === x.id) continue; const at = m.st === 2 ? m.at : Math.max(m.at, now()), g = gap(m, x) * 1000, h = gap(x, m) * 1000; if (g + h && t < at + g && t > at - h) c = Math.max(c, at + g + 500); } if (!c) return t; t = c; } return t;
  }
  function order(a) {
    const l = [], w = [], t = now(), wish = (b, R, land, s) => w.push({ m: moveOf(b, R, land, 0, 0), s, wait: s < 60 });
    for (const s of slots.values()) if (s.a === a && live(s)) l.push(mine(s));
    for (const b of bots.values()) { const R = b.R; if (!R || b.ph === P.CRUISE) { if (b.ph !== P.PARK) continue; } if (b.ph === P.PARK) { if (b.at === a.i && b.t < 240 && (b.T.jet || b.laps > 0 || b.left > 0 || b.leaves)) { const E = ends(a, b.T, true)[0]; if (E) wish(b, E, false, rollIn(b, a)); } continue; }
      if (R.r.field !== a) continue; switch (b.ph) { case P.FINAL: l.push(moveOf(b, R, true, t + eta(b) * 1000, 2)); break; case P.ROLLOUT: case P.TAXIIN: l.push({ ...moveOf(b, R, true, R.r.last, 2), past: true }); break; case P.LINEUP: case P.TAKEOFF: l.push(moveOf(b, R, false, t + rollIn(b, a) * 1000, 2)); break; case P.CLIMB: if (b.R0 === R) l.push({ ...moveOf(b, R, false, R.r.lastDep - 35000, 2), past: true }); break; case P.PUSH: case P.TAXIOUT: case P.HOLD: wish(b, R, false, rollIn(b, a)); break; case P.ROUTE: if (b.to === a.i && !b.out) wish(b, R, true, eta(b)); break; } }
    w.sort((p, q) => p.s - q.s); for (const wait of [true, false]) for (const q of w) if (q.wait === wait) { q.m.at = place(l, q.m, t + Math.max(q.s, 15) * 1000); l.push(q.m); }
    for (const m of l) if (m.id < 1000 && !m.past) { const k = m.id * 4 + (m.land ? 1 : 0), o = told.get(k); if (o && t - o.t < 3000 && Math.abs(o.at - m.at) < Math.max(12000, (m.at - t) * .12)) m.at = o.at; told.set(k, { at: m.at, t }); m.wait = !m.st && m.at - t < 12000; } // a time once told runs down and is only corrected when it is clearly wrong
    return l.sort((p, q) => p.at - q.at);
  }
  // ---------------------------------------------------------------- what the planes of the computer ask
  const held = (R, land, at, T) => { const x = { R, land, cat: catT(T), v: T.vApp, jet: T.jet }; for (const s of slots.values()) if (live(s) && s.R.r.field === R.r.field) { const m = mine(s), t = Math.max(s.at, now()), g = gap(m, x) * 1000, h = gap(x, m) * 1000; if (g + h && at < t + g && at > t - h) return true; } return false; }; // is the runway kept free for a player then?
  const given = r => { for (const s of slots.values()) if (!s.land && live(s) && (s.say === SAY.START || s.say === SAY.LINEUP) && (s.R.r === r || s.R.r.cross.includes(r))) return true; return false; }; // a player was sent onto it
  const apart = (R, T) => { const x = { R, land: false, cat: T.cat ?? catT(T), v: T.vApp, jet: T.jet }; for (const q of R.r.near) { for (const b of bots.values()) if (b.R && b.R.r === q && (b.ph === P.LINEUP || b.ph === P.TAKEOFF) && wake({ land: false, cat: catT(b.T) }, x)) return false; for (const s of slots.values()) if (!s.land && s.R.r === q && s.st === ST.CLEAR && wake(s, x)) return false; } /* a heavier one is just rolling beside it */ for (const q of R.r.field.runs) { const d = q.dep; if (d && now() - d.at < gap({ ...d, R: { r: q, e: d.e }, land: false }, x) * 1000) return false; } return true; }, left = (R, T) => { R.r.dep = { at: now() - 30000 /* when it began to roll */, e: R.e, cat: T.cat ?? catT(T), jet: T.jet }; }; // far enough behind the last start, on this runway and on those beside it
  const behind = (R, d, b) => { for (const p of players.values()) if (p.air) { for (const r of R.r.cross) for (const e of [0, 1]) { const Q = { r, e, h: r.h + e * Math.PI }; if (!lined(Q, p, 6000)) continue; const s = d / Math.max(b.v, 20) + uv(Q, p.x, p.z)[0] / Math.max(p.v, 20); if (s > 0 && s < 35) return true; } for (const r of [R.r, ...R.r.near]) { const Q = { r, e: 0, h: r.h }; if (Math.abs(wrap(r.h - R.h)) > 1.5) { Q.e = 1; Q.h += Math.PI; } if (!lined(Q, p, 6000)) continue; const s = slots.get(p.id), x = { R, land: true, cat: catT(b.T), v: b.T.vApp }, w = r === R.r || wake({ land: true, cat: s ? s.cat : p.size > 60 ? 2 : p.size > 25 ? 1 : 0 }, x), q = -uv(Q, p.x, p.z)[0]; if (w && q < d && d - q < b.v * (r === R.r ? 35 : 70)) return true; } } return false; }; // a player on the same final, on that of a crossing runway, or a heavier one on that beside it, is too close in front
  // ---------------------------------------------------------------- the players
  const empty = (R, who) => { for (const r of [R.r, ...R.r.cross]) { if (r.busy) return false; for (const p of players.values()) if (p.id !== who && onStrip(r.field, p, 10) === r) return false; for (const s of slots.values()) if (s.who !== who && live(s) && !s.land && (s.say === SAY.START || s.say === SAY.LINEUP) && s.R.r === r) return false; } return true; };
  const wind = (a, R) => { const [x, z] = windAt(a); return -(x * Math.sin(R.h) - z * Math.cos(R.h)); }, both = a => a.runs.flatMap(r => [0, 1].map(e => ({ r, e, h: r.h + e * Math.PI }))); // m/s from the front
  function used(a, T, start) { const E = ends(a, T, start); if (E.length) return E; const most = Math.max(...a.runs.map(r => r.len)); return both(a).filter(R => R.r.len === most).sort((x, y) => wind(a, y) - wind(a, x)).slice(0, 1); } // too short everywhere: the longest, the pilot has to know
  function runway(a, p, q, land, l) { // the one a player gets
    const T = { need: q.need, jet: q.jet, size: p.size, vApp: q.v }, on = onStrip(a, p), all = both(a); if (!land && on) return all.find(R => R.r === on && Math.abs(wrap(p.h - R.h)) <= Math.PI / 2) || all[0]; // stands on it already
    const E = used(a, T, !land), fine = R => { const u = rules(a)[R.r.n[R.e]]; return R.r.len >= q.need * .9 && (R.r.surf || !q.jet) && !(u && (land || u !== 'start')) && wind(a, R) > -5 * KT && Math.abs(wrap(R.h - E[0].h)) < 1.75; }; // not in use, but possible: up to 5 kt from behind, never against the others
    const wish = all.find(R => fine(R) && (land && lined(R, p, 14000))) || all.find(R => fine(R) && R.r.n[R.e] === q.wish); if (wish) return wish;
    let best = null, b = Infinity; for (const R of E) { const t = land ? place(l, { id: -1, R, land, cat: q.cat, v: q.v, jet: q.jet }, now()) : taxi({ a, R }, p); if (t < b) { b = t; best = R; } } return best;
  }
  const again = (s, l, need) => { s.at = place(l, mine(s), now() + Math.max(need * 1.08 + (s.land ? 10 : 20), 30) * 1000); s.due = s.at; s.st = ST.GIVEN; };
  function request(c, p, l) {
    const q = c.tower, a = by.get(q.at), land = q.kind === KIND.LAND; if (!a || land === !p.air || land && Math.hypot(a.x - p.x, a.z - p.z) > 150000) return; if (!land && Math.min(...a.runs.map(r => Math.hypot((r.p[0][0] + r.p[1][0]) / 2 - p.x, (r.p[0][1] + r.p[1][1]) / 2 - p.z) - r.len / 2)) > 4000) return;
    const s = { who: c.id, name: c.name, seq: q.seq, a, land, R: runway(a, p, q, land, l), at: 0, st: ST.GIVEN, say: SAY.NONE, cat: q.cat, v: q.v, jet: q.jet, need: q.need, moves: 0, nr: 1, ahead: '', wrong: '', left: 0, seen: now() }; s.left = reach(s, p); again(s, l, s.left); slots.set(c.id, s); serve(s, p, l);
  }
  function serve(s, p, l) { // one step for the slot of a player
    const t = now(), a = s.a, on = onStrip(a, p), need = s.left = reach(s, p), late = (t - s.at) / 1000, x = mine(s), free = empty(s.R, s.who), info = !a.size; if (on) s.on = on;
    if (s.left > 200 && !on && t > (s.look || 0)) { s.look = t + 10000; if (!ends(a, { need: s.need, jet: s.jet, size: 0, vApp: s.v }, !s.land).some(E => Math.abs(wrap(E.h - s.R.h)) < 1.75)) { const R = runway(a, p, s, s.land, l); if (R.h !== s.R.h) { s.R = R; s.route = null; s.left = reach(s, p); again(s, l, s.left); return; } } } // the wind has turned while there is time: another runway
    const before = l.filter(m => m.id !== x.id && !m.past && m.at < s.at && related(m.R.r, s.R.r) === 2 && (m.st || m.land === s.land)), same = before.filter(m => m.land === s.land); s.nr = same.length + 1; s.ahead = same.length ? same[same.length - 1].name : '';
    s.wake = l.some(m => m.id !== x.id && m.at < Math.max(s.at, t) && Math.max(s.at, t) - m.at < 240000 && m.land === s.land && m.cat > s.cat && related(m.R.r, s.R.r)) ? 1 : 0; const lapse = () => { if (s.moves < MOVES) { s.moves++; again(s, l, need); s.say = SAY.NONE; } else s.st = ST.GONE; }, first = !before.some(m => m.st === 2);
    if (s.land) {
      const [u] = uv(s.R, p.x, p.z), final = lined(s.R, p, 14000); if (!p.air && (on || Math.min(...a.runs.map(r => Math.abs(uv({ r, e: 0, h: r.h }, p.x, p.z)[1]) + Math.max(0, -uv({ r, e: 0, h: r.h }, p.x, p.z)[0], uv({ r, e: 0, h: r.h }, p.x, p.z)[0] - r.len))) < 700)) { s.st = ST.DONE; if (on && on !== s.R.r) s.wrong = on.n[Math.abs(wrap(p.h - on.h)) < Math.PI / 2 ? 0 : 1]; if (on) on.last = t; return; }
      if (final && s.st === ST.GIVEN && s.say !== SAY.AROUND) { const n = place(l.filter(m => m.st === 2 || m.st && m.land), x, t + need * 1000); if (Math.abs(n - s.at) > 4000 && (n < s.at || late + need > 20 && need < 150)) s.at = n; } // on final approach the place in the air counts, not the time agreed on before
      if (s.say === SAY.AROUND) { if (t - s.around < 25000) return; s.say = SAY.NONE; } const away = () => { s.around = t; again(s, l, s.jet ? 420 : 240); s.say = SAY.AROUND; }; // somebody is on the runway, or will be
      if (late > LATE_L && !(final && need < 90)) return lapse(); const alone = need < 40 && !l.some(m => m.id !== x.id && !m.past && m.st === 2 && related(m.R.r, s.R.r) === 2 && Math.abs(m.at - t - need * 1000) < 45000), clear = free && (final && alone || first && need < (final ? 120 : 45) && late > -90); if (!clear && final && !info && need < 14 && p.y - s.R.r.e[s.R.e] < 150) return away(); s.st = clear ? ST.CLEAR : ST.GIVEN; s.say = clear ? SAY.LAND : SAY.APPROACH; return;
    }
    if (p.air) { s.st = ST.DONE; if (s.on && s.on !== s.R.r) s.wrong = s.on.n[0] + '/' + s.on.n[1]; left({ r: s.on || s.R.r, e: s.R.e }, { cat: s.cat, jet: s.jet }); return; }
    const inn = coming(s.R, 0, s.who), rolling = on === s.R.r && p.v > 12, ready = need < 25; if (rolling && s.st === ST.CLEAR) return; s.idle = p.v >= 2 ? 0 : (s.idle || 0) + (s.st === ST.CLEAR || s.say === SAY.LINEUP && on !== s.R.r ? .5 : 0); if (s.idle > LATE_S) { s.st = ST.GONE; return; } /* may go and does not: the others want to */ if (s.st === ST.GIVEN && ready) { const n = place(l, x, t + (on ? 5000 : 15000)); if (n < s.at - 4000) s.at = s.due = n; } // is ready earlier
    if ((s.st === ST.CLEAR || s.say === SAY.LINEUP) && inn < 35 && !info) { again(s, l, 60); s.say = SAY.CANCEL; s.around = t; return; } if (s.say === SAY.CANCEL && t - s.around < 10000) return; if (late > LATE_S && !ready) return lapse(); const lined_ = s.say === SAY.LINEUP; /* once told it stands, until it is taken back */ s.ready = ready; if (late > 20 && ready && s.st !== ST.CLEAR && !lined_) s.at = place(l.filter(m => m.st === 2 || m.st && (!m.slot || m.land || m.slot.due < s.due)), x, t + 5000); /* stands ready and has to wait for others: that costs nothing. Behind those in the air, but in front of starts that were due later */
    const turn = lined_ || ![...slots.values()].some(o => o !== s && !o.land && live(o) && o.ready && o.due < s.due && o.at < t + 10000 && related(o.R.r, s.R.r) === 2), ok = turn && free && inn > 65 && apart(s.R, s), go = late > -EARLY && ready && ok && first; if (go) { s.st = ST.CLEAR; s.say = SAY.START; } else { s.st = ST.GIVEN; s.say = lined_ ? SAY.LINEUP : !ready && on !== s.R.r ? SAY.TAXI : late > -75 && turn && free && first && inn > 95 ? SAY.LINEUP : SAY.HOLD; }
  }
  let next = 0; function step() { // called by flights.js in every step, works twice a second
    const t = now(); if (t < next) return; next = t + 500; lists.clear(); if (told.size > 600) for (const [k, o] of told) if (t - o.t > 5000) told.delete(k); const list = a => { let l = lists.get(a); if (!l) lists.set(a, l = order(a)); return l; };
    for (const s of [...slots.values()]) { const c = clients.get(s.who), q = c && c.tower; if (!q || !q.kind || q.seq !== s.seq || q.at !== s.a.id) slots.delete(s.who); } // given back, or the player has left
    for (const s of slots.values()) if (live(s)) { const p = players.get(s.who); if (!p) { if (t - s.seen > 15000) s.st = ST.GONE; continue; } s.seen = t; /* a connection that stumbles does not cost the slot */ const l = list(s.a); serve(s, p, l); const m = l.find(m => m.id === 1000 + s.who); if (m) { m.at = s.at; m.st = s.st === ST.CLEAR ? 2 : 1; if (!live(s)) l.splice(l.indexOf(m), 1); else l.sort((x, y) => x.at - y.at); } }
    for (const c of clients.values()) if (c.tower && c.tower.kind && !slots.has(c.id)) { const p = players.get(c.id), a = by.get(c.tower.at); if (p && a) { request(c, p, list(a)); lists.delete(a); } }
    for (const c of clients.values()) if (c.tower && by.has(c.tower.view)) c.text('Z', ...message(c, by.get(c.tower.view), list));
  }
  // Z to a game: airfield, 1 if it has a tower, wind from and in kt, runways in use for landing and starting, a runway the player blocks; the slot: airfield, number, landing, state, seconds, runway, what is said, place in the order, who is in front, seconds to the runway, how often it was moved, another runway that was used, 1: in the wake of a heavier plane; then a line for each movement: who, state, landing, waits, seconds, runway, name
  function message(c, a, list) {
    const [wx, wz] = windAt(a), jet = a.size > 0 && a.runs.some(r => r.surf && r.len > 1500), T = { need: jet ? 1750 : 450, jet: jet ? 1 : 0, size: 10 }, names = start => [...new Set(used(a, T, start).map(E => E.r.n[E.e]))].sort().join(', '), s = slots.get(c.id), p = players.get(c.id), on = p && a.size ? onStrip(a, p) : null, n = v => v.toFixed(1), name = R => R.r.n[R.e];
    const mayBe = s && s.a === a && on === s.R.r && (s.st === ST.CLEAR || s.say === SAY.LINEUP), warn = on && !mayBe && p.v < 40 && coming({ r: on, e: 0 }, 0, c.id) < 60 ? on.n.join('/') : '';
    return [a.id, a.size ? 1 : 0, Math.round(((Math.atan2(-wx, wz) * 180 / Math.PI + 360) % 360) / 10) * 10 || 360, Math.round(Math.hypot(wx, wz) / KT), names(false), names(true), warn, s ? [s.a.id, s.seq, s.land ? 1 : 0, s.st, n(sec(s.at)), name(s.R), s.say, s.nr, s.ahead, Math.round(s.left), s.moves, s.wrong, s.wake || 0].join('\t') : '', ...list(a).filter(m => !m.past).slice(0, 7).map(m => [m.id, m.st, m.land ? 1 : 0, m.wait ? 1 : 0, n(sec(m.at)), name(m.R), m.name].join('\t'))];
  }
  function ask(c, text) { // Z from a game: airfield whose list is wanted; kind of slot, number of the request, airfield for it, runway wished for, runway length in m, greatest weight in kg, approach speed in m/s
    const f = text.split('\n'), num = (s, a, b, d) => { const v = parseFloat(s); return v >= a && v <= b ? v : d; }, jet = c.info && c.info[3] ? 1 : 0; if (!f[0] && !+f[1]) { c.tower = null; return; } const kg = num(f[6], 100, 7e5, jet ? 70000 : 1100), wish = /^\d{1,2}[LRCG]?$/.test(f[4] || '') ? f[4] : '';
    c.tower = { view: String(f[0]).slice(0, 12), kind: Math.round(num(f[1], 0, 2, 0)), seq: Math.round(num(f[2], 0, 255, 0)), at: String(f[3] || '').slice(0, 12), wish, need: num(f[5], 150, 3600, jet ? 1750 : 450), cat: catOf(kg), v: num(f[7], 15, 110, jet ? 71 : 34), jet };
  }
  return { step, ask, held, given, behind, apart, left, gap, slots, order, eta };
};
Object.assign(module.exports, { gap, wake, related, catOf, ST, SAY, KIND, prepare });
