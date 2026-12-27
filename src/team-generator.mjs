// Pokemon Showdown Forge — générateur de teams (aléatoire + critères),
// tous les formats du serveur principal.
//
// Légalité par construction : les sets du pool (src/format-data.mjs,
// généré par tools/build_format_data.mjs) ont été validés un par un
// contre CHAQUE format avec le vrai validateur d'équipe du serveur
// amont officiel (smogon/pokemon-showdown, MIT). Le générateur ne
// pioche que dans les sets légaux du format choisi, applique les
// clauses d'équipe du format (espèces, objets, monotype, taille,
// niveau, SP Champions…) et auto-valide la team avant de l'afficher :
// une team illégale n'est jamais présentée comme prête.
// Aucun réseau, aucune donnée personnelle. Embarquable tel quel dans la
// Forge intégrée / PWA (imports remplacés) : garder le code sans
// syntaxe Node, sauf le bloc CLI en bas.
import {analyserEquipe, toID, estMegaPierre, eff, TYPES18}
  from './team-analysis.mjs';
import {FORMAT_DATA} from './format-data.mjs';

export const ARCHETYPES = ['aleatoire', 'balance', 'offense', 'stall',
  'pluie', 'soleil', 'sable'];

// Décodage des données embarquées (tableaux compacts -> objets).
const ROLES_REF = ['hazard', 'removal', 'pivot', 'breaker', 'wall',
  'support', 'sweeper', 'speed', 'mega'];
const ARCH_REF = ['balance', 'offense', 'stall', 'pluie', 'soleil',
  'sable', 'neige'];
const TYPES_REF = [...TYPES18, 'Stellar'];
const demasquer = (masque, ref) =>
  ref.filter((_, i) => masque & (1 << i));
const SETS = FORMAT_DATA.sets.map(s => ({
  espece: s[0], item: s[1], ability: s[2], nature: s[3],
  evs: {hp: s[4][0], atk: s[4][1], def: s[4][2], spa: s[4][3],
    spd: s[4][4], spe: s[4][5]},
  moves: s[5], teraType: s[6], types: demasquer(s[7], TYPES_REF),
  roles: demasquer(s[8], ROLES_REF), arch: demasquer(s[9], ARCH_REF),
  color: s[10], baseSpecies: s[11], bst: s[12],
  stats: {hp: s[13][0], atk: s[13][1], def: s[13][2], spa: s[13][3],
    spd: s[13][4], spe: s[13][5]},
  tierRang: s[14] ?? 45, prio: s[15] ?? 3, nfe: !!s[16],
}));
const FORMATS = FORMAT_DATA.formats.map(f => ({
  id: f[0], nom: f[1], section: f[2], type: f[3], raison: f[4],
  gameType: f[5], taille: f[6], niveau: f[7], champions: !!f[8],
  gen: f[9], evMode: f[10], itemMode: f[11], abilityMode: f[12],
  natureMode: f[13], speciesClause: !!f[14], itemClause: !!f[15],
  sameType: !!f[16], sameColor: !!f[17], abilityClause: !!f[18],
  teraBanned: !!f[19], picked: f[20], sameStat: !!f[21],
  batonPassClause: !!f[22], itemAlternates: f[23] || [],
  evIllimite: !!f[24],
}));
const PAR_ID = new Map(FORMATS.map(f => [f.id, f]));

function decoderIndices(chaine) {
  if (!chaine) return [];
  const out = [];
  let courant = 0;
  for (const part of chaine.split(',')) {
    courant += parseInt(part, 36);
    out.push(courant);
  }
  return out;
}
const LEGAUX = new Map(Object.entries(FORMAT_DATA.legal)
  .map(([id, chaine]) => [id, decoderIndices(chaine)]));

export const FORMATS_GENERATEUR = FORMATS.map(f => ({
  id: f.id, nom: f.nom, section: f.section, type: f.type,
  raison: f.raison, gameType: f.gameType, taille: f.taille,
  niveau: f.niveau, champions: f.champions, gen: f.gen,
  pool: (LEGAUX.get(f.id) || []).length,
}));
export const FORMAT_DATA_DATE = FORMAT_DATA.date;

// Accès au pool validé pour l'extraction/complétion depuis un replay.
export function metaFormat(id) {
  return PAR_ID.get(ALIAS[toID(id)] || toID(id)) || null;
}
export function setsLegaux(formatId) {
  const meta = metaFormat(formatId);
  if (!meta) return [];
  return (LEGAUX.get(meta.id) || []).map(idx => SETS[idx]);
}
export function tousLesSets() { return SETS; }
export function rendreSetPourFormat(set, meta, itemOverride) {
  return rendreSet(set, meta, itemOverride);
}

const ALIAS = {
  champions: 'gen9championsbssregmd',
  gen9ou: 'gen9ou',
  ou: 'gen9ou',
};

function rngSeed(seed) {
  let a = (Number(seed) || Math.floor(Math.random() * 2 ** 31)) >>> 0;
  return () => {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

function evsPour(set, meta) {
  if (meta.evMode === 'none') return {};
  if (meta.evMode === 'max')
    return {hp: 252, atk: 252, def: 252, spa: 252, spd: 252, spe: 252};
  if (meta.evMode === 'sp') {
    const valeurs = Object.values(set.evs);
    const total = valeurs.reduce((a, b) => a + b, 0);
    if (total <= 66 && Math.max(...valeurs) <= 32) return {...set.evs};
    const conv = v => v >= 200 ? 32 : v >= 100 ? 20 : v >= 50 ? 12 :
      v > 0 ? 2 : 0;
    const sp = {};
    for (const [k, v] of Object.entries(set.evs)) if (v) sp[k] = conv(v);
    let tot = Object.values(sp).reduce((a, b) => a + b, 0);
    for (const k of Object.keys(sp).sort((a, b) => sp[a] - sp[b])) {
      while (tot > 66 && sp[k] > 0) { sp[k]--; tot--; }
    }
    return sp;
  }
  // Set Champions (SP) rendu dans un format EV : convertir en vraie
  // répartition EV (32 SP -> 252 EV) au lieu d'afficher 2/32/32.
  const valeurs = Object.values(set.evs);
  const total = valeurs.reduce((a, b) => a + b, 0);
  if (total <= 66 && Math.max(...valeurs) <= 32 && total > 0) {
    const evs = {};
    for (const [k, v] of Object.entries(set.evs))
      if (v) evs[k] = Math.min(252, v * 8);
    let tot = Object.values(evs).reduce((a, b) => a + b, 0);
    for (const k of Object.keys(evs).sort((a, b) => evs[a] - evs[b])) {
      while (tot > 510 && evs[k] > 0) { evs[k] -= 4; tot -= 4; }
    }
    return evsPourFormat(evs, meta);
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

// Set au format attendu par l'analyseur + rendu paste.
function rendreSet(set, meta, itemOverride) {
  return {
    espece: estMegaPierre(set.item) ? set.baseSpecies : set.espece,
    item: meta.itemMode === 'none' ? '' :
      (itemOverride !== undefined ? itemOverride : set.item),
    ability: meta.abilityMode === 'none' ? '' : set.ability,
    nature: meta.natureMode === 'none' ? 'Serious' : set.nature,
    level: meta.niveau || 100,
    evs: evsPour(set, meta),
    moves: [...set.moves],
    // Tera toujours renseigné quand le format le permet (défaut :
    // premier type, STAB renforcé) plutôt qu'un champ vide.
    tera: meta.teraBanned ? '' : (set.teraType || set.types[0] || ''),
    ivs: {}, surnom: '', gender: '',
    types: set.types, roles: set.roles, arch: set.arch,
    baseSpecies: set.baseSpecies, color: set.color, bst: set.bst,
    tierRang: set.tierRang, nfe: set.nfe,
  };
}

export function setVersPaste(s, meta) {
  const noms = {hp: 'HP', atk: 'Atk', def: 'Def', spa: 'SpA', spd: 'SpD',
    spe: 'Spe'};
  const lignes = [s.espece + (s.item ? ' @ ' + s.item : '')];
  if (s.ability) lignes.push('Ability: ' + s.ability);
  if (meta.niveau) lignes.push('Level: ' + meta.niveau);
  if (s.tera) lignes.push('Tera Type: ' + s.tera);
  const evs = Object.entries(s.evs).filter(([, v]) => v > 0)
    .map(([k, v]) => v + ' ' + noms[k]).join(' / ');
  if (evs) lignes.push('EVs: ' + evs);
  if (meta.natureMode !== 'none' && s.nature)
    lignes.push(s.nature + ' Nature');
  for (const m of s.moves) lignes.push('- ' + m);
  return lignes.join('\n');
}

// Auto-validation interne : clauses d'équipe du format + appartenance
// de chaque set à la matrice de légalité validée par l'oracle amont.
// 4 moves obligatoires par Pokémon (règle Eric-Carl, 27 déc. 2026).
// Seule exception : Metronome Battle, dont le validateur du format
// impose exactement 1 move (Metronome). Les Custom Games autorisent
// jusqu'à 24 moves, on y génère quand même 4.
export function movesAttendus(meta) {
  return meta && meta.id === 'gen9metronomebattle' ? 1 : 4;
}

function validerInterne(sets, meta, indices) {
  const problemes = [];
  const attendu = movesAttendus(meta);
  for (const s of sets) {
    if (s.moves.length !== attendu)
      problemes.push(s.espece + ' : ' + s.moves.length +
        ' moves ≠ ' + attendu + ' obligatoires');
  }
  const legaux = new Set(LEGAUX.get(meta.id) || []);
  indices.forEach((idx, i) => {
    if (!legaux.has(idx))
      problemes.push(sets[i].espece + ' : set non validé pour ce format');
  });
  if (sets.length !== meta.taille)
    problemes.push('Taille d\'équipe ' + sets.length + ' ≠ ' + meta.taille);
  if (meta.speciesClause) {
    const bases = sets.map(s => toID(s.baseSpecies));
    if (new Set(bases).size !== bases.length)
      problemes.push('Species Clause violée');
  }
  if (meta.itemClause) {
    const items = sets.map(s => toID(s.item)).filter(Boolean);
    if (new Set(items).size !== items.length)
      problemes.push('Item Clause violée');
  }
  if (meta.abilityClause) {
    const abs = sets.map(s => toID(s.ability)).filter(Boolean);
    if (new Set(abs).size !== abs.length)
      problemes.push('Ability Clause violée');
  }
  if (meta.sameType) {
    const commun = TYPES18.filter(t =>
      sets.every(s => s.types.includes(t)));
    if (!commun.length) problemes.push('Same Type Clause violée');
  }
  if (meta.sameColor) {
    const couleurs = new Set(sets.map(s => s.color));
    if (couleurs.size !== 1) problemes.push('Same Color Clause violée');
  }
  if (meta.id.includes('monoletter')) {
    const lettres = new Set(sets.map(s => s.espece.charAt(0)));
    if (lettres.size !== 1) problemes.push('Monoletter violé');
  }
  return problemes;
}

const SETUP_MOVES = ['swordsdance', 'dragondance', 'quiverdance',
  'calmmind', 'nastyplot', 'bulkup', 'shellsmash', 'shiftgear',
  'tailglow', 'victorydance', 'filletaway', 'clangoroussoul',
  'geomancy', 'bellydrum', 'curse', 'coil', 'irondefense',
  'acidarmor', 'cosmicpower', 'stockpile', 'growth', 'workup',
  'honeclaws', 'poweruppunch', 'fellstinger', 'trailblaze',
  'flamecharge', 'aquastep', 'agility', 'rockpolish', 'autotomize',
  'minimize', 'doubleteam', 'acupressure', 'substitute', 'ingrain',
  'aquaring', 'leechseed', 'meanlook', 'block', 'spiderweb',
  'fairylock', 'anchorshot', 'spiritshackle', 'thousandwaves',
  'silverwind', 'ominouswind', 'ancientpower', 'chargebeam',
  'meteorbeam', 'scaleshot', 'steelroller', 'clangingscales',
  'partingshot', 'flipturn', 'uturn', 'voltswitch', 'teleport',
  'chillyreception', 'shedtail', 'wish', 'healingwish', 'lunardance'];
const ROLES_VOULUS = {
  balance: ['hazard', 'removal', 'pivot', 'breaker', 'wall', 'speed'],
  offense: ['hazard', 'breaker', 'sweeper', 'speed', 'pivot', 'breaker'],
  stall: ['hazard', 'wall', 'wall', 'removal', 'support', 'wall'],
  pluie: ['pluie', 'breaker', 'pivot', 'hazard', 'speed', 'wall'],
  soleil: ['soleil', 'breaker', 'hazard', 'pivot', 'speed', 'wall'],
  sable: ['sable', 'hazard', 'wall', 'breaker', 'removal', 'speed'],
};

// --- Qualité de teambuilding (chantier 27 déc. 2026) ---
// Rang cible du format : ne pas mélanger Ubers et LC/NFE dans un
// format tieré. null = format libre (custom, draft, OM…) : pas de
// filtre, seulement la pondération qualité.
export function rangCibleFormat(meta) {
  const id = meta.id;
  // Tiers amont non fiables avant la Gen 4 (Illegal partout) :
  // pas de filtre, seulement la pondération BST/source.
  if (meta.gen && meta.gen < 4) return null;
  if (/customgame|draft/.test(id)) return null;
  if (/anythinggoes/.test(id)) return 95;
  if (/ubersuu/.test(id)) return 82;
  if (/ubers/.test(id)) return 90;
  if (/(^|gen\d)lc|baby/.test(id)) return 10;
  if (/champions|vgc|bss/.test(id)) return 72;
  if (/doublesou|doubles$/.test(id)) return 72;
  if (/ou$/.test(id)) return 75;
  if (/uu$/.test(id)) return 65;
  if (/ru$/.test(id)) return 55;
  if (/nu$/.test(id)) return 45;
  if (/pu$/.test(id)) return 35;
  if (/zu$/.test(id)) return 25;
  return null;
}
export function libelleTier(rang) {
  if (rang >= 100) return 'AG';
  if (rang >= 90) return 'Uber';
  if (rang >= 80) return 'UUBL';
  if (rang >= 75) return 'OU';
  if (rang >= 65) return 'UU';
  if (rang >= 60) return 'RUBL';
  if (rang >= 55) return 'RU';
  if (rang >= 50) return 'NUBL';
  if (rang >= 45) return 'NU';
  if (rang >= 40) return 'PUBL';
  if (rang >= 35) return 'PU';
  if (rang >= 30) return 'ZUBL';
  if (rang >= 25) return 'ZU';
  if (rang >= 15) return 'NFE';
  return 'LC';
}
const RECOVERY_Q = ['recover', 'roost', 'slackoff', 'softboiled',
  'milkdrink', 'moonlight', 'morningsun', 'synthesis', 'shoreup',
  'strengthsap', 'wish', 'rest', 'leechseed', 'painsplit',
  'drainpunch', 'gigadrain', 'hornleech', 'leechlife'];
const PRIORITE_Q = ['suckerpunch', 'shadowsneak', 'aquajet',
  'machpunch', 'bulletpunch', 'iceshard', 'extremespeed',
  'accelerock', 'firstimpression', 'grassyglide', 'fakeout',
  'quickattack', 'vacuumwave', 'watershuriken', 'thunderclap'];
const ECRANS_Q = ['reflect', 'lightscreen', 'auroraveil'];
const PIECES_Q = ['stealthrock', 'spikes', 'toxicspikes', 'stickyweb'];

// Qualité intrinsèque d'un set pour le format : proximité de tier,
// source (curé/factory > random), cohérence spread/objet/moves.
// Un set gimmick (offensif sur un mur lent, Choice + setup, Light
// Clay sans écrans…) est fortement pénalisé.
export function qualiteSet(set, meta) {
  let q = set.bst / 12;
  q += [10, 6, 2, 0][Math.min(set.prio, 3)] || 0;
  const cible = rangCibleFormat(meta);
  if (cible !== null) {
    const ecart = cible - set.tierRang;
    if (ecart > 0) q -= ecart * 1.6;
    else q += Math.min(-ecart, 15) * 0.4;
    if (set.nfe && cible > 20) q -= 25;
    // VGC/BSS : les restreints (Uber/AG) sont limités en nombre,
    // ne pas en empiler par défaut.
    if (/vgc|bss/.test(meta.id) && set.tierRang >= 90) q -= 30;
  }
  const moves = set.moves.map(toID);
  const item = toID(set.item);
  if (set.evs.atk >= 200 && set.stats.atk <= 65) q -= 14;
  if (set.evs.spa >= 200 && set.stats.spa <= 65) q -= 14;
  if (set.evs.spe >= 200 && set.stats.spe <= 50) q -= 7;
  if (['choiceband', 'choicespecs', 'choicescarf'].includes(item) &&
      moves.some(m => SETUP_MOVES.includes(m) ||
        ['stealthrock', 'defog', 'recover', 'roost'].includes(m)))
    q -= 16;
  if (item === 'lightclay' && !moves.some(m => ECRANS_Q.includes(m)))
    q -= 16;
  if (item === 'eviolite' && !set.nfe) q -= 16;
  if (set.evs.def + set.evs.spd >= 400 &&
      !moves.some(m => RECOVERY_Q.includes(m)) &&
      !moves.some(m => ECRANS_Q.includes(m))) q -= 8;
  if (moves.some(m => ['dragondance', 'quiverdance', 'swordsdance',
        'nastyplot', 'calmmind'].includes(m)) &&
      set.evs.atk < 100 && set.evs.spa < 100) q -= 8;
  return q;
}

// Génère une team légale et raisonnablement solide selon les critères.
// criteres: {format (id Showdown ou alias champions/gen9ou), archetype,
// inclure:[espèces], exclureEspeces:[], exclureTypes:[],
// mega:'auto'|'requise'|'interdite'|nomEspèce, seed}
export function genererTeam(criteres = {}) {
  const demande = criteres.format || 'champions';
  const id = ALIAS[toID(demande)] || toID(demande);
  const meta = PAR_ID.get(id);
  if (!meta) throw new Error('Format inconnu : ' + demande +
    ' (utiliser un id de format du serveur principal, ex. gen9ou, ' +
    'gen9uu, gen9championsvgc2026regmd)');
  if (meta.type === 'random') throw new Error(meta.nom +
    ' : format à équipes aléatoires, il n\'y a pas de team à ' +
    'construire ni à coller.');
  if (meta.type === 'exclu') throw new Error(meta.nom +
    ' : génération non couverte — ' + meta.raison);

  const rand = rngSeed(criteres.seed);
  const archetype = ARCHETYPES.includes(criteres.archetype) &&
    criteres.archetype !== 'aleatoire' ? criteres.archetype :
    ['balance', 'offense', 'stall', 'pluie', 'soleil', 'sable']
      [Math.floor(rand() * 6)];
  const exclEspeces = new Set((criteres.exclureEspeces || []).map(toID));
  const exclTypes = new Set((criteres.exclureTypes || []).map(
    t => t.charAt(0).toUpperCase() + t.slice(1).toLowerCase()));
  const megaCrit = criteres.mega || 'auto';
  const doubles = meta.gameType !== 'singles';

  let pool = (LEGAUX.get(meta.id) || []).filter(idx => {
    const s = SETS[idx];
    if (exclEspeces.has(toID(s.espece)) ||
        exclEspeces.has(toID(s.baseSpecies))) return false;
    if (s.types.some(t => exclTypes.has(t))) return false;
    if (megaCrit === 'interdite' && estMegaPierre(s.item)) return false;
    if (meta.batonPassClause && s.moves.map(toID).includes('batonpass') &&
        s.moves.map(toID).some(m => SETUP_MOVES.includes(m)))
      return false;
    return true;
  });
  if (!pool.length) throw new Error(
    'Aucun set légal ne survit à ces critères dans ' + meta.nom + '.');

  // Contraintes d'équipe homogène : on choisit le type/couleur/lettre
  // qui laisse le plus gros pool (sauf espèces imposées, voir plus bas).
  const imposesNoms = criteres.inclure || [];
  function restreindre(cle, valeurImposee) {
    const compte = new Map();
    for (const idx of pool) {
      for (const v of cle(SETS[idx]))
        compte.set(v, (compte.get(v) || 0) + 1);
    }
    let choix = valeurImposee;
    if (!choix) {
      choix = [...compte.entries()].sort((a, b) => b[1] - a[1])[0][0];
    }
    pool = pool.filter(idx => cle(SETS[idx]).includes(choix));
    return choix;
  }
  let typeCommun = '', couleurCommune = '', lettreCommune = '';
  const imposeSet = nom => pool.filter(idx =>
    toID(SETS[idx].espece) === toID(nom) ||
    toID(SETS[idx].baseSpecies) === toID(nom));
  if (meta.sameType) {
    const typesImposes = imposesNoms.flatMap(nom =>
      imposeSet(nom).flatMap(idx => SETS[idx].types));
    typeCommun = restreindre(s => s.types,
      typesImposes.length ? typesImposes[0] : '');
  }
  if (meta.sameColor) {
    const couleurs = imposesNoms.flatMap(nom =>
      imposeSet(nom).map(idx => SETS[idx].color));
    couleurCommune = restreindre(s => [s.color],
      couleurs.length ? couleurs[0] : '');
  }
  if (meta.id.includes('monoletter')) {
    lettreCommune = restreindre(s => [s.espece.charAt(0)],
      imposesNoms.length ? imposesNoms[0].charAt(0).toUpperCase() : '');
  }

  let statCommune = '';
  if (meta.sameStat) {
    const stats = ['hp', 'atk', 'def', 'spa', 'spd', 'spe'];
    const compte = stats.map(st => [st, pool.filter(idx =>
      SETS[idx].stats[st] > 100).length]);
    statCommune = compte.sort((a, b) => b[1] - a[1])[0][0];
    pool = pool.filter(idx => SETS[idx].stats[statCommune] > 100);
  }
  const imposes = [];
  for (const nom of imposesNoms) {
    const options = imposeSet(nom);
    if (!options.length) throw new Error('Pokémon imposé illégal ou ' +
      'introuvable dans ' + meta.nom + ' : ' + nom +
      ' (espèce absente du format, bannie, ou exclue par les critères)');
    imposes.push(options[Math.floor(rand() * options.length)]);
  }
  if (megaCrit && !['auto', 'requise', 'interdite'].includes(megaCrit)) {
    const options = pool.filter(idx =>
      toID(SETS[idx].baseSpecies) === toID(megaCrit) &&
      estMegaPierre(SETS[idx].item));
    if (!options.length) throw new Error('Méga imposée illégale ou ' +
      'introuvable dans ' + meta.nom + ' : ' + megaCrit);
    if (!imposes.some(idx =>
        toID(SETS[idx].baseSpecies) === toID(megaCrit)))
      imposes.push(options[0]);
  }
  if (imposes.length > meta.taille) throw new Error(
    'Plus de Pokémon imposés (' + imposes.length + ') que de places (' +
    meta.taille + ') dans ' + meta.nom + '.');
  if (megaCrit === 'requise' &&
      !pool.some(idx => estMegaPierre(SETS[idx].item)))
    throw new Error('Méga requise mais aucune Méga-pierre légale dans ' +
      meta.nom + '.');

  // Cohérence de tier : dans un format tieré, écarter les espèces
  // très en dessous du niveau du format (LC/NFE en Ubers/OU…), sauf
  // imposées explicitement. Relâchement progressif si le pool
  // restant est trop petit pour assembler (formats étroits).
  {
    const cible = rangCibleFormat(meta);
    if (cible !== null && !meta.sameType && !meta.sameColor) {
      const gardeImposes = new Set(imposes);
      for (let marge = 24; marge <= 72; marge += 12) {
        const filtre = pool.filter(idx => gardeImposes.has(idx) ||
          (cible <= 10 ? SETS[idx].tierRang <= 20 :
            SETS[idx].tierRang >= cible - marge &&
            !(SETS[idx].nfe && cible > 20)));
        const especes = new Set(filtre.map(idx =>
          toID(SETS[idx].baseSpecies)));
        if (especes.size >= Math.max(meta.taille * 4, 24) ||
            marge === 72) { pool = filtre; break; }
      }
    }
  }

  const rolesVoulus = ROLES_VOULUS[archetype].slice(0, meta.taille);
  function compatible(idx, team) {
    const s = SETS[idx];
    if (meta.speciesClause && team.some(t =>
        toID(SETS[t].baseSpecies) === toID(s.baseSpecies))) return false;
    if (!meta.speciesClause && team.some(t =>
        toID(SETS[t].espece) === toID(s.espece))) return false;
    if (meta.abilityClause && s.ability && team.some(t =>
        toID(SETS[t].ability) === toID(s.ability))) return false;
    if (estMegaPierre(s.item) && team.some(t =>
        estMegaPierre(SETS[t].item))) return false;
    return true;
  }

  function assembler() {
    const team = [...imposes];
    // Échantillonnage pondéré par la qualité du set (tier, source,
    // cohérence) au lieu d'un tirage uniforme dans tout le pool.
    const melange = [...pool]
      .map(idx => [Math.pow(rand(),
        1 / Math.max(1, qualiteSet(SETS[idx], meta) + 30)), idx])
      .sort((a, b) => b[0] - a[0]).map(([, idx]) => idx);
    for (const role of rolesVoulus) {
      if (team.length >= meta.taille) break;
      if (team.some(idx => SETS[idx].roles.includes(role) ||
          SETS[idx].arch.includes(role)) &&
          !['wall', 'breaker'].includes(role)) continue;
      const candidat = melange.find(idx => compatible(idx, team) &&
        (SETS[idx].roles.includes(role) ||
         SETS[idx].arch.includes(role)) &&
        (SETS[idx].arch.includes(archetype) || rand() < 0.4));
      if (candidat !== undefined) team.push(candidat);
    }
    for (const idx of melange) {
      if (team.length >= meta.taille) break;
      if (compatible(idx, team) &&
          (SETS[idx].arch.includes(archetype) || rand() < 0.3))
        team.push(idx);
    }
    for (const idx of melange) {
      if (team.length >= meta.taille) break;
      if (compatible(idx, team)) team.push(idx);
    }
    return team.slice(0, meta.taille);
  }

  function legaliserObjets(team, meta) {
    const vus = new Set();
    return team.map(idx => {
      const set = SETS[idx];
      let item = set.item;
      if (meta.itemClause && item && vus.has(toID(item)) &&
          !estMegaPierre(item)) {
        const alt = meta.itemAlternates.find(a =>
          !vus.has(toID(a)) && toID(a) !== toID(item));
        if (alt) item = alt;
      }
      if (item) vus.add(toID(item));
      return rendreSet(set, meta, item);
    });
  }

  function noter(team) {
    const sets = team.map(idx => SETS[idx]);
    let score = 0;
    const roles = new Set(sets.flatMap(s => s.roles));
    score += roles.size * 4;
    score += sets.filter(s => s.arch.includes(archetype)).length * 3;
    if (archetype === 'pluie' || archetype === 'soleil' ||
        archetype === 'sable') {
      score += sets.filter(s => s.arch.includes(archetype)).length * 4;
    }
    const types = new Set(sets.flatMap(s => s.types));
    score += types.size * 2;
    // Faiblesses partagées : pénalité si 3+ membres faibles au même type.
    for (const t of TYPES18) {
      const faibles = sets.filter(s => eff(t, s.types) > 1).length;
      if (faibles >= 3) score -= (faibles - 2) * 5;
      const immunises = sets.filter(s => eff(t, s.types) === 0).length;
      if (immunises) score += 2;
    }
    score += sets.reduce((a, s) => a + s.bst, 0) / sets.length / 25;
    // Objets en double : pénalisés même hors Item Clause (qualité).
    const items = sets.map(s => toID(s.item)).filter(Boolean);
    score -= (items.length - new Set(items).size) * 35;
    if (doubles) {
      const moves = sets.flatMap(s => s.moves.map(toID));
      score += moves.filter(m => ['protect', 'fakeout', 'tailwind',
        'followme', 'ragepowder', 'helpinghand', 'wideguard',
        'trickroom', 'icywind', 'electroweb'].includes(m)).length * 3;
      score -= moves.filter(m => ['stealthrock', 'spikes',
        'toxicspikes'].includes(m)).length * 4;
    }
    if (!doubles && meta.gen >= 4) {
      const moves = sets.flatMap(s => s.moves.map(toID));
      if (moves.some(m => ['stealthrock', 'spikes', 'toxicspikes',
          'stickyweb'].includes(m))) score += 6;
      if (moves.some(m => ['rapidspin', 'defog', 'mortalspin',
          'tidyup', 'courtchange'].includes(m))) score += 5;
    }
    // Qualité des sets + cohérence de tier : le cœur de la note.
    score += sets.reduce((a, s) => a + qualiteSet(s, meta), 0) / 2;
    const rangs = sets.map(s => s.tierRang);
    score -= (Math.max(...rangs) - Math.min(...rangs)) * 0.5;
    // Anti-synergies : Defog/Court Change enlèvent aussi nos écrans
    // et nos pièges ; les spins, non.
    {
      const moves = sets.flatMap(s => s.moves.map(toID));
      const defog = moves.some(m => ['defog', 'courtchange']
        .includes(m));
      if (defog && moves.some(m => ECRANS_Q.includes(m))) score -= 20;
      if (defog && moves.some(m => PIECES_Q.includes(m))) score -= 12;
      // Contrôle de vitesse : rapide, Scarf, priorité ou Tailwind.
      const controle = sets.some(s => s.stats.spe >= 100 ||
        toID(s.item) === 'choicescarf') ||
        moves.some(m => PRIORITE_Q.includes(m) ||
          ['tailwind', 'trickroom'].includes(m));
      if (meta.taille >= 6 && meta.gen >= 4)
        score += controle ? 8 : -14;
    }
    return score;
  }

  let meilleur = null;
  for (let essai = 0; essai < 250; essai++) {
    const team = assembler();
    if (team.length < meta.taille) continue;
    if (megaCrit === 'requise' &&
        !team.some(idx => estMegaPierre(SETS[idx].item))) continue;
    const sets = legaliserObjets(team, meta);
    if (validerInterne(sets, meta, team).length) continue;
    const score = noter(team);
    if (!meilleur || score > meilleur.score)
      meilleur = {team, sets, score};
  }
  if (!meilleur) throw new Error('Impossible d\'assembler une team ' +
    'légale de ' + meta.taille + ' dans ' + meta.nom +
    ' avec ces critères (pool trop réduit ?).');

  const sets = meilleur.sets;
  const problemes = validerInterne(sets, meta, meilleur.team);
  if (problemes.length) throw new Error('Team générée rejetée par ' +
    'l\'auto-validation : ' + problemes.join(' ; '));

  const paste = sets.map(s => setVersPaste(s, meta)).join('\n\n');
  const analyse = analyserEquipe(sets, 9,
    {format: meta.champions ? 'champions' : 'classique'});
  const controles = [
    'Format : ' + meta.nom + ' (' + meta.id + ')',
    'Sets validés un par un contre ce format (validateur officiel ' +
      'amont, données du ' + FORMAT_DATA.date + ') : oui',
    'Taille : ' + sets.length + '/' + meta.taille +
      (meta.picked ? ' (pick-' + meta.picked + ' en combat)' : ''),
  ];
  if (meta.speciesClause) controles.push('Species Clause : oui');
  if (meta.itemClause) controles.push('Item Clause : oui');
  if (meta.abilityClause) controles.push('Ability Clause : oui');
  if (typeCommun) controles.push('Type commun : ' + typeCommun);
  if (couleurCommune) controles.push('Couleur commune : ' + couleurCommune);
  if (lettreCommune) controles.push('Lettre commune : ' + lettreCommune);
  if (statCommune) controles.push('Stat de base commune > 100 : ' +
    statCommune.toUpperCase());
  controles.push(movesAttendus(meta) === 1
    ? '1 move par Pokémon (Metronome, imposé par le format) : oui'
    : '4 capacités par Pokémon : oui');
  const megas = sets.filter(s => estMegaPierre(s.item));
  controles.push('Méga-pierres : ' + megas.length);
  // Tiers explicites (listes amont officielles embarquées) + date
  // des données, avec avertissement si elles datent.
  controles.push('Tiers (données amont du ' + FORMAT_DATA.date +
    ') : ' + sets.map(s => s.espece + ' ' +
      libelleTier(s.tierRang)).join(', '));
  {
    const ageJours = Math.floor((Date.now() -
      Date.parse(FORMAT_DATA.date)) / 86400000);
    if (ageJours > 45) controles.push('⚠️ Données tiers/banlists ' +
      'du ' + FORMAT_DATA.date + ' (' + ageJours + ' jours) : ' +
      'possiblement périmées, mise à jour automatique en attente.');
  }
  if (meta.evMode === 'sp')
    controles.push('SP ≤ 32/stat, ≤ 66 total, niveau 50 : oui');
  else if (meta.evMode === 'ev')
    controles.push('EV ≤ 252/stat, ≤ 510 total : oui');
  if (meta.niveau && meta.evMode !== 'sp')
    controles.push('Niveau ' + meta.niveau + ' : oui');
  return {
    format: meta.id, formatNom: meta.nom,
    formatAnalyse: meta.champions ? 'champions' : 'classique',
    archetype, paste, controles, analyse, score: meilleur.score,
    especes: sets.map(s => s.espece),
  };
}

// CLI : stdin JSON {format, archetype, inclure, exclureEspeces,
// exclureTypes, mega, seed} ou {listeFormats: true}
if (typeof process !== 'undefined' && process.argv &&
    process.argv[1] && process.argv[1].endsWith('team-generator.mjs')) {
  let data = '';
  process.stdin.on('data', c => data += c);
  process.stdin.on('end', () => {
    try {
      const input = JSON.parse(data || '{}');
      if (input.listeFormats) {
        console.log(JSON.stringify({formats: FORMATS_GENERATEUR,
          date: FORMAT_DATA_DATE}));
        return;
      }
      const r = genererTeam(input);
      console.log(JSON.stringify({format: r.format,
        formatNom: r.formatNom, formatAnalyse: r.formatAnalyse,
        archetype: r.archetype, paste: r.paste,
        controles: r.controles, especes: r.especes,
        verdict: r.analyse.verdict, resume_analyse: r.analyse.resume}));
    } catch (e) {
      console.error(String(e && e.message ? e.message : e).split('\n')[0]);
      process.exit(1);
    }
  });
}
