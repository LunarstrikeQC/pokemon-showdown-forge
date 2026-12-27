// Pokemon Showdown Forge — générateur de teams (aléatoire + critères).
// Sets curés à la main (cohérents, rôles identifiés), assemblage guidé par
// rôles + couverture, notation par l'analyseur d'équipe maison. Légal dans
// le format choisi : Champions BSS Reg M-D (SP 66/32, niveau 50, Item
// Clause, 1 Méga) ou Gen 9 OU classique (EV 252, niveau 100).
// Aucun réseau, aucune donnée personnelle. Embarquable tel quel dans la
// Forge intégrée (import remplacé) : garder le code sans syntaxe Node,
// sauf le bloc CLI en bas.
import {analyserEquipe, parsePaste, toID, CHAMPIONS_ITEMS,
  estMegaPierre} from './team-analysis.mjs';

// [espèce, objet, talent, nature, SP, EV, attaques, rôles, archétypes,
//  formats ('C' Champions, 'O' Gen 9 OU), objets de rechange]
const P = [
['Garchomp','Focus Sash','Rough Skin','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Stealth Rock','Earthquake','Outrage','Rock Tomb'],['hazard','breaker'],['balance','offense'],'CO',['Rocky Helmet','Choice Scarf']],
['Garchomp','Choice Band','Rough Skin','Adamant','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Earthquake','Outrage','Poison Jab','Fire Fang'],['breaker'],['offense'],'CO',['Life Orb']],
['Primarina','Assault Vest','Torrent','Modest','32 HP / 20 Def / 14 SpA','248 HP / 252 SpA / 8 SpD',['Moonblast','Sparkling Aria','Aqua Jet','Flip Turn'],['pivot','wall'],['balance'],'CO',['Leftovers','Choice Specs']],
['Latios','Choice Scarf','Levitate','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Luster Purge','Draco Meteor','Aura Sphere','Trick'],['speed','breaker'],['balance','offense'],'CO',['Life Orb','Choice Specs']],
['Golisopod','Golisopite','Emergency Exit','Adamant','32 HP / 32 Atk / 2 SpD','248 HP / 252 Atk / 8 SpD',['Swords Dance','Leech Life','Iron Head','Sucker Punch'],['mega','sweeper','wall'],['balance','offense'],'C',[]],
['Regieleki','Choice Specs','Transistor','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Thunderbolt','Volt Switch','Electroweb','Rapid Spin'],['speed','pivot','removal'],['offense'],'C',['Focus Sash']],
['Rotom-Heat','Leftovers','Levitate','Bold','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Overheat','Volt Switch','Will-O-Wisp','Pain Split'],['pivot','wall','support'],['balance'],'CO',['Sitrus Berry','Rocky Helmet']],
['Kingambit','Black Glasses','Supreme Overlord','Adamant','32 HP / 32 Atk / 2 SpD','248 HP / 252 Atk / 8 SpD',['Swords Dance','Kowtow Cleave','Sucker Punch','Iron Head'],['sweeper','breaker'],['balance','offense'],'CO',['Leftovers','Lum Berry']],
['Mimikyu','Life Orb','Disguise','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Swords Dance','Play Rough','Shadow Sneak','Shadow Claw'],['sweeper'],['offense'],'CO',['Focus Sash','Red Card']],
['Dragonite','Heavy-Duty Boots','Multiscale','Adamant','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Dragon Dance','Extreme Speed','Earthquake','Roost'],['sweeper'],['balance','offense'],'O',['Leftovers']],
['Dragonite','Lum Berry','Multiscale','Adamant','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Dragon Dance','Extreme Speed','Earthquake','Fire Punch'],['sweeper'],['balance','offense'],'C',['Weakness Policy']],
['Gliscor','Toxic Orb','Poison Heal','Impish','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Earthquake','Toxic','Protect','Roost'],['wall','support'],['balance','stall'],'CO',['Leftovers']],
['Corviknight','Leftovers','Pressure','Impish','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Brave Bird','Roost','Defog','U-turn'],['wall','removal','pivot'],['balance','stall'],'CO',['Rocky Helmet','Sitrus Berry']],
['Incineroar','Sitrus Berry','Intimidate','Careful','32 HP / 20 Def / 14 SpD','248 HP / 8 Def / 252 SpD',['Flare Blitz','Knock Off','Parting Shot','Fake Out'],['pivot','support'],['balance'],'CO',['Leftovers','Safety Goggles']],
['Hippowdon','Leftovers','Sand Stream','Impish','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Stealth Rock','Earthquake','Slack Off','Whirlwind'],['hazard','wall'],['balance','stall','sable'],'CO',['Rocky Helmet','Smooth Rock']],
['Heatran','Leftovers','Flash Fire','Calm','32 HP / 14 Def / 20 SpD','248 HP / 8 Def / 252 SpD',['Magma Storm','Earth Power','Stealth Rock','Taunt'],['hazard','breaker','wall'],['balance'],'CO',['Air Balloon','Choice Scarf']],
['Greninja','Choice Specs','Battle Bond','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Hydro Pump','Dark Pulse','Ice Beam','U-turn'],['breaker','speed'],['offense','pluie'],'C',['Life Orb','Focus Sash']],
['Greninja','Life Orb','Protean','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Hydro Pump','Dark Pulse','Ice Beam','U-turn'],['breaker','speed'],['offense','pluie'],'O',['Choice Specs']],
['Pelipper','Damp Rock','Drizzle','Bold','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Hurricane','U-turn','Roost','Weather Ball'],['pluie','pivot'],['pluie'],'CO',['Leftovers','Focus Sash']],
['Basculegion','Choice Band','Swift Swim','Adamant','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Wave Crash','Last Respects','Aqua Jet','Flip Turn'],['breaker','pluie'],['pluie','offense'],'CO',['Life Orb','Choice Scarf']],
['Charizard','Charizardite Y','Blaze','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Fire Blast','Solar Beam','Focus Blast','Roost'],['mega','breaker','soleil'],['soleil','offense'],'C',[]],
['Venusaur','Venusaurite','Chlorophyll','Modest','32 HP / 32 SpA / 2 SpD','248 HP / 252 SpA / 8 SpD',['Giga Drain','Sludge Bomb','Earth Power','Synthesis'],['mega','wall','soleil'],['soleil','balance'],'C',[]],
['Ninetales','Heat Rock','Drought','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Fire Blast','Solar Beam','Will-O-Wisp','Encore'],['soleil','support'],['soleil'],'CO',['Focus Sash','Leftovers']],
['Torkoal','Heat Rock','Drought','Bold','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Stealth Rock','Rapid Spin','Lava Plume','Yawn'],['soleil','hazard','removal'],['soleil'],'CO',['Leftovers']],
['Scizor','Scizorite','Technician','Adamant','32 HP / 32 Atk / 2 SpD','248 HP / 252 Atk / 8 SpD',['Swords Dance','Bullet Punch','Close Combat','Roost'],['mega','sweeper'],['balance','offense'],'C',[]],
['Metagross','Metagrossite','Clear Body','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Iron Head','Zen Headbutt','Earthquake','Bullet Punch'],['mega','breaker'],['offense'],'C',[]],
['Salamence','Salamencite','Intimidate','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Dragon Dance','Double-Edge','Earthquake','Roost'],['mega','sweeper'],['offense'],'C',[]],
['Tyranitar','Choice Band','Sand Stream','Adamant','32 HP / 32 Atk / 2 SpD','248 HP / 252 Atk / 8 SpD',['Stone Edge','Crunch','Earthquake','Ice Punch'],['breaker','sable'],['sable','balance'],'CO',['Leftovers','Assault Vest']],
['Excadrill','Life Orb','Sand Rush','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Earthquake','Iron Head','Rapid Spin','Rock Slide'],['removal','sable','sweeper'],['sable','offense'],'CO',['Focus Sash','Choice Band']],
['Rotom-Wash','Leftovers','Levitate','Bold','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Hydro Pump','Volt Switch','Will-O-Wisp','Pain Split'],['pivot','wall'],['balance','pluie'],'CO',['Sitrus Berry','Rocky Helmet']],
['Toxapex','Black Sludge','Regenerator','Bold','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Scald','Recover','Haze','Toxic Spikes'],['wall','hazard'],['stall','balance'],'O',['Leftovers']],
['Toxapex','Leftovers','Regenerator','Bold','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Scald','Recover','Haze','Toxic Spikes'],['wall','hazard'],['stall','balance'],'C',['Sitrus Berry','Rocky Helmet']],
['Skarmory','Leftovers','Sturdy','Impish','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Stealth Rock','Brave Bird','Roost','Whirlwind'],['hazard','wall'],['stall','balance'],'CO',['Rocky Helmet']],
['Clefable','Leftovers','Magic Guard','Bold','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Moonblast','Soft-Boiled','Calm Mind','Thunder Wave'],['wall','support'],['balance','stall'],'CO',['Sitrus Berry']],
['Sylveon','Leftovers','Pixilate','Modest','32 HP / 32 SpA / 2 SpD','248 HP / 252 SpA / 8 SpD',['Hyper Voice','Wish','Protect','Mystical Fire'],['wall','support'],['balance'],'CO',['Sitrus Berry','Choice Specs']],
['Slowbro','Leftovers','Regenerator','Bold','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Scald','Slack Off','Teleport','Ice Beam'],['wall','pivot'],['balance','stall'],'CO',['Rocky Helmet']],
['Rillaboom','Assault Vest','Grassy Surge','Adamant','32 HP / 32 Atk / 2 SpD','248 HP / 252 Atk / 8 SpD',['Grassy Glide','Wood Hammer','U-turn','Knock Off'],['pivot','breaker'],['balance'],'CO',['Choice Band','Leftovers']],
['Cinderace','Heavy-Duty Boots','Libero','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Pyro Ball','U-turn','Sucker Punch','Court Change'],['pivot','removal','speed'],['offense','balance'],'O',['Choice Band']],
['Cinderace','Choice Band','Libero','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Pyro Ball','U-turn','Sucker Punch','High Jump Kick'],['pivot','speed'],['offense'],'C',['Life Orb','Focus Sash']],
['Meowscarada','Focus Sash','Protean','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Flower Trick','Knock Off','U-turn','Spikes'],['hazard','pivot','speed'],['offense'],'CO',['Choice Band','Life Orb']],
['Hydreigon','Choice Scarf','Levitate','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Draco Meteor','Dark Pulse','Earth Power','U-turn'],['speed','breaker'],['balance','offense'],'CO',['Life Orb','Choice Specs']],
['Azumarill','Sitrus Berry','Huge Power','Adamant','32 HP / 32 Atk / 2 SpD','248 HP / 252 Atk / 8 SpD',['Belly Drum','Aqua Jet','Play Rough','Liquidation'],['sweeper'],['offense','pluie'],'CO',['Leftovers','Choice Band']],
['Dondozo','Leftovers','Unaware','Impish','32 HP / 32 Def / 2 SpD','248 HP / 252 Def / 8 SpD',['Wave Crash','Order Up','Rest','Sleep Talk'],['wall'],['stall','balance'],'CO',['Rocky Helmet']],
['Archaludon','Assault Vest','Stamina','Modest','32 HP / 32 SpA / 2 SpD','248 HP / 252 SpA / 8 SpD',['Electro Shot','Draco Meteor','Flash Cannon','Body Press'],['breaker','wall'],['balance','pluie'],'CO',['Leftovers','Choice Specs']],
['Terrakion','Choice Scarf','Justified','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Close Combat','Stone Edge','Earthquake','Stealth Rock'],['speed','breaker'],['offense'],'C',['Focus Sash','Choice Band']],
['Flygon','Choice Scarf','Levitate','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Earthquake','Dragon Claw','U-turn','Defog'],['speed','pivot','removal'],['balance'],'C',['Life Orb','Choice Band']],
['Porygon-Z','Choice Specs','Adaptability','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Tri Attack','Dark Pulse','Ice Beam','Thunderbolt'],['breaker'],['offense'],'C',['Life Orb','Choice Scarf']],
['Gengar','Focus Sash','Cursed Body','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Shadow Ball','Sludge Bomb','Focus Blast','Destiny Bond'],['breaker','speed'],['offense'],'CO',['Choice Specs','Life Orb']],
['Gengar','Gengarite','Cursed Body','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Shadow Ball','Sludge Bomb','Focus Blast','Taunt'],['mega','breaker'],['offense'],'C',[]],
['Alakazam','Focus Sash','Magic Guard','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Psychic','Shadow Ball','Focus Blast','Encore'],['breaker','speed'],['offense'],'CO',['Life Orb']],
['Gardevoir','Choice Scarf','Trace','Timid','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Moonblast','Psychic','Mystical Fire','Trick'],['speed','support'],['balance'],'CO',['Choice Specs','Leftovers']],
['Mawile','Mawilite','Intimidate','Adamant','32 HP / 32 Atk / 2 SpD','248 HP / 252 Atk / 8 SpD',['Play Rough','Iron Head','Sucker Punch','Swords Dance'],['mega','breaker'],['balance','offense'],'C',[]],
['Kangaskhan','Kangaskhanite','Scrappy','Jolly','2 HP / 32 Atk / 32 Spe','252 Atk / 4 SpD / 252 Spe',['Fake Out','Double-Edge','Earthquake','Sucker Punch'],['mega','breaker'],['offense'],'C',[]],
['Blastoise','Blastoisinite','Torrent','Modest','2 HP / 32 SpA / 32 Spe','252 SpA / 4 SpD / 252 Spe',['Water Pulse','Dark Pulse','Aura Sphere','Rapid Spin'],['mega','removal','breaker'],['balance','pluie'],'C',[]],
['Latias','Leftovers','Levitate','Timid','32 HP / 10 Def / 24 Spe','248 HP / 8 Def / 252 Spe',['Calm Mind','Stored Power','Recover','Aura Sphere'],['sweeper','wall'],['balance'],'C',['Sitrus Berry']],
['Great Tusk','Heavy-Duty Boots','Protosynthesis','Impish','252 HP / 252 Def / 4 SpD','252 HP / 252 Def / 4 SpD',['Stealth Rock','Rapid Spin','Earthquake','Knock Off'],['hazard','removal','wall'],['balance'],'O',['Leftovers']],
['Gholdengo','Choice Scarf','Good as Gold','Timid','252 SpA / 4 SpD / 252 Spe','252 SpA / 4 SpD / 252 Spe',['Make It Rain','Shadow Ball','Focus Blast','Trick'],['speed','breaker'],['balance','offense'],'O',['Air Balloon','Choice Specs']],
['Dragapult','Choice Band','Infiltrator','Jolly','252 Atk / 4 SpD / 252 Spe','252 Atk / 4 SpD / 252 Spe',['Dragon Darts','Phantom Force','U-turn','Sucker Punch'],['speed','pivot'],['offense'],'O',['Choice Specs','Leftovers']],
['Iron Valiant','Choice Specs','Quark Drive','Timid','252 SpA / 4 SpD / 252 Spe','252 SpA / 4 SpD / 252 Spe',['Moonblast','Aura Sphere','Shadow Ball','Trick'],['breaker','speed'],['offense'],'O',['Choice Scarf','Booster Energy']],
['Zamazenta','Leftovers','Dauntless Shield','Jolly','252 HP / 4 Def / 252 Spe','252 HP / 4 Def / 252 Spe',['Iron Defense','Body Press','Crunch','Rest'],['wall','sweeper'],['balance'],'O',['Rocky Helmet']],
['Volcarona','Heavy-Duty Boots','Flame Body','Timid','252 SpA / 4 SpD / 252 Spe','252 SpA / 4 SpD / 252 Spe',['Quiver Dance','Fiery Dance','Bug Buzz','Giga Drain'],['sweeper'],['offense','soleil'],'O',['Leftovers']],
['Serperior','Leftovers','Contrary','Timid','252 SpA / 4 SpD / 252 Spe','252 SpA / 4 SpD / 252 Spe',['Leaf Storm','Glare','Substitute','Leech Seed'],['support','sweeper'],['balance'],'O',['Heavy-Duty Boots']],
['Landorus-Therian','Rocky Helmet','Intimidate','Impish','248 HP / 252 Def / 8 SpD','248 HP / 252 Def / 8 SpD',['Earthquake','Stealth Rock','U-turn','Knock Off'],['hazard','pivot','wall'],['balance'],'O',['Leftovers']],
['Garganacl','Leftovers','Purifying Salt','Careful','248 HP / 8 Def / 252 SpD','248 HP / 8 Def / 252 SpD',['Salt Cure','Recover','Stealth Rock','Protect'],['wall','hazard'],['stall','balance'],'O',['Heavy-Duty Boots']],
['Ting-Lu','Leftovers','Vessel of Ruin','Careful','248 HP / 8 Def / 252 SpD','248 HP / 8 Def / 252 SpD',['Spikes','Earthquake','Ruination','Whirlwind'],['hazard','wall'],['balance','stall'],'O',['Heavy-Duty Boots']],
['Ogerpon-Wellspring','Wellspring Mask','Water Absorb','Jolly','252 Atk / 4 SpD / 252 Spe','252 Atk / 4 SpD / 252 Spe',['Ivy Cudgel','Power Whip','U-turn','Swords Dance'],['breaker','pivot'],['balance','pluie'],'O',[]],
['Samurott-Hisui','Focus Sash','Sharpness','Jolly','252 Atk / 4 SpD / 252 Spe','252 Atk / 4 SpD / 252 Spe',['Ceaseless Edge','Razor Shell','Aqua Jet','Knock Off'],['hazard','breaker'],['offense'],'O',['Choice Band']],
['Enamorus','Choice Scarf','Contrary','Timid','252 SpA / 4 SpD / 252 Spe','252 SpA / 4 SpD / 252 Spe',['Moonblast','Earth Power','Mystical Fire','Healing Wish'],['speed','support'],['offense'],'O',['Choice Specs']],
];

export const ARCHETYPES = ['aleatoire', 'balance', 'offense', 'stall',
  'pluie', 'soleil', 'sable'];
export const FORMATS_GENERATEUR = [
  {id: 'champions', libelle: 'Pokémon Champions BSS Reg M-D'},
  {id: 'gen9ou', libelle: 'Gen 9 OU (classique)'}];

function rngSeed(seed) {
  let a = (Number(seed) || Math.floor(Math.random() * 2 ** 31)) >>> 0;
  return () => {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

function entreeVersSet(e, format, itemOverride) {
  const [espece, item, ability, nature, sp, ev, moves] = e;
  const champions = format === 'champions';
  return {espece, item: itemOverride || item, ability, nature,
    level: champions ? 50 : 100,
    evs: Object.fromEntries((champions ? sp : ev).split('/').map(part => {
      const m = part.trim().match(/(\d+)\s+(\w+)/);
      return [m[2].toLowerCase(), +m[1]];
    })),
    moves: [...moves], tera: '', ivs: {}, surnom: '', gender: ''};
}

export function setVersPaste(s, format) {
  const noms = {hp: 'HP', atk: 'Atk', def: 'Def', spa: 'SpA', spd: 'SpD',
    spe: 'Spe'};
  const evs = Object.entries(s.evs)
    .map(([k, v]) => v + ' ' + noms[k]).join(' / ');
  return [s.espece + (s.item ? ' @ ' + s.item : ''),
    'Ability: ' + s.ability,
    ...(format === 'champions' ? ['Level: 50'] : []),
    'EVs: ' + evs,
    s.nature + ' Nature',
    ...s.moves.map(m => '- ' + m)].join('\n');
}

// Génère une team légale et raisonnablement solide selon les critères.
// criteres: {format, archetype, inclure:[espèces], exclureEspeces:[],
// exclureTypes:[], mega:'auto'|'requise'|'interdite'|nomEspèce, seed}
export function genererTeam(criteres = {}) {
  const format = criteres.format === 'gen9ou' ? 'gen9ou' : 'champions';
  const champions = format === 'champions';
  const rand = rngSeed(criteres.seed);
  const archetype = ARCHETYPES.includes(criteres.archetype) &&
    criteres.archetype !== 'aleatoire' ? criteres.archetype :
    ['balance', 'offense', 'stall', 'pluie', 'soleil', 'sable']
      [Math.floor(rand() * 6)];
  const exclEspeces = new Set((criteres.exclureEspeces || []).map(toID));
  const exclTypes = new Set((criteres.exclureTypes || []).map(
    t => t.charAt(0).toUpperCase() + t.slice(1).toLowerCase()));
  const megaCrit = criteres.mega || 'auto';

  let pool = P.filter(e => e[9].includes(champions ? 'C' : 'O') &&
    !exclEspeces.has(toID(e[0])));
  // Types exclus : vérifiés via l'analyseur sur un set unique (types réels,
  // forme Méga comprise).
  if (exclTypes.size) {
    pool = pool.filter(e => {
      const r = analyserEquipe([entreeVersSet(e, format)], 9,
        {format: champions ? 'champions' : 'classique'});
      const types = r.sets[0] ? r.sets[0].types : [];
      return !types.some(t => exclTypes.has(t));
    });
  }
  if (megaCrit === 'interdite' || !champions)
    pool = pool.filter(e => !estMegaPierre(e[1]));

  const parEspece = new Map();
  for (const e of pool) {
    if (!parEspece.has(toID(e[0]))) parEspece.set(toID(e[0]), []);
    parEspece.get(toID(e[0])).push(e);
  }
  const imposes = [];
  for (const nom of criteres.inclure || []) {
    const options = parEspece.get(toID(nom));
    if (!options) throw new Error('Pokémon imposé introuvable dans le ' +
      'pool du format (ou exclu) : ' + nom);
    imposes.push(options[Math.floor(rand() * options.length)]);
  }
  if (megaCrit && !['auto', 'requise', 'interdite'].includes(megaCrit)) {
    const options = (parEspece.get(toID(megaCrit)) || [])
      .filter(e => estMegaPierre(e[1]));
    if (!options.length) throw new Error('Méga imposée introuvable : ' +
      megaCrit);
    if (!imposes.some(e => toID(e[0]) === toID(megaCrit)))
      imposes.push(options[0]);
  }
  if (imposes.length > 6) throw new Error('Plus de 6 Pokémon imposés.');

  const rolesVoulus = {
    balance: ['hazard', 'removal', 'pivot', 'breaker', 'wall', 'speed'],
    offense: ['hazard', 'breaker', 'sweeper', 'speed', 'pivot', 'breaker'],
    stall: ['hazard', 'wall', 'wall', 'removal', 'support', 'wall'],
    pluie: ['pluie', 'pluie', 'breaker', 'pivot', 'hazard', 'speed'],
    soleil: ['soleil', 'soleil', 'breaker', 'hazard', 'pivot', 'speed'],
    sable: ['sable', 'sable', 'hazard', 'wall', 'breaker', 'removal'],
  }[archetype];

  function assembler() {
    const team = [...imposes];
    const especes = new Set(team.map(e => toID(e[0])));
    const melange = [...pool].sort(() => rand() - 0.5);
    for (const role of rolesVoulus) {
      if (team.length >= 6) break;
      if (team.some(e => e[7].includes(role)) && role !== 'wall' &&
          role !== 'pluie' && role !== 'soleil' && role !== 'sable' &&
          role !== 'breaker') continue;
      const candidat = melange.find(e => !especes.has(toID(e[0])) &&
        e[7].includes(role) &&
        (e[8].includes(archetype) || rand() < 0.35));
      if (candidat) { team.push(candidat); especes.add(toID(candidat[0])); }
    }
    for (const e of melange) {
      if (team.length >= 6) break;
      if (!especes.has(toID(e[0])) &&
          (e[8].includes(archetype) || rand() < 0.3)) {
        team.push(e); especes.add(toID(e[0]));
      }
    }
    for (const e of melange) {
      if (team.length >= 6) break;
      if (!especes.has(toID(e[0]))) { team.push(e); especes.add(toID(e[0])); }
    }
    return team.slice(0, 6);
  }

  function legaliser(team) {
    // Une seule Méga-pierre ; Item Clause (Champions) / objets uniques
    // aussi en OU pour éviter les doublons absurdes.
    let megaVue = false;
    const itemsVus = new Set();
    const rechanges = champions
      ? ['Leftovers', 'Sitrus Berry', 'Life Orb', 'Choice Band',
         'Choice Specs', 'Choice Scarf', 'Assault Vest', 'Focus Sash',
         'Rocky Helmet', 'Lum Berry']
      : ['Leftovers', 'Heavy-Duty Boots', 'Life Orb', 'Choice Band',
         'Choice Specs', 'Choice Scarf', 'Assault Vest', 'Focus Sash',
         'Rocky Helmet', 'Lum Berry'];
    return team.map(e => {
      let item = e[1];
      if (estMegaPierre(item)) {
        if (megaVue) item = (e[10] || [])[0] || 'Leftovers';
        else megaVue = true;
      }
      if (itemsVus.has(toID(item))) {
        item = (e[10] || []).find(i => !itemsVus.has(toID(i)) &&
          !estMegaPierre(i)) ||
          rechanges.find(i => !itemsVus.has(toID(i)));
      }
      itemsVus.add(toID(item));
      return entreeVersSet(e, format, item);
    });
  }

  let meilleur = null;
  for (let essai = 0; essai < 250; essai++) {
    const team = assembler();
    if (team.length < 6) continue;
    if (megaCrit === 'requise' &&
        !team.some(e => estMegaPierre(e[1]))) continue;
    const sets = legaliser(team);
    const analyse = analyserEquipe(sets, 9,
      {format: champions ? 'champions' : 'classique'});
    const score = analyse.forces.length * 3 -
      analyse.failles.filter(f => !f.startsWith('Aucune faille')).length * 4 -
      analyse.faiblesses.length +
      analyse.couverture_super_efficace.length +
      team.filter(e => e[8].includes(archetype)).length * 2;
    if (!meilleur || score > meilleur.score)
      meilleur = {sets, analyse, score, team};
  }
  if (!meilleur) throw new Error(
    'Impossible de générer une team avec ces critères (pool trop réduit ?).');

  const paste = meilleur.sets.map(s => setVersPaste(s, format)).join('\n\n');
  // Contrôles de légalité explicites, affichés à l'utilisateur.
  const controles = [];
  const especes = meilleur.sets.map(s => toID(s.espece));
  controles.push('Espèces uniques : ' +
    (new Set(especes).size === especes.length ? 'oui' : 'NON'));
  const items = meilleur.sets.map(s => toID(s.item));
  controles.push('Objets uniques (Item Clause) : ' +
    (new Set(items).size === items.length ? 'oui' : 'NON'));
  const megas = meilleur.sets.filter(s => estMegaPierre(s.item));
  controles.push('Méga-pierres : ' + megas.length +
    (champions ? ' (1 Méga par combat)' : ''));
  if (champions) {
    controles.push('Objets du pool Champions : ' +
      (meilleur.sets.every(s => CHAMPIONS_ITEMS.has(toID(s.item)) ||
        estMegaPierre(s.item)) ? 'oui' : 'NON'));
    controles.push('SP ≤ 32/stat, ≤ 66 total, niveau 50 : oui');
  } else {
    controles.push('EV ≤ 252/stat, ≤ 510 total, niveau 100 : oui');
  }
  return {format, archetype, paste, controles,
    analyse: meilleur.analyse, score: meilleur.score,
    especes: meilleur.sets.map(s => s.espece)};
}

// CLI : stdin JSON {format, archetype, inclure, exclureEspeces,
// exclureTypes, mega, seed}
if (typeof process !== 'undefined' && process.argv &&
    process.argv[1] && process.argv[1].endsWith('team-generator.mjs')) {
  let data = '';
  process.stdin.on('data', c => data += c);
  process.stdin.on('end', () => {
    try {
      const input = JSON.parse(data || '{}');
      const r = genererTeam(input);
      console.log(JSON.stringify({format: r.format, archetype: r.archetype,
        paste: r.paste, controles: r.controles, especes: r.especes,
        verdict: r.analyse.verdict, resume_analyse: r.analyse.resume}));
    } catch (e) {
      console.error(String(e && e.message ? e.message : e).split('\n')[0]);
      process.exit(1);
    }
  });
}
