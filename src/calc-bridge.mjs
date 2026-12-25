import {calculate, Generations, Pokemon, Move} from '@smogon/calc';
const [atk, def, move, gen] = process.argv.slice(2);
const g = Generations.get(Number(gen || 9));
const res = calculate(g, new Pokemon(g, atk), new Pokemon(g, def), new Move(g, move));
console.log(JSON.stringify({attaquant: atk, defenseur: def, move, desc: res.desc(), damage: res.damage, range: res.range()}));
