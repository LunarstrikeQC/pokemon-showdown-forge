#!/usr/bin/env node
// Spectateur lecture seule d'un combat public en direct (invité, aucun compte,
// aucun message). Usage: node live_battle.mjs battle-gen9ou-123456 [secondes]
const room = String(process.argv[2] || '').trim();
const seconds = Math.min(3600, Math.max(10, Number(process.argv[3] || 1800)));
if (!/^battle-[a-z0-9-]+$/i.test(room)) { console.error('salle invalide: battle-... attendu'); process.exit(2); }
const ws = new WebSocket('wss://sim3.psim.us/showdown/websocket');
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
