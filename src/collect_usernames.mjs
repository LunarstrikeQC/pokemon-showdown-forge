#!/usr/bin/env node
// Extraction publique bornée des pseudos connectés dans TOUS les salons publics Showdown.
// Invité seulement, aucun compte, aucun message de chat envoyé : seulement /cmd rooms,
// /join et /leave. Énumération via /cmd rooms (salons publics + sous-salons),
// jonction par lots bornés avec pauses, départ après lecture de |users|,
// arrêt sur blocage/déconnexion. Les salles de combat (battle-*) sont exclues.
import fs from 'node:fs';
import path from 'node:path';

const argv = process.argv.slice(2);
let mode = 'all';                 // all | rooms | list-rooms | list-servers
let requestedRooms = [];
let txtArg = null;
let serverArg = 'main';           // main | registered id | custom address/URL
let serverNameArg = null;
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === 'all' || a === '--all') mode = 'all';
  else if (a === '--list-rooms' || a === 'list-rooms' || a === '--rooms-list') mode = 'list-rooms';
  else if (a === '--room') { mode = 'rooms'; if (argv[++i]) requestedRooms.push(argv[i]); }
  else if (a === '--rooms') { mode = 'rooms'; if (argv[++i]) requestedRooms.push(...argv[i].split(',')); }
  else if (a === '--output') { txtArg = argv[++i] || null; }
  else if (a === '--server') { serverArg = argv[++i] || 'main'; }
  else if (a === '--server-name') { serverNameArg = argv[++i] || null; }
  else if (a === '--list-servers' || a === 'list-servers') mode = 'list-servers';
  else if (!txtArg && i > 0 && (argv[0] === 'all' || argv[0].includes(','))) txtArg = a; // legacy: all <txt> / room,room <txt>
  else { mode = 'rooms'; requestedRooms.push(...a.split(',')); } // legacy: lobby,tournaments
}
requestedRooms = [...new Set(requestedRooms.map(x=>String(x).trim()).filter(Boolean))];
const arg = mode === 'all' ? 'all' : requestedRooms.join(',');
const MAX_ROOMS = 150;          // plafond salons par run
const BATCH = 1;                // séquentiel : lots de 5 saturent la file de jonction (38 timeouts prouvés)
const PAUSE_MS = 300;           // pause entre lots
const ROOM_TIMEOUT_MS = 6000;   // attente |users| par salon
const GLOBAL_TIMEOUT_MS = 180000;

const outDir = path.dirname(new URL(import.meta.url).pathname);
const dataDir = path.join(outDir, '..', 'data');
const registryPath = path.join(dataDir, 'username-registry.json');

function decodeEntities(x){return x.replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&amp;/g,'&');}
async function fetchText(url){const r=await fetch(url,{headers:{'User-Agent':'ShowdownRegistryToolkit/1.1 (public data only)'}});if(!r.ok)throw new Error(`HTTP ${r.status} ${url}`);return r.text();}
async function listRegisteredServers(){
  const html=await fetchText('https://pokemonshowdown.com/servers/');
  const active=html.split(/Inactive servers/i)[0];
  const rows=[]; const re=/<a[^>]+href=\"\/servers\/([a-z0-9-]+)\"[^>]*><strong>([^<]+)<\/strong>\s*<small>\((\d+)\)<\/small>/gi;
  let m; while((m=re.exec(active))){const id=m[1].toLowerCase();rows.push({id,name:m[2].trim(),users:Number(m[3]),registered:true,url:id==='showdown'?'https://play.pokemonshowdown.com/':`https://${id}.psim.us/`});}
  if(!rows.some(r=>r.id==='showdown'))rows.unshift({id:'showdown',name:'Smogon University (Main)',users:null,registered:true,url:'https://play.pokemonshowdown.com/'});
  return rows;
}
function customWebSocket(input){
  let x=String(input).trim();
  if(!x) throw new Error('empty server address');
  if(!/^[a-z][a-z0-9+.-]*:\/\//i.test(x)) x='https://'+x;
  const u=new URL(x);
  if(u.protocol==='http:')u.protocol='ws:'; else if(u.protocol==='https:')u.protocol='wss:';
  if(!['ws:','wss:'].includes(u.protocol))throw new Error('server address must be http(s):// or ws(s)://');
  if(!u.pathname||u.pathname==='/')u.pathname='/showdown/websocket';
  return u.toString();
}
async function resolveServer(input){
  const raw=String(input||'main').trim();
  const id=raw.toLowerCase();
  if(['main','showdown','play.pokemonshowdown.com','https://play.pokemonshowdown.com','https://play.pokemonshowdown.com/'].includes(id))
    return {id:'showdown',name:serverNameArg||'Smogon University (Main)',registered:true,websocket:'wss://sim3.psim.us/showdown/websocket',url:'https://play.pokemonshowdown.com/'};
  if(/^[a-z0-9-]+$/.test(id)){
    // Registered side server: official crossdomain config resolves its real host/port.
    const html=await fetchText(`https://play.pokemonshowdown.com/crossdomain.php?host=${id}.psim.us`);
    const m=html.match(/data-config="([^"]+)"/);
    if(!m)throw new Error(`registered server not found: ${id}`);
    const cfg=JSON.parse(decodeEntities(m[1]));
    if(cfg.banned)throw new Error(`registered server is banned: ${id}`);
    const port=Number(cfg.port||8000);
    const scheme=port===443?'wss':'ws';
    const host=String(cfg.host);
    const websocket=`${scheme}://${host}${port===443?'':':'+port}/showdown/websocket`;
    return {id:cfg.id||id,name:serverNameArg||id,registered:!!cfg.registered,host,port,altport:cfg.altport||null,websocket,url:`https://${id}.psim.us/`};
  }
  const websocket=customWebSocket(raw);
  const u=new URL(websocket);
  return {id:toID(serverNameArg||u.hostname)||'custom',name:serverNameArg||u.hostname,registered:false,custom:true,host:u.hostname,port:u.port?Number(u.port):(u.protocol==='wss:'?443:80),websocket,url:raw};
}
let serverInfo=null;
let url=null;
const found = new Map(); // userid -> {pseudo, rank, rooms:Set}
const roomStats = new Map(); // roomid -> {title, users, status}
let usercount = null;
let battleCount = null;
let battleUsers = 0;
let stopped = null;

function toID(name){ return String(name).toLowerCase().replace(/[^a-z0-9]/g,''); }
function sleep(ms){ return new Promise(r=>setTimeout(r,ms)); }

function parseUsers(room, payload){
  const parts = payload.split(',');
  let count = 0;
  for (const raw of parts.slice(1)){
    if (!raw) continue;
    const rank = raw[0];
    const name = raw.slice(1).split('@')[0].trim();
    if (!name || /^guest\d+$/i.test(name)) continue;
    const id = toID(name);
    if (!id) continue;
    if (!found.has(id)) found.set(id, {pseudo:name, rank, rooms:new Set()});
    found.get(id).rooms.add(room);
    count++;
  }
  return count;
}

let ws=null;
const pending = new Map(); // roomid -> resolve
let roomsList = null;
let resolveRooms;
const roomsPromise = new Promise(r=>resolveRooms=r);

function attachHandlers(){
ws.onmessage = (ev) => {
  const text = String(ev.data);
  let room = 'lobby';
  for (const line of text.split('\n')){
    if (line.startsWith('>')) { room = line.slice(1).trim(); continue; }
    if (line.startsWith('|usercount|')) usercount = Number(line.split('|')[2]);
    else if (line.startsWith('|queryresponse|rooms|')){
      try { roomsList = JSON.parse(line.slice('|queryresponse|rooms|'.length)); } catch {}
      resolveRooms(roomsList);
    }
    else if (line.startsWith('|queryresponse|roomlist|')){
      try {
        const j = JSON.parse(line.substring(line.indexOf('{')));
        const before = found.size;
        for (const [bid, v] of Object.entries(j.rooms || {})){
          for (const name of [v.p1, v.p2]){
            if (!name || /^guest\d+$/i.test(name)) continue;
            const id = toID(name); if (!id) continue;
            if (!found.has(id)) found.set(id, {pseudo:name, rank:' ', rooms:new Set()});
            found.get(id).rooms.add('battle-public');
          }
        }
        battleUsers = found.size - before;
        roomStats.set('battle-public', {title:'Combats publics (roomlist)', users:Object.keys(j.rooms||{}).length, status:'ok'});
      } catch {}
      if (pending.has('__roomlist')){ pending.get('__roomlist')('ok'); pending.delete('__roomlist'); }
    }
    else if (line.startsWith('|users|')){
      const n = parseUsers(room, line.slice(7));
      const st = roomStats.get(room) || {};
      roomStats.set(room, {...st, users:n, status:'ok'});
      if (pending.has(room)){ pending.get(room)('ok'); pending.delete(room); }
    }
    else if (line.startsWith('|popup|') && /throttl|too many|slow down|banned|locked/i.test(line)){
      stopped = 'blocage: ' + line.slice(7, 160);
    }
    else if (line.startsWith('|init|') && room.startsWith('battle-')){
      // ne devrait pas arriver : on ne joint pas les combats
    }
  }
};
ws.onerror = () => { stopped = stopped || 'erreur websocket'; resolveRooms(null); for (const [,r] of pending) r('error'); pending.clear(); };
ws.onclose = () => { for (const [,r] of pending) r('closed'); pending.clear(); };
}

function send(s){ if (ws.readyState === 1) ws.send(s); }

async function joinRoom(roomid){
  if (stopped) return 'stopped';
  const p = new Promise(r=>pending.set(roomid, r));
  send(`|/join ${roomid}`);
  const res = await Promise.race([p, sleep(ROOM_TIMEOUT_MS).then(()=>'timeout')]);
  pending.delete(roomid);
  if (!roomStats.has(roomid)) roomStats.set(roomid, {users:0, status:res});
  else if (res !== 'ok' && roomStats.get(roomid).status !== 'ok') roomStats.get(roomid).status = res;
  send(`|/leave ${roomid}`);
  return res;
}

async function main(){
  if(mode==='list-servers'){
    const servers=await listRegisteredServers();
    console.log(JSON.stringify({status:'ok',mode:'list-servers',source:'https://pokemonshowdown.com/servers/',servers_total:servers.length,servers},null,2));
    return;
  }
  serverInfo=await resolveServer(serverArg); url=serverInfo.websocket;
  ws=new WebSocket(url); attachHandlers();
  await new Promise((res, rej)=>{
    const t = setTimeout(()=>rej(new Error('connexion timeout')), 15000);
    ws.onopen = ()=>{ clearTimeout(t); res(); };
  });

  async function enumeratePublicRooms(){
    send('|/cmd rooms');
    const data = await Promise.race([roomsPromise, sleep(15000).then(()=>null)]);
    if (!data || !Array.isArray(data.chat)) throw new Error('énumération /cmd rooms sans réponse');
    usercount = data.userCount ?? usercount;
    battleCount = data.battleCount ?? null;
    const rooms = [], seen = new Set();
    for (const room of data.chat){
      const id = toID(room.title);
      if (id && !seen.has(id)){ seen.add(id); rooms.push({id, title:room.title, section:room.section||null, userCount:room.userCount??null}); }
      for (const sub of (room.subRooms || [])){
        const sid = toID(sub);
        if (sid && !seen.has(sid)){ seen.add(sid); rooms.push({id:sid, title:sub, parent:id, section:room.section||null, userCount:null}); }
      }
    }
    return rooms;
  }

  if (mode === 'list-rooms'){
    const rooms = await enumeratePublicRooms();
    console.log(JSON.stringify({status:'ok', mode:'list-rooms', rooms_total:rooms.length,
      usercount, battleCount, rooms}, null, 2));
    try{ ws.close(); }catch{}
    return;
  }

  let targets = []; // {id, title}
  if (mode === 'rooms'){
    if (!requestedRooms.length) throw new Error('aucun salon précis demandé');
    // Resolve titles/ids against the public list when possible, so a precise
    // choice from the UI list keeps its real title; unknown ids are still tried.
    let known = new Map();
    try { known = new Map((await enumeratePublicRooms()).map(r=>[r.id, r])); } catch {}
    const seen = new Set();
    for (const requested of requestedRooms){
      const id = toID(requested);
      if (!id || seen.has(id)) continue;
      seen.add(id);
      targets.push(known.get(id) || {id, title:requested});
    }
  } else {
    targets = await enumeratePublicRooms();
  }
  const enumerated = targets.length;
  targets = targets.slice(0, MAX_ROOMS);
  for (const t of targets) roomStats.set(t.id, {title:t.title, users:0, status:'pending'});

  const deadline = Date.now() + GLOBAL_TIMEOUT_MS;
  for (let i=0; i<targets.length; i+=BATCH){
    if (stopped || Date.now() > deadline) break;
    const batch = targets.slice(i, i+BATCH);
    await Promise.all(batch.map(t=>joinRoom(t.id)));
    if (i + BATCH < targets.length) await sleep(PAUSE_MS);
  }

  // Retry unique des salons en timeout, séquentiel avec pause plus longue
  const failedOnce = targets.filter(t=>roomStats.get(t.id)?.status !== 'ok');
  for (const t of failedOnce){
    if (stopped || Date.now() > deadline) break;
    await sleep(800);
    await joinRoom(t.id);
  }
  // Joueurs des combats publics (échantillon roomlist, p1/p2, sans joindre les combats).
  // All-rooms mode only: a precise room choice must stay precise.
  if (mode === 'all' && !stopped){
    const p = new Promise(r=>pending.set('__roomlist', r));
    send('|/query roomlist');
    await Promise.race([p, sleep(10000)]);
    pending.delete('__roomlist');
  }

  const okRooms = [...roomStats.values()].filter(r=>r.status==='ok');
  const failedRooms = [...roomStats.entries()].filter(([,r])=>r.status!=='ok').map(([id,r])=>({id, title:r.title||id, status:r.status}));

  const now = new Date().toISOString();
  let registry = {pseudos:{}, runs:[]};
  if (fs.existsSync(registryPath)) registry = JSON.parse(fs.readFileSync(registryPath,'utf8'));
  let added = 0; const newPseudos = [];
  for (const [id, u] of found){
    const key=`${serverInfo.id}:${id}`;
    if (!registry.pseudos[key]){ registry.pseudos[key]={pseudo:u.pseudo, server:serverInfo.id, first_seen:now, source: mode==='all' ? 'all-rooms-extraction' : 'selected-rooms-extraction'}; added++; newPseudos.push({pseudo:u.pseudo, server:serverInfo.id, rooms:[...u.rooms]}); }
    registry.pseudos[key].last_seen = now;
    registry.pseudos[key].rooms = [...new Set([...(registry.pseudos[key].rooms||[]), ...u.rooms])];
  }
  const summary = {
    at: now, status: stopped ? 'stopped' : 'ok', server: serverInfo,
    mode: mode==='all' ? 'all-public-rooms' : 'rooms:'+arg,
    selection: mode==='all' ? 'all' : targets.map(t=>t.id),
    rooms_enumerated: enumerated, rooms_attempted: targets.length,
    rooms_ok: okRooms.length, rooms_failed: failedRooms.length, failed: failedRooms,
    usercount, battleCount, battle_new_users: battleUsers, extracted: found.size, added,
    coverage_vs_usercount: usercount ? +(100*found.size/usercount).toFixed(1)+'%' : null,
    registry_total: Object.keys(registry.pseudos).length,
    top_rooms: [...roomStats.entries()].filter(([,r])=>r.status==='ok')
      .sort((a,b)=>b[1].users-a[1].users).slice(0,10).map(([id,r])=>({id, title:r.title, users:r.users})),
  };
  registry.runs.push(summary);
  if (newPseudos.length) fs.mkdirSync(dataDir,{recursive:true}); fs.appendFileSync(path.join(dataDir,'username-journal.jsonl'),
    JSON.stringify({at:now, added:newPseudos.length, pseudos:newPseudos})+'\n');
  fs.mkdirSync(dataDir,{recursive:true});
  fs.writeFileSync(registryPath, JSON.stringify(registry,null,2));
  // Liste vide au depart, constituee par l'utilisateur : usernames.txt (union, dedup)
  const txtPath = txtArg || path.join(dataDir, 'usernames.txt');
  fs.mkdirSync(path.dirname(txtPath), {recursive:true});
  const existing = fs.existsSync(txtPath) ? fs.readFileSync(txtPath,'utf8').split(/\r?\n/).map(x=>x.trim()).filter(Boolean) : [];
  const all = [...new Map([...existing, ...Object.values(registry.pseudos).map(u=>u.pseudo)].map(n=>[n.toLowerCase(),n])).values()].sort((a,b)=>a.toLowerCase().localeCompare(b.toLowerCase()));
  fs.writeFileSync(txtPath, all.join('\n') + (all.length ? '\n' : ''));
  summary.usernames_txt = txtPath; summary.usernames_total = all.length;
  console.log(JSON.stringify(summary, null, 2));
  try{ ws.close(); }catch{}
  process.exit(okRooms.length ? 0 : 1);
}

main().catch(e=>{ console.error(JSON.stringify({status:'error', server:serverArg, error:String(e.message||e)})); try{ws&&ws.close();}catch{} process.exit(1); });
