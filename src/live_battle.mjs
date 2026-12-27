#!/usr/bin/env node
// Spectateur lecture seule d'un combat public en direct (invité, aucun compte,
// aucun message). Usage: node live_battle.mjs battle-gen9ou-123456 [secondes]
//        [--server main|<id enregistré>|<adresse custom>]
// Le serveur choisi dans l'interface est honoré (résolution partagée).
import {resolveServer} from './server_resolve.mjs';

const argv = process.argv.slice(2);
const opt = (name, fallback) => {
  const i = argv.indexOf(name);
  return i >= 0 && argv[i + 1] !== undefined ? argv[i + 1] : fallback;
};
const positionals = argv.filter((a, i) =>
  !a.startsWith('--') && argv[i - 1] !== '--server');
const room = String(positionals[0] || '').trim();
const seconds = Math.min(3600, Math.max(10, Number(positionals[1] || 1800)));
const serverArg = opt('--server', 'main');
if (!/^battle-[a-z0-9-]+$/i.test(room)) {
  console.error('salle invalide: battle-... attendu'); process.exit(2);
}
const serverInfo = await resolveServer(serverArg);
const ws = new WebSocket(serverInfo.websocket);
const timer = setTimeout(() => { try { ws.close(); } catch {} process.exit(0); }, seconds * 1000);
ws.onopen = () => ws.send(`|/join ${room}`);
ws.onmessage = (ev) => {
  for (const line of String(ev.data).split('\n')) {
    if (line.startsWith('|')) {
      console.log(line);
      if (line.startsWith('|win|') || line.startsWith('|tie|')) {
        clearTimeout(timer); try { ws.close(); } catch {} process.exit(0);
      }
    }
  }
};
ws.onerror = () => { console.error('erreur websocket'); process.exit(1); };
ws.onclose = () => process.exit(0);
