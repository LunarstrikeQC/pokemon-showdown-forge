#!/usr/bin/env node
// Secure Showdown account dashboard collector.
// Credentials arrive ONLY on stdin as JSON {"username","password"} — never
// argv, never files, never logs. The session (cookies + assertion) lives in
// memory for this process only and is discarded at exit. Collects the
// essentials for the dashboard: Elo/ratings, account (uploaded) teams,
// public replays and the user's own private replays.
let input = '';
process.stdin.setEncoding('utf8');
for await (const chunk of process.stdin) input += chunk;
let creds;
try { creds = JSON.parse(input); } catch { console.error('stdin JSON attendu'); process.exit(2); }
input = '';
const username = String(creds.username || '').trim();
let password = String(creds.password || '');
creds.password = '';
const maximum = Math.min(50, Math.max(1, Number(creds.maximum || 30) || 30));
if (!username || !password) { console.error('username et password requis'); process.exit(2); }
const toID = x => String(x || '').toLowerCase().replace(/[^a-z0-9]/g, '');
const userid = toID(username);
const UA = {'User-Agent': 'ShowdownRegistryToolkit/1.2 (account dashboard, user session)'};
const cookies = new Map(); // in-memory only, never persisted
function cookieHeader() { return [...cookies.entries()].map(([k, v]) => `${k}=${v}`).join('; '); }
function storeCookies(res) {
  const raw = typeof res.headers.getSetCookie === 'function'
    ? res.headers.getSetCookie()
    : [res.headers.get('set-cookie')].filter(Boolean);
  for (const line of raw) {
    const first = String(line).split(';')[0];
    const eq = first.indexOf('=');
    if (eq > 0) cookies.set(first.slice(0, eq).trim(), first.slice(eq + 1).trim());
  }
}
async function fetchJson(url, options = {}) {
  const res = await fetch(url, {...options, headers: {...UA, ...(options.headers || {}),
    ...(cookies.size ? {Cookie: cookieHeader()} : {})}});
  storeCookies(res);
  const text = await res.text();
  const body = text.startsWith(']') ? text.slice(1) : text;
  try { return JSON.parse(body); } catch { return {raw: body.slice(0, 500), status: res.status}; }
}

const ws = new WebSocket('wss://sim3.psim.us/showdown/websocket');
let challstr = null, userdetails = null, loggedInAs = null;
const waiters = [];
function notify() { for (const w of [...waiters]) w(); }
function waitFor(pred, timeoutMs = 20000) {
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('timeout session Showdown')), timeoutMs);
    const check = () => { if (pred()) { clearTimeout(t); resolve(); } };
    waiters.push(check); check();
  });
}
ws.onmessage = (ev) => {
  for (const line of String(ev.data).split('\n')) {
    if (line.startsWith('|challstr|')) challstr = line.slice('|challstr|'.length);
    else if (line.startsWith('|updateuser|')) loggedInAs = line.split('|')[2] || null;
    else if (line.startsWith('|queryresponse|userdetails|')) {
      try { userdetails = JSON.parse(line.slice('|queryresponse|userdetails|'.length)); } catch {}
    }
    else if (line.startsWith('|popup|') && /password|login|incorrect/i.test(line)) {
      loggedInAs = '__error__:' + line.slice(7, 200);
    }
  }
  notify();
};
ws.onerror = () => { loggedInAs = '__error__:websocket'; notify(); };

try {
  await waitFor(() => challstr !== null);
  const form = new URLSearchParams({act: 'login', name: username, pass: password, challstr});
  password = ''; // drop as early as possible
  const login = await fetchJson('https://play.pokemonshowdown.com/action.php', {
    method: 'POST', body: form,
    headers: {'Content-Type': 'application/x-www-form-urlencoded'},
  });
  if (!login || login.actionerror || !login.assertion) {
    throw new Error('connexion refusée par Showdown' +
      (login && login.actionerror ? `: ${login.actionerror}` : ''));
  }
  ws.send(`|/trn ${username},0,${login.assertion}`);
  login.assertion = '';
  await waitFor(() => loggedInAs !== null);
  if (String(loggedInAs).startsWith('__error__')) throw new Error(loggedInAs.slice(10));
  ws.send(`|/query userdetails ${userid}`);
  await waitFor(() => userdetails !== null, 10000).catch(() => {});

  const [profile, privateReplays, publicReplays, teamsData] = await Promise.all([
    fetchJson(`https://pokemonshowdown.com/users/${userid}.json`),
    fetchJson(`https://replay.pokemonshowdown.com/api/replays/searchprivate?username=${encodeURIComponent(userid)}`),
    fetchJson(`https://replay.pokemonshowdown.com/search.json?user=${encodeURIComponent(userid)}`),
    fetchJson('https://pokemonshowdown.com/api/getteams?full=1'),
  ]);
  const ratings = Object.entries(profile.ratings || {})
    .map(([format, r]) => ({format, elo: Math.round(r.elo || 0), gxe: r.gxe ?? null,
                            glicko: r.rpr ? Math.round(r.rpr) : null,
                            deviation: r.rprd ? Math.round(r.rprd) : null,
                            wins: r.w ?? null, losses: r.l ?? null}))
    .sort((a, b) => b.elo - a.elo);
  const cleanReplay = r => ({
    id: r.id, format: r.format, players: r.players, rating: r.rating ?? null,
    private: r.private ?? 0, uploadtime: r.uploadtime,
    url: `https://replay.pokemonshowdown.com/${r.id}` +
         (r.password ? `-${r.password}pw` : ''),
  });
  const teams = (teamsData.teams || []).slice(0, 100).map(t => ({
    teamid: t.teamid, name: t.name, format: t.format,
    private: t.private ?? null, packed_team: t.team || t.packedTeam || null,
  }));
  console.log(JSON.stringify({
    status: 'ok', connected_as: loggedInAs, userid,
    session: 'in-memory only; credentials and cookies never stored',
    userdetails, registertime: profile.registertime ?? null,
    elo_par_format: ratings,
    equipes_compte: teams, equipes_compte_total: (teamsData.teams || []).length,
    note_equipes: 'Account (uploaded) teams only; teambuilder-local teams stay in the browser localStorage and are imported via Team Vault/paste.',
    replays_prives: Array.isArray(privateReplays)
      ? privateReplays.slice(0, maximum).map(cleanReplay) : privateReplays,
    replays_publics: Array.isArray(publicReplays)
      ? publicReplays.filter(r => !r.private).slice(0, maximum).map(cleanReplay) : [],
  }, null, 2));
} catch (e) {
  console.log(JSON.stringify({status: 'error', error: String(e.message || e)}));
  process.exitCode = 1;
} finally {
  password = ''; cookies.clear();
  try { ws.close(); } catch {}
}
