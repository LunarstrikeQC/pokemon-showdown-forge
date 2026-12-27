// Pokemon Showdown Forge — extraction des teams depuis un replay.
//
// Réalité technique, affichée honnêtement : un replay Showdown ne
// contient PAS les sets complets. Il révèle les espèces (team preview
// selon le format), les capacités utilisées, les objets/talents
// révélés, le type Tera si utilisé, les surnoms et parfois le niveau.
// Il ne révèle pas les EVs/IVs/nature, les capacités jamais utilisées
// ni l'objet jamais révélé. Exception : les formats à team sheet
// ouverte (VGC) incluent les sets complets dans le log (|showteam|).
// Chaque champ extrait est donc marqué « connu » (prouvé par le log)
// ou « inconnu », et la complétion automatique marque ses ajouts
// « inféré/choisi », jamais présentés comme des faits.
// Aucun réseau, le chat du replay n'est jamais inclus dans l'export.
import {toID, estMegaPierre} from './team-analysis.mjs';
import {metaFormat, setsLegaux, tousLesSets, setVersPaste,
  FORMATS_GENERATEUR} from './team-generator.mjs';

export function extraireLog(contenu) {
  const texte = String(contenu || '');
  const m = texte.match(
    /<script[^>]*class="battle-log-data"[^>]*>([\s\S]*?)<\/script>/);
  if (m) return m[1].trim();
  const m2 = texte.match(/id="replaylog-[^"]*"[^>]*>([\s\S]*?)<\/script>/);
  if (m2) return m2[1].trim();
  if (texte.includes('|player|') || texte.includes('|poke|') ||
      texte.includes('|switch|')) return texte.trim();
  throw new Error('Aucun log de combat trouvé dans ce fichier ' +
    '(replay HTML Showdown ou log brut attendu).');
}

function parseDetails(details) {
  // "Garchomp, L50, M, shiny" / "Rotom-Wash, L100" / "Pikachu, F"
  const parties = String(details || '').split(',').map(p => p.trim());
  const out = {espece: parties[0] || '', niveau: null, genre: ''};
  for (const p of parties.slice(1)) {
    if (/^L\d+$/.test(p)) out.niveau = parseInt(p.slice(1), 10);
    else if (p === 'M' || p === 'F') out.genre = p;
  }
  return out;
}

// Team sheet ouverte : format « packed » Showdown.
function parsePacked(packed) {
  return packed.split(']').filter(Boolean).map(entree => {
    const champs = entree.split('|');
    const [surnom, espece, item, ability, moves, nature, evs, genre,
      ivs, shiny, niveau, misc] = champs;
    const evObj = {};
    const cles = ['hp', 'atk', 'def', 'spa', 'spd', 'spe'];
    (evs || '').split(',').forEach((v, i) => {
      if (v) evObj[cles[i]] = parseInt(v, 10);
    });
    const miscParties = (misc || '').split(',');
    return {
      espece: espece || surnom, surnom: espece ? surnom : '',
      niveau: niveau ? parseInt(niveau, 10) : null,
      genre: genre || '', movesConnus: (moves || '').split(',')
        .filter(Boolean),
      itemConnu: item || '', abilityConnu: ability || '',
      teraConnu: miscParties[2] || '',
      natureConnue: nature || '', evsConnus: evObj,
      complet: true,
    };
  });
}

export function analyserReplay(contenu) {
  const log = extraireLog(contenu);
  const joueurs = {
    p1: {nom: '', team: []},
    p2: {nom: '', team: []},
  };
  let formatNom = '', vainqueur = '', tours = 0;
  let openTeamSheet = false;
  // Index surnom -> mon, par camp (les surnoms peuvent changer de forme).
  const parSurnom = {p1: new Map(), p2: new Map()};

  function monPour(camp, surnom, espece) {
    const cle = toID(surnom);
    let mon = parSurnom[camp].get(cle);
    const especeCherchee = espece || surnom;
    if (!mon && especeCherchee) {
      mon = joueurs[camp].team.find(m =>
        toID(m.espece) === toID(especeCherchee) && !m.surnom) ||
        joueurs[camp].team.find(m =>
          toID(m.espece) === toID(especeCherchee));
    }
    if (!mon) {
      mon = {espece: espece || surnom, surnom: surnom || '',
        niveau: null, genre: '', movesConnus: [], itemConnu: '',
        abilityConnu: '', teraConnu: '', megaForme: '',
        natureConnue: '', evsConnus: null, complet: false};
      joueurs[camp].team.push(mon);
    }
    if (surnom) {
      mon.surnom = surnom;
      parSurnom[camp].set(cle, mon);
    }
    if (espece && toID(mon.espece) !== toID(espece) &&
        !mon.megaForme) {
      // Forme révélée plus tard (ex. espèce de base au preview).
      if (!mon.espece) mon.espece = espece;
    }
    return mon;
  }

  for (const ligne of log.split('\n')) {
    if (!ligne.startsWith('|')) continue;
    const parties = ligne.split('|');
    const type = parties[1];
    if (type === 'player') {
      const camp = parties[2];
      if (joueurs[camp]) joueurs[camp].nom = parties[3] || '';
    } else if (type === 'tier') {
      formatNom = parties[2] || '';
    } else if (type === 'poke') {
      const camp = parties[2];
      const d = parseDetails(parties[3]);
      const mon = monPour(camp, '', d.espece);
      mon.espece = d.espece;
      if (d.niveau) mon.niveau = d.niveau;
      if (d.genre) mon.genre = d.genre;
    } else if (type === 'showteam') {
      const camp = parties[2];
      const packed = parties.slice(3).join('|');
      joueurs[camp].team = parsePacked(packed);
      openTeamSheet = true;
      for (const mon of joueurs[camp].team)
        if (mon.surnom) parSurnom[camp].set(toID(mon.surnom), mon);
    } else if (['switch', 'drag', 'replace'].includes(type)) {
      const ident = parties[2] || '';
      const camp = ident.slice(0, 2);
      const surnom = ident.slice(ident.indexOf(':') + 1).trim();
      const d = parseDetails(parties[3]);
      if (!joueurs[camp]) continue;
      const mon = monPour(camp, surnom, d.espece);
      if (!mon.complet) {
        if (d.niveau) mon.niveau = d.niveau;
        if (d.genre) mon.genre = d.genre;
        if (d.espece && mon.espece !== d.espece &&
            toID(mon.espece) !== toID(d.espece)) {
          // Illusion/Zoroark ou forme : l'espèce réelle révélée gagne
          // si l'ancienne n'était qu'un surnom deviné.
          if (toID(mon.espece) === toID(surnom)) mon.espece = d.espece;
        }
      }
    } else if (type === 'move') {
      const ident = parties[2] || '';
      const camp = ident.slice(0, 2);
      const surnom = ident.slice(ident.indexOf(':') + 1).trim();
      const move = parties[3] || '';
      if (!joueurs[camp] || !move) continue;
      const mon = monPour(camp, surnom, '');
      if (!mon.movesConnus.some(m => toID(m) === toID(move)))
        mon.movesConnus.push(move);
    } else if (type === '-ability' || type === '-endability') {
      const ident = parties[2] || '';
      const camp = ident.slice(0, 2);
      const surnom = ident.slice(ident.indexOf(':') + 1).trim();
      if (!joueurs[camp]) continue;
      const mon = monPour(camp, surnom, '');
      if (!mon.abilityConnu) mon.abilityConnu = parties[3] || '';
    } else if (type === '-item' || type === '-enditem') {
      const ident = parties[2] || '';
      const camp = ident.slice(0, 2);
      const surnom = ident.slice(ident.indexOf(':') + 1).trim();
      if (!joueurs[camp]) continue;
      const mon = monPour(camp, surnom, '');
      if (!mon.itemConnu) mon.itemConnu = parties[3] || '';
    } else if (type === '-activate') {
      const ident = parties[2] || '';
      const camp = ident.slice(0, 2);
      const surnom = ident.slice(ident.indexOf(':') + 1).trim();
      const effet = parties[3] || '';
      if (joueurs[camp] && effet.startsWith('item:')) {
        const mon = monPour(camp, surnom, '');
        if (!mon.itemConnu) mon.itemConnu = effet.slice(5).trim();
      } else if (joueurs[camp] && effet.startsWith('ability:')) {
        const mon = monPour(camp, surnom, '');
        if (!mon.abilityConnu) mon.abilityConnu = effet.slice(8).trim();
      }
    } else if (type === '-mega') {
      const ident = parties[2] || '';
      const camp = ident.slice(0, 2);
      const surnom = ident.slice(ident.indexOf(':') + 1).trim();
      if (!joueurs[camp]) continue;
      const mon = monPour(camp, surnom, '');
      mon.megaForme = parties[3] || '';
      if (parties[4] && !mon.itemConnu) mon.itemConnu = parties[4];
    } else if (type === '-terastallize') {
      const ident = parties[2] || '';
      const camp = ident.slice(0, 2);
      const surnom = ident.slice(ident.indexOf(':') + 1).trim();
      if (!joueurs[camp]) continue;
      const mon = monPour(camp, surnom, '');
      mon.teraConnu = parties[3] || '';
    } else if (type === 'detailschange' || type === '-formechange') {
      const ident = parties[2] || '';
      const camp = ident.slice(0, 2);
      const surnom = ident.slice(ident.indexOf(':') + 1).trim();
      const d = parseDetails(parties[3]);
      if (!joueurs[camp]) continue;
      const mon = monPour(camp, surnom, '');
      if (d.espece && /Mega/.test(d.espece)) mon.megaForme = d.espece;
    } else if (type === 'turn') {
      tours = parseInt(parties[2], 10) || tours;
    } else if (type === 'win') {
      vainqueur = parties[2] || '';
    }
  }

  const formatId = formatNom ? toID(formatNom) : '';
  const meta = formatId ? metaFormat(formatId) : null;
  for (const camp of ['p1', 'p2']) {
    joueurs[camp].gagne = !!vainqueur &&
      toID(joueurs[camp].nom) === toID(vainqueur);
  }
  return {formatNom, formatId: meta ? meta.id : formatId,
    formatConnu: !!meta, joueurs, vainqueur, tours, openTeamSheet};
}

export const ROLES_COMPLETION = ['auto', 'sweeper', 'wall', 'support',
  'pivot', 'breaker', 'speed'];
export const STYLES_COMPLETION = ['auto', 'offensif', 'defensif',
  'vitesse'];

// Complétion guidée d'un Pokémon : les champs connus du log sont
// intouchables ; les inconnus viennent d'un set légal du format
// (pool validé du générateur), choisi selon le rôle/style demandés,
// et marqués inférés. Retourne {set, connus, inferes, role}.
export function completerMon(mon, formatId, choix = {}) {
  const meta = metaFormat(formatId);
  const roleVoulu = choix.role || 'auto';
  const style = choix.style || 'auto';
  let pool = meta ? setsLegaux(meta.id) : [];
  let poolValide = pool.length > 0;
  if (!pool.length) pool = tousLesSets();
  let candidats = pool.filter(s =>
    toID(s.espece) === toID(mon.espece) ||
    toID(s.baseSpecies) === toID(mon.espece));
  if (!candidats.length) {
    candidats = tousLesSets().filter(s =>
      toID(s.espece) === toID(mon.espece) ||
      toID(s.baseSpecies) === toID(mon.espece));
    poolValide = false;
  }
  const connus = [];
  const inferes = [];
  if (mon.movesConnus.length)
    connus.push('capacités utilisées : ' + mon.movesConnus.join(', '));
  if (mon.itemConnu) connus.push('objet révélé : ' + mon.itemConnu);
  if (mon.abilityConnu) connus.push('talent révélé : ' + mon.abilityConnu);
  if (mon.teraConnu) connus.push('Tera utilisé : ' + mon.teraConnu);
  if (mon.niveau) connus.push('niveau : ' + mon.niveau);
  if (mon.complet) connus.push('set complet (team sheet ouverte)');

  if (mon.complet) {
    return {set: {
      espece: mon.espece, item: mon.itemConnu, ability: mon.abilityConnu,
      nature: mon.natureConnue || 'Serious', level: mon.niveau || 100,
      evs: mon.evsConnus || {}, moves: mon.movesConnus,
      tera: mon.teraConnu, ivs: {}, surnom: mon.surnom, gender: mon.genre,
    }, connus, inferes, role: roleVoulu, poolValide: true};
  }

  function scoreSet(s) {
    let score = 0;
    const movesIds = s.moves.map(toID);
    for (const m of mon.movesConnus)
      if (movesIds.includes(toID(m))) score += 30;
    if (mon.itemConnu && toID(s.item) === toID(mon.itemConnu))
      score += 25;
    if (mon.abilityConnu && toID(s.ability) === toID(mon.abilityConnu))
      score += 25;
    if (roleVoulu !== 'auto' && s.roles.includes(roleVoulu)) score += 20;
    if (style === 'offensif' &&
        (s.roles.includes('breaker') || s.roles.includes('sweeper')))
      score += 10;
    if (style === 'defensif' &&
        (s.roles.includes('wall') || s.roles.includes('support')))
      score += 10;
    if (style === 'vitesse' && s.roles.includes('speed')) score += 10;
    return score;
  }
  const base = candidats.length
    ? [...candidats].sort((a, b) => scoreSet(b) - scoreSet(a))[0]
    : null;

  const moves = [...mon.movesConnus];
  // 4 moves obligatoires : compléter depuis le set de base, puis
  // depuis les autres sets légaux de l'espèce si ça ne suffit pas
  // (sauf Metronome Battle : 1 move imposé par le format).
  const cible = meta && meta.id === 'gen9metronomebattle' ? 1 : 4;
  const sources = [...candidats].sort((a, b) => scoreSet(b) - scoreSet(a));
  for (const src of sources) {
    if (moves.length >= cible) break;
    for (const m of src.moves) {
      if (moves.length >= cible) break;
      if (!moves.some(x => toID(x) === toID(m))) {
        moves.push(m);
        inferes.push('capacité complétée : ' + m);
      }
    }
  }
  if (moves.length < cible)
    inferes.push('ATTENTION : seulement ' + moves.length + '/' + cible +
      ' capacités trouvées pour cette espèce dans le pool du format');
  const item = mon.itemConnu || (base ? base.item : '');
  if (!mon.itemConnu && item) inferes.push('objet inféré : ' + item);
  const ability = mon.abilityConnu || (base ? base.ability : '');
  if (!mon.abilityConnu && ability)
    inferes.push('talent inféré : ' + ability);
  const nature = base ? base.nature : 'Serious';
  inferes.push('nature inférée : ' + nature);
  let evs = base ? {...base.evs} : {hp: 248, atk: 4, spe: 252};
  if (meta && meta.evMode === 'sp') {
    const total = Object.values(evs).reduce((a, b) => a + b, 0);
    if (total > 66) {
      const conv = v => v >= 200 ? 32 : v >= 100 ? 20 : v >= 50 ? 12 :
        v > 0 ? 2 : 0;
      evs = Object.fromEntries(Object.entries(evs)
        .filter(([, v]) => v).map(([k, v]) => [k, conv(v)]));
    }
    inferes.push('SP inférés (format Champions)');
  } else if (meta && meta.evMode === 'max') {
    evs = {hp: 252, atk: 252, def: 252, spa: 252, spd: 252, spe: 252};
  } else if (meta && meta.evMode === 'none') {
    evs = {};
  } else {
    inferes.push('EVs inférés');
  }
  inferes.push('IVs supposés parfaits (31)');
  const tera = mon.teraConnu ||
    (meta && !meta.teraBanned && base ? base.teraType : '');
  if (!mon.teraConnu && tera) inferes.push('Tera inféré : ' + tera);
  const role = roleVoulu !== 'auto' ? roleVoulu :
    (base && base.roles[0]) || 'auto';
  return {set: {
    espece: mon.espece, item, ability, nature,
    level: mon.niveau || (meta ? meta.niveau || 100 : 100),
    evs, moves: moves.slice(0, cible), tera, ivs: {},
    surnom: mon.surnom, gender: mon.genre,
  }, connus, inferes, role, poolValide};
}

// Complète une team entière. choixParMon : {index: {role, style}}.
export function completerTeam(team, formatId, choixParMon = {}) {
  const meta = metaFormat(formatId);
  const resultats = team.map((mon, i) =>
    completerMon(mon, formatId, choixParMon[i] || {}));
  const paste = resultats.map(r => {
    const lignes = [];
    const s = r.set;
    lignes.push(s.espece + (s.item ? ' @ ' + s.item : ''));
    if (s.ability) lignes.push('Ability: ' + s.ability);
    if (meta && meta.niveau) lignes.push('Level: ' + meta.niveau);
    else if (s.level && s.level !== 100)
      lignes.push('Level: ' + s.level);
    if (s.tera) lignes.push('Tera Type: ' + s.tera);
    const noms = {hp: 'HP', atk: 'Atk', def: 'Def', spa: 'SpA',
      spd: 'SpD', spe: 'Spe'};
    const evs = Object.entries(s.evs).filter(([, v]) => v > 0)
      .map(([k, v]) => v + ' ' + noms[k]).join(' / ');
    if (evs) lignes.push('EVs: ' + evs);
    if (s.nature && (!meta || meta.natureMode !== 'none'))
      lignes.push(s.nature + ' Nature');
    for (const m of s.moves) lignes.push('- ' + m);
    return lignes.join('\n');
  }).join('\n\n');
  return {paste, resultats,
    poolValide: resultats.every(r => r.poolValide)};
}

// Export TXT : paste prêt à coller + annotations connu/inféré dessous
// (le chat du replay n'y figure jamais).
export function exporterTxt(analyse, camp, completion) {
  const joueur = analyse.joueurs[camp];
  const lignes = [
    'Team extraite d\'un replay — ' + (analyse.formatNom || 'format ?'),
    'Joueur : ' + (joueur.nom || camp) +
      (joueur.gagne ? ' (vainqueur)' : ''),
    analyse.openTeamSheet
      ? 'Team sheet ouverte : sets complets prouvés par le log.'
      : 'Replay sans team sheet : seuls les champs marqués « connu » ' +
        'sont prouvés par le log ; le reste est inféré/choisi.',
    '',
    completion.paste,
    '',
    '--- Connu (prouvé par le log) / inféré (complétion) ---',
  ];
  completion.resultats.forEach((r, i) => {
    lignes.push(joueur.team[i].espece + ' — rôle : ' + r.role);
    for (const c of r.connus) lignes.push('  connu : ' + c);
    for (const inf of r.inferes) lignes.push('  inféré : ' + inf);
    if (!r.connus.length) lignes.push('  connu : espèce seulement');
  });
  return lignes.join('\n') + '\n';
}

// CLI : stdin JSON {contenu, camp, choixParMon} ou {contenu, analyser:1}
if (typeof process !== 'undefined' && process.argv &&
    process.argv[1] && process.argv[1].endsWith('replay-teams.mjs')) {
  let data = '';
  process.stdin.on('data', c => data += c);
  process.stdin.on('end', () => {
    try {
      const input = JSON.parse(data || '{}');
      const analyse = analyserReplay(input.contenu || '');
      if (input.analyser) {
        console.log(JSON.stringify(analyse));
        return;
      }
      const camps = input.camp === 'both' ? ['p1', 'p2']
        : [input.camp || 'p1'];
      const out = {};
      for (const camp of camps) {
        const completion = completerTeam(analyse.joueurs[camp].team,
          analyse.formatId, input.choixParMon || {});
        out[camp] = {paste: completion.paste,
          txt: exporterTxt(analyse, camp, completion),
          poolValide: completion.poolValide,
          resultats: completion.resultats.map(r => ({
            connus: r.connus, inferes: r.inferes, role: r.role}))};
      }
      console.log(JSON.stringify({analyse, equipes: out}));
    } catch (e) {
      console.error(String(e && e.message ? e.message : e).split('\n')[0]);
      process.exit(1);
    }
  });
}
