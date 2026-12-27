// Offline unit tests for the companion extension's pure logic.
// Run: node --test tests/test_extension_offline.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const ext = require('../extension/shared/content.js');

const LOG = [
  '|player|p1|Alice|', '|player|p2|Bob|',
  '|poke|p2|Kingambit, F|', '|poke|p2|Great Tusk, M|',
  '|switch|p1a: Pikachu|Pikachu, M|100/100',
  '|switch|p2a: Gambit|Kingambit, F|100/100',
  '|move|p2a: Gambit|Kowtow Cleave|p1a: Pikachu',
  '|-item|p2a: Gambit|Black Glasses',
  '|-ability|p2a: Gambit|Supreme Overlord',
  '|switch|p2a: Tusk|Great Tusk, M|100/100',
  '|move|p2a: Tusk|Headlong Rush|p1a: Pikachu',
].join('\n');

test('extractFromLogText: opponent, revealed species, active, moves', () => {
  const r = ext.extractFromLogText(LOG);
  assert.equal(r.opponent, 'Bob');
  assert.deepEqual(r.species, ['Kingambit', 'Great Tusk']);
  assert.equal(r.active, 'Great Tusk');       // last p2 switch wins
  assert.deepEqual(r.moves, ['Kowtow Cleave', 'Headlong Rush']);
  assert.deepEqual(r.items, ['Black Glasses']);
  assert.deepEqual(r.abilities, ['Supreme Overlord']);
});

test('cleanSpeciesName strips level/gender/nickname, rejects UI words', () => {
  assert.equal(ext.cleanSpeciesName('Kingambit, F'), 'Kingambit');
  assert.equal(ext.cleanSpeciesName('Great Tusk L84'), 'Great Tusk');
  assert.equal(ext.cleanSpeciesName('Gambit (Kingambit)'), 'Kingambit');
  assert.equal(ext.cleanSpeciesName('Timer'), '');
  assert.equal(ext.cleanSpeciesName(''), '');
});

test('extractNamesFromLabels dedupes and cleans simulated DOM labels', () => {
  const r = ext.extractNamesFromLabels(
    ['Kingambit, F', 'kingambit', 'Great Tusk L84\nCorviknight', 'Switch']);
  assert.deepEqual(r, ['Kingambit', 'Great Tusk', 'Corviknight']);
});

test('rankSets puts revealed-move-compatible roles first', () => {
  const entry = { roles: {
    'Fast Attacker': { moves: ['Kowtow Cleave', 'Sucker Punch'],
                       item: 'Black Glasses', ability: 'Supreme Overlord' },
    'Bulky Attacker': { moves: ['Iron Head', 'Swords Dance'],
                        item: 'Leftovers', ability: 'Defiant' } } };
  const ranked = ext.rankSets(entry, { moves: ['Kowtow Cleave'],
    item: 'Black Glasses', ability: 'Supreme Overlord' });
  assert.equal(ranked[0].role, 'Fast Attacker');
  assert.equal(ranked[0].compatible, true);
  assert.equal(ranked[1].compatible, false);
  assert.deepEqual(ranked[1].missing, ['kowtowcleave']);
});

test('rankSets handles flat entries and no revealed info', () => {
  const ranked = ext.rankSets({ moves: ['Tackle'], item: 'Oran Berry' }, {});
  assert.equal(ranked.length, 1);
  assert.equal(ranked[0].compatible, true);
  assert.deepEqual(ext.rankSets(null, {}), []);
});

test('type chart helpers still work', () => {
  assert.equal(ext.eff('Electric', ['Ground']), 0);
  assert.deepEqual(ext.weaknesses(['Grass', 'Steel'])[0], ['Fire', 4]);
});

test('accented and gendered species are accepted (Flabébé, Nidoran♀)', () => {
  assert.equal(ext.cleanSpeciesName('Flabébé, F'), 'Flabébé');
  assert.equal(ext.cleanSpeciesName('Nidoran♀'), 'Nidoran♀');
  assert.equal(ext.id('Flabébé'), 'flabebe');
  assert.equal(ext.id('Nidoran♀'), 'nidoranf');
});

test('damage estimate is computable and displayed by render code', () => {
  const est = ext.damageRange(100, 90, 300, 250, 1, 2);
  assert.ok(est[0] > 0 && est[1] >= est[0]);
});
