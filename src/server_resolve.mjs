// Shared server resolution: main | registered side-server id | custom
// address/URL -> websocket endpoint. Used by the username collector,
// live battle spectator and tournament mode so the server chosen in the
// UI is honored everywhere, not just by the collector.
import fs from 'node:fs';
import path from 'node:path';

let FORGE_VERSION = '1.1.0';
try {
  FORGE_VERSION = JSON.parse(fs.readFileSync(
    path.join(path.dirname(new URL(import.meta.url).pathname),
              '..', 'package.json'), 'utf8')).version || FORGE_VERSION;
} catch {}

export const USER_AGENT = `PokemonShowdownForge/${FORGE_VERSION} (public data only)`;

export function toID(x) {
  return String(x || '').toLowerCase().replace(/[^a-z0-9]/g, '');
}

function decodeEntities(x) {
  return x.replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');
}

export async function fetchText(url) {
  const r = await fetch(url, {headers: {'User-Agent': USER_AGENT}});
  if (!r.ok) throw new Error(`HTTP ${r.status} ${url}`);
  return r.text();
}

export function customWebSocket(input) {
  let x = String(input).trim();
  if (!x) throw new Error('empty server address');
  if (!/^[a-z][a-z0-9+.-]*:\/\//i.test(x)) x = 'https://' + x;
  const u = new URL(x);
  if (u.protocol === 'http:') u.protocol = 'ws:';
  else if (u.protocol === 'https:') u.protocol = 'wss:';
  if (!['ws:', 'wss:'].includes(u.protocol)) {
    throw new Error('server address must be http(s):// or ws(s)://');
  }
  if (!u.pathname || u.pathname === '/') u.pathname = '/showdown/websocket';
  return u.toString();
}

export async function resolveServer(input, serverNameArg = null) {
  const raw = String(input || 'main').trim();
  const id = raw.toLowerCase();
  if (['main', 'showdown', 'play.pokemonshowdown.com',
       'https://play.pokemonshowdown.com',
       'https://play.pokemonshowdown.com/'].includes(id)) {
    return {id: 'showdown', name: serverNameArg || 'Smogon University (Main)',
            registered: true,
            websocket: 'wss://sim3.psim.us/showdown/websocket',
            url: 'https://play.pokemonshowdown.com/'};
  }
  if (/^[a-z0-9-]+$/.test(id)) {
    // Registered side server: official crossdomain config resolves host/port.
    const html = await fetchText(
      `https://play.pokemonshowdown.com/crossdomain.php?host=${id}.psim.us`);
    const m = html.match(/data-config="([^"]+)"/);
    if (!m) throw new Error(`registered server not found: ${id}`);
    const cfg = JSON.parse(decodeEntities(m[1]));
    if (cfg.banned) throw new Error(`registered server is banned: ${id}`);
    const port = Number(cfg.port || 8000);
    const scheme = port === 443 ? 'wss' : 'ws';
    const host = String(cfg.host);
    const websocket = `${scheme}://${host}${port === 443 ? '' : ':' + port}/showdown/websocket`;
    return {id: cfg.id || id, name: serverNameArg || id,
            registered: !!cfg.registered, host, port,
            altport: cfg.altport || null, websocket,
            url: `https://${id}.psim.us/`};
  }
  const websocket = customWebSocket(raw);
  const u = new URL(websocket);
  return {id: toID(serverNameArg || u.hostname) || 'custom',
          name: serverNameArg || u.hostname, registered: false,
          custom: true, host: u.hostname,
          port: u.port ? Number(u.port) : (u.protocol === 'wss:' ? 443 : 80),
          websocket, url: raw};
}
