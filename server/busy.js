// How much goes on at the airfields of the real world: for each ICAO code thousands of airliner movements (starts and landings) in a year, and of light planes. flights.js shares out the planes of the computer by it. Not in the map file, so numbers can change without building the map again.
// Airliners: all movements of 2025 (2024 at EDDP, EDDV, LFSB, ELLX) as in the English Wikipedia, read in December 2026, where nearly all of them are airliners.
// At the smaller airports (marked ~) these numbers hold many light planes, so airliners are estimated there from the passengers of 2025, 70 to 150 in each plane, and the rest is light (all movements there from 2022 to 2025, the newest that was given). Light planes without a source are guesses too.
'use strict';
const BUSY = {
  EDDF: [460, 0], EDDM: [337, 0], EDDB: [193, 0], EDDL: [160, 0], EDDH: [127, 0], EDDK: [116, 0], EDDS: [96, 2], EDDP: [77, 0], EDDV: [62, 3], EDDN: [45, 8] /* ~ */,
  EDJA: [25, 8] /* ~ */, EDLW: [22, 14] /* ~ */, EDDW: [18, 10] /* ~ */, EDFH: [17, 0] /* ~ */, EDSB: [16, 30] /* ~ */, EDLV: [15, 0], EDDG: [11, 27] /* ~ */, EDDC: [10, 10] /* ~ */, EDLP: [5.5, 31] /* ~ */, EDDR: [4.5, 2] /* ~ */, EDNY: [3, 26] /* ~ */, EDDE: [2.5, 5] /* ~ */,
  EDXW: [1.8, 11] /* ~ */, EDHL: [1, 20] /* ~ */, EDVE: [.6, 27] /* ~ */, ETNL: [.4, 12] /* ~ */, EDVK: [.3, 29] /* ~ */, EDLN: [0, 46], EDHI: [2, 0] /* guess: the works airfield of Airbus */, EDAH: [.3, 10] /* guess */,
  LSZH: [270, 3], LFSB: [94, 3], ELLX: [92, 5], LOWS: [15, 8], LOWI: [7.5, 5], EHBK: [4, 10] /* guess */, LFST: [12, 10] /* guess */,
};
// everybody else: no airliners at military airfields (ET.. in Germany), hardly any at the others
module.exports = a => BUSY[a.id] || (/^ET[A-Z]{2}$/.test(a.id) ? [0, 1] : [[0, .5, 10][a.size], a.size ? 12 : a.runs.some(r => r.surf) ? 8 : 4]);
module.exports.BUSY = BUSY;
// Directions of runways that are not used, or only to take off, whatever the wind: Frankfurt starts to the south on 18 and never lands there. Without this all of its landings went to that one runway in a north or south wind.
module.exports.RULES = { EDDF: { 18: 'start', 36: 'never' } };
