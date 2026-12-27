#!/usr/bin/env node
// Live tournament mode: follow several public battles at once.
// Read-only guest spectator, no account, no chat message. Polls the public
// roomlist, joins a bounded number of public battles (followed players
// first), alerts when a followed player enters a battle, and streams each
// battle line as JSON for the app's plain-language summaries.
// Usage: node tournament_live.mjs [--followed "A,B"] [--max-battles 6]
//        [--seconds 3600] [--format gen9ou]
//        [--server main|<id enregistré>|<adresse custom>]
// Le serveur choisi dans l'interface est honoré (résolution partagée).
import {resolveServer} from './server_resolve.mjs';
const argv = process.argv.slice(2);
const opt = (name, fallback) => {
  const i = argv.indexOf(name);
  return i >= 0 && argv[i + 1] !== undefined ? argv[i + 1] : fallback;
};
const followed = new Set(String(opt('--followed', '')).split(',')
  .map(x => x.toLowerCase().replace(/[^a-z0-9]/g, '')).filter(Boolean));
const maxBattles = Math.min(12, Math.max(1, Number(opt('--max-battles', 6)) || 6));
const seconds = Math.min(7200, Math.max(15, Number(opt('--seconds', 3600)) || 3600));
const formatFilter = String(opt('--format', '')).toLowerCase().replace(/[^a-z0-9]/g, '');
const toID = x => String(x || '').toLowerCase().replace(/[^a-z0-9]/g, '');
const emit = obj => console.log(JSON.stringify(obj));

const serverInfo = await resolveServer(opt('--server', 'main'));
const ws = new WebSocket(serverInfo.websocket);
const joined = new Map();       // room -> {p1, p2, format, done}
const seenFollowed = new Set(); // room:userid already alerted
let stopped = false;

const timer = setTimeout(() => finish('timeout'), seconds * 1000);
function finish(reason) {
  if (stopped) return; stopped = true;
  emit({type: 'status', status: 'finished', reason,
        battles_followed: joined.size,
        battles_finished: [...joined.values()].filter(b => b.done).length});
  try { ws.close(); } catch {}
  process.exit(0);
}
function send(s) { if (ws.readyState === 1) ws.send(s); }
function pollRoomlist() { if (!stopped) send('|/query roomlist'); }

ws.onopen = () => {
  emit({type: 'status', status: 'connected', server: serverInfo.id, max_battles: maxBattles,
        followed: [...followed]});
  pollRoomlist();
  setInterval(pollRoomlist, 30000);
};
ws.onmessage = (ev) => {
  let room = 'lobby';
  for (const line of String(ev.data).split('\n')) {
    if (line.startsWith('>')) { room = line.slice(1).trim(); continue; }
    if (line.startsWith('|queryresponse|roomlist|')) {
      let rooms = {};
      try { rooms = JSON.parse(line.substring(line.indexOf('{'))).rooms || {}; } catch {}
      const battles = Object.entries(rooms)
        .filter(([id]) => id.startsWith('battle-'))
        .map(([id, v]) => ({id, p1: v.p1 || '', p2: v.p2 || '',
                            format: id.split('-')[1] || ''}))
        .filter(b => !formatFilter || toID(b.format) === formatFilter);
      // Alert + prioritize battles involving followed players.
      for (const b of battles) {
        for (const name of [b.p1, b.p2]) {
          const key = `${b.id}:${toID(name)}`;
          if (followed.has(toID(name)) && !seenFollowed.has(key)) {
            seenFollowed.add(key);
            emit({type: 'alerte_joueur_suivi', room: b.id, joueur: name,
                  message: `🔔 ${name} vient d'entrer en combat public (${b.id}).`});
          }
        }
      }
      const active = [...joined.values()].filter(b => !b.done).length;
      const candidates = battles
        .filter(b => !joined.has(b.id))
        .sort((a, b) => {
          const fa = followed.has(toID(a.p1)) || followed.has(toID(a.p2)) ? 0 : 1;
          const fb = followed.has(toID(b.p1)) || followed.has(toID(b.p2)) ? 0 : 1;
          return fa - fb;
        });
      let slots = Math.max(0, maxBattles - active);
      for (const b of candidates) {
        if (slots <= 0) break;
        joined.set(b.id, {...b, done: false});
        send(`|/join ${b.id}`);
        slots--;
      }
      emit({type: 'battles', public_battles_seen: battles.length,
            following: [...joined.entries()].filter(([, b]) => !b.done)
              .map(([id, b]) => ({room: id, p1: b.p1, p2: b.p2, format: b.format}))});
      continue;
    }
    if (room.startsWith('battle-') && line.startsWith('|')) {
      emit({type: 'battle_line', room, line});
      if (line.startsWith('|win|') || line.startsWith('|tie|')) {
        const b = joined.get(room);
        if (b) b.done = true;
        emit({type: 'battle_finished', room,
              winner: line.startsWith('|win|') ? line.slice(5) : null});
        send(`|/leave ${room}`);
        pollRoomlist(); // refill the freed slot with another public battle
      }
    }
    if (line.startsWith('|popup|') && /throttl|too many|slow down|banned|locked/i.test(line)) {
      emit({type: 'status', status: 'stopped', reason: line.slice(7, 160)});
      finish('blocked');
    }
  }
};
ws.onerror = () => { emit({type: 'status', status: 'error', reason: 'websocket'}); finish('error'); };
ws.onclose = () => finish('closed');
