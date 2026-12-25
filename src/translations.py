"""Interface translations: 8 languages, English default."""
LANGS = ['en', 'fr', 'es', 'de', 'it', 'pt', 'ja', 'zh']
LANG_NAMES = {'en': 'English', 'fr': 'Français', 'es': 'Español', 'de': 'Deutsch', 'it': 'Italiano', 'pt': 'Português', 'ja': '日本語', 'zh': '中文'}
DEFAULT = 'en'
STRINGS = {
 'players_bank': {'en': 'Players / Bank', 'fr': 'Joueurs / Banque', 'es': 'Jugadores / Banco', 'de': 'Spieler / Bank', 'it': 'Giocatori / Banca', 'pt': 'Jogadores / Banco', 'ja': 'プレイヤー / バンク', 'zh': '玩家 / 名单'},
 'local_replays': {'en': 'Local replays / Training', 'fr': 'Replays locaux / Entraînement', 'es': 'Repeticiones locales / Entrenamiento', 'de': 'Lokale Replays / Training', 'it': 'Replay locali / Allenamento', 'pt': 'Replays locais / Treino', 'ja': 'ローカルリプレイ / トレーニング', 'zh': '本地录像 / 训练'},
 'ladders_usage': {'en': 'Ladders / Smogon usage', 'fr': 'Ladders / Usage Smogon', 'es': 'Clasificaciones / Uso Smogon', 'de': 'Ladders / Smogon-Nutzung', 'it': 'Classifiche / Uso Smogon', 'pt': 'Ladders / Uso Smogon', 'ja': 'ラダー / Smogon使用率', 'zh': '天梯 / Smogon使用率'},
 'team_paste': {'en': 'Team / Paste', 'fr': 'Équipe / Paste', 'es': 'Equipo / Paste', 'de': 'Team / Paste', 'it': 'Squadra / Paste', 'pt': 'Equipe / Paste', 'ja': 'チーム / ペースト', 'zh': '队伍 / Paste'},
 'damage_speed': {'en': 'Damage Calc / Speed', 'fr': 'Damage Calc / Vitesse', 'es': 'Calculadora de daño / Velocidad', 'de': 'Schadensrechner / Geschwindigkeit', 'it': 'Calcolatore danni / Velocità', 'pt': 'Calculadora de dano / Velocidade', 'ja': 'ダメージ計算 / 素早さ', 'zh': '伤害计算 / 速度'},
 'tools': {'en': 'Downloaded tools', 'fr': 'Outils téléchargés', 'es': 'Herramientas descargadas', 'de': 'Heruntergeladene Tools', 'it': 'Strumenti scaricati', 'pt': 'Ferramentas baixadas', 'ja': 'ダウンロード済みツール', 'zh': '已下载工具'},
 'verify_all_zip': {'en': 'Verify ALL usernames → ZIP (choose destination, else Downloads)', 'fr': 'Vérifier TOUS les pseudos → ZIP (destination au choix, sinon Téléchargements)', 'es': 'Verificar TODOS los usuarios → ZIP (destino a elegir, si no Descargas)', 'de': 'ALLE Benutzernamen prüfen → ZIP (Ziel wählen, sonst Downloads)', 'it': 'Verifica TUTTI gli utenti → ZIP (destinazione a scelta, altrimenti Download)', 'pt': 'Verificar TODOS os usuários → ZIP (destino à escolha, senão Downloads)', 'ja': '全ユーザー名を確認 → ZIP（保存先を選択、なければダウンロード）', 'zh': '验证所有用户名 → ZIP（选择位置，否则下载文件夹）'},
 'refresh_usernames': {'en': 'Refresh connected usernames', 'fr': 'Rafraîchir les pseudos connectés', 'es': 'Actualizar usuarios conectados', 'de': 'Verbundene Benutzernamen aktualisieren', 'it': 'Aggiorna utenti connessi', 'pt': 'Atualizar usuários conectados', 'ja': '接続中のユーザー名を更新', 'zh': '刷新已连接用户名'},
 'download_txt_replays': {'en': 'Download replays from the list', 'fr': 'Télécharger les replays du TXT', 'es': 'Descargar repeticiones de la lista', 'de': 'Replays aus der Liste herunterladen', 'it': 'Scarica i replay dalla lista', 'pt': 'Baixar replays da lista', 'ja': 'リストのリプレイをダウンロード', 'zh': '下载名单中的录像'},
 'open_folder': {'en': 'Open folder', 'fr': 'Ouvrir le dossier', 'es': 'Abrir carpeta', 'de': 'Ordner öffnen', 'it': 'Apri cartella', 'pt': 'Abrir pasta', 'ja': 'フォルダを開く', 'zh': '打开文件夹'},
 'language': {'en': 'Language', 'fr': 'Langue', 'es': 'Idioma', 'de': 'Sprache', 'it': 'Lingua', 'pt': 'Idioma', 'ja': '言語', 'zh': '语言'},
 'profile': {'en': 'Profile (public replays)', 'fr': 'Profil (replays publics)', 'es': 'Perfil (repeticiones públicas)', 'de': 'Profil (öffentliche Replays)', 'it': 'Profilo (replay pubblici)', 'pt': 'Perfil (replays públicos)', 'ja': 'プロフィール（公開リプレイ）', 'zh': '资料（公开录像）'},
 'search_bank': {'en': 'Search the bank', 'fr': 'Chercher dans la banque', 'es': 'Buscar en el banco', 'de': 'In der Bank suchen', 'it': 'Cerca nella banca', 'pt': 'Buscar no banco', 'ja': 'バンク内を検索', 'zh': '在名单中搜索'},
 'bank_state': {'en': 'Bank status', 'fr': 'État de la banque', 'es': 'Estado del banco', 'de': 'Bankstatus', 'it': 'Stato della banca', 'pt': 'Estado do banco', 'ja': 'バンクの状態', 'zh': '名单状态'},
 'analyse_local': {'en': 'Analyse local replays (species, moves, leads, winners)', 'fr': 'Analyser les replays locaux (espèces, moves, leads, vainqueurs)', 'es': 'Analizar repeticiones locales (especies, movimientos, leads, ganadores)', 'de': 'Lokale Replays analysieren (Arten, Attacken, Leads, Sieger)', 'it': 'Analizza replay locali (specie, mosse, lead, vincitori)', 'pt': 'Analisar replays locais (espécies, golpes, leads, vencedores)', 'ja': 'ローカルリプレイを分析（種族・技・リード・勝者）', 'zh': '分析本地录像（宝可梦、招式、先发、胜者）'},
 'username': {'en': 'Username:', 'fr': 'Pseudo :', 'es': 'Usuario:', 'de': 'Benutzername:', 'it': 'Utente:', 'pt': 'Usuário:', 'ja': 'ユーザー名：', 'zh': '用户名：'},
 'format': {'en': 'Format:', 'fr': 'Format :', 'es': 'Formato:', 'de': 'Format:', 'it': 'Formato:', 'pt': 'Formato:', 'ja': 'フォーマット：', 'zh': '格式：'},
 'usage_month': {'en': 'Usage month:', 'fr': 'Mois usage :', 'es': 'Mes de uso:', 'de': 'Nutzungsmonat:', 'it': 'Mese uso:', 'pt': 'Mês de uso:', 'ja': '使用率の月：', 'zh': '使用率月份：'},
 'top_ladder': {'en': 'Top ladder', 'fr': 'Top ladder', 'es': 'Top clasificación', 'de': 'Top-Ladder', 'it': 'Top classifica', 'pt': 'Top ladder', 'ja': 'ラダートップ', 'zh': '天梯前列'},
 'usage_top': {'en': 'Usage top', 'fr': 'Usage top', 'es': 'Uso top', 'de': 'Nutzung Top', 'it': 'Uso top', 'pt': 'Uso top', 'ja': '使用率トップ', 'zh': '使用率前列'},
 'analyse_paste': {'en': 'Analyse paste', 'fr': 'Analyser le paste', 'es': 'Analizar paste', 'de': 'Paste analysieren', 'it': 'Analizza paste', 'pt': 'Analisar paste', 'ja': 'ペーストを分析', 'zh': '分析 Paste'},
 'calculate': {'en': 'Calculate (@smogon/calc)', 'fr': 'Calculer (@smogon/calc)', 'es': 'Calcular (@smogon/calc)', 'de': 'Berechnen (@smogon/calc)', 'it': 'Calcola (@smogon/calc)', 'pt': 'Calcular (@smogon/calc)', 'ja': '計算（@smogon/calc）', 'zh': '计算（@smogon/calc）'},
 'speed_tiers': {'en': 'Speed tiers', 'fr': 'Paliers de vitesse', 'es': 'Niveles de velocidad', 'de': 'Geschwindigkeitsstufen', 'it': 'Livelli di velocità', 'pt': 'Níveis de velocidade', 'ja': '素早さランク', 'zh': '速度档位'},
 'inventory_licenses': {'en': 'Inventory + licenses', 'fr': 'Inventaire + licences', 'es': 'Inventario + licencias', 'de': 'Inventar + Lizenzen', 'it': 'Inventario + licenze', 'pt': 'Inventário + licenças', 'ja': '一覧＋ライセンス', 'zh': '清单＋许可证'},
}

def t(key, lang='en'):
    return STRINGS.get(key, {}).get(lang) or STRINGS.get(key, {}).get('en') or key
