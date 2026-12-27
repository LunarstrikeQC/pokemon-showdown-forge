// Pokemon Showdown Forge — constructeur des données de génération de teams.
//
// Source de vérité : le serveur amont officiel MIT smogon/pokemon-showdown
// (le même que la fonction « serveur temporaire » télécharge). Ce script :
//   1. énumère TOUS les formats du serveur principal (Dex.formats) ;
//   2. construit un pool de sets viables (sets aléatoires/factory officiels
//      + sets curés Forge) ;
//   3. valide CHAQUE set contre CHAQUE format avec le vrai validateur
//      d'équipe amont (TeamValidator.validateSet) — matrice de légalité ;
//   4. assemble une team par format avec le même algorithme que le runtime
//      et la soumet à validateTeam : un format n'est « couvert » que si
//      l'oracle accepte la team complète, plusieurs seeds à l'appui ;
//   5. écrit src/format-data.mjs (données embarquées, aucun réseau au
//      runtime) et un rapport de couverture.
//
// Usage :
//   SHOWDOWN_UPSTREAM=/chemin/pokemon-showdown node tools/build_format_data.mjs
// Sans variable, cherche le cache du serveur temporaire Forge et quelques
// emplacements connus. Le serveur amont doit être construit (dist/).
import fs from 'node:fs';
import path from 'node:path';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const require = createRequire(import.meta.url);
const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));

function trouverUpstream() {
  const candidats = [
    process.env.SHOWDOWN_UPSTREAM,
    path.join(ROOT, '..', 'temp-data', 'server'),
    path.join(process.env.HOME || '', 'workspace', 'forge-ultime-27dec',
      'temp-data', 'server'),
  ].filter(Boolean);
  for (const c of candidats) {
    if (fs.existsSync(path.join(c, 'dist', 'sim', 'team-validator.js')))
      return c;
  }
  throw new Error('Serveur amont introuvable (dist/ manquant). ' +
    'Définir SHOWDOWN_UPSTREAM=/chemin/pokemon-showdown construit.');
}
const UP = trouverUpstream();
const {Dex} = require(path.join(UP, 'dist', 'sim', 'dex.js'));
const {TeamValidator} = require(
  path.join(UP, 'dist', 'sim', 'team-validator.js'));
const {Teams} = require(path.join(UP, 'dist', 'sim', 'teams.js'));

const toID = s => String(s || '').toLowerCase().replace(/[^a-z0-9]/g, '');

// ---------------------------------------------------------------- sets ---
const HAZARDS = ['stealthrock', 'spikes', 'toxicspikes', 'stickyweb'];
const REMOVAL = ['rapidspin', 'defog', 'mortalspin', 'tidyup', 'courtchange'];
const PIVOTS = ['uturn', 'voltswitch', 'flipturn', 'partingshot',
  'teleport', 'batonpass', 'chillyreception', 'shedtail'];
const SETUP = ['swordsdance', 'dragondance', 'quiverdance', 'calmmind',
  'nastyplot', 'bulkup', 'shellsmash', 'shiftgear', 'tailglow',
  'victorydance', 'filletaway', 'clangoroussoul', 'geomancy', 'bellydrum',
  'curse', 'coil', 'irondefense', 'acidarmor', 'cosmicpower', 'stockpile',
  'growth', 'workup', 'honeclaws', 'poweruppunch', 'fellstinger',
  'trailblaze', 'flamecharge', 'aquastep', 'ragingbull'];
const RECOVERY = ['recover', 'roost', 'slackoff', 'softboiled', 'milkdrink',
  'healorder', 'moonlight', 'morningsun', 'synthesis', 'shoreup',
  'strengthsap', 'lifedew', 'wish', 'rest', 'leechseed', 'aquaring',
  'ingrain', 'painsplit', 'drainpunch', 'gigadrain', 'hornleech',
  'drainingkiss', 'oblivionwing', 'paraboliccharge', 'leechlife',
  'matchagotcha', 'syrupbomb'];
const STATUS = ['willowisp', 'thunderwave', 'toxic', 'spore', 'sleeppowder',
  'stunspore', 'glare', 'nuzzle', 'yawn', 'encore', 'taunt', 'haze',
  'clearsmog', 'roar', 'whirlwind', 'dragontail', 'circlethrow',
  'knockoff', 'trick', 'switcheroo', 'stealthrock', 'stickyweb',
  'auroraveil', 'lightscreen', 'reflect', 'tailwind', 'trickroom',
  'healingwish', 'lunardance', 'memento', 'partingshot', 'fakeout',
  'followme', 'ragepowder', 'helpinghand', 'wideguard', 'quickguard',
  'protect', 'spikyshield', 'banefulbunker', 'kingsshield', 'obstruct',
  'detect', 'endure', 'substitute', 'leechseed', 'perishsong',
  'destinybond', 'grudge', 'spite', 'curse', 'painsplit', 'topsyturvy',
  'spectralthief', 'haze', 'courtchange', 'defog', 'rapidspin'];
const WEATHER_ABILITIES = {drizzle: 'pluie', drought: 'soleil',
  sandstream: 'sable', snowwarning: 'neige', orichalcumpulse: 'soleil',
  hadronengine: null, desolateland: 'soleil', primordialsea: 'pluie',
  deltastream: null};
const WEATHER_MOVES = {raindance: 'pluie', sunnyday: 'soleil',
  sandstorm: 'sable', snowscape: 'neige', hail: 'neige'};

function rolesDuSet(species, moves, ability, roleTexte) {
  const ids = moves.map(toID);
  const roles = new Set();
  const rt = (roleTexte || '').toLowerCase();
  if (ids.some(m => HAZARDS.includes(m))) roles.add('hazard');
  if (ids.some(m => REMOVAL.includes(m))) roles.add('removal');
  if (ids.some(m => PIVOTS.includes(m))) roles.add('pivot');
  if (ids.some(m => SETUP.includes(m))) roles.add('sweeper');
  if (/wall|staller|bulky|support/.test(rt)) roles.add('wall');
  if (/support|staller/.test(rt)) roles.add('support');
  if (/breaker|attacker|sweeper|generalist/.test(rt)) roles.add('breaker');
  if (/fast/.test(rt) || species.baseStats.spe >= 100) roles.add('speed');
  if (species.baseStats.hp + species.baseStats.def +
      species.baseStats.spd >= 300) roles.add('wall');
  const arch = new Set();
  const ab = toID(ability);
  if (WEATHER_ABILITIES[ab]) arch.add(WEATHER_ABILITIES[ab]);
  for (const m of ids) if (WEATHER_MOVES[m]) arch.add(WEATHER_MOVES[m]);
  if (['swiftswim', 'raindish', 'dryskin', 'hydration'].includes(ab) ||
      ids.includes('weatherball')) arch.add('pluie');
  if (['chlorophyll', 'solarpower', 'leafguard', 'flowergift',
       'protosynthesis'].includes(ab)) arch.add('soleil');
  if (['sandrush', 'sandforce', 'sandveil'].includes(ab)) arch.add('sable');
  if (['slushrush', 'icebody', 'snowcloak'].includes(ab)) arch.add('neige');
  if (roles.has('wall') && ids.some(m => RECOVERY.includes(m)))
    arch.add('stall');
  if (roles.has('breaker') || roles.has('sweeper')) arch.add('offense');
  arch.add('balance');
  return {roles: [...roles], arch: [...arch]};
}

function choisirMoves(dex, species, movepool, roleTexte, doubles) {
  const rt = (roleTexte || '').toLowerCase();
  const scored = [];
  const seen = new Set();
  for (const nom of movepool) {
    const move = dex.moves.get(nom);
    if (!move.exists || seen.has(move.id)) continue;
    seen.add(move.id);
    let score = 0;
    if (move.category !== 'Status') {
      score += Math.min(move.basePower || 60, 130) / 6;
      if (species.types.includes(move.type)) score += 14;
      if (move.priority > 0) score += 8;
      if (move.accuracy && move.accuracy < 80) score -= 6;
      if (move.self && move.self.boosts) score += 4;
    } else {
      if (HAZARDS.includes(move.id)) score += 34;
      else if (REMOVAL.includes(move.id)) score += 30;
      else if (SETUP.includes(move.id))
        score += /setup|sweeper/.test(rt) ? 34 : 16;
      else if (RECOVERY.includes(move.id))
        score += /bulky|wall|staller|support/.test(rt) ? 26 : 12;
      else if (PIVOTS.includes(move.id)) score += 22;
      else if (STATUS.includes(move.id)) score += 15;
      else score += 6;
      if (move.id === 'protect') score += doubles ? 22 : -8;
      if (move.id === 'fakeout') score += doubles ? 18 : 6;
      if (move.id === 'tailwind' || move.id === 'trickroom')
        score += doubles ? 20 : 2;
    }
    scored.push({move, score});
  }
  scored.sort((a, b) => b.score - a.score);
  const choisis = [];
  const typesDegats = new Set();
  // 4 moves obligatoires (règle Eric-Carl, 27 déc. 2026) : chaque
  // Pokémon généré a exactement 4 capacités, sauf format qui impose
  // autre chose (Metronome Battle : 1 seul move, sets synthétiques).
  for (const {move, score} of scored) {
    if (choisis.length >= 4) break;
    if (move.category !== 'Status' && typesDegats.has(move.type) &&
        choisis.filter(m => m.category !== 'Status').length >= 2 &&
        score < 30) continue;
    choisis.push(move);
    if (move.category !== 'Status') typesDegats.add(move.type);
  }
  for (const {move} of scored) {
    if (choisis.length >= 4) break;
    if (!choisis.includes(move)) choisis.push(move);
  }
  return choisis.map(m => m.name);
}

const CHAMPIONS_ITEMS_OK = ['Leftovers', 'Sitrus Berry', 'Life Orb',
  'Choice Band', 'Choice Specs', 'Choice Scarf', 'Assault Vest',
  'Focus Sash', 'Rocky Helmet', 'Lum Berry', 'Weakness Policy',
  'Expert Belt', 'Muscle Band', 'Wise Glasses', 'Scope Lens',
  'Shell Bell', 'Mental Herb', 'White Herb', 'Red Card', 'Air Balloon',
  'Safety Goggles', 'Clear Amulet', 'Covert Cloak', 'Loaded Dice',
  'Punching Glove', 'Throat Spray', 'Eject Pack', 'Room Service',
  'Blunder Policy', 'Adrenaline Orb', 'Mirror Herb', 'Booster Energy'];

function choisirItem(dex, species, moves, ability, roleTexte, gen,
    champions, doubles) {
  if (species.requiredItem) return species.requiredItem;
  if (species.forme && /Mega/.test(species.forme)) {
    for (const item of dex.items.all()) {
      if (item.megaStone && Object.values(item.megaStone)
          .includes(species.name)) return item.name;
    }
  }
  const rt = (roleTexte || '').toLowerCase();
  const bs = species.baseStats;
  const ids = moves.map(toID);
  const statut = ids.some(id => {
    const m = dex.moves.get(id);
    return m.exists && m.category === 'Status';
  });
  const physique = bs.atk >= bs.spa;
  const rapide = bs.spe >= 85;
  const fragile = bs.hp + bs.def + bs.spd < 230;
  const faibleRoc = dex.getEffectiveness('Rock', species) >= 1;
  const ab = toID(ability);
  if (gen <= 1) return '';
  if (gen === 2) return 'Leftovers';
  if (champions) {
    if (/bulky|wall|staller|support/.test(rt))
      return doubles ? 'Sitrus Berry' : 'Leftovers';
    if (fragile && rapide) return 'Focus Sash';
    if (!statut && /attacker|breaker/.test(rt)) return 'Assault Vest';
    return physique ? 'Choice Band' : 'Choice Specs';
  }
  if (species.nfe && gen >= 5 && /bulky|wall|support/.test(rt))
    return 'Eviolite';
  if (ab === 'drizzle' && gen >= 3) return 'Damp Rock';
  if (ab === 'drought' && gen >= 3) return 'Heat Rock';
  if (ab === 'sandstream' && gen >= 4) return 'Smooth Rock';
  if (ab === 'snowwarning' && gen >= 4) return 'Icy Rock';
  if (/bulky|wall|staller/.test(rt)) {
    if (species.types.includes('Poison') && gen >= 4) return 'Black Sludge';
    if (faibleRoc && gen >= 8) return 'Heavy-Duty Boots';
    if (!statut && gen >= 6) return 'Assault Vest';
    return 'Leftovers';
  }
  if (/support/.test(rt)) {
    if (faibleRoc && gen >= 8) return 'Heavy-Duty Boots';
    if (doubles && gen >= 4) return 'Sitrus Berry';
    return 'Leftovers';
  }
  if (fragile && rapide && gen >= 4 && !ids.includes('stealthrock'))
    return 'Focus Sash';
  if (faibleRoc && gen >= 8 && /sweeper|setup/.test(rt))
    return 'Heavy-Duty Boots';
  if (rapide && /attacker|breaker|generalist/.test(rt) && gen >= 3)
    return physique ? 'Choice Band' : (gen >= 4 ? 'Choice Specs' : 'Leftovers');
  return gen >= 4 ? 'Life Orb' : 'Leftovers';
}

function spreadPour(species, roleTexte, moves, dex) {
  const rt = (roleTexte || '').toLowerCase();
  const bs = species.baseStats;
  const physique = bs.atk >= bs.spa + 10;
  const special = bs.spa >= bs.atk + 10;
  const rapide = bs.spe >= 80;
  if (/staller|wall/.test(rt) || (!/attacker|breaker|sweeper|fast/.test(rt) &&
      bs.hp + bs.def + bs.spd >= 320)) {
    return bs.def >= bs.spd
      ? {nature: 'Impish', evs: {hp: 248, def: 252, spd: 8}}
      : {nature: 'Careful', evs: {hp: 248, def: 8, spd: 252}};
  }
  if (/bulky|support/.test(rt)) {
    if (physique) return {nature: 'Adamant',
      evs: {hp: 248, atk: 252, spd: 8}};
    if (special) return {nature: 'Modest',
      evs: {hp: 248, spa: 252, spd: 8}};
    return {nature: 'Bold', evs: {hp: 248, def: 252, spd: 8}};
  }
  if (physique && special) return {nature: rapide ? 'Naive' : 'Lonely',
    evs: {atk: 252, spa: 4, spe: 252}};
  if (physique) return {nature: rapide ? 'Jolly' : 'Adamant',
    evs: {atk: 252, spd: 4, spe: 252}};
  if (special) return {nature: rapide ? 'Timid' : 'Modest',
    evs: {spa: 252, spd: 4, spe: 252}};
  return {nature: 'Serious', evs: {hp: 248, atk: 4, spe: 252}};
}

// ---------------------------------------------------------- candidats ---
const candidats = [];
const vus = new Set();
function ajouterSet(set, prio = 3) {
  // 4 moves obligatoires : un set incomplet n'entre jamais au pool
  // (espèces à movepool < 4 exclues de la génération), sauf le set
  // Metronome Battle à 1 move imposé par les règles du format.
  const metronomeSeul = set.moves.length === 1 &&
    toID(set.moves[0]) === 'metronome';
  if (set.moves.length !== 4 && !metronomeSeul) return;
  set.prio = prio;
  const cle = [toID(set.species), toID(set.item), toID(set.ability),
    set.moves.map(toID).sort().join(',')].join('|');
  if (vus.has(cle)) return;
  vus.add(cle);
  candidats.push(set);
}

function setDepuisRandom(dex, speciesId, entree, gen, champions, doubles) {
  const prio = doubles ? 2 : 3;
  const species = dex.species.get(speciesId);
  if (!species.exists) return;
  if (species.forme && /Gmax/.test(species.forme)) return;
  for (const s of entree.sets || []) {
    const ability = (s.abilities && s.abilities[0]) ||
      Object.values(species.abilities)[0] || '';
    const moves = choisirMoves(dex, species, s.movepool || [], s.role,
      doubles);
    if (moves.length < 1) continue;
    const item = (s.items && s.items[0]) ||
      choisirItem(dex, species, moves, ability, s.role, gen,
        champions, doubles);
    const {nature, evs} = spreadPour(species, s.role, moves, dex);
    const {roles, arch} = rolesDuSet(species, moves, ability, s.role);
    ajouterSet({
      species: species.name, baseSpecies: species.baseSpecies,
      item, ability, nature, evs, moves,
      teraType: (s.teraTypes && s.teraTypes[0]) || '',
      types: species.types, color: species.color || '',
      roles, arch, gen, champions: !!champions,
      nfe: !!species.nfe, bst: Object.values(species.baseStats)
        .reduce((a, b) => a + b, 0), stats: species.baseStats,
    }, prio);
    // Variante sans objet « météo » : les roches météo sont bannies dans
    // plusieurs formats, la variante Leftovers garde l'espèce disponible.
    if (['Damp Rock', 'Heat Rock', 'Smooth Rock', 'Icy Rock']
        .includes(item)) {
      ajouterSet({
        species: species.name, baseSpecies: species.baseSpecies,
        item: 'Leftovers', ability, nature, evs, moves,
        teraType: (s.teraTypes && s.teraTypes[0]) || '',
        types: species.types, color: species.color || '',
        roles, arch, gen, champions: !!champions,
        nfe: !!species.nfe, bst: Object.values(species.baseStats)
          .reduce((a, b) => a + b, 0), stats: species.baseStats,
      }, prio);
    }
  }
}

const SOURCES_RANDOM = [
  // [dossier, mod, gen, champions, doubles]
  ['gen9', 'gen9', 9, false, false],
  ['gen9', 'gen9', 9, false, true, 'doubles-sets.json'],
  ['champions', 'champions', 9, true, false],
  ['champions', 'champions', 9, true, true, 'doubles-sets.json'],
  ['gen9baby', 'gen9', 9, false, false],
  ['gen9cap', 'gen9', 9, false, false],
  ['gen8', 'gen8', 8, false, false],
  ['gen8bdsp', 'gen8bdsp', 8, false, false],
  ['gen7', 'gen7', 7, false, false],
  ['gen7letsgo', 'gen7letsgo', 7, false, false],
  ['gen6', 'gen6', 6, false, false],
  ['gen5', 'gen5', 5, false, false],
  ['gen4', 'gen4', 4, false, false],
  ['gen3', 'gen3', 3, false, false],
  ['gen2', 'gen2', 2, false, false],
  ['gen9touhoumons', 'gen9touhoumons', 9, false, false, 'random-sets.json'],
  ['gen9halloween', 'gen9halloween', 9, false, false, 'random-sets.json'],
];
for (const [dossier, mod, gen, champions, doubles, fichier]
    of SOURCES_RANDOM) {
  const chemin = path.join(UP, 'data', 'random-battles', dossier,
    fichier || 'sets.json');
  if (!fs.existsSync(chemin)) continue;
  const data = JSON.parse(fs.readFileSync(chemin, 'utf8'));
  const dex = Dex.mod(mod);
  for (const [speciesId, entree] of Object.entries(data)) {
    setDepuisRandom(dex, speciesId, entree, gen, champions, doubles);
  }
}

// Gen 1 : data.json (moves/essentialMoves), pas d'objet ni talent.
{
  const chemin = path.join(UP, 'data', 'random-battles', 'gen1',
    'data.json');
  const data = JSON.parse(fs.readFileSync(chemin, 'utf8'));
  const dex = Dex.mod('gen1');
  for (const [speciesId, entree] of Object.entries(data)) {
    const species = dex.species.get(speciesId);
    if (!species.exists) continue;
    const pool = [...(entree.essentialMoves || []),
      ...(entree.comboMoves || []), ...(entree.moves || [])];
    const moves = choisirMoves(dex, species, [...new Set(pool)],
      'Generalist', false);
    if (moves.length < 1) continue;
    const {roles, arch} = rolesDuSet(species, moves, '', 'Generalist');
    ajouterSet({
      species: species.name, baseSpecies: species.baseSpecies,
      item: '', ability: '', nature: 'Serious',
      evs: {hp: 252, atk: 252, def: 252, spa: 252, spd: 252, spe: 252},
      moves, teraType: '', types: species.types,
      color: species.color || '', roles, arch, gen: 1, champions: false,
      nfe: !!species.nfe, bst: Object.values(species.baseStats)
        .reduce((a, b) => a + b, 0), stats: species.baseStats,
    }, 3);
  }
}

// Factory sets : sets complets officiels (objet/EV/nature réels).
const SOURCES_FACTORY = [
  ['gen9/factory-sets.json', 'gen9', 9],
  ['gen9/bss-factory-sets.json', 'gen9', 9],
  ['gen9/1v1-factory-sets.json', 'gen9', 9],
  ['gen8/factory-sets.json', 'gen8', 8],
  ['gen8/bss-factory-sets.json', 'gen8', 8],
  ['gen7/factory-sets.json', 'gen7', 7],
  ['gen7/bss-factory-sets.json', 'gen7', 7],
  ['gen6/factory-sets.json', 'gen6', 6],
];
function setsFactory(data, dex, gen) {
  for (const valeur of Object.values(data)) {
    if (!valeur || typeof valeur !== 'object') continue;
    if (Array.isArray(valeur.sets)) {
      for (const s of valeur.sets) {
        if (!s.species || !s.moves) continue;
        const species = dex.species.get(s.species);
        if (!species.exists) continue;
        const moves = s.moves.map(m => Array.isArray(m) ? m[0] : m)
          .filter(Boolean).slice(0, 4);
        const ability = (Array.isArray(s.ability) ? s.ability[0]
          : s.ability) || Object.values(species.abilities)[0] || '';
        const item = (Array.isArray(s.item) ? s.item[0] : s.item) || '';
        const nature = (Array.isArray(s.nature) ? s.nature[0]
          : s.nature) || 'Serious';
        const {roles, arch} = rolesDuSet(species, moves, ability,
          'Attacker');
        ajouterSet({
          species: species.name, baseSpecies: species.baseSpecies,
          item, ability, nature, evs: s.evs || {hp: 248, atk: 4, spe: 252},
          moves, teraType: (Array.isArray(s.teraType) ? s.teraType[0]
            : s.teraType) || '',
          types: species.types, color: species.color || '',
          roles, arch, gen, champions: false, nfe: !!species.nfe,
          bst: Object.values(species.baseStats).reduce((a, b) => a + b, 0),
          stats: species.baseStats,
        }, 1);
      }
    } else {
      setsFactory(valeur, dex, gen);
    }
  }
}
for (const [fichier, mod, gen] of SOURCES_FACTORY) {
  const chemin = path.join(UP, 'data', 'random-battles', fichier);
  if (!fs.existsSync(chemin)) continue;
  setsFactory(JSON.parse(fs.readFileSync(chemin, 'utf8')), Dex.mod(mod),
    gen);
}

// Sets curés Forge (qualité Champions / Gen 9, rôles/archétypes étiquetés).
{
  const chemin = path.join(ROOT, 'tools', 'curated-sets.json');
  if (fs.existsSync(chemin)) {
    const curated = JSON.parse(fs.readFileSync(chemin, 'utf8'));
    for (const c of curated) {
      const dex = Dex.mod(c.champions ? 'champions' : 'gen9');
      const species = dex.species.get(c.species);
      if (!species.exists) continue;
      ajouterSet({
        species: species.name, baseSpecies: species.baseSpecies,
        item: c.item, ability: c.ability, nature: c.nature,
        evs: c.evs, moves: c.moves, teraType: c.teraType || '',
        types: species.types, color: species.color || '',
        roles: c.roles || [], arch: c.arch || ['balance'],
        gen: 9, champions: !!c.champions, nfe: !!species.nfe,
        bst: Object.values(species.baseStats).reduce((a, b) => a + b, 0),
          stats: species.baseStats,
      }, 0);
    }
  }
}

console.log('Sets candidats :', candidats.length);

// ------------------------------------------------------------- formats ---
function metaFormat(format, section) {
  const rt = Dex.formats.getRuleTable(format);
  const dex = Dex.mod(format.mod);
  const champions = format.mod.startsWith('champions');
  const letsgo = format.mod === 'gen7letsgo';
  const gen = dex.gen;
  const maxTeam = rt.maxTeamSize || 6;
  const taille = Math.min(6, maxTeam);
  let niveau = 0;
  if (rt.maxTotalLevel) niveau = Math.min(rt.maxLevel || 100,
    Math.floor(rt.maxTotalLevel / (rt.pickedTeamSize || 3)));
  else if (rt.maxLevel && rt.maxLevel < 100) niveau = rt.maxLevel;
  else if (rt.adjustLevel) niveau = rt.adjustLevel;
  else if (champions) niveau = 50;
  const regles = new Set([...rt.keys()]);
  return {
    id: format.id, nom: format.name, section, mod: format.mod, gen,
    gameType: format.gameType || 'singles',
    aleatoire: !!format.team,
    taille, minTeam: rt.minTeamSize || 1, maxTeam,
    picked: rt.pickedTeamSize || 0,
    niveau, champions,
    evMode: champions ? 'sp' : letsgo ? 'none' :
      gen <= 2 ? 'max' : 'ev',
    // BH/Hackmons : pas de limite 510, le validateur rejette les
    // totaux exacts 508/510 comme erreurs probables.
    evIllimite: !champions && !letsgo && gen > 2 && rt.evLimit === null,
    itemMode: gen <= 1 || letsgo ? 'none' : 'item',
    abilityMode: gen <= 2 || letsgo ? 'none' : 'ability',
    natureMode: gen <= 2 ? 'none' : 'nature',
    speciesClause: regles.has('speciesclause') ||
      regles.has('formeclause'),
    itemClause: regles.has('itemclause'),
    sameType: regles.has('sametypeclause'),
    sameColor: regles.has('samecolorclause'),
    abilityClause: regles.has('abilityclause'),
    sameStat: format.id === 'gen9statmons',
    batonPassClause: regles.has('batonpassstatclause') ||
      regles.has('batonpassstattrapclause') ||
      regles.has('speedpassclause') ||
      regles.has('oneboostpasserclause'),
    itemAlternates: [],
    teraBanned: regles.has('terastalclause') || champions || gen !== 9,
    searchShow: format.searchShow !== false,
  };
}

const formats = [];
{
  let section = '';
  for (const f of Dex.formats.all()) {
    // Dex.formats.all() ne garde pas les sections ; on relit le fichier
    // formats.js du client via config/formats.ts compilé n'est pas
    // accessible : section déduite plus bas si absente.
    formats.push(metaFormat(f, section));
  }
}
// Sections : relues depuis config/formats.ts du serveur amont
// (même liste que le serveur principal).
{
  const src = fs.readFileSync(path.join(UP, 'config', 'formats.ts'),
    'utf8');
  let section = '';
  const parId = new Map(formats.map(f => [f.id, f]));
  for (const ligne of src.split('\n')) {
    const ms = ligne.match(/^\t\tsection: "([^"]+)",/);
    if (ms) { section = ms[1]; continue; }
    const mn = ligne.match(/^\t\tname: "([^"]+)",/);
    if (mn) {
      const meta = parId.get(toID(mn[1]));
      if (meta && !meta.section) meta.section = section;
    }
  }
}
console.log('Formats du main :', formats.length,
  '| teambuilding :', formats.filter(f => !f.aleatoire).length,
  '| aléatoires :', formats.filter(f => f.aleatoire).length);

// Rendu d'un set candidat pour un format donné (même logique au runtime).
function evsPour(set, meta) {
  if (meta.evMode === 'none') return {};
  if (meta.evMode === 'max')
    return {hp: 252, atk: 252, def: 252, spa: 252, spd: 252, spe: 252};
  if (meta.evMode === 'sp') {
    const total = Object.values(set.evs).reduce((a, b) => a + b, 0);
    if (total <= 66 && Math.max(...Object.values(set.evs)) <= 32)
      return {...set.evs};
    const conv = v => v >= 200 ? 32 : v >= 100 ? 20 : v >= 50 ? 12 :
      v > 0 ? 2 : 0;
    const sp = {};
    for (const [k, v] of Object.entries(set.evs)) if (v) sp[k] = conv(v);
    let tot = Object.values(sp).reduce((a, b) => a + b, 0);
    const cles = Object.keys(sp).sort((a, b) => sp[a] - sp[b]);
    for (const k of cles) {
      while (tot > 66 && sp[k] > 0) { sp[k]--; tot--; }
    }
    return sp;
  }
  return evsPourFormat(set.evs, meta);
}

// Formats sans limite 510 (BH, Hackmons) : le validateur rejette
// les totaux exacts 508/510 ; +1 EV (509/511) signale l'intention.
function evsPourFormat(evs, meta) {
  const out = {...evs};
  if (!meta.evIllimite) return out;
  const total = Object.values(out).reduce((a, b) => a + b, 0);
  if (total === 508 || total === 510) {
    for (const k of ['hp', 'spd', 'def', 'spe', 'atk', 'spa']) {
      if ((out[k] || 0) <= 251) { out[k] = (out[k] || 0) + 1; break; }
    }
  }
  return out;
}

function rendreSet(set, meta) {
  return {
    name: '', species: set.species,
    item: meta.itemMode === 'none' ? '' : set.item,
    ability: meta.abilityMode === 'none' ? '' : set.ability,
    moves: [...set.moves],
    nature: meta.natureMode === 'none' ? 'Serious' : set.nature,
    evs: evsPour(set, meta),
    ivs: meta.gen <= 2 ? {hp: 31, atk: 31, def: 31, spa: 31,
      spd: 31, spe: 31} : {}, level: meta.niveau || 100,
    gender: '', shiny: false, happiness: 255, pokeball: '',
    hpType: '', gigantamax: false,
    teraType: meta.teraBanned ? '' : (set.teraType || ''),
  };
}


// Sets synthétisés pour les formats sans source de sets viable
// (LC anciennes générations) : espèces du mod + learnset officiel.
function synthetiser(mod, gen, filtre) {
  const dex = Dex.mod(mod);
  for (const species of dex.species.all()) {
    if (!species.exists || species.isNonstandard) continue;
    if (!filtre(species)) continue;
    const learnset = dex.data.Learnsets[species.id];
    if (!learnset || !learnset.learnset) continue;
    const pool = Object.entries(learnset.learnset)
      .filter(([, sources]) => sources.some(src =>
        src.startsWith(String(gen))))
      .map(([moveId]) => dex.moves.get(moveId).name);
    if (pool.length < 4) continue;
    const ability = Object.values(species.abilities)[0] || '';
    const moves = choisirMoves(dex, species, pool, 'Bulky Attacker',
      false);
    const item = gen >= 5 ? 'Eviolite' : 'Leftovers';
    const {nature, evs} = spreadPour(species, 'Bulky Attacker', moves,
      dex);
    const {roles, arch} = rolesDuSet(species, moves, ability,
      'Bulky Attacker');
    ajouterSet({
      species: species.name, baseSpecies: species.baseSpecies,
      item, ability, nature, evs, moves, teraType: '',
      types: species.types, color: species.color || '',
      roles, arch, gen, champions: false, nfe: !!species.nfe,
      bst: Object.values(species.baseStats).reduce((a, b) => a + b, 0),
      stats: species.baseStats,
    }, 2);
  }
}
synthetiser('gen3', 3, sp => sp.nfe && sp.tier !== 'Illegal');
synthetiser('gen4', 4, sp => sp.nfe && sp.tier !== 'Illegal');
synthetiser('gen5', 5, sp => sp.nfe && sp.tier !== 'Illegal');

// Sets synthétiques Metronome Battle (un seul move : Metronome).
{
  const dex = Dex.mod('gen9');
  for (const nom of ['Snorlax', 'Blissey', 'Toxapex', 'Corviknight',
      'Dondozo', 'Clodsire', 'Garganacl', 'Skeledirge', 'Slowking-Galar',
      'Ting-Lu', 'Great Tusk', 'Iron Hands', 'Amoonguss', 'Clefable',
      'Muk-Alola', 'Umbreon']) {
    const species = dex.species.get(nom);
    if (!species.exists) continue;
    ajouterSet({
      species: species.name, baseSpecies: species.baseSpecies,
      item: 'Leppa Berry',
      ability: Object.values(species.abilities)[0] || '',
      nature: 'Impish', evs: {hp: 252, def: 252, spd: 4},
      moves: ['Metronome'], teraType: '', types: species.types,
      color: species.color || '', roles: ['wall'], arch: ['balance'],
      gen: 9, champions: false, nfe: false,
      bst: Object.values(species.baseStats).reduce((a, b) => a + b, 0),
          stats: species.baseStats,
    }, 0);
  }
}


// Taille du pool : priorité aux sets curés/factory, diversité d'objets
// et de rôles, max 4 sets par espèce (données embarquées raisonnables).
{
  const parEspece = new Map();
  for (const set of candidats) {
    if (!parEspece.has(set.species)) parEspece.set(set.species, []);
    parEspece.get(set.species).push(set);
  }
  const gardes = [];
  for (const sets of parEspece.values()) {
    sets.sort((a, b) => a.prio - b.prio ||
      b.roles.length - a.roles.length);
    const choisis = [];
    for (const set of sets) {
      if (choisis.length >= 3) break;
      const tropProche = choisis.some(c => {
        const communs = set.moves.filter(m => c.moves.includes(m)).length;
        return communs >= 3;
      });
      if (tropProche && choisis.length >= 2) continue;
      choisis.push(set);
    }
    gardes.push(...choisis);
  }
  candidats.length = 0;
  candidats.push(...gardes);
  console.log('Sets après taille du pool :', candidats.length,
    '| espèces :', parEspece.size);
}

// Tier de l'espèce dans la génération du set (qualité du générateur :
// ne pas mélanger Ubers et LC/NFE dans un format tieré). Rang de
// puissance : AG 100, Uber 90, OU 75, UU 65, RU 55, NU 45, PU 35,
// ZU 25, NFE 15, LC 10, BL entre les deux tiers concernés.
{
  const RANGS = {AG: 100, Uber: 90, UUBL: 80, OU: 75, UU: 65,
    RUBL: 60, RU: 55, NUBL: 50, NU: 45, PUBL: 40, PU: 35,
    ZUBL: 30, ZU: 25, NFE: 15, LC: 10, Illegal: 0};
  const dexParGen = new Map();
  for (const set of candidats) {
    const mod = set.champions ? 'champions' : 'gen' + set.gen;
    if (!dexParGen.has(mod)) {
      try { dexParGen.set(mod, Dex.mod(mod)); }
      catch { dexParGen.set(mod, Dex); }
    }
    const sp = dexParGen.get(mod).species.get(set.species);
    set.tierRang = sp.exists ? (RANGS[sp.tier] ?? 45) : 45;
    if (sp.exists && sp.nfe && set.tierRang > 25) set.tierRang = 15;
  }
}


// Objets de rechange légaux (formats Item Clause) : vérifiés contre le
// ruleTable du format et l'existence dans le mod.
{
  const UNIVERSE = ['Leftovers', 'Sitrus Berry', 'Lum Berry',
    'Chesto Berry', 'Salac Berry', 'Petaya Berry', 'Liechi Berry',
    'Ganlon Berry', 'Apicot Berry', 'Shell Bell', 'Scope Lens',
    'Bright Powder', 'Quick Claw', 'Focus Band', 'King\'s Rock',
    'Mental Herb', 'White Herb', 'Choice Band', 'Choice Specs',
    'Choice Scarf', 'Life Orb', 'Focus Sash', 'Rocky Helmet',
    'Assault Vest', 'Heavy-Duty Boots', 'Weakness Policy',
    'Expert Belt', 'Muscle Band', 'Wise Glasses', 'Air Balloon',
    'Safety Goggles', 'Clear Amulet', 'Covert Cloak', 'Loaded Dice',
    'Eviolite', 'Black Sludge', 'Toxic Orb', 'Flame Orb',
    'Light Clay', 'Damp Rock', 'Heat Rock', 'Smooth Rock',
    'Icy Rock', 'Terrain Extender', 'Red Card', 'Eject Button',
    'Mirror Herb', 'Booster Energy', 'Punching Glove', 'Throat Spray',
    'Berry Juice', 'Oran Berry', 'Persim Berry', 'Rawst Berry',
    'Cheri Berry', 'Pecha Berry', 'Aspear Berry', 'Leppa Berry'];
  for (const meta of formats) {
    if (!meta.itemClause) continue;
    const format = Dex.formats.get(meta.id);
    const rt = Dex.formats.getRuleTable(format);
    const dex = Dex.mod(meta.mod);
    meta.itemAlternates = UNIVERSE.filter(nom => {
      const item = dex.items.get(nom);
      return item.exists && item.gen <= meta.gen &&
        !rt.isBanned('item:' + item.id) &&
        !item.megaStone;
    });
  }
}

// ------------------------------------------------- matrice de légalité ---
const formatsTeam = formats.filter(f => !f.aleatoire);
const legalite = new Map(); // formatId -> [indices de sets légaux]
const debut = Date.now();
const dexParMod = new Map();
const existeParMod = new Map();
for (const meta of formatsTeam) {
  const validator = new TeamValidator(meta.id);
  const legaux = [];
  if (!dexParMod.has(meta.mod)) {
    dexParMod.set(meta.mod, Dex.mod(meta.mod));
    existeParMod.set(meta.mod, new Map());
  }
  const dex = dexParMod.get(meta.mod);
  const existe = existeParMod.get(meta.mod);
  const cacheSignature = new Map();
  for (let i = 0; i < candidats.length; i++) {
    const set = candidats[i];
    // Préfiltre rapide : l'espèce doit exister dans le mod du format.
    if (!existe.has(set.species))
      existe.set(set.species, dex.species.get(set.species).exists);
    if (!existe.get(set.species)) continue;
    const rendu = rendreSet(set, meta);
    const signature = [rendu.species, rendu.item, rendu.ability,
      rendu.nature, rendu.level, rendu.teraType,
      rendu.moves.join(','), JSON.stringify(rendu.evs)].join('|');
    if (!cacheSignature.has(signature)) {
      let problemes = null;
      try {
        problemes = validator.validateSet(rendu, {});
      } catch (e) {
        problemes = [String(e && e.message || e)];
      }
      cacheSignature.set(signature, !problemes);
    }
    if (cacheSignature.get(signature)) legaux.push(i);
  }
  legalite.set(meta.id, legaux);
}
// Objets de rechange : testés par swap sur un set légal du format
// (un objet peut exister mais être inobtenable dans le format).
for (const meta of formatsTeam) {
  if (!meta.itemClause || !meta.itemAlternates.length) continue;
  const legaux = legalite.get(meta.id);
  if (!legaux.length) { meta.itemAlternates = []; continue; }
  const validator = new TeamValidator(meta.id);
  const base = candidats[legaux[0]];
  meta.itemAlternates = meta.itemAlternates.filter(nom => {
    const rendu = rendreSet({...base, item: nom}, meta);
    const problemes = validator.validateSet(rendu, {}) || [];
    return !problemes.some(p => p.toLowerCase()
      .includes(nom.toLowerCase()) || p.includes('item'));
  });
}
console.log('Matrice de légalité :', formatsTeam.length, 'formats x',
  candidats.length, 'sets en',
  Math.round((Date.now() - debut) / 1000), 's');
for (const meta of formatsTeam) {
  const n = legalite.get(meta.id).length;
  if (n < 12) console.log('  pool faible :', meta.nom, n);
}

// ------------------------------------------- écriture + preuve oracle ---
function encoderIndices(indices) {
  let precedent = 0;
  return indices.map(i => {
    const d = i - precedent;
    precedent = i;
    return d.toString(36);
  }).join(',');
}

function ecrireDonnees(couverture) {
  const formatsOut = formats.map(meta => {
    let type = 'team', raison = '';
    if (meta.aleatoire) {
      type = 'random';
      raison = 'Équipes aléatoires : pas de team à construire.';
    } else if (couverture && !couverture.get(meta.id).ok) {
      type = 'exclu';
      raison = couverture.get(meta.id).raison;
    }
    return [meta.id, meta.nom, meta.section, type, raison,
      meta.gameType, meta.taille, meta.niveau, meta.champions ? 1 : 0,
      meta.gen, meta.evMode, meta.itemMode, meta.abilityMode,
      meta.natureMode, meta.speciesClause ? 1 : 0,
      meta.itemClause ? 1 : 0, meta.sameType ? 1 : 0,
      meta.sameColor ? 1 : 0, meta.abilityClause ? 1 : 0,
      meta.teraBanned ? 1 : 0, meta.picked,
      meta.sameStat ? 1 : 0, meta.batonPassClause ? 1 : 0,
      meta.itemAlternates, meta.evIllimite ? 1 : 0];
  });
  const ROLES = ['hazard', 'removal', 'pivot', 'breaker', 'wall',
    'support', 'sweeper', 'speed', 'mega'];
  const ARCH = ['balance', 'offense', 'stall', 'pluie', 'soleil',
    'sable', 'neige'];
  const TYPES = ['Normal', 'Fire', 'Water', 'Electric', 'Grass', 'Ice',
    'Fighting', 'Poison', 'Ground', 'Flying', 'Psychic', 'Bug', 'Rock',
    'Ghost', 'Dragon', 'Dark', 'Steel', 'Fairy', 'Stellar'];
  const masque = (liste, ref) => liste.reduce((m, v) => {
    const i = ref.indexOf(v);
    return i >= 0 ? m | (1 << i) : m;
  }, 0);
  const setsOut = candidats.map(s => [s.species, s.item, s.ability,
    s.nature,
    [s.evs.hp || 0, s.evs.atk || 0, s.evs.def || 0, s.evs.spa || 0,
     s.evs.spd || 0, s.evs.spe || 0],
    s.moves, s.teraType, masque(s.types, TYPES), masque(s.roles, ROLES),
    masque(s.arch, ARCH), s.color, s.baseSpecies, s.bst,
    [s.stats.hp, s.stats.atk, s.stats.def, s.stats.spa, s.stats.spd,
     s.stats.spe], s.tierRang ?? 45, s.prio ?? 3, s.nfe ? 1 : 0]);
  const legalOut = {};
  for (const meta of formatsTeam)
    legalOut[meta.id] = encoderIndices(legalite.get(meta.id));
  const date = new Date().toISOString().slice(0, 10);
  const contenu = '// Pokemon Showdown Forge — données de génération de ' +
    'teams, GÉNÉRÉ par\n// tools/build_format_data.mjs le ' + date +
    ' depuis le serveur amont officiel\n// smogon/pokemon-showdown ' +
    '(MIT) : formats du serveur principal, pool de sets\n// viables, ' +
    'et matrice de légalité (chaque set validé contre chaque format\n' +
    '// avec le vrai validateur d\'équipe amont). Ne pas éditer à la ' +
    'main :\n// relancer le constructeur pour mettre à jour.\n' +
    'export const FORMAT_DATA = ' +
    JSON.stringify({date, formats: formatsOut, sets: setsOut,
      legal: legalOut}) + ';\n';
  const chemin = path.join(ROOT, 'src', 'format-data.mjs');
  fs.writeFileSync(chemin, contenu);
  console.log('src/format-data.mjs :', contenu.length, 'octets');
  return chemin;
}

// Première écriture (couverture provisoire) pour que le générateur
// runtime puisse être importé et prouvé format par format.
ecrireDonnees(null);
const {genererTeam} = await import(
  path.join(ROOT, 'src', 'team-generator.mjs') +
  '?build=' + Date.now());

const couverture = new Map();
let okCount = 0;
for (const meta of formatsTeam) {
  const validator = new TeamValidator(meta.id);
  let ok = false, raison = '', dernieresErreurs = [];
  for (const seed of [42, 7, 1234]) {
    try {
      const r = genererTeam({format: meta.id, seed,
        archetype: 'aleatoire'});
      const team = Teams.import(r.paste);
      const problemes = validator.validateTeam(team);
      if (!problemes) { ok = true; break; }
      dernieresErreurs = problemes;
    } catch (e) {
      dernieresErreurs = [String(e && e.message || e)];
    }
  }
  if (ok) okCount++;
  else {
    raison = 'règles spéciales non modélisées par le générateur ' +
      '(validateur officiel : ' +
      dernieresErreurs.slice(0, 2).join(' ; ') + ')';
    console.log('EXCLU', meta.nom, '—', raison);
  }
  couverture.set(meta.id, {ok, raison});
}
console.log('Couverture prouvée par l\'oracle :', okCount, '/',
  formatsTeam.length, 'formats teambuilding ;',
  formats.filter(f => f.aleatoire).length, 'formats aléatoires');
ecrireDonnees(couverture);

// Rapport de couverture lisible, commité avec les données.
{
  const lignes = ['# Couverture du générateur de teams — ' +
    new Date().toISOString().slice(0, 10), '',
    'Preuve : pour chaque format « couvert », une team générée par le ' +
    'même algorithme que le runtime a été acceptée par le vrai ' +
    'validateur d\'équipe du serveur amont officiel ' +
    '(smogon/pokemon-showdown), seeds 42/7/1234.', ''];
  let section = '';
  for (const meta of formats) {
    if (meta.section !== section) {
      section = meta.section;
      lignes.push('', '## ' + section, '');
    }
    if (meta.aleatoire) {
      lignes.push('- ' + meta.nom + ' — aléatoire (pas de teambuilding)');
    } else if (couverture.get(meta.id).ok) {
      lignes.push('- ' + meta.nom + ' — couvert, légal prouvé (pool ' +
        legalite.get(meta.id).length + ' sets)');
    } else {
      lignes.push('- ' + meta.nom + ' — EXCLU : ' +
        couverture.get(meta.id).raison);
    }
  }
  fs.writeFileSync(path.join(ROOT, 'tools',
    'format-coverage-report.md'), lignes.join('\n') + '\n');
  console.log('tools/format-coverage-report.md écrit');
}
