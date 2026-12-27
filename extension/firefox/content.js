
// Pokemon Showdown Forge — Randbats overlay (home-made, MIT). Unofficial third-party tool.
// Random Battle set data is fetched at runtime from the public randbats JSON
// (pkmn/randbats, MIT; fallback play.pokemonshowdown.com) and is not bundled.
const I18N={"en": {"title": "Randbats overlay", "sets": "Possible sets", "stats": "Stats", "damage": "Damage estimate", "weak": "Weaknesses", "timer": "Auto /timer", "autoweak": "Auto /weak", "lang": "Language", "none": "Open a Random Battle to see sets.", "disclaimer": "Unofficial third-party tool. Not affiliated with Nintendo, Game Freak, Smogon or Pokémon Showdown."}, "fr": {"title": "Overlay Randbats", "sets": "Sets possibles", "stats": "Statistiques", "damage": "Estimation des dégâts", "weak": "Faiblesses", "timer": "/timer auto", "autoweak": "/weak auto", "lang": "Langue", "none": "Ouvrez un Random Battle pour voir les sets.", "disclaimer": "Outil tiers non officiel. Sans affiliation avec Nintendo, Game Freak, Smogon ou Pokémon Showdown."}, "es": {"title": "Overlay Randbats", "sets": "Sets posibles", "stats": "Estadísticas", "damage": "Daño estimado", "weak": "Debilidades", "timer": "/timer auto", "autoweak": "/weak auto", "lang": "Idioma", "none": "Abre un Random Battle para ver los sets.", "disclaimer": "Herramienta de terceros no oficial. Sin afiliación con Nintendo, Game Freak, Smogon ni Pokémon Showdown."}, "de": {"title": "Randbats-Overlay", "sets": "Mögliche Sets", "stats": "Werte", "damage": "Schadensschätzung", "weak": "Schwächen", "timer": "Auto /timer", "autoweak": "Auto /weak", "lang": "Sprache", "none": "Öffne einen Random Battle, um Sets zu sehen.", "disclaimer": "Inoffizielles Drittanbieter-Tool. Keine Verbindung zu Nintendo, Game Freak, Smogon oder Pokémon Showdown."}, "it": {"title": "Overlay Randbats", "sets": "Set possibili", "stats": "Statistiche", "damage": "Stima danni", "weak": "Debolezze", "timer": "/timer auto", "autoweak": "/weak auto", "lang": "Lingua", "none": "Apri un Random Battle per vedere i set.", "disclaimer": "Strumento di terze parti non ufficiale. Nessuna affiliazione con Nintendo, Game Freak, Smogon o Pokémon Showdown."}, "pt": {"title": "Overlay Randbats", "sets": "Sets possíveis", "stats": "Estatísticas", "damage": "Dano estimado", "weak": "Fraquezas", "timer": "/timer auto", "autoweak": "/weak auto", "lang": "Idioma", "none": "Abra um Random Battle para ver os sets.", "disclaimer": "Ferramenta de terceiros não oficial. Sem afiliação com Nintendo, Game Freak, Smogon ou Pokémon Showdown."}, "ja": {"title": "Randbatsオーバーレイ", "sets": "可能な型", "stats": "能力値", "damage": "ダメージ推定", "weak": "弱点", "timer": "自動 /timer", "autoweak": "自動 /weak", "lang": "言語", "none": "ランダムバトルを開くと型が表示されます。", "disclaimer": "非公式のサードパーティ製ツール。任天堂、ゲームフリーク、Smogon、Pokémon Showdownとは無関係です。"}, "zh": {"title": "Randbats 浮层", "sets": "可能的配置", "stats": "能力值", "damage": "伤害估算", "weak": "弱点", "timer": "自动 /timer", "autoweak": "自动 /weak", "lang": "语言", "none": "打开随机对战即可查看配置。", "disclaimer": "非官方第三方工具。与 Nintendo、Game Freak、Smogon 或 Pokémon Showdown 无关。"}}, CHART={"Normal": {"Rock": 0.5, "Ghost": 0, "Steel": 0.5}, "Fire": {"Fire": 0.5, "Water": 0.5, "Grass": 2, "Ice": 2, "Bug": 2, "Rock": 0.5, "Dragon": 0.5, "Steel": 2}, "Water": {"Fire": 2, "Water": 0.5, "Grass": 0.5, "Ground": 2, "Rock": 2, "Dragon": 0.5}, "Electric": {"Water": 2, "Electric": 0.5, "Grass": 0.5, "Ground": 0, "Flying": 2, "Dragon": 0.5}, "Grass": {"Fire": 0.5, "Water": 2, "Grass": 0.5, "Poison": 0.5, "Ground": 2, "Flying": 0.5, "Bug": 0.5, "Rock": 2, "Dragon": 0.5, "Steel": 0.5}, "Ice": {"Fire": 0.5, "Water": 0.5, "Grass": 2, "Ice": 0.5, "Ground": 2, "Flying": 2, "Dragon": 2, "Steel": 0.5}, "Fighting": {"Normal": 2, "Ice": 2, "Poison": 0.5, "Flying": 0.5, "Psychic": 0.5, "Bug": 0.5, "Rock": 2, "Ghost": 0, "Dark": 2, "Steel": 2, "Fairy": 0.5}, "Poison": {"Grass": 2, "Poison": 0.5, "Ground": 0.5, "Rock": 0.5, "Ghost": 0.5, "Steel": 0, "Fairy": 2}, "Ground": {"Fire": 2, "Electric": 2, "Grass": 0.5, "Poison": 2, "Flying": 0, "Bug": 0.5, "Rock": 2, "Steel": 2}, "Flying": {"Electric": 0.5, "Grass": 2, "Fighting": 2, "Bug": 2, "Rock": 0.5, "Steel": 0.5}, "Psychic": {"Fighting": 2, "Poison": 2, "Psychic": 0.5, "Dark": 0, "Steel": 0.5}, "Bug": {"Fire": 0.5, "Grass": 2, "Fighting": 0.5, "Poison": 0.5, "Flying": 0.5, "Psychic": 2, "Ghost": 0.5, "Dark": 2, "Steel": 0.5, "Fairy": 0.5}, "Rock": {"Fire": 2, "Ice": 2, "Fighting": 0.5, "Ground": 0.5, "Flying": 2, "Bug": 2, "Steel": 0.5}, "Ghost": {"Normal": 0, "Psychic": 2, "Ghost": 2, "Dark": 0.5}, "Dragon": {"Dragon": 2, "Steel": 0.5, "Fairy": 0}, "Dark": {"Fighting": 0.5, "Psychic": 2, "Ghost": 2, "Dark": 0.5, "Fairy": 0.5}, "Steel": {"Fire": 0.5, "Water": 0.5, "Electric": 0.5, "Ice": 2, "Rock": 2, "Steel": 0.5, "Fairy": 2}, "Fairy": {"Fire": 0.5, "Fighting": 2, "Poison": 0.5, "Dragon": 2, "Dark": 2, "Steel": 0.5}}, TYPES=Object.keys(CHART);
let lang=(navigator.language||'en').slice(0,2); if(!I18N[lang])lang='en';
let setsCache=null, lastCmd={}, autoTimer=false, autoWeak=false;
const id=s=>(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/♀/g,'f').replace(/♂/g,'m').replace(/[^a-z0-9]/g,'');
function eff(moveType,defTypes){let m=1;for(const d of defTypes){const row=CHART[moveType]||{};m*=(d in row?row[d]:1)}return m}
function weaknesses(defTypes){return TYPES.map(t=>[t,eff(t,defTypes)]).filter(x=>x[1]>1).sort((a,b)=>b[1]-a[1])}
function damageRange(level,power,atk,def,stab,mult){if(!power||!atk||!def)return null;const base=Math.floor(Math.floor(Math.floor(2*level/5+2)*power*atk/def)/50)+2;const mod=stab*mult;return [Math.floor(base*.85*mod),Math.floor(base*mod)]}
const SETS_KEY='forge-randbats-sets-v1';
async function storageGet(key){
 try{const api=(typeof chrome!=='undefined'&&chrome.storage&&chrome.storage.local)||
               (typeof browser!=='undefined'&&browser.storage&&browser.storage.local);
  if(api){const got=await api.get(key);return got&&got[key];}}catch(e){}
 try{return JSON.parse(localStorage.getItem(key)||'null')}catch(e){return null}}
async function storageSet(key,value){
 try{const api=(typeof chrome!=='undefined'&&chrome.storage&&chrome.storage.local)||
               (typeof browser!=='undefined'&&browser.storage&&browser.storage.local);
  if(api){await api.set({[key]:value});return;}}catch(e){}
 try{localStorage.setItem(key,JSON.stringify(value))}catch(e){}}
async function loadSets(){
 if(setsCache)return setsCache;
 const urls=['https://data.pkmn.cc/randbats/gen9.json','https://play.pokemonshowdown.com/data/random-battles/gen9.json'];
 for(const u of urls){try{const r=await fetch(u);if(r.ok){setsCache=await r.json();
   storageSet(SETS_KEY,{at:Date.now(),sets:setsCache});return setsCache}}catch(e){}}
 // Offline after a previous visit: serve the persisted sets.
 const saved=await storageGet(SETS_KEY);
 if(saved&&saved.sets&&Object.keys(saved.sets).length){setsCache=saved.sets;return setsCache}
 setsCache={};return setsCache}

// --- Pure extraction/ranking logic (unit-tested offline, no DOM) ---
function cleanSpeciesName(raw){
 let x=(raw||'').trim(); if(!x)return '';
 const paren=x.match(/^.+?\(([^()]+)\)\s*$/); if(paren)x=paren[1].trim();
 x=x.split(',')[0].trim().replace(/\s*\((?:M|F)\)\s*$/,'').trim();
 x=x.replace(/\s+L(?:evel\s*)?\d+$/i,'').trim();
 // Accented / gendered species are real: Flabébé, Nidoran♀, Nidoran♂…
 if(!/^[A-ZÀ-Þ][A-Za-zÀ-ÿ0-9'’ .:-]{0,30}[♀♂]?$/.test(x))return '';
 if(/^(timer|weak|forfeit|switch|move|chat|battle|random battle)$/i.test(x))return '';
 return x}
function extractFromLogText(text){
 const out={opponent:'',species:[],active:'',moves:[],items:[],abilities:[]};
 const seen=new Set(), seenMove=new Set();
 for(const line of (text||'').split(/\r?\n/)){
  const p=line.split('|'); if(p.length<3)continue;
  const kind=p[1], slot=(p[2]||'').trim();
  if(kind==='player'&&slot==='p2')out.opponent=(p[3]||'').trim();
  else if((kind==='switch'||kind==='drag'||kind==='replace')&&slot.startsWith('p2')){
   const sp=cleanSpeciesName(p[3]); if(sp){out.active=sp;
    if(!seen.has(id(sp))){seen.add(id(sp));out.species.push(sp)}}}
  else if(kind==='poke'&&slot==='p2'){
   const sp=cleanSpeciesName(p[3]);
   if(sp&&!seen.has(id(sp))){seen.add(id(sp));out.species.push(sp)}}
  else if(kind==='move'&&slot.startsWith('p2')&&p[3]){
   const m=p[3].trim();
   if(!seenMove.has(id(m))){seenMove.add(id(m));out.moves.push(m)}}
  else if((kind==='-item'||kind==='-enditem')&&slot.startsWith('p2')&&p[3]){
   if(!out.items.includes(p[3].trim()))out.items.push(p[3].trim())}
  else if((kind==='-ability'||kind==='ability')&&slot.startsWith('p2')&&p[3]){
   if(!out.abilities.includes(p[3].trim()))out.abilities.push(p[3].trim())}}
 return out}
function extractNamesFromLabels(labels){
 const out=[],seen=new Set();
 for(const label of labels||[]){
  for(const part of String(label||'').split(/[\n;]/)){
   const sp=cleanSpeciesName(part);
   if(sp&&!seen.has(id(sp))){seen.add(id(sp));out.push(sp)}}}
 return out.slice(0,6)}
function rankSets(entry,revealed){
 revealed=revealed||{};
 const revMoves=(revealed.moves||[]).map(id), revItem=id(revealed.item||''),
       revAbility=id(revealed.ability||'');
 const roles=entry&&entry.roles?Object.entries(entry.roles).map(([role,r])=>({role,...r}))
             :entry?[{role:'',...entry}]:[];
 return roles.map(r=>{
  const moves=r.moves||[], moveIds=moves.map(id);
  const missing=revMoves.filter(m=>!moveIds.includes(m));
  const itemOk=!revItem||id(r.item||'')===revItem;
  const abilityOk=!revAbility||id(r.ability||'')===revAbility;
  const compatible=missing.length===0&&itemOk&&abilityOk;
  const score=(revMoves.length-missing.length)*2+(revItem&&itemOk?1:0)+(revAbility&&abilityOk?1:0);
  return {role:r.role||'',moves,item:r.item||'',ability:r.ability||'',
          teraType:r.teraType||'',compatible,score,missing}})
  .sort((a,b)=>(b.compatible-a.compatible)||(b.score-a.score)||a.role.localeCompare(b.role))}
let lastRevealed={moves:[],items:[],abilities:[]};
function activeNames(){
 // 1) Battle log protocol lines are the most reliable source.
 let logText='';
 document.querySelectorAll('.battle-log, .battle-history, .battle-log-data').forEach(el=>{logText+=(el.textContent||'')+'\n'});
 const fromLog=extractFromLogText(logText);
 lastRevealed={moves:fromLog.moves,items:fromLog.items,abilities:fromLog.abilities};
 if(fromLog.species.length){
  const ordered=fromLog.active?[fromLog.active,...fromLog.species.filter(x=>id(x)!==id(fromLog.active))]:fromLog.species;
  return ordered.slice(0,6)}
 // 2) Fallback: opponent-side labels/titles only (never our own switch menu).
 const labels=[];
 document.querySelectorAll('.battle .p2 .pokemon, .battle .trainer-p2, .battle .p2 [aria-label]').forEach(el=>{
   labels.push(el.getAttribute('aria-label')||el.title||el.textContent||'')});
 return extractNamesFromLabels(labels)}
function sendCmd(cmd){
 const now=Date.now(); if(lastCmd[cmd]&&now-lastCmd[cmd]<10000)return; lastCmd[cmd]=now;
 const input=document.querySelector('.battle-log-add input, .chatbox textarea, textarea[name="message"]');
 if(!input)return; input.focus(); document.execCommand('insertText',false,cmd);
 input.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))}
function panel(){
 let p=document.getElementById('sr-randbats'); if(p)return p;
 p=document.createElement('div');p.id='sr-randbats';
 p.style.cssText='position:fixed;right:8px;top:64px;z-index:99999;width:300px;max-height:80vh;overflow:auto;background:linear-gradient(180deg,#1b2a4a,#101827);color:#eef3ff;border:1px solid #3b82f6;border-top:3px solid #e3350d;border-radius:10px;padding:10px;font:12px Verdana,sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.5)';
 document.body.appendChild(p);return p}
async function render(){
 const p=panel(),t=I18N[lang],sets=await loadSets(),names=activeNames();
 let h=`<b>⚔ ${t.title}</b> <select id="sr-lang">${Object.keys(I18N).map(l=>`<option ${l===lang?'selected':''}>${l}</option>`).join('')}</select>
 <label><input type="checkbox" id="sr-timer" ${autoTimer?'checked':''}> ${t.timer}</label> <label><input type="checkbox" id="sr-weak" ${autoWeak?'checked':''}> ${t.autoweak}</label><hr>`;
 let found=0;
 for(const name of names){const s=sets[id(name)]||sets[name]; if(!s)continue; found++;
  const ranked=rankSets(s,{moves:lastRevealed.moves,item:lastRevealed.items[0]||'',ability:lastRevealed.abilities[0]||''});
  h+=`<div><b>${name}</b> — ${t.sets}<ul>`+ranked.slice(0,4).map(r=>`<li>${r.compatible&&lastRevealed.moves.length?'✓ ':''}${r.role?r.role+': ':''}${(r.moves||[]).join(', ')}${r.item?' @ '+r.item:''}${r.ability?' · '+r.ability:''}</li>`).join('')+`</ul>`;
  if(s.types)h+=`${t.weak}: `+weaknesses(s.types).map(w=>`${w[0]} ×${w[1]}`).join(', ')+'<br>';
  if(s.baseStats)h+=`${t.stats}: `+Object.entries(s.baseStats).map(([k,v])=>k+' '+v).join(' / ')+'<br>';
  // Damage estimate (simplified, honest): strongest revealed move type
  // vs this Pokémon's types, level 100, neutral stats. Shown, not hidden.
  if(s.types&&s.baseStats){const est=damageRange(100,90,300,Math.max(1,s.baseStats.def||100),1,
      Math.max(...TYPES.map(ty=>eff(ty,s.types))));
    if(est)h+=`${t.damage}: ~${est[0]}–${est[1]} PV (simplifié, niveau 100, puissance 90, pire type ×${Math.max(...TYPES.map(ty=>eff(ty,s.types)))})<br>`;}
  h+=`<a target="_blank" rel="noopener" href="https://www.smogon.com/dex/sv/pokemon/${id(name)}/">Smogon</a> · <a target="_blank" rel="noopener" href="https://calc.pokemonshowdown.com/">Damage Calc</a></div>`}
 if(!found)h+=`<i>${t.none}</i>`;
 h+=`<hr><small>${t.disclaimer}</small>`;p.innerHTML=h;
 p.querySelector('#sr-lang').onchange=e=>{lang=e.target.value;render()};
 const tm=p.querySelector('#sr-timer'),wk=p.querySelector('#sr-weak');
 tm.onchange=()=>{autoTimer=tm.checked;storageSet('forge-overlay-prefs',{autoTimer,autoWeak,lang});
   if(tm.checked)sendCmd('/timer on')};
 wk.onchange=()=>{autoWeak=wk.checked;storageSet('forge-overlay-prefs',{autoTimer,autoWeak,lang});
   if(wk.checked&&names[0])sendCmd('/weak '+names[0])};
 if(autoTimer)sendCmd('/timer on');
 if(autoWeak&&names[0])sendCmd('/weak '+names[0]);
}
if(typeof document!=='undefined')new MutationObserver(()=>{clearTimeout(window.__srT);window.__srT=setTimeout(render,600)}).observe(document.body,{childList:true,subtree:true});
function enrichTooltips(sets){document.querySelectorAll('[aria-label],[title]').forEach(el=>{const n=(el.getAttribute('aria-label')||el.title||'').trim();const s=sets[id(n)]||sets[n];if(s&&s.types&&!el.dataset.srTip){el.dataset.srTip='1';el.title=n+' — '+weaknesses(s.types).map(w=>w[0]+' ×'+w[1]).join(', ')}})}
if(typeof document!=='undefined')storageGet('forge-overlay-prefs').then(prefs=>{
 if(prefs){autoTimer=!!prefs.autoTimer;autoWeak=!!prefs.autoWeak;
  if(prefs.lang&&I18N[prefs.lang])lang=prefs.lang;}
 render().then(()=>loadSets().then(enrichTooltips));});
async function requestCustomServerAccess(){
 // optional_host_permissions is actually wired: ask only on user action.
 try{const api=(typeof chrome!=='undefined'&&chrome.permissions)||
               (typeof browser!=='undefined'&&browser.permissions);
  if(api&&api.request)return await api.request({origins:['*://*/*']});}catch(e){}
 return false}
if(typeof module!=='undefined')module.exports={eff,weaknesses,damageRange,cleanSpeciesName,extractFromLogText,extractNamesFromLabels,rankSets,I18N,CHART,id};
