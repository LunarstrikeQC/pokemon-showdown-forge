'use strict';
const $=id=>document.getElementById(id);
const toID=s=>String(s||'').toLowerCase().replace(/[^a-z0-9]/g,'');
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const T={
en:{disclaimer:'Unofficial third-party tool · Not affiliated with Nintendo, Game Freak, Smogon or Pokémon Showdown',language:'Language',install:'Install app',server:'Server',format:'Battle format',refresh:'Refresh servers & formats',players:'Players / Bank',bankHelp:'Your list starts empty and stays on this phone.',addUsers:'Add usernames (deduplicated)',export:'Export TXT',clear:'Clear list',savedUsers:'saved usernames',replayFinder:'Replay Finder',find:'Find public replays',downloadAll:'Download public replays for my list',downloadHelp:'Bounded mobile download: public replays only, one HTML file per battle, duplicates removed. Cancelling the save/share step cancels the export.',analyzer:'Battle analyzer',analyze:'Analyze battle',dashboard:'My dashboard',loadDashboard:'Load public dashboard',dashboardHelp:'Public profile only on mobile. Account login and private replays stay in the desktop app, where credentials are never stored.',live:'Tournament live',startLive:'Watch public battles',stop:'Stop',liveHelp:'Read-only guest spectating on the selected main/side server. Keep the app open: phones limit background work.',playersShort:'Players',replaysShort:'Replays',analyzerShort:'Analyzer',dashboardShort:'Dashboard',liveShort:'Live',allFormats:'All formats',updated:'updated',loading:'Loading…',error:'Error',none:'No public result.',cancelled:'Cancelled: nothing exported.',done:'Done',installAndroid:'Tap Install app, or Chrome menu → Install app / Add to Home screen.',installIOS:'iOS: Safari Share → Add to Home Screen. Push notifications and long background collection are limited by Safari; ZIP files go through Files.',installOther:'Use your browser menu → Install app / Add to Home screen.'},
fr:{disclaimer:'Outil tiers non officiel · Sans affiliation avec Nintendo, Game Freak, Smogon ou Pokémon Showdown',language:'Langue',install:"Installer l'application",server:'Serveur',format:'Format de combat',refresh:'Actualiser serveurs et formats',players:'Joueurs / Banque',bankHelp:'Votre liste commence vide et reste sur ce téléphone.',addUsers:'Ajouter les pseudos (dédoublonnés)',export:'Exporter TXT',clear:'Effacer la liste',savedUsers:'pseudos enregistrés',replayFinder:'Recherche de replays',find:'Trouver les replays publics',downloadAll:'Télécharger les replays publics de ma liste',downloadHelp:'Téléchargement mobile borné : replays publics seulement, un HTML par combat, doublons éliminés. Annuler l’enregistrement/partage annule l’export.',analyzer:'Analyseur de combat',analyze:'Analyser le combat',dashboard:'Mon tableau de bord',loadDashboard:'Charger le tableau public',dashboardHelp:'Profil public seulement sur mobile. Connexion au compte et replays privés restent dans l’application bureau, sans identifiants stockés.',live:'Tournoi en direct',startLive:'Regarder les combats publics',stop:'Arrêter',liveHelp:'Spectateur invité en lecture seule sur le serveur choisi. Gardez l’application ouverte : les téléphones limitent l’arrière-plan.',playersShort:'Joueurs',replaysShort:'Replays',analyzerShort:'Analyse',dashboardShort:'Tableau',liveShort:'Direct',allFormats:'Tous les formats',updated:'mis à jour',loading:'Chargement…',error:'Erreur',none:'Aucun résultat public.',cancelled:'Annulé : rien exporté.',done:'Terminé',installAndroid:'Touchez Installer, ou menu Chrome → Installer / Ajouter à l’écran d’accueil.',installIOS:'iOS : Safari Partager → Sur l’écran d’accueil. Notifications et longue collecte en arrière-plan limitées par Safari ; ZIP via Fichiers.',installOther:'Menu du navigateur → Installer / Ajouter à l’écran d’accueil.'},
es:{disclaimer:'Herramienta externa no oficial · Sin afiliación con Nintendo, Game Freak, Smogon o Pokémon Showdown',language:'Idioma',install:'Instalar app',server:'Servidor',format:'Formato',refresh:'Actualizar servidores y formatos',players:'Jugadores / Banco',bankHelp:'Tu lista empieza vacía y queda en este teléfono.',addUsers:'Añadir nombres (sin duplicados)',export:'Exportar TXT',clear:'Borrar lista',savedUsers:'nombres guardados',replayFinder:'Buscador de repeticiones',find:'Buscar repeticiones públicas',downloadAll:'Descargar repeticiones de mi lista',downloadHelp:'Descarga móvil limitada: solo públicas, un HTML por batalla, sin duplicados. Cancelar guardar/compartir cancela la exportación.',analyzer:'Analizador de batallas',analyze:'Analizar batalla',dashboard:'Mi panel',loadDashboard:'Cargar panel público',dashboardHelp:'Solo perfil público en móvil. Cuenta y repeticiones privadas quedan en escritorio, sin guardar credenciales.',live:'Torneo en directo',startLive:'Ver batallas públicas',stop:'Detener',liveHelp:'Espectador invitado de solo lectura. Mantén la app abierta: el teléfono limita el fondo.',playersShort:'Jugadores',replaysShort:'Replays',analyzerShort:'Análisis',dashboardShort:'Panel',liveShort:'Directo',allFormats:'Todos los formatos',updated:'actualizado',loading:'Cargando…',error:'Error',none:'Sin resultados públicos.',cancelled:'Cancelado: nada exportado.',done:'Hecho',installAndroid:'Toca Instalar o menú de Chrome → Instalar app.',installIOS:'iOS: Safari Compartir → Añadir a pantalla de inicio. Safari limita fondo y notificaciones; ZIP en Archivos.',installOther:'Menú del navegador → Instalar / Añadir a inicio.'},
de:{disclaimer:'Inoffizielles Drittanbieter-Tool · Keine Verbindung zu Nintendo, Game Freak, Smogon oder Pokémon Showdown',language:'Sprache',install:'App installieren',server:'Server',format:'Kampfformat',refresh:'Server & Formate aktualisieren',players:'Spieler / Bank',bankHelp:'Ihre Liste beginnt leer und bleibt auf diesem Telefon.',addUsers:'Namen hinzufügen (dedupliziert)',export:'TXT exportieren',clear:'Liste löschen',savedUsers:'gespeicherte Namen',replayFinder:'Replay-Finder',find:'Öffentliche Replays finden',downloadAll:'Replays meiner Liste laden',downloadHelp:'Begrenzter mobiler Download: nur öffentlich, eine HTML-Datei pro Kampf, keine Duplikate. Abbrechen bricht den Export ab.',analyzer:'Kampfanalyse',analyze:'Kampf analysieren',dashboard:'Mein Dashboard',loadDashboard:'Öffentliches Dashboard laden',dashboardHelp:'Mobil nur öffentliches Profil. Konto und private Replays bleiben auf dem Desktop, ohne gespeicherte Zugangsdaten.',live:'Turnier live',startLive:'Öffentliche Kämpfe ansehen',stop:'Stopp',liveHelp:'Nur-Lesen-Gast auf dem gewählten Server. App offen lassen: Telefone begrenzen Hintergrundarbeit.',playersShort:'Spieler',replaysShort:'Replays',analyzerShort:'Analyse',dashboardShort:'Dashboard',liveShort:'Live',allFormats:'Alle Formate',updated:'aktualisiert',loading:'Laden…',error:'Fehler',none:'Kein öffentliches Ergebnis.',cancelled:'Abgebrochen: nichts exportiert.',done:'Fertig',installAndroid:'Installieren tippen oder Chrome-Menü → App installieren.',installIOS:'iOS: Safari Teilen → Zum Home-Bildschirm. Safari begrenzt Hintergrund/Push; ZIP über Dateien.',installOther:'Browser-Menü → Installieren / Zum Startbildschirm.'},
it:{disclaimer:'Strumento di terze parti non ufficiale · Nessuna affiliazione con Nintendo, Game Freak, Smogon o Pokémon Showdown',language:'Lingua',install:'Installa app',server:'Server',format:'Formato',refresh:'Aggiorna server e formati',players:'Giocatori / Banca',bankHelp:'La lista inizia vuota e resta su questo telefono.',addUsers:'Aggiungi nomi (senza duplicati)',export:'Esporta TXT',clear:'Cancella lista',savedUsers:'nomi salvati',replayFinder:'Cerca replay',find:'Trova replay pubblici',downloadAll:'Scarica replay della mia lista',downloadHelp:'Download mobile limitato: solo pubblici, un HTML per battaglia, duplicati rimossi. Annullare annulla l’esportazione.',analyzer:'Analizzatore battaglie',analyze:'Analizza battaglia',dashboard:'La mia dashboard',loadDashboard:'Carica dashboard pubblica',dashboardHelp:'Solo profilo pubblico su mobile. Account e replay privati restano su desktop, senza credenziali salvate.',live:'Torneo live',startLive:'Guarda battaglie pubbliche',stop:'Ferma',liveHelp:'Spettatore ospite in sola lettura. Tieni aperta l’app: il telefono limita il background.',playersShort:'Giocatori',replaysShort:'Replay',analyzerShort:'Analisi',dashboardShort:'Dashboard',liveShort:'Live',allFormats:'Tutti i formati',updated:'aggiornato',loading:'Caricamento…',error:'Errore',none:'Nessun risultato pubblico.',cancelled:'Annullato: nulla esportato.',done:'Fatto',installAndroid:'Tocca Installa o menu Chrome → Installa app.',installIOS:'iOS: Safari Condividi → Aggiungi a Home. Safari limita background/notifiche; ZIP in File.',installOther:'Menu browser → Installa / Aggiungi a Home.'},
pt:{disclaimer:'Ferramenta de terceiros não oficial · Sem afiliação com Nintendo, Game Freak, Smogon ou Pokémon Showdown',language:'Idioma',install:'Instalar app',server:'Servidor',format:'Formato',refresh:'Atualizar servidores e formatos',players:'Jogadores / Banco',bankHelp:'Sua lista começa vazia e fica neste telefone.',addUsers:'Adicionar nomes (sem duplicados)',export:'Exportar TXT',clear:'Limpar lista',savedUsers:'nomes salvos',replayFinder:'Busca de replays',find:'Encontrar replays públicos',downloadAll:'Baixar replays da minha lista',downloadHelp:'Download móvel limitado: só públicos, um HTML por batalha, duplicados removidos. Cancelar cancela a exportação.',analyzer:'Analisador de batalhas',analyze:'Analisar batalha',dashboard:'Meu painel',loadDashboard:'Carregar painel público',dashboardHelp:'Só perfil público no celular. Conta e replays privados ficam no desktop, sem credenciais salvas.',live:'Torneio ao vivo',startLive:'Assistir batalhas públicas',stop:'Parar',liveHelp:'Espectador convidado somente leitura. Mantenha o app aberto: o telefone limita o fundo.',playersShort:'Jogadores',replaysShort:'Replays',analyzerShort:'Análise',dashboardShort:'Painel',liveShort:'Ao vivo',allFormats:'Todos os formatos',updated:'atualizado',loading:'Carregando…',error:'Erro',none:'Nenhum resultado público.',cancelled:'Cancelado: nada exportado.',done:'Pronto',installAndroid:'Toque Instalar ou menu Chrome → Instalar app.',installIOS:'iOS: Safari Compartilhar → Tela de Início. Safari limita fundo/notificações; ZIP em Arquivos.',installOther:'Menu do navegador → Instalar / Tela inicial.'},
ja:{disclaimer:'非公式のサードパーティ製ツール · Nintendo、Game Freak、Smogon、Pokémon Showdown とは無関係です',language:'言語',install:'アプリをインストール',server:'サーバー',format:'対戦形式',refresh:'サーバーと形式を更新',players:'プレイヤー / バンク',bankHelp:'リストは空で始まり、この電話内に保存されます。',addUsers:'名前を追加（重複なし）',export:'TXTを書き出す',clear:'リストを消去',savedUsers:'保存済みの名前',replayFinder:'リプレイ検索',find:'公開リプレイを探す',downloadAll:'リストの公開リプレイを保存',downloadHelp:'モバイル向け制限付き：公開のみ、対戦ごとにHTML、重複削除。保存をキャンセルすると書き出しも中止します。',analyzer:'対戦アナライザー',analyze:'対戦を分析',dashboard:'マイダッシュボード',loadDashboard:'公開ダッシュボードを表示',dashboardHelp:'モバイルは公開プロフィールのみ。アカウントと非公開リプレイはデスクトップ版で、認証情報は保存しません。',live:'大会ライブ',startLive:'公開対戦を見る',stop:'停止',liveHelp:'選択サーバーで読み取り専用のゲスト観戦。アプリを開いたままにしてください。',playersShort:'選手',replaysShort:'リプレイ',analyzerShort:'分析',dashboardShort:'概要',liveShort:'ライブ',allFormats:'すべての形式',updated:'更新',loading:'読み込み中…',error:'エラー',none:'公開結果なし。',cancelled:'キャンセル：書き出しなし。',done:'完了',installAndroid:'インストール、またはChromeメニュー→アプリをインストール。',installIOS:'iOS：Safari共有→ホーム画面に追加。背景処理と通知はSafari制限、ZIPはファイル経由。',installOther:'ブラウザメニュー→インストール／ホーム画面に追加。'},
zh:{disclaimer:'非官方第三方工具 · 与 Nintendo、Game Freak、Smogon 或 Pokémon Showdown 无隶属关系',language:'语言',install:'安装应用',server:'服务器',format:'对战格式',refresh:'刷新服务器和格式',players:'玩家 / 名单',bankHelp:'名单从空开始，只保存在这台手机上。',addUsers:'添加用户名（去重）',export:'导出 TXT',clear:'清空名单',savedUsers:'已保存用户名',replayFinder:'回放查找',find:'查找公开回放',downloadAll:'下载名单的公开回放',downloadHelp:'移动端有限下载：仅公开回放，每场一个 HTML，删除重复。取消保存即取消导出。',analyzer:'对战分析器',analyze:'分析对战',dashboard:'我的仪表板',loadDashboard:'加载公开仪表板',dashboardHelp:'移动端仅公开资料。账户和私人回放保留在桌面版，不保存凭据。',live:'锦标赛直播',startLive:'观看公开对战',stop:'停止',liveHelp:'在所选服务器以只读访客观看。请保持应用打开，手机会限制后台运行。',playersShort:'玩家',replaysShort:'回放',analyzerShort:'分析',dashboardShort:'仪表板',liveShort:'直播',allFormats:'所有格式',updated:'已更新',loading:'加载中…',error:'错误',none:'没有公开结果。',cancelled:'已取消：未导出。',done:'完成',installAndroid:'点安装，或 Chrome 菜单→安装应用。',installIOS:'iOS：Safari 分享→添加到主屏幕。Safari 限制后台和通知；ZIP 通过文件。',installOther:'浏览器菜单→安装／添加到主屏幕。'}};
let lang=localStorage.getItem('srt-lang')||'en'; if(!T[lang])lang='en';
let servers=[],formats=[],users=[]; try{users=JSON.parse(localStorage.getItem('srt-users')||'[]')}catch{}
let deferredInstall=null,liveSocket=null;
const t=k=>(T[lang]&&T[lang][k])||T.en[k]||k;
function applyLang(){document.documentElement.lang=lang;$('language').value=lang;document.querySelectorAll('[data-i18n]').forEach(e=>e.textContent=t(e.dataset.i18n));const ios=/iphone|ipad|ipod/i.test(navigator.userAgent);$('installHelp').textContent=ios?t('installIOS'):(/android/i.test(navigator.userAgent)?t('installAndroid'):t('installOther'));renderUsers();fillFormats();}
$('language').addEventListener('change',e=>{lang=e.target.value;localStorage.setItem('srt-lang',lang);applyLang();});
document.querySelectorAll('nav button').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('nav button').forEach(x=>x.classList.toggle('active',x===b));document.querySelectorAll('.tab').forEach(x=>x.classList.toggle('active',x.id==='tab-'+b.dataset.tab));window.scrollTo({top:0,behavior:'smooth'});}));
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();deferredInstall=e;$('install').classList.remove('hidden');});
$('install').addEventListener('click',async()=>{if(!deferredInstall)return;deferredInstall.prompt();await deferredInstall.userChoice;deferredInstall=null;$('install').classList.add('hidden');});
if('serviceWorker' in navigator)window.addEventListener('load',()=>navigator.serviceWorker.register('./sw.js').catch(()=>{}));

async function fetchText(url,timeout=12000){const c=new AbortController();const timer=setTimeout(()=>c.abort(),timeout);try{const r=await fetch(url,{cache:'no-store',signal:c.signal});if(!r.ok)throw new Error('HTTP '+r.status);return await r.text();}finally{clearTimeout(timer);}}
const RELAYS=['https://api.codetabs.com/v1/proxy?quest=','https://api.allorigins.win/raw?url=','https://corsproxy.io/?url='];
let relayMode='direct';
function looksPrivateReplayUrl(url){ // private replay ids carry a long access token after the battle id
  const m=String(url).match(/replay\.pokemonshowdown\.com\/([a-z0-9-]+)/i);
  return !!(m&&/-[a-z0-9]{16,}$/i.test(m[1]));}
async function fetchPublicText(url){ // PUBLIC data only, never credentials, never a private replay
  if(looksPrivateReplayUrl(url))throw new Error('private replay: direct fetch only, never a relay or cache');
  const cacheKey='srt-cache:'+url;
  try{const text=await fetchText(url);relayMode='direct';try{localStorage.setItem(cacheKey,JSON.stringify({at:Date.now(),text:text.slice(0,400000)}))}catch{}return text;}catch(directError){
    for(const proxy of RELAYS){
      try{const text=await fetchText(proxy+encodeURIComponent(url),15000);
        if(!text||text.length<2)continue;
        relayMode='relay';try{localStorage.setItem(cacheKey,JSON.stringify({at:Date.now(),text:text.slice(0,400000)}))}catch{}
        return text;}catch{}
    }
    try{const cached=JSON.parse(localStorage.getItem(cacheKey)||'null');if(cached&&Date.now()-cached.at<86400000){relayMode='cache';return cached.text;}}catch{}
    throw directError;
  }
}
function cached(key){try{return JSON.parse(localStorage.getItem(key)||'null')}catch{return null}}
async function refreshLists(force=false){
  const now=Date.now(),sc=cached('srt-servers'),fc=cached('srt-formats');
  if(!force&&sc&&fc&&now-sc.at<900000&&now-fc.at<900000){servers=sc.items;formats=fc.items;}
  else{
    $('listStatus').textContent=t('loading');
    try{
      // Formats: script-load the official file (fetch is CORS-blocked in browsers).
      window.exports={};
      await new Promise((resolve,reject)=>{const el=document.createElement('script');el.src='https://play.pokemonshowdown.com/data/formats.js?ts='+now;el.onload=resolve;el.onerror=reject;document.head.appendChild(el);setTimeout(reject,15000);});
      formats=[];let section='';
      for(const item of (window.exports.Formats||[])){if(item.section)section=item.section;else if(item.name)formats.push({id:toID(item.name),name:item.name,section});}
      if(formats.length<50)throw new Error('official format list too small');
      // Servers: try the official page; browsers may CORS-block it, then use bundled fallback.
      try{
        const serverHtml=await fetchText('https://pokemonshowdown.com/servers/');
        const active=serverHtml.split(/Inactive servers/i)[0],rows=[],re=/<a[^>]+href="\/servers\/([a-z0-9-]+)"[^>]*><strong>([^<]+)<\/strong>\s*<small>\((\d+)\)<\/small>/gi;let m;
        while((m=re.exec(active)))rows.push({id:m[1].toLowerCase(),name:m[2].trim(),users:+m[3]});
        if(rows.length<2)throw new Error('official server list empty');
        servers=rows;
      }catch(serverError){
        const fallback=await (await fetch('./fallback.json',{cache:'no-store'})).json();
        servers=fallback.servers;
      }
      if(!servers.some(x=>x.id==='showdown'))servers.unshift({id:'showdown',name:'Smogon University (Main)',users:null});
      localStorage.setItem('srt-servers',JSON.stringify({at:now,items:servers}));
      localStorage.setItem('srt-formats',JSON.stringify({at:now,items:formats}));
    }catch(e){
      try{const fallback=await (await fetch('./fallback.json')).json();servers=sc?sc.items:fallback.servers;formats=fc?fc.items:fallback.formats;}catch{if(sc)servers=sc.items;if(fc)formats=fc.items;}
      if(!servers.length)servers=[{id:'showdown',name:'Smogon University (Main)'}];
    }
  }
  const oldServer=$('server').value,oldFormat=$('format').value;
  $('server').innerHTML=servers.map(s=>`<option value="${esc(s.id)}">${esc(s.name)}${s.users!=null?' ('+s.users+')':''}</option>`).join('');
  if(servers.some(s=>s.id===oldServer))$('server').value=oldServer;
  fillFormats(oldFormat);
  $('listStatus').textContent=`${servers.length} servers · ${formats.length} formats · ${t('updated')} ${new Date().toLocaleTimeString()} · auto 15 min`;
}
function fillFormats(old){const cur=old??$('format').value;$('format').innerHTML=`<option value="">${esc(t('allFormats'))}</option>`+formats.map(f=>`<option value="${esc(f.id)}">${esc(f.name)}</option>`).join('');if(formats.some(f=>f.id===cur))$('format').value=cur;}
$('refreshLists').addEventListener('click',()=>refreshLists(true));
setInterval(()=>refreshLists(false),900000);

function saveUsers(){localStorage.setItem('srt-users',JSON.stringify(users));renderUsers();}
function renderUsers(){$('userCount').textContent=users.length;$('userList').innerHTML=users.map((u,i)=>`<li>${esc(u)} <button data-remove="${i}" aria-label="Remove">×</button></li>`).join('');document.querySelectorAll('[data-remove]').forEach(b=>b.onclick=()=>{users.splice(+b.dataset.remove,1);saveUsers();});}
$('addUsers').addEventListener('click',()=>{const seen=new Set(users.map(toID));for(const raw of $('usernameInput').value.split(/[,;\n]+/)){const name=raw.trim(),id=toID(name);if(name&&id&&!seen.has(id)){users.push(name);seen.add(id);}}$('usernameInput').value='';saveUsers();});
$('clearUsers').addEventListener('click',()=>{if(confirm(t('clear')+'?')){users=[];saveUsers();}});
let stagedExport=null;
async function shareOrDownload(blob,name){
  // Two-step export: stage the file, user explicitly taps Save/Share or Cancel.
  // Cancelling discards it; nothing is saved behind the user's back (iOS Files friendly).
  if(stagedExport)URL.revokeObjectURL(stagedExport.url);
  stagedExport={blob,name,url:URL.createObjectURL(blob)};
  const box=$('exportBox');box.classList.remove('hidden');
  $('exportName').textContent=name+' ('+Math.max(1,Math.round(blob.size/1024))+' KB)';
  const link=$('exportSave');link.href=stagedExport.url;link.download=name;
  box.scrollIntoView({behavior:'smooth',block:'nearest'});
  return new Promise((resolve,reject)=>{stagedExport.resolve=resolve;stagedExport.reject=reject;});
}
function finishExport(saved){
  const box=$('exportBox');box.classList.add('hidden');
  if(!stagedExport)return;
  const {resolve,reject,url}=stagedExport;stagedExport=null;
  setTimeout(()=>URL.revokeObjectURL(url),4000);
  if(saved)resolve();else{const e=new Error('cancelled');e.name='AbortError';reject(e);}
}
$('exportUsers').addEventListener('click',async()=>{try{await shareOrDownload(new Blob([users.join('\n')+'\n'],{type:'text/plain'}),'usernames.txt');}catch(e){if(e.name==='AbortError')alert(t('cancelled'));}});

function replayHost(){const id=$('server').value;return (!id||id==='showdown')?'https://replay.pokemonshowdown.com':'https://'+id+'.psim.us';}
async function searchReplays(user,format,max=51){const q=new URLSearchParams({user});if(format)q.set('format',format);
  // Honour the chosen server: main uses the official replay host, a side
  // server is queried on its own host. No silent fallback to main.
  const rows=JSON.parse(await fetchPublicText(replayHost()+'/search.json?'+q));
  return (Array.isArray(rows)?rows:[]).filter(x=>!x.private).slice(0,max);}
function replayCard(r){const host=replayHost();return `<article class="battle"><strong>${esc(r.format||r.id)}</strong><br>${esc((r.players||[]).join(' vs '))}<br><a href="${host}/${encodeURIComponent(r.id)}" target="_blank" rel="noopener">${esc(r.id)}</a> · <a href="${host}/${encodeURIComponent(r.id)}.log" target="_blank" rel="noopener">log</a></article>`;}
$('findReplays').addEventListener('click',async()=>{const user=$('replayUser').value.trim();if(!user)return;$('replayStatus').textContent=t('loading');try{const rows=await searchReplays(user,$('format').value);$('replayResults').innerHTML=rows.length?rows.map(replayCard).join(''):esc(t('none'));$('replayStatus').textContent=rows.length+' public replays';}catch(e){$('replayStatus').textContent=t('error')+': '+e.message;}});
$('downloadAll').addEventListener('click',async()=>{
  if(!users.length){$('replayStatus').textContent=t('none');return;}
  const unique=new Map();$('replayStatus').textContent=t('loading');
  try{
    for(const user of users.slice(0,100)){for(const r of await searchReplays(user,$('format').value,20))unique.set(r.id,r);await sleep(250);}
    const rows=[...unique.values()].slice(0,200),parts=[];
    for(const r of rows){const html=await fetchPublicText(replayHost()+'/'+encodeURIComponent(r.id));parts.push(`<!-- ${r.id} -->\n`+html);await sleep(200);}
    const bundle='<!doctype html><meta charset="utf-8"><title>Public Showdown replays</title><h1>Public Showdown replays ('+rows.length+')</h1>'+parts.join('\n<hr>\n');
    await shareOrDownload(new Blob([bundle],{type:'text/html'}),'showdown-replays-'+new Date().toISOString().slice(0,10)+'.html');
    $('replayStatus').textContent=t('done')+': '+rows.length+' (1 grouped HTML file, bounded: 100 users / 20 each / 200 total; desktop app = ZIP per battle)';
  }catch(e){$('replayStatus').textContent=e.name==='AbortError'?t('cancelled'):t('error')+': '+e.message;}
});

function analyzeText(text){
  const players=[...text.matchAll(/\|player\|(p[12])\|([^|]+)/g)].map(m=>m[2]);
  const winner=(text.match(/\|win\|([^\n]+)/)||[])[1]||'—';
  const turns=(text.match(/\|turn\|/g)||[]).length;
  const kos=(text.match(/\|faint\|/g)||[]).length,miss=(text.match(/\|-miss\|/g)||[]).length,crit=(text.match(/\|-crit\|/g)||[]).length,switches=(text.match(/\|switch\|/g)||[]).length;
  const species=[...text.matchAll(/\|(?:switch|drag)\|p[12]a: [^|]+\|([^,|]+)/g)].map(m=>m[1].trim());
  const teamSpecies=[...text.matchAll(/^[A-Za-z][^()\n]{1,40}(?: \([^)]+\))?(?: @ .+)?$/gm)].slice(0,12).map(m=>m[0].trim());
  return [`Players: ${players.join(' vs ')||'—'}`,`Winner: ${winner}`,`Turns: ${turns} · K.O.: ${kos} · Switches: ${switches} · Misses: ${miss} · Crits: ${crit}`,`Seen Pokémon: ${[...new Set(species)].join(', ')||teamSpecies.join(', ')||'—'}`,'','Strengths / weaknesses: compare K.O. balance, missed moves, switching pressure and hazards in the full desktop analyzer for the scored /100 team-building report.'].join('\n');
}
$('analyze').addEventListener('click',async()=>{let text=$('battleText').value.trim();const raw=$('replayId').value.trim();try{if(raw){const id=raw.split('/').pop().replace(/\.(log|html)$/,'');text=await fetchPublicText('https://replay.pokemonshowdown.com/'+encodeURIComponent(id)+'.log');}$('analysis').textContent=text?analyzeText(text):t('none');}catch(e){$('analysis').textContent=t('error')+': '+e.message;}});

$('loadDashboard').addEventListener('click',async()=>{const user=$('dashboardUser').value.trim();if(!user)return;$('dashboardResult').textContent=t('loading');try{const rows=await searchReplays(user,'',51),formatsCount={},opponents={},ratings=[];for(const r of rows){formatsCount[r.format]=(formatsCount[r.format]||0)+1;if(r.rating)ratings.push(r.rating);for(const p of r.players||[])if(toID(p)!==toID(user))opponents[p]=(opponents[p]||0)+1;}const top=o=>Object.entries(o).sort((a,b)=>b[1]-a[1]).slice(0,8).map(([k,v])=>`${k}: ${v}`).join('\n')||'—';$('dashboardResult').textContent=[user,`Public replays sampled: ${rows.length}`,`Average replay rating: ${ratings.length?Math.round(ratings.reduce((a,b)=>a+b,0)/ratings.length):'—'}`,'','Formats\n'+top(formatsCount),'','Frequent opponents\n'+top(opponents)].join('\n');}catch(e){$('dashboardResult').textContent=t('error')+': '+e.message;}});

async function resolveWebSocket(id){
  if(id==='showdown')return 'wss://sim3.psim.us/showdown/websocket';
  const html=await fetchPublicText(`https://play.pokemonshowdown.com/crossdomain.php?host=${encodeURIComponent(id)}.psim.us`);
  const m=html.match(/data-config="([^"]+)"/);if(!m)throw new Error('server config not found');
  const cfg=JSON.parse(m[1].replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&amp;/g,'&'));
  const port=+cfg.port||8000;return `${port===443?'wss':'ws'}://${cfg.host}${port===443?'':':'+port}/showdown/websocket`;
}
$('startLive').addEventListener('click',async()=>{
  $('liveStatus').textContent=t('loading');$('liveResults').innerHTML='';
  try{
    const url=await resolveWebSocket($('server').value),followed=new Set($('followed').value.split(',').map(toID).filter(Boolean)),seen=new Set();
    liveSocket=new WebSocket(url);$('startLive').classList.add('hidden');$('stopLive').classList.remove('hidden');
    liveSocket.onopen=()=>{liveSocket.send('|/cmd rooms');$('liveStatus').textContent='Live · '+$('server').selectedOptions[0].textContent;};
    liveSocket.onmessage=ev=>{
      for(const line of String(ev.data).split('\n')){
        if(line.startsWith('|queryresponse|rooms|')){try{const data=JSON.parse(line.slice(21));for(const b of data.battles||[]){const players=[b.p1,b.p2].filter(Boolean);if(followed.size&&!players.some(p=>followed.has(toID(p))))continue;if(seen.has(b.id))continue;seen.add(b.id);$('liveResults').insertAdjacentHTML('beforeend',`<article class="battle"><strong>${esc(b.format||'Battle')}</strong><br>${esc(players.join(' vs '))}<br><a target="_blank" rel="noopener" href="${$('server').value==='showdown'?'https://play.pokemonshowdown.com/':'https://'+esc($('server').value)+'.psim.us/'}${encodeURIComponent(b.id)}">${esc(b.id)}</a></article>`);if(seen.size>=30)liveSocket.close();}}catch{}}
      }
    };
    liveSocket.onerror=()=>{$('liveStatus').textContent=t('error')+': WebSocket';};
    liveSocket.onclose=()=>{$('startLive').classList.remove('hidden');$('stopLive').classList.add('hidden');};
  }catch(e){$('liveStatus').textContent=t('error')+': '+e.message;}
});
$('stopLive').addEventListener('click',()=>liveSocket&&liveSocket.close());

applyLang();refreshLists(false);


// --- Workarounds: state restore (iOS background), notifications, wake lock ---
function persistState(){
  try{localStorage.setItem('srt-state',JSON.stringify({
    server:$('server').value,format:$('format').value,
    replayUser:$('replayUser').value,dashboardUser:$('dashboardUser').value,
    followed:$('followed').value,
    tab:(document.querySelector('nav button.active')||{}).dataset?.tab||'players'
  }));}catch{}
}
function restoreState(){
  try{const s=JSON.parse(localStorage.getItem('srt-state')||'null');if(!s)return;
    if(s.replayUser)$('replayUser').value=s.replayUser;
    if(s.dashboardUser)$('dashboardUser').value=s.dashboardUser;
    if(s.followed)$('followed').value=s.followed;
    if(s.tab){const b=document.querySelector(`nav button[data-tab="${s.tab}"]`);if(b)b.click();}
    const apply=()=>{if(s.server&&servers.some(x=>x.id===s.server))$('server').value=s.server;
      if(s.format&&formats.some(x=>x.id===s.format))$('format').value=s.format;};
    setTimeout(apply,1500);setTimeout(apply,4000);
  }catch{}
}
['server','format','replayUser','dashboardUser','followed'].forEach(id=>$(id).addEventListener('change',persistState));
document.querySelectorAll('nav button').forEach(b=>b.addEventListener('click',()=>setTimeout(persistState,50)));
document.addEventListener('visibilitychange',()=>{persistState();if(!document.hidden)refreshLists(false);});
window.addEventListener('pagehide',persistState);
restoreState();

let wakeLock=null;
async function requestWakeLock(){try{if('wakeLock' in navigator)wakeLock=await navigator.wakeLock.request('screen');}catch{}}
async function notifyLocal(title,body){
  try{
    if(!('Notification' in window)||Notification.permission!=='granted')return;
    const reg=await navigator.serviceWorker?.getRegistration();
    if(reg&&reg.showNotification)await reg.showNotification(title,{body,icon:'icons/icon.svg'});
    else new Notification(title,{body});
  }catch{}
}
const notifyBtn=$('notifyBtn');
if(notifyBtn)notifyBtn.addEventListener('click',async()=>{
  if(!('Notification' in window)){$('liveStatus').textContent='Notifications not supported here (install the PWA first on iOS 16.4+).';return;}
  const perm=await Notification.requestPermission();
  $('liveStatus').textContent='Notifications: '+perm;
  if(perm==='granted')notifyLocal('Pokemon Showdown Forge','Alerts on for followed players.');
});
// hook live start: wake lock + alert on followed battles (poll DOM additions)
const liveObserver=new MutationObserver(muts=>{
  for(const m of muts)for(const node of m.addedNodes){
    if(node.nodeType===1&&node.classList?.contains('battle')){
      notifyLocal('Followed player in battle',node.textContent.trim().slice(0,120));
    }
  }
});
liveObserver.observe($('liveResults'),{childList:true});
$('startLive').addEventListener('click',requestWakeLock);
$('stopLive').addEventListener('click',()=>{try{wakeLock?.release()}catch{}wakeLock=null;});

// --- Secure mobile account workaround: official login tab + private replay by pasted link ---
// No password is ever typed into this PWA or sent through a CORS relay.
const loginBtn=$('officialLogin');
if(loginBtn)loginBtn.addEventListener('click',()=>{
  const id=$('server').value;
  const url=id==='showdown'?'https://play.pokemonshowdown.com/':'https://'+id+'.psim.us/';
  window.open(url,'_blank','noopener');
});
const privBtn=$('privateReplay');
if(privBtn)privBtn.addEventListener('click',async()=>{
  const raw=$('privateReplayUrl').value.trim();if(!raw)return;
  $('dashboardResult').textContent=t('loading');
  try{
    const id=raw.split('/').pop().split('?')[0].replace(/\.(log|html)$/,'');
    // Private replay id carries its own access token: DIRECT fetch only.
    // Never a CORS relay, never localStorage cache. If the browser blocks
    // the direct read (CORS), say so honestly instead of leaking the token.
    let text;
    try{text=await fetchText('https://replay.pokemonshowdown.com/'+encodeURIComponent(id)+'.log');}
    catch{throw new Error('Lecture directe bloquée par le navigateur (CORS). Par vie privée, ce replay privé n\'est jamais envoyé à un relais tiers ni mis en cache : ouvrez-le dans l\'application bureau ou collez son log dans l\'analyseur. / Direct read blocked (CORS); for privacy this private replay is never sent to a third-party relay or cached: use the desktop app or paste its log in the analyzer.');}
    $('dashboardResult').textContent=analyzeText(text);
    $('privateReplayUrl').value='';
  }catch(e){$('dashboardResult').textContent=t('error')+': '+e.message;}
});
// export box buttons
const saveBtn=$('exportSave'),shareBtn=$('exportShare'),cancelBtn=$('exportCancel');
if(saveBtn)saveBtn.addEventListener('click',()=>setTimeout(()=>finishExport(true),300));
if(cancelBtn)cancelBtn.addEventListener('click',()=>finishExport(false));
if(shareBtn)shareBtn.addEventListener('click',async()=>{
  if(!stagedExport)return;
  const file=new File([stagedExport.blob],stagedExport.name,{type:stagedExport.blob.type||'application/octet-stream'});
  try{
    if(navigator.canShare&&navigator.canShare({files:[file]})){await navigator.share({files:[file],title:stagedExport.name});finishExport(true);}
    else{$('exportName').textContent+=' — use Save file';}
  }catch(e){if(e.name==='AbortError')finishExport(false);}
});

// --- Équipe : analyseur (détection Champions/classique + forçage),
// générateur de teams tous formats du serveur principal et extraction
// de team depuis un replay, même moteur que l'application bureau
// (team-forge.js, généré depuis src/team-analysis.mjs,
// src/format-data.mjs, src/team-generator.mjs et src/replay-teams.mjs).
(function(){
  const out=$('teamResult'); if(!out) return;
  const TF=window.TeamForge||null;
  const liste=id=>$(id).value.split(',').map(x=>x.trim()).filter(Boolean);
  const messageMoteur='Moteur d\'équipe indisponible (team-forge.js non chargé) : recharge la page. / Team engine unavailable (team-forge.js not loaded): reload the page.';
  function analyser(){
    const txt=$('teamPaste').value.trim();
    if(!txt){out.textContent='Colle une équipe d\'abord, ou génère-en une. / Paste a team first, or generate one.';return;}
    if(!TF){out.textContent=messageMoteur;return;}
    try{
      const sets=TF.parsePaste(txt);
      if(!sets.length){out.textContent='Aucun Pokémon reconnu : un bloc par Pokémon, séparés par une ligne vide. / No Pokémon recognized.';return;}
      out.textContent=TF.analyserEquipe(sets,9,{format:$('teamFormat').value}).resume;
    }catch(e){out.textContent='Analyse impossible / Analysis failed : '+String(e.message||e);}
  }
  $('analyzeTeam').addEventListener('click',analyser);
  $('analyzeGenerated').addEventListener('click',analyser);
  $('copyTeam').addEventListener('click',async()=>{
    const txt=$('teamPaste').value.trim(); if(!txt)return;
    try{await navigator.clipboard.writeText(txt);out.textContent='Paste copié. / Paste copied.\n\n'+txt;}
    catch{$('teamPaste').select();document.execCommand('copy');}
  });

  // --- Fichier d'équipe Forge (.fgtm) : import .fgtm/.txt/texte brut/
  // URL de paste (lecture seulement sur clic explicite, jamais auto),
  // export .fgtm avec checksum. Moteur : fgtm.js (window.Fgtm),
  // spec docs/FGTM-SPEC-1.0.md. Le texte Showdown plain reste roi :
  // un .fgtm importé remplit simplement le paste ci-dessus.
  const FGTM=window.Fgtm||null;
  async function importerTexte(txt,nomFichier){
    if(!FGTM){out.textContent='Module .fgtm indisponible (fgtm.js non chargé) : recharge la page. / .fgtm module unavailable: reload the page.';return;}
    try{
      const r=await FGTM.importAny(txt,nomFichier||'');
      if(r.kind==='url'){
        out.textContent='Lecture de l\'URL collée… / Fetching pasted URL…';
        const rep=await fetch(r.url);
        if(!rep.ok)throw new Error('HTTP '+rep.status);
        return importerTexte(await rep.text(),'');
      }
      $('teamPaste').value=r.teamExport;
      out.textContent=r.kind==='fgtm'
        ?('Fichier .fgtm importé / .fgtm file imported — format '+r.formatId+
          ', checksum '+(r.checksumOk?'OK ✓':'INVALIDE ✗ (contenu non fiable / untrusted)')+
          '.\n\n'+r.teamExport)
        :('Team importée (texte/.txt) / Team imported (text/.txt).\n\n'+r.teamExport);
    }catch(e){out.textContent='Import impossible / Import failed : '+String(e.message||e);}
  }
  if($('fgtmFile'))$('fgtmFile').addEventListener('change',async ev=>{
    const f=ev.target.files&&ev.target.files[0]; if(!f)return;
    importerTexte(await f.text(),f.name);
  });
  if($('importFgtm'))$('importFgtm').addEventListener('click',()=>{
    const txt=$('teamPaste').value.trim();
    if(!txt){out.textContent='Colle une team, un .fgtm ou une URL d\'abord. / Paste a team, a .fgtm or a URL first.';return;}
    importerTexte(txt,'');
  });
  if($('exportFgtm'))$('exportFgtm').addEventListener('click',async()=>{
    const txt=$('teamPaste').value.trim();
    if(!txt){out.textContent='Colle ou génère une team d\'abord. / Paste or generate a team first.';return;}
    if(!FGTM){out.textContent='Module .fgtm indisponible (fgtm.js non chargé) : recharge la page. / .fgtm module unavailable: reload the page.';return;}
    try{
      const formatId=($('genFormat')&&$('genFormat').value)||'gen9ou';
      const doc=await FGTM.buildFgtm({teamExport:txt,formatId,
        source:'edited',toolVersion:'1.3.0'});
      const blob=new Blob([FGTM.serializeFgtm(doc)],
        {type:FGTM.MEDIA_TYPE});
      const a=document.createElement('a');
      a.href=URL.createObjectURL(blob);a.download='team.fgtm';
      document.body.appendChild(a);a.click();a.remove();
      setTimeout(()=>URL.revokeObjectURL(a.href),5000);
      out.textContent='Fichier team.fgtm exporté / team.fgtm exported — format '+
        formatId+', checksum SHA-256 inclus / included.';
    }catch(e){out.textContent='Export .fgtm impossible / .fgtm export failed : '+String(e.message||e);}
  });

  // --- Générateur : sélecteur de format rempli depuis le catalogue
  // embarqué (tous les formats du serveur principal), groupé par
  // section ; formats aléatoires / non couverts grisés avec la raison.
  const formatsGen=(TF&&TF.FORMATS_GENERATEUR)||[];
  const formatParId=new Map(formatsGen.map(f=>[f.id,f]));
  const selFormat=$('genFormat'),rechercheFormat=$('genFormatSearch'),
    infoFormat=$('genFormatInfo');
  const FORMAT_DEFAUT='gen9championsbssregmd';
  let derniersComptes=null;
  const normaliser=s=>String(s||'').toLowerCase().normalize('NFD')
    .replace(/[\u0300-\u036f]/g,'');
  const libelleFormat=f=>f.nom+' ('+f.id+')'+
    (f.type!=='team'&&f.raison?' — '+f.raison:'');
  function majInfoFormat(){
    if(!infoFormat)return;
    if(!formatsGen.length){infoFormat.textContent=messageMoteur;return;}
    const f=formatParId.get(selFormat?selFormat.value:'');
    let txt=f?f.nom+' ('+f.id+') · '+f.section+' · '+(f.gameType||'')+
      ' · team de / team of '+f.taille+
      (f.niveau?' · niveau / level '+f.niveau:'')+
      ' · pool : '+f.pool+' sets légaux / legal sets':'';
    if(derniersComptes&&rechercheFormat&&rechercheFormat.value.trim())
      txt+=(txt?' — ':'')+derniersComptes.affiches+
        ' format(s) affiché(s) / shown, '+derniersComptes.generables+
        ' générable(s) / generatable';
    infoFormat.textContent=txt;
  }
  function remplirFormats(){
    if(!selFormat||!formatsGen.length){majInfoFormat();return;}
    let selection=selFormat.value;
    if(!formatParId.has(selection)||
        formatParId.get(selection).type!=='team')
      selection=formatParId.has(FORMAT_DEFAUT)?FORMAT_DEFAUT:
        ((formatsGen.find(f=>f.type==='team')||{}).id||selection);
    const termes=normaliser(rechercheFormat?rechercheFormat.value:'')
      .trim().split(/\s+/).filter(Boolean);
    const correspond=f=>{
      const cible=normaliser(f.nom+' '+f.id);
      return termes.every(t=>cible.includes(t));
    };
    // La sélection courante reste toujours dans la liste, même si la
    // recherche l'exclut : filtrer ne change jamais le format choisi.
    const visibles=formatsGen.filter(f=>
      correspond(f)||f.id===selection);
    let html='',sectionCourante=null,generables=0;
    for(const f of visibles){
      if(f.section!==sectionCourante){
        if(sectionCourante!==null)html+='</optgroup>';
        sectionCourante=f.section;
        html+='<optgroup label="'+esc(sectionCourante||'Formats')+'">';
      }
      const desactive=f.type!=='team';
      if(!desactive)generables++;
      html+='<option value="'+esc(f.id)+'"'+(desactive?' disabled':'')+
        (f.id===selection?' selected':'')+' title="'+
        esc(libelleFormat(f))+'">'+esc(libelleFormat(f))+'</option>';
    }
    if(sectionCourante!==null)html+='</optgroup>';
    if(!visibles.length)
      html='<option value="" disabled>Aucun format / No format matches</option>';
    selFormat.innerHTML=html;
    selFormat.value=selection;
    derniersComptes={affiches:visibles.length,generables};
    majInfoFormat();
  }
  if(selFormat){
    remplirFormats();
    selFormat.addEventListener('change',majInfoFormat);
  }
  if(rechercheFormat)
    rechercheFormat.addEventListener('input',remplirFormats);
  $('generateTeam').addEventListener('click',()=>{
    if(!TF){out.textContent=messageMoteur;return;}
    const formatId=selFormat?selFormat.value:'';
    if(!formatId){
      out.textContent='Choisis un format générable d\'abord. / Pick a generatable format first.';
      return;
    }
    try{
      const r=TF.genererTeam({
        format:formatId, archetype:$('genArch').value,
        mega:$('genMega').value, inclure:liste('genInclude'),
        exclureEspeces:liste('genExclude'), exclureTypes:liste('genTypes')});
      $('teamPaste').value=r.paste;
      if(r.formatAnalyse==='champions'||r.formatAnalyse==='classique')
        $('teamFormat').value=r.formatAnalyse;
      out.textContent='Team générée / Generated team — '+r.formatNom+
        ' ('+r.format+') / '+r.archetype+'\n\n'+r.paste+
        '\n\nContrôles de légalité / Legality checks :\n- '+
        r.controles.join('\n- ')+
        '\n\nVerdict : '+(r.analyse.verdict||'')+
        '\n\n'+r.analyse.resume;
    }catch(e){
      out.textContent='Génération impossible / Generation failed : '+
        String(e.message||e);
    }
  });

  // --- Extraction de team depuis un replay : fichier HTML/log
  // téléversé ou URL publique lue directement (son .log, jamais de
  // relais tiers ni de cache), complétion guidée rôle/style par
  // Pokémon, export TXT annoté connu vs inféré.
  const statutReplay=$('replayExtractStatus'),zoneReplay=$('replayTeams'),
    resultatReplay=$('replayResult');
  const ROLES=(TF&&TF.ROLES_COMPLETION)||
    ['auto','sweeper','wall','support','pivot','breaker','speed'];
  const STYLES=(TF&&TF.STYLES_COMPLETION)||
    ['auto','offensif','defensif','vitesse'];
  const LIBELLES={auto:'Auto',sweeper:'Sweeper',wall:'Mur / Wall',
    support:'Support',pivot:'Pivot',breaker:'Breaker',
    speed:'Vitesse / Speed',offensif:'Offensif / Offensive',
    defensif:'Défensif / Defensive',vitesse:'Vitesse / Speed'};
  let replayCourant=null; // {analyse, choix:{p1:[{role,style}],p2:[...]}}
  const campsChoisis=()=>{
    const v=$('replayCamp')?$('replayCamp').value:'both';
    return v==='p1'||v==='p2'?[v]:['p1','p2'];
  };
  const optionsChoix=(valeurs,actuel)=>valeurs.map(v=>
    '<option value="'+esc(v)+'"'+(v===actuel?' selected':'')+'>'+
    esc(LIBELLES[v]||v)+'</option>').join('');
  function connusMon(mon){
    const c=[];
    if(mon.complet)
      c.push('set complet (team sheet ouverte) / full set (open team sheet)');
    if(mon.movesConnus&&mon.movesConnus.length)
      c.push('capacités utilisées / moves used : '+mon.movesConnus.join(', '));
    if(mon.itemConnu)
      c.push('objet révélé / item revealed : '+mon.itemConnu);
    if(mon.abilityConnu)
      c.push('talent révélé / ability revealed : '+mon.abilityConnu);
    if(mon.teraConnu)
      c.push('Tera utilisé / Tera used : '+mon.teraConnu);
    if(mon.megaForme)
      c.push('Méga-forme / Mega form : '+mon.megaForme);
    if(mon.niveau)c.push('niveau / level : '+mon.niveau);
    return c;
  }
  function rendreReplay(){
    if(!zoneReplay)return;
    if(!replayCourant){zoneReplay.innerHTML='';return;}
    const a=replayCourant.analyse;
    let html='';
    for(const camp of campsChoisis()){
      const joueur=a.joueurs[camp];
      html+='<div class="replayCamp"><h4>'+camp.toUpperCase()+' — '+
        esc(joueur.nom||camp)+(joueur.gagne?' 🏆':'')+'</h4>';
      if(!joueur.team.length)
        html+='<p class="help">Aucun Pokémon révélé pour ce joueur dans le log. / No Pokémon revealed for this player in the log.</p>';
      joueur.team.forEach((mon,i)=>{
        const choix=replayCourant.choix[camp][i]||{role:'auto',style:'auto'};
        const connus=connusMon(mon);
        html+='<div class="replayMon"><strong>'+esc(mon.espece)+'</strong>'+
          (mon.surnom&&mon.surnom!==mon.espece?
            ' <span class="help">« '+esc(mon.surnom)+' »</span>':'')+
          (mon.genre?' <span class="help">('+esc(mon.genre)+')</span>':'')+
          '<p class="help">Connu / Known : '+
          (connus.length?esc(connus.join(' · ')):
            'espèce seulement / species only')+
          (mon.complet?'':'<br>Inconnu / Unknown : EVs, nature, capacités jamais utilisées, objet/talent jamais révélés — complétés ci-dessous et marqués inférés. / EVs, nature, never-used moves, never-revealed item/ability — completed below and marked inferred.')+
          '</p><div class="row"><label>Rôle / Role'+
          '<select data-replay-choix="role" data-camp="'+camp+
          '" data-index="'+i+'">'+optionsChoix(ROLES,choix.role)+
          '</select></label><label>Style'+
          '<select data-replay-choix="style" data-camp="'+camp+
          '" data-index="'+i+'">'+optionsChoix(STYLES,choix.style)+
          '</select></label></div></div>';
      });
      if(joueur.team.length)
        html+='<div class="row"><button data-replay-action="export" data-camp="'+camp+'">Exporter TXT '+camp+' / Export TXT '+camp+'</button>'+
          '<button data-replay-action="send" data-camp="'+camp+'">Envoyer le paste '+camp+' vers l\'analyse / Send '+camp+' paste to analyzer</button></div>';
      html+='</div>';
    }
    zoneReplay.innerHTML=html;
  }
  function completer(camp){
    const choixParMon={};
    replayCourant.choix[camp].forEach((c,i)=>{choixParMon[i]=c;});
    return TF.completerTeam(replayCourant.analyse.joueurs[camp].team,
      replayCourant.analyse.formatId,choixParMon);
  }
  function previsualiser(){
    if(!replayCourant||!resultatReplay)return;
    try{
      const a=replayCourant.analyse;
      const blocs=campsChoisis()
        .filter(c=>a.joueurs[c].team.length)
        .map(camp=>{
          const completion=completer(camp);
          let txt=TF.exporterTxt(a,camp,completion);
          if(!completion.poolValide)
            txt+='\n⚠ Format non reconnu ou pool non validé pour ce format : complétion indicative, à vérifier avant de jouer. / Unrecognized format or unvalidated pool for this format: indicative completion, check before playing.\n';
          return txt;
        });
      resultatReplay.textContent=blocs.length?
        blocs.join('\n'+'='.repeat(60)+'\n\n'):
        'Aucune team à compléter. / No team to complete.';
    }catch(e){
      resultatReplay.textContent='Complétion impossible / Completion failed : '+
        String(e.message||e);
    }
  }
  function chargerReplay(contenu,source){
    if(!TF||!TF.analyserReplay){
      if(statutReplay)statutReplay.textContent=messageMoteur;
      return;
    }
    try{
      const a=TF.analyserReplay(contenu);
      replayCourant={analyse:a,choix:{
        p1:a.joueurs.p1.team.map(()=>({role:'auto',style:'auto'})),
        p2:a.joueurs.p2.team.map(()=>({role:'auto',style:'auto'}))}};
      const avertissement=a.openTeamSheet?
        'Team sheet ouverte : sets complets prouvés par le log. / Open team sheet: full sets proven by the log.':
        '⚠ Un replay ne contient pas les sets complets : connu = prouvé par le log, le reste sera inféré/choisi et étiqueté comme tel. / A replay does not contain the full sets: known = proven by the log, the rest will be inferred/chosen and labelled as such.';
      if(statutReplay)statutReplay.textContent=
        'Replay chargé / Replay loaded ('+source+') : '+
        (a.formatNom||'format inconnu / unknown format')+
        (a.formatId?' ('+a.formatId+')':'')+
        (a.formatConnu?'':' — format non reconnu dans le catalogue / format not in the catalog')+
        ' · '+(a.joueurs.p1.nom||'p1')+' vs '+(a.joueurs.p2.nom||'p2')+
        (a.vainqueur?' · vainqueur / winner : '+a.vainqueur:'')+
        (a.tours?' · '+a.tours+' tours / turns':'')+
        '\n'+avertissement;
      rendreReplay();
      previsualiser();
    }catch(e){
      replayCourant=null;
      rendreReplay();
      if(resultatReplay)resultatReplay.textContent='';
      if(statutReplay)statutReplay.textContent=
        'Extraction impossible / Extraction failed : '+
        String(e.message||e);
    }
  }
  const inputFichier=$('replayFile');
  if(inputFichier)inputFichier.addEventListener('change',async()=>{
    const fichier=inputFichier.files&&inputFichier.files[0];
    if(!fichier)return;
    if(fichier.size>25*1024*1024){
      if(statutReplay)statutReplay.textContent=
        'Fichier trop gros (25 Mo max) : un replay HTML fait normalement quelques centaines de Ko. / File too large (25 MB max): a replay HTML is normally a few hundred KB.';
      return;
    }
    if(statutReplay)
      statutReplay.textContent='Lecture du fichier… / Reading file…';
    try{
      const texte=fichier.text?await fichier.text():
        await new Promise((resolve,reject)=>{
          const lecteur=new FileReader();
          lecteur.onload=()=>resolve(String(lecteur.result||''));
          lecteur.onerror=()=>reject(lecteur.error||
            new Error('lecture impossible / read failed'));
          lecteur.readAsText(fichier);
        });
      chargerReplay(texte,'fichier / file '+fichier.name);
    }catch(e){
      if(statutReplay)statutReplay.textContent=
        'Lecture du fichier impossible / Could not read the file : '+
        String(e.message||e);
    }
  });
  // URL de replay Showdown -> son .log public, lu directement.
  function urlLogReplay(brut){
    const texte=String(brut||'').trim();
    if(!texte)return '';
    if(/^[a-z0-9]+-[a-z0-9-]+$/i.test(texte))
      return 'https://replay.pokemonshowdown.com/'+
        texte.toLowerCase()+'.log';
    let u;
    try{u=new URL(texte);}catch{return '';}
    if(u.protocol!=='https:'&&u.protocol!=='http:')return '';
    const hote=u.hostname.toLowerCase();
    if(hote!=='replay.pokemonshowdown.com'&&
        !hote.endsWith('.pokemonshowdown.com'))return '';
    const id=(u.pathname.split('/').filter(Boolean).pop()||'')
      .replace(/\.(log|html?)$/i,'');
    if(!/^[a-z0-9-]+$/i.test(id))return '';
    return 'https://replay.pokemonshowdown.com/'+id+'.log';
  }
  const boutonUrl=$('loadReplayUrl');
  if(boutonUrl)boutonUrl.addEventListener('click',async()=>{
    const brut=$('replayUrl').value;
    const url=urlLogReplay(brut);
    if(!url){
      if(statutReplay)statutReplay.textContent=
        'URL de replay Showdown non reconnue : colle une URL https://replay.pokemonshowdown.com/… ou téléverse le fichier HTML du replay. / Unrecognized Showdown replay URL: paste an https://replay.pokemonshowdown.com/… URL or upload the replay HTML file.';
      return;
    }
    if(statutReplay)statutReplay.textContent=
      'Chargement du .log public… / Loading the public .log…';
    try{
      const texte=await fetchText(url,15000);
      chargerReplay(texte,'URL');
    }catch(e){
      if(statutReplay)statutReplay.textContent=
        'Lecture directe impossible (CORS/réseau : '+String(e.message||e)+') : téléverse le fichier HTML du replay à la place (champ fichier ci-dessus). / Direct read failed (CORS/network: '+String(e.message||e)+'): upload the replay HTML file instead (file field above).';
    }finally{
      // Un id de replay privé porte son jeton d'accès : ne pas le
      // laisser traîner dans le champ.
      if(looksPrivateReplayUrl(brut))$('replayUrl').value='';
    }
  });
  const selCamp=$('replayCamp');
  if(selCamp)selCamp.addEventListener('change',()=>{
    rendreReplay();
    previsualiser();
  });
  function telecharger(nom,texte){
    const blob=new Blob([texte],{type:'text/plain;charset=utf-8'});
    const url=URL.createObjectURL(blob);
    const lien=document.createElement('a');
    lien.href=url;
    lien.download=nom;
    document.body.appendChild(lien);
    lien.click();
    lien.remove();
    setTimeout(()=>URL.revokeObjectURL(url),4000);
  }
  function exporterCamps(camps){
    if(!replayCourant){
      if(statutReplay)statutReplay.textContent=
        'Charge d\'abord un replay (fichier ou URL). / Load a replay first (file or URL).';
      return;
    }
    const a=replayCourant.analyse;
    const retenus=camps.filter(c=>a.joueurs[c].team.length);
    if(!retenus.length){
      if(statutReplay)statutReplay.textContent=
        'Aucune team révélée à exporter pour ce choix. / No revealed team to export for this choice.';
      return;
    }
    try{
      const texte=retenus
        .map(c=>TF.exporterTxt(a,c,completer(c)))
        .join('\n'+'='.repeat(60)+'\n\n');
      const fmt=(a.formatId||'replay')
        .replace(/[^a-z0-9-]/gi,'').toLowerCase()||'replay';
      const nom='team-'+fmt+'-'+retenus.join('-')+'.txt';
      telecharger(nom,texte);
      if(statutReplay)statutReplay.textContent=
        'TXT exporté / TXT exported : '+nom+
        ' (connu vs inféré annotés, chat jamais inclus / known vs inferred annotated, chat never included).';
    }catch(e){
      if(statutReplay)statutReplay.textContent=
        'Export impossible / Export failed : '+String(e.message||e);
    }
  }
  function envoyerVersAnalyse(camp){
    if(!replayCourant)return;
    try{
      const completion=completer(camp);
      if(!completion.paste.trim()){
        if(statutReplay)statutReplay.textContent=
          'Aucun paste à envoyer pour '+camp+'. / No paste to send for '+camp+'.';
        return;
      }
      $('teamPaste').value=completion.paste;
      const meta=formatParId.get(replayCourant.analyse.formatId);
      $('teamFormat').value=meta?
        (meta.champions?'champions':'classique'):'auto';
      if(statutReplay)statutReplay.textContent=
        'Paste '+camp+' envoyé vers la zone d\'analyse ci-dessus (format analyseur : '+$('teamFormat').value+'). / '+camp+' paste sent to the analyzer box above.';
      if($('teamPaste').scrollIntoView)
        $('teamPaste').scrollIntoView({behavior:'smooth',block:'center'});
      if($('teamPaste').focus)$('teamPaste').focus();
    }catch(e){
      if(statutReplay)statutReplay.textContent=
        'Envoi impossible / Send failed : '+String(e.message||e);
    }
  }
  if(zoneReplay){
    zoneReplay.addEventListener('change',e=>{
      const el=e.target;
      if(!el.dataset||!el.dataset.replayChoix||!replayCourant)return;
      const camp=el.dataset.camp,index=+el.dataset.index;
      if(replayCourant.choix[camp]&&replayCourant.choix[camp][index]){
        replayCourant.choix[camp][index][el.dataset.replayChoix]=el.value;
        previsualiser();
      }
    });
    zoneReplay.addEventListener('click',e=>{
      const el=e.target;
      if(!el.dataset||!el.dataset.replayAction)return;
      if(el.dataset.replayAction==='export')
        exporterCamps([el.dataset.camp]);
      else if(el.dataset.replayAction==='send')
        envoyerVersAnalyse(el.dataset.camp);
    });
  }
  const boutonExport=$('exportReplayTxt');
  if(boutonExport)boutonExport.addEventListener('click',()=>
    exporterCamps(campsChoisis()));
  const boutonCompleter=$('completeReplay');
  if(boutonCompleter)boutonCompleter.addEventListener('click',()=>{
    if(!replayCourant){
      if(statutReplay)statutReplay.textContent=
        'Charge d\'abord un replay (fichier ou URL). / Load a replay first (file or URL).';
      return;
    }
    rendreReplay();
    previsualiser();
  });
})();
