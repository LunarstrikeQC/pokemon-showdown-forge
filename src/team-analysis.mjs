// Pokemon Showdown Forge — analyse d'équipe expliquée (forces, failles,
// suggestions priorisées), pas seulement un réaffichage du paste.
// Données espèces/attaques/types : @smogon/calc (MIT), déjà la seule
// dépendance du projet. Aucun réseau, aucune donnée personnelle.
// Ce fichier est aussi embarqué tel quel (import remplacé par window.calc)
// dans la Forge intégrée à Protocole X : garder le code sans syntaxe Node.
import {Generations, Pokemon} from '@smogon/calc';

export const TYPES18 = ['Normal', 'Fire', 'Water', 'Electric', 'Grass', 'Ice',
  'Fighting', 'Poison', 'Ground', 'Flying', 'Psychic', 'Bug', 'Rock',
  'Ghost', 'Dragon', 'Dark', 'Steel', 'Fairy'];
export const TYPE_FR = {Normal: 'Normal', Fire: 'Feu', Water: 'Eau',
  Electric: 'Électrik', Grass: 'Plante', Ice: 'Glace', Fighting: 'Combat',
  Poison: 'Poison', Ground: 'Sol', Flying: 'Vol', Psychic: 'Psy',
  Bug: 'Insecte', Rock: 'Roche', Ghost: 'Spectre', Dragon: 'Dragon',
  Dark: 'Ténèbres', Steel: 'Acier', Fairy: 'Fée', Stellar: 'Stellaire'};

const CHART = {Normal: {Rock: .5, Ghost: 0, Steel: .5},
  Fire: {Fire: .5, Water: .5, Grass: 2, Ice: 2, Bug: 2, Rock: .5, Dragon: .5, Steel: 2},
  Water: {Fire: 2, Water: .5, Grass: .5, Ground: 2, Rock: 2, Dragon: .5},
  Electric: {Water: 2, Electric: .5, Grass: .5, Ground: 0, Flying: 2, Dragon: .5},
  Grass: {Fire: .5, Water: 2, Grass: .5, Poison: .5, Ground: 2, Flying: .5, Bug: .5, Rock: 2, Dragon: .5, Steel: .5},
  Ice: {Fire: .5, Water: .5, Grass: 2, Ice: .5, Ground: 2, Flying: 2, Dragon: 2, Steel: .5},
  Fighting: {Normal: 2, Ice: 2, Poison: .5, Flying: .5, Psychic: .5, Bug: .5, Rock: 2, Ghost: 0, Dark: 2, Steel: 2, Fairy: .5},
  Poison: {Grass: 2, Poison: .5, Ground: .5, Rock: .5, Ghost: .5, Steel: 0, Fairy: 2},
  Ground: {Fire: 2, Electric: 2, Grass: .5, Poison: 2, Flying: 0, Bug: .5, Rock: 2, Steel: 2},
  Flying: {Electric: .5, Grass: 2, Fighting: 2, Bug: 2, Rock: .5, Steel: .5},
  Psychic: {Fighting: 2, Poison: 2, Psychic: .5, Dark: 0, Steel: .5},
  Bug: {Fire: .5, Grass: 2, Fighting: .5, Poison: .5, Flying: .5, Psychic: 2, Ghost: .5, Dark: 2, Steel: .5, Fairy: .5},
  Rock: {Fire: 2, Ice: 2, Fighting: .5, Ground: .5, Flying: 2, Bug: 2, Steel: .5},
  Ghost: {Normal: 0, Psychic: 2, Ghost: 2, Dark: .5},
  Dragon: {Dragon: 2, Steel: .5, Fairy: 0},
  Dark: {Fighting: .5, Psychic: 2, Ghost: 2, Dark: .5, Fairy: .5},
  Steel: {Fire: .5, Water: .5, Electric: .5, Ice: 2, Rock: 2, Steel: .5, Fairy: 2},
  Fairy: {Fire: .5, Fighting: 2, Poison: .5, Dragon: 2, Dark: 2, Steel: .5}};

// Talents qui annulent un type d'attaque entrant (immunité défensive).
const ABILITY_IMMUNE = {'Levitate': 'Ground', 'Earth Eater': 'Ground',
  'Flash Fire': 'Fire', 'Well-Baked Body': 'Fire', 'Water Absorb': 'Water',
  'Storm Drain': 'Water', 'Dry Skin': 'Water', 'Volt Absorb': 'Electric',
  'Lightning Rod': 'Electric', 'Motor Drive': 'Electric',
  'Sap Sipper': 'Grass', 'Bulletproof': null, 'Soundproof': null};

const HAZARDS = ['Stealth Rock', 'Spikes', 'Toxic Spikes', 'Sticky Web',
  'Ceaseless Edge', 'Stone Axe'];
const REMOVAL = ['Rapid Spin', 'Mortal Spin', 'Defog', 'Court Change',
  'Tidy Up'];
const RECOVERY = ['Recover', 'Roost', 'Soft-Boiled', 'Slack Off', 'Moonlight',
  'Morning Sun', 'Synthesis', 'Shore Up', 'Rest', 'Wish', 'Strength Sap',
  'Milk Drink', 'Heal Order', 'Life Dew', 'Jungle Healing', 'Floral Healing',
  'Pollen Puff', 'Lunar Blessing', 'Healing Wish'];
const PIVOTS = ['U-turn', 'Volt Switch', 'Flip Turn', 'Parting Shot',
  'Chilly Reception', 'Teleport', 'Baton Pass', 'Shed Tail'];
const SETUP = ['Swords Dance', 'Dragon Dance', 'Nasty Plot', 'Calm Mind',
  'Bulk Up', 'Quiver Dance', 'Shell Smash', 'Tail Glow', 'Coil', 'Curse',
  'Iron Defense', 'Acid Armor', 'Barrier', 'Cosmic Power', 'Stockpile',
  'Victory Dance', 'Fillet Away', 'No Retreat', 'Clangorous Soul',
  'Shift Gear', 'Autotomize', 'Rock Polish', 'Agility', 'Trailblaze',
  'Scale Shot', 'Meteor Beam', 'Geomancy', 'Take Heart', 'Tidy Up',
  'Howl', 'Work Up', 'Growth', 'Hone Claws', 'Charge Beam', 'Fell Stinger',
  'Power-Up Punch', 'Ancient Power', 'Silver Wind', 'Ominous Wind'];
const SPEED_CONTROL = ['Tailwind', 'Trick Room', 'Thunder Wave', 'Sticky Web',
  'Icy Wind', 'Electroweb', 'Glaciate', 'Scary Face', 'String Shot',
  'Bulldoze', 'Rock Tomb', 'Low Sweep', 'Cotton Spore', 'Nuzzle'];
const STATUS_MOVES = ['Toxic', 'Will-O-Wisp', 'Thunder Wave', 'Spore',
  'Sleep Powder', 'Stun Spore', 'Yawn', 'Nuzzle', 'Hypnosis', 'Dark Void',
  'Glare', 'Poison Powder', 'Leech Seed', 'Salt Cure', 'Mortal Spin',
  'Toxic Spikes'];
const PHAZING = ['Roar', 'Whirlwind', 'Dragon Tail', 'Circle Throw', 'Haze',
  'Clear Smog', 'Perish Song', 'Encore', 'Taunt'];
const SCREENS = ['Reflect', 'Light Screen', 'Aurora Veil'];
const WEATHER_SET = {'Drought': 'soleil', 'Orichalcum Pulse': 'soleil',
  'Drizzle': 'pluie', 'Sand Stream': 'sable', 'Snow Warning': 'neige',
  'Desolate Land': 'soleil intense', 'Primordial Sea': 'pluie intense',
  'Delta Stream': 'vents forts'};
const TERRAIN_SET = {'Electric Surge': 'Électrik', 'Grassy Surge': 'Herbu',
  'Psychic Surge': 'Psychique', 'Misty Surge': 'Brumeux',
  'Hadron Engine': 'Électrik'};
const WEATHER_ABUSE = {'Chlorophyll': 'soleil', 'Solar Power': 'soleil',
  'Swift Swim': 'pluie', 'Sand Rush': 'sable', 'Sand Force': 'sable',
  'Slush Rush': 'neige', 'Protosynthesis': 'soleil'};
const TERRAIN_ABUSE = {'Surge Surfer': 'Électrik', 'Quark Drive': 'Électrik',
  'Grass Pelt': 'Herbu'};

// Menaces type Gen 9 OU (indicatif, selon format) : STABs à encaisser.
const THREATS = ['Kingambit', 'Dragapult', 'Great Tusk', 'Gholdengo',
  'Iron Valiant', 'Roaring Moon', 'Dragonite', 'Gliscor', 'Zamazenta',
  'Kyurem', 'Raging Bolt', 'Serperior', 'Darkrai', 'Pecharunt',
  'Ogerpon-Wellspring', 'Samurott-Hisui', 'Cinderace', 'Meowscarada',
  'Enamorus', 'Iron Moth', 'Landorus-Therian', 'Walking Wake',
  'Garganacl', 'Ting-Lu'];

export function toID(s) {
  return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '')
    .toLowerCase().replace(/[^a-z0-9]/g, '');
}
export function eff(atkType, defTypes) {
  let m = 1;
  for (const d of defTypes) m *= (CHART[atkType] && CHART[atkType][d]) ?? 1;
  return m;
}
const fr = t => TYPE_FR[t] || t;
const frList = ts => ts.map(fr).join('/');

function parseStats(text) {
  const out = {};
  const alias = {hp: 'hp', atk: 'atk', def: 'def', spa: 'spa', spd: 'spd',
    spe: 'spe'};
  for (const part of String(text || '').split('/')) {
    const m = part.match(/(\d+)\s*([A-Za-z]+)/);
    if (m && alias[m[2].toLowerCase()]) out[alias[m[2].toLowerCase()]] = +m[1];
  }
  return out;
}

// Parse un paste Showdown complet (surnom, genre, EVs/IVs, nature, téra,
// niveau, attaques avec ou sans espace après le tiret).
export function parsePaste(texte) {
  const sets = [];
  for (const bloc of String(texte || '').trim().split(/\n\s*\n/)) {
    const lignes = bloc.split(/\r?\n/).map(l => l.trim()).filter(Boolean);
    if (!lignes.length) continue;
    const s = {espece: '', surnom: '', item: '', ability: '', moves: [],
      nature: '', evs: {}, ivs: {}, level: 100, tera: '', gender: ''};
    let tete = lignes[0];
    if (tete.includes('@')) {
      const i = tete.lastIndexOf('@');
      s.item = tete.slice(i + 1).trim();
      tete = tete.slice(0, i).trim();
    }
    let m = tete.match(/^(.*?)\s*\(([^)]+)\)\s*(?:\((M|F)\))?$/);
    if (m && !['M', 'F'].includes(m[2])) {
      s.surnom = m[1].trim(); s.espece = m[2].trim();
      if (m[3]) s.gender = m[3];
    } else {
      m = tete.match(/^(.*?)\s*\((M|F)\)$/);
      if (m) { tete = m[1].trim(); s.gender = m[2]; }
      s.espece = tete;
    }
    for (const l of lignes.slice(1)) {
      const low = l.toLowerCase();
      if (l.startsWith('-')) s.moves.push(l.slice(1).trim());
      else if (low.startsWith('ability:')) s.ability = l.split(':').slice(1).join(':').trim();
      else if (low.startsWith('level:')) s.level = parseInt(l.split(':')[1], 10) || 100;
      else if (low.startsWith('tera type:')) s.tera = l.split(':').slice(1).join(':').trim();
      else if (low.startsWith('evs:')) s.evs = parseStats(l.split(':').slice(1).join(':'));
      else if (low.startsWith('ivs:')) s.ivs = parseStats(l.split(':').slice(1).join(':'));
      else if (/nature$/i.test(l)) s.nature = l.replace(/\s*nature$/i, '').trim();
    }
    if (s.espece) sets.push(s);
  }
  return sets;
}

function rolesOf(mon) {
  const mv = mon.moves.map(x => x.name);
  const has = list => list.filter(x => mv.includes(x));
  const roles = [];
  if (has(HAZARDS).length) roles.push('pose les hazards (' + has(HAZARDS).join(', ') + ')');
  if (has(REMOVAL).length) roles.push('retire les hazards (' + has(REMOVAL).join(', ') + ')');
  if (has(RECOVERY).length || mon.ability === 'Regenerator' ||
      mon.ability === 'Poison Heal' || toID(mon.item) === 'leftovers')
    roles.push('récupération');
  if (has(PIVOTS).length) roles.push('pivot (' + has(PIVOTS).join(', ') + ')');
  if (has(SETUP).length) roles.push('setup (' + has(SETUP).join(', ') + ')');
  if (mon.moves.some(x => x.category !== 'Status' && x.priority > 0) ||
      ['Gale Wings', 'Prankster', 'Triage'].includes(mon.ability))
    roles.push('priorité');
  if (has(SPEED_CONTROL).length) roles.push('contrôle de vitesse');
  if (has(STATUS_MOVES).length) roles.push('statuts');
  if (has(PHAZING).length) roles.push('anti-setup/phazing');
  if (has(SCREENS).length) roles.push('écrans');
  if (WEATHER_SET[mon.ability]) roles.push('météo ' + WEATHER_SET[mon.ability]);
  if (TERRAIN_SET[mon.ability]) roles.push('terrain ' + TERRAIN_SET[mon.ability]);
  const bs = mon.baseStats;
  if (Math.max(bs.atk, bs.spa) >= 120 && mon.stats.spe >= 280)
    roles.push('menace offensive rapide');
  else if (Math.max(bs.atk, bs.spa) >= 130) roles.push('wallbreaker');
  if (bs.hp + bs.def + bs.spd >= 330) roles.push('mur/pivot défensif');
  if (toID(mon.item) === 'choicescarf') roles.push('Choice Scarf (revenge killer)');
  return roles;
}

export function analyserEquipe(sets, genNum = 9) {
  const gen = Generations.get(genNum);
  const avertissements = [];
  const mons = [];
  for (const s of sets) {
    const sp = gen.species.get(toID(s.espece));
    if (!sp) {
      avertissements.push('Espèce inconnue en Gen ' + genNum + ' : « ' +
        s.espece + ' » (ignorée dans les calculs de types).');
      continue;
    }
    const moves = [];
    for (const name of s.moves) {
      const mv = gen.moves.get(toID(name));
      if (!mv) avertissements.push(sp.name + ' : attaque inconnue « ' + name + ' ».');
      else moves.push(mv);
    }
    if (s.ability && !gen.abilities.get(toID(s.ability)))
      avertissements.push(sp.name + ' : talent inconnu « ' + s.ability + ' ».');
    if (s.item && !gen.items.get(toID(s.item)))
      avertissements.push(sp.name + ' : objet inconnu « ' + s.item + ' ».');
    const evTotal = Object.values(s.evs || {}).reduce((a, b) => a + b, 0);
    if (evTotal > 510)
      avertissements.push(sp.name + ' : ' + evTotal + ' EVs au total (maximum 510).');
    for (const [k, v] of Object.entries(s.evs || {}))
      if (v > 252) avertissements.push(sp.name + ' : ' + v + ' EVs en ' + k + ' (maximum 252).');
    if (s.moves.length && s.moves.length < 4)
      avertissements.push(sp.name + ' : seulement ' + s.moves.length +
        ' attaque(s) sur 4.');
    let stats;
    try {
      const p = new Pokemon(gen, sp.name, {level: s.level || 100,
        ability: s.ability || undefined, item: s.item || undefined,
        nature: s.nature || undefined, evs: s.evs, ivs: s.ivs});
      stats = p.stats;
    } catch (e) {
      stats = {...sp.baseStats};
      avertissements.push(sp.name + ' : stats finales non calculées (' +
        String(e.message || e).split('\n')[0] + ').');
    }
    const mon = {...s, espece: sp.name, types: sp.types,
      baseStats: sp.baseStats, stats, moves,
      ability: s.ability || Object.values(sp.abilities || {})[0] || ''};
    mon.roles = rolesOf(mon);
    // Multiplicateur défensif par type attaquant, talents/objets inclus.
    mon.defMult = {};
    for (const t of TYPES18) {
      let m = eff(t, sp.types);
      if (ABILITY_IMMUNE[mon.ability] === t) m = 0;
      if (t === 'Ground' && toID(s.item) === 'airballoon') m = 0;
      mon.defMult[t] = m;
    }
    mons.push(mon);
  }

  const n = mons.length;
  const defense = {};
  for (const t of TYPES18) {
    defense[t] = {
      faibles: mons.filter(m => m.defMult[t] > 1).map(m => m.espece),
      resistent: mons.filter(m => m.defMult[t] > 0 && m.defMult[t] < 1).map(m => m.espece),
      immunises: mons.filter(m => m.defMult[t] === 0).map(m => m.espece),
      tresFaibles: mons.filter(m => m.defMult[t] >= 4).map(m => m.espece),
    };
  }
  // Couverture offensive : types d'attaques de dégâts + super-efficacité.
  const atkTypes = [...new Set(mons.flatMap(m =>
    m.moves.filter(x => x.category !== 'Status').map(x => x.type)))];
  const couvertureSE = TYPES18.filter(t =>
    atkTypes.some(a => eff(a, [t]) > 1));
  const trousCouverture = TYPES18.filter(t => !couvertureSE.includes(t));
  const sansStab = mons.filter(m => !m.moves.some(x =>
    x.category !== 'Status' && m.types.includes(x.type))).map(m => m.espece);

  const vitesses = [...mons].sort((a, b) => b.stats.spe - a.stats.spe)
    .map(m => ({espece: m.espece, vitesse: m.stats.spe,
      scarf: toID(m.item) === 'choicescarf'}));
  const maxSpe = vitesses.length ? vitesses[0].vitesse : 0;
  const nbRapides = mons.filter(m =>
    m.stats.spe * (toID(m.item) === 'choicescarf' ? 1.5 : 1) >= 300).length;
  const hasRole = kw => mons.filter(m =>
    m.roles.some(r => r.includes(kw))).map(m => m.espece);
  const hazardSetters = hasRole('pose les hazards');
  const hazardRemoval = hasRole('retire les hazards');
  const recovery = hasRole('récupération');
  const pivots = hasRole('pivot (');
  const setup = mons.filter(m => m.roles.some(r => r.startsWith('setup'))).map(m => m.espece);
  const priorite = hasRole('priorité');
  const speedControl = hasRole('contrôle de vitesse');
  const ecrans = hasRole('écrans');
  const srWeak = mons.filter(m => eff('Rock', m.types) > 1 &&
    toID(m.item) !== 'heavydutyboots').map(m => m.espece);
  const grounded = mons.filter(m => !m.types.includes('Flying') &&
    m.ability !== 'Levitate' && toID(m.item) !== 'airballoon').length;
  const typeCounts = {};
  for (const m of mons) for (const t of m.types)
    typeCounts[t] = (typeCounts[t] || 0) + 1;
  const typesDoubles = Object.entries(typeCounts).filter(([, c]) => c >= 3);

  // Synergies : A faible à X, B résiste/immunisé à X.
  const synergies = [];
  for (const a of mons) for (const t of TYPES18) {
    if (a.defMult[t] <= 1) continue;
    const b = mons.find(x => x !== a && x.defMult[t] < 1);
    if (b) synergies.push(a.espece + ' (faible ' + fr(t) + ') ↔ ' +
      b.espece + ' (' + (b.defMult[t] === 0 ? 'immunisé' : 'résiste') + ')');
  }
  const weatherSet = mons.filter(m => WEATHER_SET[m.ability]);
  const weatherAbuse = mons.filter(m => WEATHER_ABUSE[m.ability] &&
    weatherSet.some(w => WEATHER_SET[w.ability] === WEATHER_ABUSE[m.ability]));
  const terrainSet = mons.filter(m => TERRAIN_SET[m.ability]);
  const terrainAbuse = mons.filter(m => TERRAIN_ABUSE[m.ability] &&
    terrainSet.some(w => TERRAIN_SET[w.ability] === TERRAIN_ABUSE[m.ability]));

  // Menaces mal couvertes : aucun switch-in sûr sur les STABs et pas de
  // couverture super efficace contre ses types.
  const menaces = [];
  if (genNum === 9) for (const name of THREATS) {
    const sp = gen.species.get(toID(name));
    if (!sp || mons.some(m => m.espece === sp.name)) continue;
    const stabs = sp.types;
    const switchIns = mons.filter(m => stabs.every(t => m.defMult[t] <= 1));
    const frappeSE = atkTypes.some(a => eff(a, sp.types) > 1);
    const baseSpe = sp.baseStats.spe;
    if (!switchIns.length && !frappeSE)
      menaces.push({espece: sp.name, types: sp.types, vitesseBase: baseSpe,
        raison: 'aucun switch-in sûr sur ses STAB ' + frList(stabs) +
          ' et aucune couverture super efficace contre ' + frList(sp.types)});
    else if (!switchIns.length && baseSpe >= 100)
      menaces.push({espece: sp.name, types: sp.types, vitesseBase: baseSpe,
        raison: 'rapide (base ' + baseSpe + ') et aucun switch-in sûr sur ' +
          'ses STAB ' + frList(stabs) + ' : il faudra le revenge-kill'});
  }

  const forces = [], faiblesses = [], failles = [], suggestions = [];
  // --- Ce qui marche
  const bonnesResistances = TYPES18.filter(t =>
    defense[t].resistent.length + defense[t].immunises.length >= 3 &&
    defense[t].faibles.length <= 1);
  if (bonnesResistances.length)
    forces.push('Bonne couverture défensive contre ' +
      bonnesResistances.map(fr).join(', ') + ' (3+ résistances/immunités, ' +
      'au plus 1 faible).');
  if (hazardSetters.length && hazardRemoval.length)
    forces.push('Hazards des deux côtés : ' + hazardSetters.join(', ') +
      ' les pose, ' + hazardRemoval.join(', ') + ' les retire.');
  else if (hazardSetters.length)
    forces.push('Hazards posés par ' + hazardSetters.join(', ') + '.');
  if (pivots.length >= 2)
    forces.push('Momentum : ' + pivots.length + ' pivots (' +
      pivots.join(', ') + ') pour garder l\'initiative.');
  if (recovery.length >= 2)
    forces.push('Tenue sur la durée : récupération sur ' +
      recovery.join(', ') + '.');
  if (nbRapides >= 2)
    forces.push('Vitesse présente : ' + nbRapides +
      ' Pokémon à 300+ de vitesse finale (Scarf inclus).');
  if (priorite.length)
    forces.push('Priorité pour finir les menaces affaiblies : ' +
      priorite.join(', ') + '.');
  if (setup.length)
    forces.push('Plan de victoire clair : setup sur ' + setup.join(', ') + '.');
  if (ecrans.length && setup.length)
    forces.push('Écrans (' + ecrans.join(', ') + ') + setup : la synergie ' +
      'classique pour placer un sweeper.');
  if (weatherAbuse.length)
    forces.push('Synergie météo : ' + weatherSet.map(m => m.espece).join(', ') +
      ' pose, ' + weatherAbuse.map(m => m.espece).join(', ') + ' en profite.');
  if (terrainAbuse.length)
    forces.push('Synergie terrain : ' + terrainSet.map(m => m.espece).join(', ') +
      ' pose, ' + terrainAbuse.map(m => m.espece).join(', ') + ' en profite.');
  if (couvertureSE.length >= 15)
    forces.push('Couverture offensive large : super efficace contre ' +
      couvertureSE.length + '/18 types.');
  const regenPivots = mons.filter(m => m.ability === 'Regenerator' &&
    m.roles.some(r => r.startsWith('pivot')));
  if (regenPivots.length)
    forces.push('Regenerator + pivot (' +
      regenPivots.map(m => m.espece).join(', ') + ') : switchs quasi gratuits.');
  if (!forces.length)
    forces.push('Rien de net ne ressort : pas de plan (hazards, setup, ' +
      'vitesse ou mur) clairement porté par l\'équipe.');

  // --- Failles (priorisées)
  const trous = TYPES18.filter(t => defense[t].faibles.length >= 3 &&
    defense[t].resistent.length + defense[t].immunises.length <= 1)
    .sort((a, b) => defense[b].faibles.length - defense[a].faibles.length);
  for (const t of trous) {
    failles.push('Trou ' + fr(t) + ' : ' + defense[t].faibles.length +
      ' faibles (' + defense[t].faibles.join(', ') + ') pour ' +
      (defense[t].resistent.length + defense[t].immunises.length) +
      ' résistance/immunité. Un attaquant ' + fr(t) + ' force des switchs ' +
      'douloureux à chaque entrée.');
    suggestions.push('Ajouter une résistance/immunité ' + fr(t) +
      ' (ou un Tera défensif ' + fr(t) + ' sur un pivot) avant tout le reste.');
  }
  const sansReponse = TYPES18.filter(t =>
    defense[t].resistent.length + defense[t].immunises.length === 0 &&
    defense[t].faibles.length >= 2 && !trous.includes(t));
  for (const t of sansReponse) {
    failles.push('Aucune réponse ' + fr(t) + ' : personne ne résiste, ' +
      defense[t].faibles.length + ' faibles (' +
      defense[t].faibles.join(', ') + ').');
    suggestions.push('Couvrir le type ' + fr(t) +
      ' : un switch-in qui encaisse au moins neutre.');
  }
  if (!hazardRemoval.length && (srWeak.length >= 2 || grounded >= 4)) {
    failles.push('Aucun retrait de hazards alors que ' + grounded +
      ' Pokémon touchent le sol' + (srWeak.length ?
      ' et ' + srWeak.length + ' craignent Stealth Rock (' +
      srWeak.join(', ') + ')' : '') +
      ' : chaque switch coûtera cher, surtout en fin de partie.');
    suggestions.push('Ajouter Rapid Spin / Mortal Spin / Defog (ou des ' +
      'Heavy-Duty Boots sur les plus exposés).');
  }
  if (!hazardSetters.length) {
    faiblesses.push('Aucun hazard posé : l\'adversaire switch gratuitement, ' +
      'tes dégâts ne s\'accumulent pas entre les tours.');
    suggestions.push('Un poseur de Stealth Rock (au minimum) rend chaque ' +
      'switch adverse coûteux et casse les Focus Sash / Multiscale.');
  }
  if (maxSpe < 280 && !priorite.length && !speedControl.length) {
    failles.push('Équipe lente sans filet : plus rapide à ' + maxSpe +
      ' de vitesse finale, aucune priorité, aucun contrôle de vitesse. ' +
      'Un sweeper adverse placé ne pourra pas être arrêté.');
    suggestions.push('Ajouter un revenge killer (Choice Scarf ou 320+ de ' +
      'vitesse), une priorité forte, ou du contrôle de vitesse ' +
      '(Tailwind, Thunder Wave, Sticky Web).');
  } else if (maxSpe < 280) {
    faiblesses.push('Vitesse max modeste (' + maxSpe + ') : tu joueras ' +
      'souvent en second contre les équipes offensives.');
  }
  if (!pivots.length)
    faiblesses.push('Aucun pivot (U-turn, Volt Switch, Flip Turn…) : ' +
      'chaque switch est un tour offert à l\'adversaire.');
  if (!recovery.length)
    faiblesses.push('Aucune récupération : les dégâts subis sont définitifs, ' +
      'l\'équipe s\'use vite contre les hazards et les statuts.');
  const mursSansSoin = mons.filter(m =>
    m.roles.includes('mur/pivot défensif') && !recovery.includes(m.espece));
  if (mursSansSoin.length)
    faiblesses.push('Mur(s) sans soin : ' +
      mursSansSoin.map(m => m.espece).join(', ') +
      ' encaisse(nt) mais ne récupère(nt) pas — à la longue, ça casse.');
  for (const [t, c] of typesDoubles)
    faiblesses.push(c + ' Pokémon de type ' + fr(t) +
      ' : faiblesses partagées, un seul attaquant bien choisi met ' +
      'toute l\'équipe sous pression.');
  if (trousCouverture.length >= 5) {
    faiblesses.push('Couverture offensive trouée : rien de super efficace ' +
      'contre ' + trousCouverture.map(fr).join(', ') + ' (' +
      couvertureSE.length + '/18 types couverts).');
    suggestions.push('Ajouter une couverture ' +
      trousCouverture.slice(0, 3).map(fr).join(' / ') +
      ' sur un attaquant, ou accepter de wallbreaker au STAB neutre.');
  }
  if (sansStab.length)
    faiblesses.push('Sans attaque STAB de dégâts : ' + sansStab.join(', ') +
      ' (pression offensive réduite, sauf rôle 100 % support).');
  const itemsDoubles = {};
  for (const m of mons) if (m.item) itemsDoubles[toID(m.item)] =
    [...(itemsDoubles[toID(m.item)] || []), m.espece];
  for (const [item, qui] of Object.entries(itemsDoubles))
    if (qui.length > 1)
      faiblesses.push('Objet en double (' + qui.join(', ') +
        ') : interdit dans les formats à Item Clause, à vérifier selon format.');
  if (n && n < 6)
    faiblesses.push('Équipe incomplète : ' + n + '/6 Pokémon analysés.');
  if (menaces.length)
    failles.push('Menaces mal couvertes (exemples OU) : ' +
      menaces.slice(0, 5).map(m => m.espece + ' — ' + m.raison).join(' ; ') + '.');
  if (!failles.length)
    failles.push('Aucune faille structurelle majeure détectée (types, ' +
      'hazards, vitesse, récupération). Restent les matchups précis, ' +
      'à tester en partie.');

  const verdict = !n ? 'Aucun Pokémon reconnu : vérifie le paste.' :
    'Équipe de ' + n + ' : ' + forces.length + ' point(s) fort(s), ' +
    faiblesses.length + ' point(s) faible(s), ' +
    (failles[0].startsWith('Aucune faille') ? 0 : failles.length) +
    ' faille(s) à corriger en priorité. ' +
    (trous.length ? 'Le plus urgent : le trou ' + fr(trous[0]) + '. ' : '') +
    (maxSpe ? 'Plus rapide : ' + vitesses[0].espece + ' (' + maxSpe + '). ' : '') +
    'Hazards : ' + (hazardSetters.length ? 'posés' : 'absents') + ' / ' +
    (hazardRemoval.length ? 'retrait présent' : 'aucun retrait') + '.';

  const lignes = [];
  lignes.push('VERDICT — ' + verdict);
  lignes.push('', '✅ CE QUI MARCHE');
  for (const f of forces) lignes.push('• ' + f);
  lignes.push('', '⚠️ CE QUI MARCHE MOINS');
  for (const f of (faiblesses.length ? faiblesses :
    ['Rien de flagrant à ce niveau.'])) lignes.push('• ' + f);
  lignes.push('', '🕳️ FAILLES');
  for (const f of failles) lignes.push('• ' + f);
  lignes.push('', '🎯 SUGGESTIONS (par priorité)');
  for (const s of [...new Set(suggestions)].slice(0, 6))
    lignes.push('• ' + s);
  if (!suggestions.length)
    lignes.push('• Tester en partie : les faiblesses restantes sont des ' +
      'matchups, pas de la structure.');
  if (synergies.length) {
    lignes.push('', '🔗 SYNERGIES DE SWITCH (exemples)');
    for (const s of [...new Set(synergies)].slice(0, 6)) lignes.push('• ' + s);
  }
  lignes.push('', '— DÉTAILS —');
  for (const m of mons)
    lignes.push(m.espece + ' (' + frList(m.types) + ')' +
      (m.item ? ' @ ' + m.item : '') + ' · ' + (m.ability || 'talent ?') +
      (m.tera ? ' · Tera ' + fr(m.tera) : '') +
      ' · vitesse finale ' + m.stats.spe +
      (m.roles.length ? '\n   Rôles : ' + m.roles.join(' ; ') : ''));
  lignes.push('', 'Défense par type attaquant (faibles / résistent / immunisés) :');
  for (const t of TYPES18) {
    const d = defense[t];
    if (d.faibles.length || d.immunises.length)
      lignes.push('• ' + fr(t) + ' : ' + d.faibles.length + ' faible(s)' +
        (d.tresFaibles.length ? ' dont ×4 ' + d.tresFaibles.join(', ') : '') +
        ' / ' + d.resistent.length + ' résiste(nt) / ' +
        d.immunises.length + ' immunisé(s)');
  }
  lignes.push('', 'Vitesses finales : ' +
    vitesses.map(v => v.espece + ' ' + v.vitesse +
      (v.scarf ? ' (Scarf → ' + Math.floor(v.vitesse * 1.5) + ')' : ''))
      .join(' · '));
  lignes.push('Couverture super efficace : ' + couvertureSE.length +
    '/18 types' + (trousCouverture.length ?
    ' ; trous : ' + trousCouverture.map(fr).join(', ') : ''));
  if (avertissements.length) {
    lignes.push('', '⚠️ À VÉRIFIER DANS LE PASTE');
    for (const a of avertissements) lignes.push('• ' + a);
  }
  lignes.push('', 'Note : analyse structurelle (types, rôles, vitesse) ' +
    'sur le paste tel quel, Gen ' + genNum + '. Elle ne remplace pas les ' +
    'calculs de dégâts ni les parties tests.');

  return {resume: lignes.join('\n'), verdict, forces, faiblesses, failles,
    suggestions: [...new Set(suggestions)], menaces, avertissements,
    pokemon: n,
    sets: mons.map(m => ({espece: m.espece, types: m.types, item: m.item,
      ability: m.ability, tera: m.tera, nature: m.nature, evs: m.evs,
      moves: m.moves.map(x => x.name), roles: m.roles,
      vitesse_finale: m.stats.spe, stats: m.stats})),
    defense: Object.fromEntries(TYPES18.map(t => [t, {
      faibles: defense[t].faibles, resistent: defense[t].resistent,
      immunises: defense[t].immunises}])),
    couverture_super_efficace: couvertureSE,
    trous_couverture: trousCouverture, vitesses};
}

// CLI : stdin JSON {"paste": "...", "gen": 9} ou {"sets": [...]}
if (typeof process !== 'undefined' && process.argv &&
    process.argv[1] && process.argv[1].endsWith('team-analysis.mjs')) {
  let data = '';
  process.stdin.on('data', c => data += c);
  process.stdin.on('end', () => {
    try {
      const input = JSON.parse(data || '{}');
      const sets = input.sets || parsePaste(input.paste || '');
      console.log(JSON.stringify(analyserEquipe(sets, input.gen || 9)));
    } catch (e) {
      console.error(String(e && e.message ? e.message : e).split('\n')[0]);
      process.exit(1);
    }
  });
}
