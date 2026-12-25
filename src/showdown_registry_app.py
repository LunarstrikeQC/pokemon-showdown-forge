#!/usr/bin/env python3
"""Showdown Registry Toolkit — interface Showdown ultime (usage prive, donnees publiques).
Reunit : banque de pseudos, profil joueur, replays locaux, ladders, usage Smogon,
analyse de paste, outils telecharges, lanceurs PsReplayDownloader / calc."""
import json, subprocess, threading, tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import showdown_registry_core as core


def appliquer_theme_showdown(root):
    """Theme inspire de l'ambiance Showdown (sombre, bleu/rouge), 100% maison :
    aucune image, aucun asset protege, seulement des couleurs et des formes."""
    from tkinter import ttk
    BG, PANEL, ACCENT, ACCENT2, TXT, MUTED = "#14171f", "#1e2430", "#3b6ea5", "#c0392b", "#e8ecf3", "#9aa7ba"
    root.configure(bg=BG)
    st = ttk.Style(root)
    try: st.theme_use("clam")
    except Exception: pass
    st.configure(".", background=BG, foreground=TXT, fieldbackground=PANEL,
                 bordercolor="#2c3547", lightcolor=PANEL, darkcolor=BG, font=("Sans", 10))
    st.configure("TFrame", background=BG)
    st.configure("TLabel", background=BG, foreground=TXT)
    st.configure("TNotebook", background=BG, borderwidth=0)
    st.configure("TNotebook.Tab", background=PANEL, foreground=MUTED, padding=(14, 7),
                 font=("Sans", 10, "bold"))
    st.map("TNotebook.Tab", background=[("selected", ACCENT)], foreground=[("selected", "white")])
    st.configure("TButton", background=PANEL, foreground=TXT, padding=(10, 6),
                 borderwidth=1, relief="flat", font=("Sans", 10, "bold"))
    st.map("TButton", background=[("active", ACCENT), ("pressed", ACCENT2)],
           foreground=[("active", "white"), ("pressed", "white")])
    st.configure("TEntry", fieldbackground="#0f1219", foreground=TXT, insertcolor=TXT, padding=5)
    st.configure("TCombobox", fieldbackground="#0f1219", foreground=TXT, arrowcolor=TXT, padding=4)
    st.configure("TCheckbutton", background=BG, foreground=TXT)
    st.map("TCheckbutton", background=[("active", BG)])
    st.configure("Horizontal.TProgressbar", background=ACCENT2, troughcolor=PANEL, borderwidth=0)
    # Bandeau decoratif maison : barre bicolore bleu/rouge + titre
    import tkinter as tk
    bandeau = tk.Frame(root, bg=BG); bandeau.pack(fill="x", side="top")
    tk.Frame(bandeau, bg=ACCENT, height=6).pack(fill="x")
    tk.Frame(bandeau, bg=ACCENT2, height=3).pack(fill="x")
    tk.Label(bandeau, text="⚔  SHOWDOWN REGISTRY  ⚔", bg=BG, fg=TXT,
             font=("Sans", 15, "bold")).pack(pady=(8, 2))
    tk.Label(bandeau, text="Public data only · Replays · Ladders · Usage · Calc",
             bg=BG, fg=MUTED, font=("Sans", 9, "italic")).pack(pady=(0, 8))
    return bandeau

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Showdown Registry Toolkit — Interface Showdown ultime")
        self.geometry("980x700")
        appliquer_theme_showdown(self)
        barre_serveur = ttk.Frame(self); barre_serveur.pack(fill="x")
        ttk.Label(barre_serveur, text="Serveur :").pack(side="left")
        self.server_box = ttk.Combobox(barre_serveur, width=52)
        self.server_box.set("main"); self.server_box.pack(side="left")
        self.serveurs = []
        self.server_status = ttk.Label(barre_serveur, text="")
        def actualiser_serveurs(force=False):
            def run():
                try:
                    res = core.lister_serveurs(force=force); self.serveurs = res.get("servers", [])
                    valeurs = ["main"] + [f"{x['id']} — {x['name']} ({x.get('users')})" for x in self.serveurs if x['id'] != 'showdown']
                    import datetime
                    quand = datetime.datetime.fromtimestamp(res.get("updated_at", 0)).strftime("%H:%M")
                    statut = f"{len(self.serveurs)} serveurs · maj {quand} · auto 15 min"
                    if res.get("added"): statut += f" · +{len(res['added'])}"
                    if res.get("removed"): statut += f" · -{len(res['removed'])}"
                    def appliquer():
                        choix = self.server_box.get()
                        self.server_box.configure(values=valeurs)
                        if choix: self.server_box.set(choix)  # preserve user selection/custom address
                        self.server_status.configure(text=statut)
                    self.after(0, appliquer)
                except Exception: pass
            threading.Thread(target=run, daemon=True).start()
        def boucle_auto_serveurs():
            actualiser_serveurs()
            self.after(15 * 60 * 1000, boucle_auto_serveurs)  # auto-refresh every 15 min
        ttk.Button(barre_serveur, text="Actualiser les serveurs", command=lambda: actualiser_serveurs(force=True)).pack(side="left", padx=6)
        self.server_status.pack(side="left", padx=6)
        self.after(15 * 60 * 1000, boucle_auto_serveurs)
        ttk.Label(barre_serveur, text="Main, side server enregistré, ou votre adresse personnalisée/non enregistrée (https://hôte:port)").pack(side="left")
        actualiser_serveurs()
        # Battle-format filter: official list checked at startup + every 15 min
        barre_format = ttk.Frame(self); barre_format.pack(fill="x")
        ttk.Label(barre_format, text="Format de combat :").pack(side="left")
        self.format_box = ttk.Combobox(barre_format, width=52)
        self.format_box.set("Tous les formats de combat"); self.format_box.pack(side="left")
        self.formats = []
        self.format_status = ttk.Label(barre_format, text="")
        def actualiser_formats(force=False):
            def run():
                try:
                    res = core.lister_formats(force=force); self.formats = res.get("formats", [])
                    import translations as _i18n
                    valeurs = [_i18n.t("all_formats", getattr(self, "lang", "en"))] + \
                        [f"{x['id']} — {x['name']}" for x in self.formats]
                    import datetime
                    quand = datetime.datetime.fromtimestamp(res.get("updated_at", 0)).strftime("%H:%M")
                    statut = f"{len(self.formats)} formats officiels · maj {quand} · auto 15 min"
                    if res.get("added"): statut += f" · +{len(res['added'])}"
                    if res.get("removed"): statut += f" · -{len(res['removed'])}"
                    def appliquer():
                        choix = self.format_box.get()
                        self.format_box.configure(values=valeurs)
                        if choix: self.format_box.set(choix)
                        self.format_status.configure(text=statut)
                    self.after(0, appliquer)
                except Exception: pass
            threading.Thread(target=run, daemon=True).start()
        def boucle_auto_formats():
            actualiser_formats()
            self.after(15 * 60 * 1000, boucle_auto_formats)
        ttk.Button(barre_format, text="Actualiser les formats", command=lambda: actualiser_formats(force=True)).pack(side="left", padx=6)
        self.format_status.pack(side="left", padx=6)
        ttk.Label(barre_format, text="S’applique aux téléchargements de replays et au Replay Finder. La liste officielle des formats est vérifiée à l’ouverture et toutes les 15 minutes.").pack(side="left")
        self.after(15 * 60 * 1000, boucle_auto_formats)
        actualiser_formats()
        nb = ttk.Notebook(self); nb.pack(fill="both", expand=True)
        self.onglet_joueurs(nb); self.onglet_replays(nb); self.onglet_meta(nb)
        self.onglet_paste(nb); self.onglet_analyseur(nb); self.onglet_calc(nb); self.onglet_outils(nb)
        self.installer_selecteur_langue(nb)


    # --- i18n : 8 langues, anglais par defaut, selecteur ---
    def installer_selecteur_langue(self, nb):
        import translations as i18n
        self.i18n = i18n; self.lang = "en"
        barre = ttk.Frame(self); barre.pack(fill="x", side="top", before=nb)
        self.lang_label = ttk.Label(barre, text=i18n.t("language", "en"))
        self.lang_label.pack(side="right", padx=4)
        self.lang_box = ttk.Combobox(barre, state="readonly", width=12,
            values=[i18n.LANG_NAMES[c] for c in i18n.LANGS])
        self.lang_box.set(i18n.LANG_NAMES["en"]); self.lang_box.pack(side="right")
        self.lang_box.bind("<<ComboboxSelected>>", lambda e: self.changer_langue(
            i18n.LANGS[[i18n.LANG_NAMES[c] for c in i18n.LANGS].index(self.lang_box.get())]))
        # refs : textes francais connus -> cles
        self._refs = []
        fr2key = {v.get("fr"): k for k, v in i18n.STRINGS.items()}
        def walk(w):
            for c in w.winfo_children():
                try: txt = c.cget("text")
                except Exception: txt = None
                if txt in fr2key: self._refs.append((c, fr2key[txt]))
                walk(c)
        walk(self)
        self._nb = nb
        self._tab_keys = ["players_bank","local_replays","ladders_usage","team_paste","damage_speed","tools"]
        self.changer_langue("en")
    def changer_langue(self, lang):
        self.lang = lang
        for w, k in getattr(self, "_refs", []):
            try: w.configure(text=self.i18n.t(k, lang))
            except Exception: pass
        for i, k in enumerate(getattr(self, "_tab_keys", [])):
            try: self._nb.tab(i, text=self.i18n.t(k, lang))
            except Exception: pass
        self.lang_label.configure(text=self.i18n.t("language", lang))
        if hasattr(self, "_maj_valeurs_collecte"):
            self._maj_valeurs_collecte(lang)

    def format_choisi(self):
        valeur = self.format_box.get().strip() if hasattr(self, "format_box") else ""
        if " — " not in valeur: return None
        return valeur.split(" — ")[0].strip() or None
    def serveur_choisi(self):
        valeur = self.server_box.get().strip() if hasattr(self, "server_box") else "main"
        return valeur.split(" — ")[0].strip() or "main"
    def zone(self, parent):
        z = scrolledtext.ScrolledText(parent, wrap="word", font=("Monospace", 10), bg="#0f1219", fg="#d7e3f4", insertbackground="#d7e3f4", relief="flat")
        z.pack(fill="both", expand=True); return z

    def afficher(self, zone, obj):
        zone.delete("1.0", "end")
        zone.insert("end", obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, indent=1))

    def lancer(self, zone, fn):
        self.afficher(zone, "En cours…")
        def run():
            try: res = fn()
            except Exception as e: res = f"Obstacle : {e}"
            self.after(0, lambda: self.afficher(zone, res))
        threading.Thread(target=run, daemon=True).start()

    def onglet_joueurs(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Joueurs / Banque")
        haut = ttk.Frame(f); haut.pack(fill="x")
        ttk.Label(haut, text="Pseudo :").pack(side="left")
        self.pseudo = ttk.Entry(haut, width=28); self.pseudo.pack(side="left")
        z = self.zone(f)
        ttk.Button(haut, text="Profil (replays publics)", command=lambda: self.lancer(z, lambda: core.profil_joueur(self.pseudo.get().strip()))).pack(side="left")
        ttk.Button(haut, text="Chercher dans la banque", command=lambda: self.lancer(z, lambda: core.chercher_pseudo(self.pseudo.get().strip()))).pack(side="left")
        ttk.Button(haut, text="État de la banque", command=lambda: self.lancer(z, core.banque)).pack(side="left")
        ttk.Button(haut, text="Scout le joueur (replays publics)", command=lambda: self.lancer(z, lambda: core.scout_joueur(self.pseudo.get().strip()))).pack(side="left")
        finder = ttk.Frame(f); finder.pack(fill="x", pady=(6,0), before=z)
        ttk.Label(finder, text="Replay Finder (filtre Pokémon / move) :").pack(side="left")
        self.finder_pokemon = ttk.Entry(finder, width=18); self.finder_pokemon.pack(side="left")
        self.finder_move = ttk.Entry(finder, width=18); self.finder_move.pack(side="left")
        ttk.Button(finder, text="Replay Finder (filtre Pokémon / move)",
                   command=lambda: self.lancer(z, lambda: core.rechercher_replays(user=self.pseudo.get().strip() or None, formatid=self.format_choisi(), pokemon=self.finder_pokemon.get().strip() or None, move=self.finder_move.get().strip() or None, maximum=20))).pack(side="left")
        # Collector choice: ALL public rooms in one run (default), or one
        # precise room picked from the refreshed public-room list.
        collecte = ttk.Frame(f); collecte.pack(fill="x", pady=(6, 0), before=z)
        ttk.Label(collecte, text="Collecter les pseudos connectés (invité, lecture seule) :").pack(anchor="w")
        ligne_collecte = ttk.Frame(collecte); ligne_collecte.pack(fill="x")
        self.salons_publics = []
        self.collect_selection = "all"
        self.collect_box = ttk.Combobox(ligne_collecte, state="readonly", width=46)
        self.collect_box.pack(side="left")
        def valeurs_collecte(lang):
            import translations as i18n
            valeurs = [i18n.t("collect_all_rooms", lang)]
            for salon in self.salons_publics:
                titre = salon.get("title") or salon.get("id")
                compte = salon.get("userCount")
                valeurs.append(f"{titre} ({compte})" if compte is not None else titre)
            return valeurs
        def maj_valeurs_collecte(lang=None):
            lang = lang or getattr(self, "lang", "en")
            index = self.collect_box.current()
            if index < 0: index = 0
            self.collect_box.configure(values=valeurs_collecte(lang))
            self.collect_box.current(min(index, len(self.salons_publics)))
        self._maj_valeurs_collecte = maj_valeurs_collecte
        maj_valeurs_collecte("fr")
        def choix_collecte(_event=None):
            index = self.collect_box.current()
            self.collect_selection = "all" if index <= 0 else self.salons_publics[index - 1]["id"]
        self.collect_box.bind("<<ComboboxSelected>>", choix_collecte)
        def actualiser_salons():
            self.afficher(z, "En cours…")
            def run():
                try:
                    res = core.lister_salons_publics_serveur(self.serveur_choisi())
                    self.salons_publics = res.get("rooms", [])
                    def maj():
                        maj_valeurs_collecte()
                        self.collect_box.current(0); choix_collecte()
                        self.afficher(z, res)
                    self.after(0, maj)
                except Exception as e:
                    self.after(0, lambda: self.afficher(z, f"Obstacle : {e}"))
            threading.Thread(target=run, daemon=True).start()
        ttk.Button(ligne_collecte, text="Actualiser la liste des salons",
                   command=actualiser_salons).pack(side="left", padx=(6, 0))
        ttk.Button(ligne_collecte, text="Collecter les pseudos",
                   command=lambda: self.lancer(z, lambda: core.collecter_pseudos_serveur(self.serveur_choisi(), self.collect_selection))).pack(side="left", padx=(6, 0))
        ttk.Label(collecte, text="Par défaut : tous les salons publics en une fois. Actualisez la liste, puis choisissez un salon précis si vous préférez.").pack(anchor="w", pady=(2, 6))
        # Manual entry: one username, several comma-separated, or one per line.
        # The French texts below are translation keys (see translations.py).
        ajout = ttk.Frame(f); ajout.pack(fill="x", pady=(6, 0), before=z)
        ttk.Label(ajout, text="Ajouter des pseudos (un, séparés par des virgules, ou un par ligne) :").pack(anchor="w")
        self.nouveaux_pseudos = scrolledtext.ScrolledText(
            ajout, height=3, wrap="word", font=("Monospace", 10),
            bg="#0f1219", fg="#d7e3f4", insertbackground="#d7e3f4", relief="flat")
        self.nouveaux_pseudos.pack(fill="x")
        def ajouter():
            # Read/clear the widget on the UI thread; only file work runs async.
            saisie = self.nouveaux_pseudos.get("1.0", "end")
            self.nouveaux_pseudos.delete("1.0", "end")
            self.lancer(z, lambda: core.ajouter_pseudos(saisie))
        ttk.Button(ajout, text="Ajouter à usernames.txt (dédoublonné)",
                   command=ajouter).pack(anchor="w", pady=(4, 6))
        self.lancer(z, core.banque)

    def onglet_replays(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Local replays")
        z = self.zone(f)
        ttk.Button(f, text="Analyser les replays locaux (espèces, moves, leads, vainqueurs)",
                   command=lambda: self.lancer(z, core.analyser_replays_locaux)).pack(anchor="w")
        ttk.Label(f, text="Votre liste (vide au départ) : data/usernames.txt — collectez-la avec collect_usernames.mjs.").pack(anchor="w")
        prog = ttk.Progressbar(f, mode="determinate"); prog.pack(fill="x", pady=4)
        def verifier_tous(file_format="log"):
            import datetime, pathlib
            tele = pathlib.Path.home() / "Téléchargements"
            if not tele.exists(): tele = pathlib.Path.home() / "Downloads"
            dest = filedialog.asksaveasfilename(
                title="Enregistrer le zip des replays", initialdir=str(tele),
                initialfile=f"replays-{'html-' if file_format=='html' else ''}{datetime.date.today().isoformat()}.zip",
                defaultextension=".zip", filetypes=[("Zip", "*.zip")])
            if not dest:  # annulation = Téléchargements par défaut
                dest = str(tele / f"replays-{'html-' if file_format=='html' else ''}{datetime.date.today().isoformat()}.zip")
            src = pathlib.Path(__file__).resolve().parent
            users_file = src.parent / "data" / "usernames.txt"
            def run():
                proc = subprocess.Popen(
                    ["python3", str(src / "ps_replay_downloader.py"), "--verify-all",
                     "--users-file", str(users_file), "--zip-out", dest,
                     "--out", str(src.parent / "data" / ("replays-html" if file_format=="html" else "replays")),
                     "--per-user", "0", "--global-cap", "20000", "--workers", "8", "--rate", "6.0", "--file-format", file_format,
                     "--server", self.serveur_choisi() if self.serveur_choisi().replace("-","").isalnum() else "main"]
                     + (["--format", self.format_choisi()] if self.format_choisi() else []),
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                for ligne in proc.stdout:
                    try:
                        evt = json.loads(ligne); total = evt.get("pseudos_total") or 1
                        self.after(0, lambda e=evt, t=total: prog.configure(maximum=t, value=e.get("checked", 0)))
                        if evt.get("phase") == "termine":
                            self.after(0, lambda e=evt: self.afficher(z, e))
                    except Exception: pass
                proc.wait()
            self.afficher(z, f"Vérification de tous les pseudos → {dest} …")
            threading.Thread(target=run, daemon=True).start()
        ttk.Button(f, text="Vérifier TOUS les pseudos → ZIP (destination au choix, sinon Téléchargements)",
                   command=verifier_tous).pack(anchor="w")
        ttk.Button(f, text="⬇ Télécharger automatiquement TOUS les replays de TOUS les pseudos (HTML par combat, dédoublonnés) → ZIP",
                   command=lambda: verifier_tous("html")).pack(anchor="w", pady=(4, 0))
        def purger_tous():
            # Manual purge ONLY: very clear warning + explicit confirmation,
            # "No" is the default. Nothing is ever deleted automatically.
            import translations as i18n
            lang = getattr(self, "lang", "en")
            etat = core.etat_replays_locaux()
            taille = f"{etat['octets'] / 1048576:.1f} MiB"
            ok = messagebox.askyesno(
                i18n.t("purge_all_replays_title", lang),
                i18n.t("purge_all_replays_warning", lang).format(
                    count=etat["replays"], size=taille, folder=etat["dossier"]),
                icon="warning", default="no")
            if not ok:
                self.afficher(z, i18n.t("purge_all_replays_cancelled", lang)); return
            res = core.purger_tous_replays()
            self.afficher(z, i18n.t("purge_all_replays_done", lang).format(
                count=res["replays_supprimes"],
                size=f"{res['octets_supprimes'] / 1048576:.1f} MiB"))
        ttk.Button(f, text="⚠ Purger TOUS les replays locaux…",
                   command=purger_tous).pack(anchor="w", pady=(8, 0))

    def onglet_meta(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Ladders / Usage Smogon")
        haut = ttk.Frame(f); haut.pack(fill="x")
        ttk.Label(haut, text="Format :").pack(side="left")
        self.fmt = ttk.Entry(haut, width=22); self.fmt.insert(0, "gen9ou"); self.fmt.pack(side="left")
        ttk.Label(haut, text="Mois usage :").pack(side="left")
        self.mois = ttk.Entry(haut, width=10); self.mois.insert(0, "2026-11"); self.mois.pack(side="left")
        z = self.zone(f)
        ttk.Button(haut, text="Top ladder", command=lambda: self.lancer(z, lambda: core.ladder(self.fmt.get().strip()))).pack(side="left")
        ttk.Button(haut, text="Usage top", command=lambda: self.lancer(z, lambda: core.usage_top(self.mois.get().strip(), self.fmt.get().strip()))).pack(side="left")
        ttk.Button(haut, text="Instantané journal ladder", command=lambda: self.lancer(z, lambda: core.journal_ladder(self.fmt.get().strip()))).pack(side="left")

    def onglet_paste(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Équipe / Paste")
        entree = scrolledtext.ScrolledText(f, height=12, font=("Monospace", 10), bg="#0f1219", fg="#d7e3f4", insertbackground="#d7e3f4", relief="flat"); entree.pack(fill="x")
        z = self.zone(f)
        ttk.Button(f, text="Analyser le paste", command=lambda: self.afficher(z, core.analyser_paste(entree.get("1.0", "end")))).pack(anchor="w")
        vault = ttk.Frame(f); vault.pack(fill="x")
        ttk.Label(vault, text="Coffre d’équipes (sauvegarde locale) :").pack(side="left")
        self.vault_name = ttk.Entry(vault, width=24); self.vault_name.pack(side="left")
        ttk.Button(vault, text="Coffre d’équipes (sauvegarde locale)",
                   command=lambda: self.lancer(z, lambda: core.coffre_equipes("save", self.vault_name.get().strip(), entree.get("1.0", "end")))).pack(side="left")
        ttk.Button(vault, text="État de la banque", command=lambda: self.lancer(z, lambda: core.coffre_equipes())).pack(side="left")

    def onglet_analyseur(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Analyseur de combat")
        haut = ttk.Frame(f); haut.pack(fill="x")
        ttk.Label(haut, text="ID ou URL de replay public :").pack(side="left")
        self.replay_id = ttk.Entry(haut, width=42); self.replay_id.pack(side="left")
        z = self.zone(f)
        entree = scrolledtext.ScrolledText(f, height=10, font=("Monospace", 10), bg="#0f1219", fg="#d7e3f4", insertbackground="#d7e3f4", relief="flat"); entree.pack(fill="x", before=z)
        ttk.Label(f, text="…ou collez un log, un HTML de replay, ou un paste d'équipe ci-dessus.").pack(anchor="w", before=z)
        def analyser():
            rid = self.replay_id.get().strip()
            texte = entree.get("1.0", "end").strip()
            self.lancer(z, lambda: core.analyser_combat(texte=texte or None, replay_id=rid or None))
        ttk.Button(haut, text="Analyser le combat (niveau, équipe mieux bâtie, forces/faiblesses)", command=analyser).pack(side="left", padx=(6, 0))
        ttk.Button(haut, text="Rejouer tour par tour (temps réel, langage clair)",
                   command=lambda: self.lancer(z, lambda: core.analyser_temps_reel(
                       texte=entree.get("1.0", "end").strip() or None,
                       replay_id=self.replay_id.get().strip() or None)["resume_usager_moyen"])).pack(side="left", padx=(6, 0))
        live = ttk.Frame(f); live.pack(fill="x", before=z)
        ttk.Label(live, text="Combat EN DIRECT (salle publique battle-...) :").pack(side="left")
        self.live_room = ttk.Entry(live, width=34); self.live_room.pack(side="left")
        self._live_proc = None
        def live_start():
            room = self.live_room.get().strip()
            if not room.startswith("battle-"):
                self.afficher(z, "Entrez une salle de combat publique, ex. battle-gen9ou-123456789"); return
            import pathlib as _pl
            script = _pl.Path(__file__).resolve().parent / "live_battle.mjs"
            self._live_proc = subprocess.Popen(["node", str(script), room, "1800"],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            rt = core.AnalyseurTempsReel()
            self.afficher(z, f"🔴 Analyse en temps réel de {room} — en attente des tours…")
            def reader():
                for ligne in self._live_proc.stdout:
                    snap = rt.feed(ligne)
                    if snap:
                        self.after(0, lambda s=snap: self.afficher(z, s["resume_usager_moyen"]))
                self.after(0, lambda: self.afficher(z, rt.snapshot()["resume_usager_moyen"]))
            threading.Thread(target=reader, daemon=True).start()
        def live_stop():
            if self._live_proc:
                self._live_proc.terminate(); self._live_proc = None
                self.afficher(z, "Analyse en direct arrêtée.")
        ttk.Button(live, text="🔴 Démarrer l'analyse en direct", command=live_start).pack(side="left", padx=(6, 0))
        ttk.Button(live, text="Arrêter", command=live_stop).pack(side="left", padx=(6, 0))
        ttk.Label(f, text="En direct : spectateur lecture seule, aucun compte. Résumé clair à chaque tour : qui mène, pourquoi, quoi surveiller.").pack(anchor="w", before=z)


    def onglet_calc(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Damage Calc / Speed")
        haut = ttk.Frame(f); haut.pack(fill="x")
        self.atk = ttk.Entry(haut, width=18); self.atk.insert(0, "Pikachu"); self.atk.pack(side="left")
        self.move = ttk.Entry(haut, width=18); self.move.insert(0, "Thunderbolt"); self.move.pack(side="left")
        self.defn = ttk.Entry(haut, width=18); self.defn.insert(0, "Charizard"); self.defn.pack(side="left")
        z = self.zone(f)
        ttk.Button(haut, text="Calculer (@smogon/calc)", command=lambda: self.lancer(z, lambda: core.damage_calc(self.atk.get(), self.defn.get(), self.move.get()))).pack(side="left")
        ttk.Button(haut, text="Speed tiers", command=lambda: self.lancer(z, core.speed_tiers)).pack(side="left")

    def onglet_outils(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Outils téléchargés")
        z = self.zone(f)
        ttk.Button(f, text="Inventaire + licences", command=lambda: self.lancer(z, core.inventaire_outils)).pack(anchor="w")
        ttk.Button(f, text="Ouvrir PsReplayDownloader couteau suisse",
                   command=lambda: subprocess.Popen(["python3", str(core.BASE / "ps-replay-downloader" / "PsReplayDownloader.py")])).pack(anchor="w")
        ttk.Button(f, text="Ouvrir le dossier des outils téléchargés",
                   command=lambda: subprocess.Popen(["xdg-open", str(core.OUTILS)])).pack(anchor="w")
        ttk.Button(f, text="Ouvrir le damage-calc téléchargé (local)",
                   command=lambda: subprocess.Popen(["xdg-open", str(core.OUTILS / "smogon_damage-calc" / "index.html")])).pack(anchor="w")
        self.lancer(z, core.inventaire_outils)

if __name__ == "__main__":
    App().mainloop()
