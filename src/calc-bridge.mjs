// Pokemon Showdown Forge — pont calculateur de dégâts complet.
// Moteur : @smogon/calc (MIT), seule dépendance du projet, aucun réseau.
//
// Deux modes :
//  1. JSON sur stdin (mode complet) :
//     {"gen":9,"move":"Drain Punch","crit":false,"hits":null,
//      "attacker":{"species":"Conkeldurr","ability":"Guts","item":"Flame Orb",
//        "nature":"Adamant","level":100,"status":"brn","teraType":"",
//        "evs":{"atk":252},"ivs":{},"boosts":{"atk":0},"curHPPercent":100,
//        "alliesFainted":0,"boostedStat":"","abilityOn":true},
//      "defender":{...même forme...},
//      "field":{"gameType":"Singles","weather":"","terrain":"",
//        "attackerSide":{"isHelpingHand":false},
//        "defenderSide":{"isReflect":false,"isLightScreen":false,
//          "isAuroraVeil":false,"isFriendGuard":false},
//        "isGravity":false,"isMagicRoom":false,"isWonderRoom":false}}
//  2. Arguments positionnels historiques : attaquant défenseur attaque [gen]
//     (sets par défaut de @smogon/calc).
//
// Talents (Guts/Cran inclus), objets, statuts, météo, terrains, écrans,
// téracristal, boosts, critiques, doubles/multi-cibles : tout est passé
// tel quel à @smogon/calc. Les noms inconnus donnent une erreur claire,
// jamais un 0-0 silencieux ni une stack trace.
import {calculate, Generations, Pokemon, Move, Field} from '@smogon/calc';

const toID = x => String(x || '').normalize('NFD')
  .replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
const STATS = ['hp', 'atk', 'def', 'spa', 'spd', 'spe'];
const STATUTS = {'': '', brn: 'brn', burn: 'brn', brûlure: 'brn', brulure: 'brn',
  par: 'par', paralysis: 'par', paralysie: 'par', psn: 'psn', poison: 'psn',
  tox: 'tox', toxic: 'tox', slp: 'slp', sleep: 'slp', sommeil: 'slp',
  frz: 'frz', freeze: 'frz', gel: 'frz'};
const METEOS = {'': '', sun: 'Sun', soleil: 'Sun', rain: 'Rain', pluie: 'Rain',
  sand: 'Sand', sable: 'Sand', hail: 'Hail', grêle: 'Hail', grele: 'Hail',
  snow: 'Snow', neige: 'Snow', 'harsh sunshine': 'Harsh Sunshine',
  'heavy rain': 'Heavy Rain', 'strong winds': 'Strong Winds'};
const TERRAINS = {'': '', electric: 'Electric', électrique: 'Electric',
  grassy: 'Grassy', herbu: 'Grassy', psychic: 'Psychic',
  psychique: 'Psychic', misty: 'Misty', brumeux: 'Misty'};
const SIDE_FLAGS = ['isReflect', 'isLightScreen', 'isAuroraVeil',
  'isHelpingHand', 'isFriendGuard', 'isTailwind', 'isProtected', 'isSeeded',
  'isSaltCured', 'isForesight', 'isCharge', 'isFlowerGift', 'isBattery',
  'isPowerSpot', 'isSteelySpirit', 'steelsurge', 'vinelash', 'wildfire',
  'cannonade', 'volcalith'];
const FIELD_FLAGS = ['isGravity', 'isMagicRoom', 'isWonderRoom',
  'isAuraBreak', 'isFairyAura', 'isDarkAura', 'isBeadsOfRuin',
  'isSwordOfRuin', 'isTabletsOfRuin', 'isVesselOfRuin'];

function erreur(msg) { throw new Error(msg); }

function nombre(v, nom, min, max, defaut) {
  if (v === undefined || v === null || v === '') return defaut;
  const n = Number(v);
  if (!Number.isFinite(n) || n < min || n > max)
    erreur(nom + ' invalide : ' + v + ' (entre ' + min + ' et ' + max + ')');
  return n;
}

function statsTable(obj, nom, min, max) {
  const out = {};
  if (!obj) return out;
  for (const [k, v] of Object.entries(obj)) {
    const key = k.toLowerCase();
    if (!STATS.includes(key)) erreur(nom + ' : stat inconnue « ' + k + ' »');
    out[key] = nombre(v, nom + ' ' + key, min, max, 0);
  }
  return out;
}

function construirePokemon(gen, spec, role) {
  if (!spec || !spec.species) erreur(role + ' : espèce requise');
  const sp = gen.species.get(toID(spec.species));
  if (!sp) erreur('Pokémon ' + role + ' inconnu en Gen ' + gen.num +
    ' : ' + spec.species);
  const opts = {};
  opts.level = nombre(spec.level, 'Niveau ' + role, 1, 100, 100);
  if (spec.ability) {
    const ab = gen.abilities.get(toID(spec.ability));
    if (!ab) erreur('Talent ' + role + ' inconnu : ' + spec.ability);
    opts.ability = ab.name;
  }
  if (spec.item) {
    const it = gen.items.get(toID(spec.item));
    if (!it) erreur('Objet ' + role + ' inconnu : ' + spec.item);
    opts.item = it.name;
  }
  if (spec.nature) {
    const nat = [...gen.natures].find(n => toID(n.name) === toID(spec.nature));
    if (!nat) erreur('Nature ' + role + ' inconnue : ' + spec.nature);
    opts.nature = nat.name;
  }
  if (spec.status) {
    const st = STATUTS[String(spec.status).toLowerCase()];
    if (st === undefined)
      erreur('Statut ' + role + ' inconnu : ' + spec.status +
        ' (brn, par, psn, tox, slp, frz)');
    if (st) opts.status = st;
  }
  if (spec.teraType) {
    const tt = [...gen.types].find(t => toID(t.name) === toID(spec.teraType));
    if (!tt) erreur('Type Tera ' + role + ' inconnu : ' + spec.teraType);
    opts.teraType = tt.name;
  }
  opts.evs = statsTable(spec.evs, 'EVs ' + role, 0, 252);
  opts.ivs = statsTable(spec.ivs, 'IVs ' + role, 0, 31);
  opts.boosts = statsTable(spec.boosts, 'Boosts ' + role, -6, 6);
  if (spec.alliesFainted !== undefined)
    opts.alliesFainted = nombre(spec.alliesFainted, 'Alliés K.O.', 0, 5, 0);
  if (spec.boostedStat) {
    if (!STATS.includes(spec.boostedStat) && spec.boostedStat !== 'auto')
      erreur('Stat boostée (Protosynthesis/Quark Drive) inconnue : ' +
        spec.boostedStat);
    opts.boostedStat = spec.boostedStat;
  }
  if (spec.abilityOn !== undefined) opts.abilityOn = !!spec.abilityOn;
  if (spec.isDynamaxed !== undefined) opts.isDynamaxed = spec.isDynamaxed;
  if (spec.gender) opts.gender = spec.gender;
  const p = new Pokemon(gen, sp.name, opts);
  const pct = nombre(spec.curHPPercent, 'PV actuels % ' + role, 1, 100, 100);
  if (pct < 100) {
    // Recréer avec curHP absolu : Multiscale, baies, etc. en dépendent.
    return new Pokemon(gen, sp.name,
      {...opts, curHP: Math.max(1, Math.floor(p.maxHP() * pct / 100))});
  }
  return p;
}

function construireField(spec) {
  if (!spec) return new Field();
  const f = {};
  const gt = String(spec.gameType || 'Singles');
  if (!['Singles', 'Doubles'].includes(gt))
    erreur('Format de combat inconnu : ' + gt + ' (Singles ou Doubles)');
  f.gameType = gt;
  if (spec.weather) {
    const w = METEOS[String(spec.weather).toLowerCase()];
    if (w === undefined) erreur('Météo inconnue : ' + spec.weather);
    if (w) f.weather = w;
  }
  if (spec.terrain) {
    const t = TERRAINS[String(spec.terrain).toLowerCase()];
    if (t === undefined) erreur('Terrain inconnu : ' + spec.terrain);
    if (t) f.terrain = t;
  }
  for (const flag of FIELD_FLAGS)
    if (spec[flag] !== undefined) f[flag] = !!spec[flag];
  for (const side of ['attackerSide', 'defenderSide']) {
    if (!spec[side]) continue;
    f[side] = {};
    for (const flag of SIDE_FLAGS)
      if (spec[side][flag] !== undefined) f[side][flag] = !!spec[side][flag];
    if (spec[side].spikes !== undefined)
      f[side].spikes = nombre(spec[side].spikes, 'Spikes', 0, 3, 0);
  }
  return new Field(f);
}

export function calculer(input) {
  const genNum = nombre(input.gen, 'Génération', 1, 9, 9);
  const gen = Generations.get(genNum);
  if (!input.move) erreur('Attaque requise');
  const mvData = gen.moves.get(toID(input.move));
  if (!mvData) erreur('Attaque inconnue en Gen ' + genNum + ' : ' + input.move);
  const attacker = construirePokemon(gen, input.attacker, 'attaquant');
  const defender = construirePokemon(gen, input.defender, 'défenseur');
  const moveOpts = {};
  if (input.crit) moveOpts.isCrit = true;
  if (input.hits !== undefined && input.hits !== null && input.hits !== '')
    moveOpts.hits = nombre(input.hits, 'Nombre de coups', 1, 10, 1);
  if (input.useZ) moveOpts.useZ = true;
  if (input.useMax) moveOpts.useMax = input.useMax;
  if (input.isStellarFirstUse) moveOpts.isStellarFirstUse = true;
  const move = new Move(gen, mvData.name, moveOpts);
  const field = construireField(input.field);
  const res = calculate(gen, attacker, defender, move, field);
  const range = res.range();
  let desc;
  try { desc = res.desc(); } catch {
    desc = attacker.name + ' ' + move.name + ' vs ' + defender.name +
      ' : 0-0 (immunité ou aucun dégât)';
  }
  const maxHP = defender.maxHP();
  // Même arrondi que desc() de @smogon/calc : troncature au dixième.
  const pct = range.map(v => Math.floor(1000 * v / maxHP) / 10);
  const immunite = range[0] === 0 && range[1] === 0;
  const resume = desc + '\nDégâts : ' + range[0] + ' – ' + range[1] +
    ' PV (' + pct[0] + ' % – ' + pct[1] + ' % des ' + maxHP + ' PV max)' +
    (immunite ? '\nImmunité / aucun dégât.' :
      range[0] >= defender.curHP() ? '\nK.O. garanti sur les PV actuels.' :
      range[1] >= defender.curHP() ? '\nK.O. possible selon le jet.' :
      '\nPas de K.O. en un coup.');
  return {resume, desc, range, pourcent: pct, immunite,
    damage: res.damage, gen: genNum, move: move.name,
    move_type: move.type, move_categorie: move.category,
    attaquant: {espece: attacker.name, talent: attacker.ability || '',
      objet: attacker.item || '', nature: attacker.nature,
      niveau: attacker.level, statut: attacker.status || '',
      tera: attacker.teraType || '', stats: attacker.stats},
    defenseur: {espece: defender.name, talent: defender.ability || '',
      objet: defender.item || '', nature: defender.nature,
      niveau: defender.level, statut: defender.status || '',
      tera: defender.teraType || '', stats: defender.stats,
      pv_max: maxHP, pv_actuels: defender.curHP()},
    moteur: '@smogon/calc (MIT)'};
}

async function main() {
  const args = process.argv.slice(2);
  let input;
  if (args.length >= 3) {
    input = {attacker: {species: args[0]}, defender: {species: args[1]},
      move: args[2], gen: args[3] ? Number(args[3]) : 9};
  } else {
    let data = '';
    for await (const chunk of process.stdin) data += chunk;
    if (!data.trim())
      erreur('attaquant, défenseur et attaque sont requis ' +
        '(JSON sur stdin ou arguments)');
    input = JSON.parse(data);
  }
  console.log(JSON.stringify(calculer(input)));
}

if (process.argv[1] && process.argv[1].endsWith('calc-bridge.mjs')) {
  main().catch(e => {
    console.error(String(e && e.message ? e.message : e).split('\n')[0]);
    process.exit(1);
  });
}
