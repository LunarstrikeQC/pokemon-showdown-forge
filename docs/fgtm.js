/* Forge Team File (.fgtm) 1.0 — reference producer/consumer for
 * Pokemon Showdown Forge. Spec: FGTM-SPEC-1.0.md (same folder).
 * Media type (IANA registration prepared):
 * application/vnd.pokemon-showdown-forge.fgtm+json
 * Plain script: attaches globalThis.Fgtm; no dependencies.
 * Import accepts .fgtm, raw Showdown text, .txt content and a paste
 * URL reference (fetching a URL is left to an explicit user action
 * in the UI; this module only classifies it). */
(function () {
  'use strict';
  var SPEC_VERSION = '1.0';
  var SUPPORTED_MAJOR = 1;
  var MAX_BYTES = 16 * 1024 * 1024;
  var MEDIA_TYPE = 'application/vnd.pokemon-showdown-forge.fgtm+json';
  var EXTENSION = '.fgtm';

  function canonical(value) {
    if (value === null || typeof value !== 'object') return JSON.stringify(value);
    if (Array.isArray(value)) return '[' + value.map(canonical).join(',') + ']';
    return '{' + Object.keys(value).sort().map(function (k) {
      return JSON.stringify(k) + ':' + canonical(value[k]);
    }).join(',') + '}';
  }

  async function sha256Hex(text) {
    var bytes = new TextEncoder().encode(text);
    if (globalThis.crypto && crypto.subtle) {
      var digest = await crypto.subtle.digest('SHA-256', bytes);
      return Array.from(new Uint8Array(digest))
        .map(function (b) { return b.toString(16).padStart(2, '0'); }).join('');
    }
    throw new Error('SHA-256 unavailable in this environment');
  }

  async function checksumOf(obj) {
    var body = {};
    Object.keys(obj).forEach(function (k) { if (k !== 'checksum' && k !== '_checksumOk') body[k] = obj[k]; });
    return sha256Hex(canonical(body));
  }

  async function buildFgtm(opts) {
    opts = opts || {};
    var teamExport = String(opts.teamExport || '');
    if (!teamExport.trim()) throw new Error('team export is empty');
    if (!opts.formatId) throw new Error('format id is required');
    var name = String(opts.name || '');
    var notes = String(opts.notes || '');
    if (name.length > 200) throw new Error('name over 200 chars');
    if (notes.length > 10000) throw new Error('notes over 10000 chars');
    var format = { id: String(opts.formatId) };
    if (opts.generation != null) format.generation = opts.generation;
    if (opts.ruleset) format.ruleset = opts.ruleset;
    var obj = {
      fgtm: SPEC_VERSION,
      name: name,
      format: format,
      constraints: opts.constraints || {},
      tiers: opts.tiers || {},
      team: { export: teamExport, sets: opts.sets || [] },
      notes: notes,
      provenance: {
        created: new Date().toISOString(),
        tool: 'Pokemon Showdown Forge',
        toolVersion: String(opts.toolVersion || ''),
        source: opts.source || 'generated'
      }
    };
    obj.checksum = { algorithm: 'sha-256', value: await checksumOf(obj) };
    return obj;
  }

  function serializeFgtm(obj) {
    var ordered = { fgtm: obj.fgtm };
    Object.keys(obj).forEach(function (k) {
      if (k !== 'fgtm' && k !== '_checksumOk') ordered[k] = obj[k];
    });
    return JSON.stringify(ordered);
  }

  async function parseFgtm(text) {
    if (new TextEncoder().encode(text).length > MAX_BYTES)
      throw new Error('file over 16 MiB');
    var obj;
    try { obj = JSON.parse(text); }
    catch (e) { throw new Error('not JSON: ' + e.message); }
    if (!obj || typeof obj !== 'object' || !('fgtm' in obj))
      throw new Error('missing fgtm signature');
    var m = /^(\d+)\.(\d+)$/.exec(String(obj.fgtm));
    if (!m) throw new Error('bad version ' + obj.fgtm);
    if (Number(m[1]) !== SUPPORTED_MAJOR)
      throw new Error('unsupported major version ' + obj.fgtm);
    if (!obj.format || !obj.format.id) throw new Error('format.id required');
    if (!obj.team || !String(obj.team.export || '').trim())
      throw new Error('team.export required');
    if (!obj.provenance) throw new Error('provenance required');
    if (!obj.checksum || obj.checksum.algorithm !== 'sha-256' || !obj.checksum.value)
      throw new Error('checksum required');
    obj._checksumOk = (obj.checksum.value === await checksumOf(obj));
    return obj;
  }

  function classifyImport(text, filename) {
    var stripped = String(text || '').trim();
    if (String(filename || '').toLowerCase().endsWith(EXTENSION) ||
        stripped.startsWith('{"fgtm":')) return 'fgtm';
    if (/^https?:\/\/\S+$/.test(stripped)) return 'url';
    return 'text';
  }

  async function importAny(text, filename) {
    var kind = classifyImport(text, filename);
    if (kind === 'fgtm') {
      var obj = await parseFgtm(text);
      return { kind: kind, teamExport: obj.team.export,
               formatId: obj.format.id, checksumOk: obj._checksumOk,
               document: obj };
    }
    if (kind === 'url') return { kind: kind, url: String(text).trim() };
    return { kind: kind, teamExport: text };
  }

  globalThis.Fgtm = {
    SPEC_VERSION: SPEC_VERSION, MEDIA_TYPE: MEDIA_TYPE, EXTENSION: EXTENSION,
    canonical: canonical, checksumOf: checksumOf, buildFgtm: buildFgtm,
    serializeFgtm: serializeFgtm, parseFgtm: parseFgtm,
    classifyImport: classifyImport, importAny: importAny
  };
})();
