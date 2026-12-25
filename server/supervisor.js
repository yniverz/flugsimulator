// Starts the server as a second process and watches it. So the server can replace its own files and begin again, whatever it was started with (terminal, systemd, Docker),
// and when a new version does not run, the old one comes back. Kept small on purpose: this part itself is only renewed when the whole program is started again.
'use strict';
const { spawn } = require('child_process'), update = require('./update.js');
const log = (...a) => console.log(new Date().toISOString().slice(0, 19).replace('T', ' '), ...a);

exports.run = file => {
  let child = null, world = '', stopping = false, fresh = false; // fresh: the version that is running was installed just now
  const start = () => {
    const born = Date.now(); let ready = false; child = spawn(process.execPath, [...process.execArgv, file, ...process.argv.slice(2)], { stdio: ['inherit', 'inherit', 'inherit', 'ipc'], env: { ...process.env, FLUG_WORKER: '1', FLUG_WORLD: world } });
    const late = fresh ? setTimeout(() => { if (!ready) { log('the new version does not get ready'); child.kill('SIGKILL'); } }, 30000) : null;
    child.on('message', m => { if (m && m.ready) ready = true; if (m && m.world) world = JSON.stringify(m.world); });
    child.on('error', e => { log('the server cannot be started:', e.message); process.exit(1); });
    child.on('exit', (code, signal) => {
      clearTimeout(late); if (stopping) process.exit(0); if (code === update.RESTART) { fresh = true; return start(); }
      if (fresh && (!ready || Date.now() - born < 20000)) { fresh = false; log(`the new version ended at once (${signal || code}), back to the old one`); if (update.undo()) return start(); }
      process.exit(code || (signal ? 1 : 0));
    });
  };
  for (const s of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(s, () => { stopping = true; if (child) child.kill(s === 'SIGHUP' ? 'SIGTERM' : s); });
  start();
};
