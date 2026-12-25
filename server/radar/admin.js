// The button "Server": shows the version and updates the server. The work is done by ../update.js, which asks for the admin password.
'use strict';
(() => {
  const $ = id => document.getElementById(id), box = $('admin'), say = (t, bad) => { $('aSay').textContent = t; $('aSay').className = bad ? 'bad' : ''; }, name = v => v ? 'Version ' + v : 'eine Version ohne Nummer'; let before = null, target = 0;
  const lock = on => { for (const b of box.querySelectorAll('button, input')) b.disabled = on && b.id !== 'aClose'; };
  const state = async () => (await fetch('admin', { cache: 'no-store' })).json();
  const ask = async what => { const r = await fetch('admin', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ do: what, password: $('aPass').value }) }), o = await r.json(); if (!r.ok) throw new Error(o.error || 'Das hat nicht geklappt.'); return o; };
  async function open() {
    $('aNew').hidden = true; say(''); box.showModal(); try { before = await state(); $('aVer').textContent = `Auf dem Server läuft ${name(before.version)}.`; if (!before.ready) say('Auf dem Server ist kein Admin-Passwort eingerichtet, siehe README.', true); else $('aPass').focus(); lock(!before.ready); } catch { say('Der Server antwortet nicht.', true); }
  }
  async function check(e) {
    e.preventDefault(); if (!$('aPass').value) return say('Bitte das Admin-Passwort eingeben.', true); lock(true); $('aNew').hidden = true; say('Suche nach einer neueren Version …');
    try { const o = await ask('check'); target = o.latest; if (o.newer) { say(`Version ${o.latest} ist da.${before.online ? ` Gerade online: ${before.online}. Die Verbindung bricht kurz ab, die Spiele verbinden sich von selbst wieder.` : ''}`); $('aNew').hidden = false; } else say('Das ist die neueste Version.'); } catch (x) { say(x.message, true); } lock(false);
  }
  async function update() {
    lock(true); say('Lade und prüfe die neue Version …'); try { before = await state(); target = (await ask('update')).installed; } catch (x) { say(x.message, true); lock(false); return; }
    say('Eingebaut. Der Server startet neu …'); $('aNew').hidden = true; const t0 = Date.now(); // a new start is recognised by its mark; if the new version does not run, the old one comes back after some seconds
    while (Date.now() - t0 < 90000) { await new Promise(f => setTimeout(f, 1500)); try { const s = await state(); if (s.started !== before.started) { await new Promise(f => setTimeout(f, 2500)); const z = await state(); if (z.version === target) { say(`Fertig. Jetzt läuft Version ${z.version}. Die Seite lädt neu …`); setTimeout(() => location.reload(), 2500); return; } say(`Version ${target} lief nicht. Auf dem Server läuft wieder ${name(z.version)}. Der Grund steht im Protokoll des Servers.`, true); lock(false); return; } } catch { } }
    say('Der Server meldet sich nicht zurück. Bitte sein Protokoll ansehen.', true); lock(false);
  }
  $('aOpen').addEventListener('click', open); $('aClose').addEventListener('click', () => box.close()); $('aForm').addEventListener('submit', check); $('aNew').addEventListener('click', update);
})();
