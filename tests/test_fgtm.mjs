// Forge Team File (.fgtm) 1.0 tests. Run: node tests/test_fgtm.mjs
import assert from 'node:assert';
import '../docs/fgtm.js';

const F = globalThis.Fgtm;
assert.ok(F, 'globalThis.Fgtm missing');

const team = 'Pikachu @ Light Ball\nAbility: Static\n- Thunderbolt\n';
const doc = await F.buildFgtm({
  teamExport: team, formatId: 'gen9ou', generation: 9,
  name: 'Exemple', constraints: { itemClause: true },
  tiers: { snapshotDate: '2026-12-28', source: 'Forge upstream data', bans: [] },
  notes: 'test', toolVersion: '1.3.0'
});
const text = F.serializeFgtm(doc);
assert.ok(text.startsWith('{"fgtm":"1.0"'), 'signature must be first key');

const parsed = await F.parseFgtm(text);
assert.strictEqual(parsed._checksumOk, true, 'round-trip checksum');
assert.strictEqual(parsed.team.export, team);
assert.strictEqual(parsed.format.id, 'gen9ou');

// Tampering is detected, never silently validated.
const tampered = text.replace('Pikachu', 'Raichu');
assert.strictEqual((await F.parseFgtm(tampered))._checksumOk, false);

// Unknown major version and missing signature are refused.
await assert.rejects(() => F.parseFgtm(text.replace('"1.0"', '"2.0"')),
  /unsupported major/);
await assert.rejects(() => F.parseFgtm('{"team":{}}'), /signature/);
await assert.rejects(() => F.buildFgtm({ teamExport: '', formatId: 'gen9ou' }),
  /empty/);
await assert.rejects(() => F.buildFgtm({ teamExport: team, formatId: '' }),
  /format/);

// Import routing: .fgtm / raw text / .txt / URL.
assert.strictEqual(F.classifyImport(text, 'team.fgtm'), 'fgtm');
assert.strictEqual(F.classifyImport(text, ''), 'fgtm');
assert.strictEqual(F.classifyImport(team, 'team.txt'), 'text');
assert.strictEqual(F.classifyImport(team, ''), 'text');
assert.strictEqual(F.classifyImport('https://pokepast.es/abc', ''), 'url');
const imp = await F.importAny(text, 'team.fgtm');
assert.strictEqual(imp.kind, 'fgtm');
assert.strictEqual(imp.teamExport, team);
assert.strictEqual(imp.checksumOk, true);
assert.strictEqual((await F.importAny(team, 'team.txt')).kind, 'text');
assert.strictEqual((await F.importAny('https://pokepast.es/abc')).kind, 'url');

console.log('test_fgtm: ALL PASS');
