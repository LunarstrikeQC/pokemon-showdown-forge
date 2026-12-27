import {calculate, Generations, Pokemon, Move} from '@smogon/calc';
const [atk, def, move, gen] = process.argv.slice(2);
try {
  if (!atk || !def || !move) throw new Error('attaquant, défenseur et attaque sont requis');
  const g = Generations.get(Number(gen || 9));
  const toID = x => String(x).toLowerCase().replace(/[^a-z0-9]/g, '');
  if (!g.species.get(toID(atk))) throw new Error(`Pokémon attaquant inconnu : ${atk}`);
  if (!g.species.get(toID(def))) throw new Error(`Pokémon défenseur inconnu : ${def}`);
  if (!g.moves.get(toID(move))) throw new Error(`Attaque inconnue : ${move}`);
  const attacker = new Pokemon(g, atk);
  const defender = new Pokemon(g, def);
  const mv = new Move(g, move);
  const res = calculate(g, attacker, defender, mv);
  let desc, range;
  try { desc = res.desc(); range = res.range(); }
  catch { desc = `${atk} ${move} vs ${def}: 0-0 (immunité ou aucun dégât)`; range = [0, 0]; }
  const dmg = Array.isArray(res.damage) ? res.damage : [res.damage || 0];
  if (!range || (range[0] === 0 && range[1] === 0)) {
    desc = `${atk} ${move} vs ${def}: 0-0 (immunité ou aucun dégât)`;
    range = [0, 0];
  }
  console.log(JSON.stringify({attaquant: atk, defenseur: def, move, desc, damage: dmg, range,
    immunite: range[0] === 0 && range[1] === 0}));
} catch (e) {
  console.error(String(e && e.message ? e.message : e).split('\n')[0]);
  process.exit(1);
}
