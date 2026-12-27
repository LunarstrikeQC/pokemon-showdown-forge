#!/usr/bin/env python3
"""Pokemon Showdown Forge — interface Showdown ultime (usage prive, donnees publiques).
Reunit : banque de pseudos, profil joueur, replays locaux, ladders, usage Smogon,
analyse de paste, outils telecharges, lanceurs PsReplayDownloader / calc."""
import json, subprocess, sys, threading, tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import showdown_registry_core as core


def _tr(app, key, **kw):
    try:
        import translations as _i18n
        txt = _i18n.t(key, getattr(app, "lang", "en"))
        return txt.format(**kw) if kw else txt
    except Exception:
        return key

def _banner_text(root, key):
    try:
        import translations as _i18n
        return _i18n.t(key, getattr(root, "_lang", "en"))
    except Exception:
        return key

def ouvrir_chemin(chemin):
    """Open a file/folder with the OS handler, on every platform.

    Returns None on success, or a plain-language obstacle string when the
    path does not exist or no handler is available — never a silent
    callback crash (the old xdg-open buttons died on Windows/macOS)."""
    import os, pathlib, platform
    cible = pathlib.Path(chemin)
    if not cible.exists():
        return f"Introuvable sur cette machine : {cible}"
    try:
        systeme = platform.system()
        if systeme == "Windows":
            os.startfile(str(cible))  # noqa: S606 - user-clicked local path
        elif systeme == "Darwin":
            subprocess.Popen(["open", str(cible)])
        else:
            subprocess.Popen(["xdg-open", str(cible)])
    except Exception as e:
        return f"Ouverture impossible ({platform.system()}) : {e}"
    return None


def appliquer_theme_showdown(root):
    """Theme tres inspire de l'ambiance Pokemon Showdown, 100% maison :
    aucune image, aucun asset protege, seulement couleurs/formes/police.
    Degrade bleu marine, boutons differencies (primaire bleu, Battle vert,
    danger rouge), onglets type salons, champs sombres bordes de bleu."""
    from tkinter import ttk
    import tkinter as tk
    BG      = "#101623"   # fond bleu nuit
    PANEL   = "#1d2739"   # panneaux
    PANEL2  = "#28354d"   # panneaux clairs / boutons neutres
    FIELD   = "#0b0f18"   # champs de saisie
    ACCENT  = "#2e6db4"   # bleu Showdown
    ACCENT_H= "#3f8ad6"   # bleu survol
    ACCENT_D= "#1f4d82"   # bleu presse
    RED     = "#c62f3b"   # rouge accent
    RED_D   = "#8e1f2a"
    GOLD    = "#f2c14e"   # liseré dore
    GREEN   = "#3f9e57"   # vert Battle / barre de PV
    GREEN_H = "#4db96a"
    GREEN_D = "#2c7a40"
    TXT     = "#eef3fa"
    MUTED   = "#a7b6cc"
    BORDER  = "#3a4a66"
    root.configure(bg=BG)
    st = ttk.Style(root)
    try: st.theme_use("clam")
    except Exception: pass
    st.configure(".", background=BG, foreground=TXT, fieldbackground=FIELD,
                 bordercolor=BORDER, lightcolor=PANEL2, darkcolor=BG,
                 troughcolor=FIELD, focuscolor=ACCENT, font=("Verdana", 10))
    st.configure("TFrame", background=BG)
    st.configure("Panel.TFrame", background=PANEL, relief="solid", borderwidth=1)
    st.configure("TLabel", background=BG, foreground=TXT)
    st.configure("Muted.TLabel", background=BG, foreground=MUTED, font=("Verdana", 9, "italic"))
    st.configure("Panel.TLabel", background=PANEL, foreground=TXT)
    st.configure("PanelMuted.TLabel", background=PANEL, foreground=MUTED, font=("Verdana", 9, "italic"))
    st.configure("Status.TLabel", background=BG, foreground=GOLD, font=("Verdana", 9, "bold"))
    # Onglets type salons Showdown
    st.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(6, 6, 6, 0))
    st.configure("TNotebook.Tab", background=PANEL, foreground=MUTED,
                 padding=(8, 8), borderwidth=1, font=("Verdana", 10, "bold"))
    st.map("TNotebook.Tab",
           background=[("selected", ACCENT), ("active", PANEL2)],
           foreground=[("selected", "white"), ("active", TXT)],
           lightcolor=[("selected", GOLD)])
    # Boutons neutres : panneau clair, survol bleu, presse bleu fonce
    st.configure("TButton", background=PANEL2, foreground=TXT, padding=(12, 7),
                 borderwidth=1, relief="raised", font=("Verdana", 10, "bold"))
    st.map("TButton",
           background=[("pressed", ACCENT_D), ("active", ACCENT), ("disabled", PANEL)],
           foreground=[("pressed", "white"), ("active", "white"), ("disabled", MUTED)],
           bordercolor=[("active", ACCENT_H), ("focus", GOLD)])
    # Bouton primaire bleu (action principale de l'onglet)
    st.configure("Primary.TButton", background=ACCENT, foreground="white",
                 padding=(14, 8), borderwidth=1, relief="raised",
                 font=("Verdana", 10, "bold"))
    st.map("Primary.TButton",
           background=[("pressed", ACCENT_D), ("active", ACCENT_H), ("disabled", PANEL)],
           foreground=[("disabled", MUTED)],
           bordercolor=[("active", GOLD), ("focus", GOLD)])
    # Bouton Battle vert (grosse action, esprit du bouton Battle!)
    st.configure("Battle.TButton", background=GREEN, foreground="white",
                 padding=(16, 10), borderwidth=1, relief="raised",
                 font=("Verdana", 11, "bold"))
    st.map("Battle.TButton",
           background=[("pressed", GREEN_D), ("active", GREEN_H), ("disabled", PANEL)],
           foreground=[("disabled", MUTED)],
           bordercolor=[("active", GOLD), ("focus", GOLD)])
    # Bouton danger rouge (purge, actions irreversibles)
    st.configure("Danger.TButton", background=RED, foreground="white",
                 padding=(12, 7), borderwidth=1, relief="raised",
                 font=("Verdana", 10, "bold"))
    st.map("Danger.TButton",
           background=[("pressed", RED_D), ("active", "#d94a56"), ("disabled", PANEL)],
           foreground=[("disabled", MUTED)],
           bordercolor=[("active", GOLD), ("focus", GOLD)])
    # Champs : fond tres sombre, bordure bleue au focus, selection bleue
    st.configure("TEntry", fieldbackground=FIELD, foreground=TXT,
                 insertcolor=GOLD, padding=6, borderwidth=1,
                 selectbackground=ACCENT, selectforeground="white")
    st.map("TEntry", bordercolor=[("focus", ACCENT_H)])
    st.configure("TCombobox", fieldbackground=FIELD, foreground=TXT,
                 arrowcolor=GOLD, padding=5, borderwidth=1,
                 selectbackground=ACCENT, selectforeground="white")
    st.map("TCombobox",
           fieldbackground=[("readonly", FIELD), ("disabled", PANEL)],
           foreground=[("readonly", TXT), ("disabled", MUTED)],
           bordercolor=[("focus", ACCENT_H), ("active", ACCENT)])
    root.option_add("*TCombobox*Listbox.background", PANEL)
    root.option_add("*TCombobox*Listbox.foreground", TXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
    root.option_add("*TCombobox*Listbox.selectForeground", "white")
    root.option_add("*TCombobox*Listbox.font", ("Verdana", 10))
    st.configure("TCheckbutton", background=BG, foreground=TXT,
                 indicatorbackground=FIELD, indicatorforeground=GOLD)
    st.map("TCheckbutton", background=[("active", BG)],
           indicatorbackground=[("selected", ACCENT)])
    st.configure("TRadiobutton", background=BG, foreground=TXT,
                 indicatorbackground=FIELD, indicatorforeground=GOLD)
    st.map("TRadiobutton", background=[("active", BG)],
           indicatorbackground=[("selected", ACCENT)])
    # Barre de progression verte type barre de PV
    st.configure("Horizontal.TProgressbar", background=GREEN,
                 troughcolor=FIELD, borderwidth=1, lightcolor=GREEN_H,
                 darkcolor=GREEN_D)
    st.configure("Vertical.TScrollbar", background=PANEL2, troughcolor=BG,
                 arrowcolor=MUTED, borderwidth=0)
    st.map("Vertical.TScrollbar", background=[("active", ACCENT), ("pressed", ACCENT_D)])
    st.configure("Horizontal.TScrollbar", background=PANEL2, troughcolor=BG,
                 arrowcolor=MUTED, borderwidth=0)
    st.map("Horizontal.TScrollbar", background=[("active", ACCENT), ("pressed", ACCENT_D)])
    st.configure("TLabelframe", background=PANEL, bordercolor=BORDER, relief="solid")
    st.configure("TLabelframe.Label", background=PANEL, foreground=GOLD,
                 font=("Verdana", 10, "bold"))
    st.configure("Treeview", background=FIELD, fieldbackground=FIELD,
                 foreground=TXT, borderwidth=0, rowheight=22)
    st.configure("Treeview.Heading", background=ACCENT, foreground="white",
                 font=("Verdana", 10, "bold"), relief="flat")
    st.map("Treeview", background=[("selected", ACCENT)],
           foreground=[("selected", "white")])
    st.configure("TSeparator", background=BORDER)
    # Bandeau maison : degrade bleu marine -> bleu, liseres rouge et dore,
    # titre facon ecran d'accueil Showdown. Aucun asset, que du dessin.
    bandeau = tk.Canvas(root, height=92, bg=BG, highlightthickness=0, bd=0)
    bandeau.pack(fill="x", side="top")
    def _dessiner_bandeau(event=None):
        w = max(bandeau.winfo_width(), 640); h = 92
        bandeau.delete("all")
        haut, bas = (16, 26, 48), (38, 84, 138)  # bleu nuit -> bleu Showdown
        for y in range(h - 7):
            t = y / max(h - 8, 1)
            r = int(haut[0] + (bas[0] - haut[0]) * t)
            g = int(haut[1] + (bas[1] - haut[1]) * t)
            b = int(haut[2] + (bas[2] - haut[2]) * t)
            bandeau.create_line(0, y, w, y, fill="#%02x%02x%02x" % (r, g, b))
        bandeau.create_rectangle(0, h - 7, w, h - 3, fill=RED, outline="")
        bandeau.create_rectangle(0, h - 3, w, h, fill=GOLD, outline="")
        bandeau.create_text(w // 2, 34, text="\u2694  POKEMON SHOWDOWN FORGE  \u2694",
                            fill="white", font=("Verdana", 19, "bold"))
        bandeau.create_text(w // 2, 62,
                            text=_banner_text(root,"banner_subtitle"),
                            fill="#cfe0f4", font=("Verdana", 10, "italic"))
        bandeau.create_text(w - 12, 20, anchor="e", text="MAIN \u00b7 SIDE SERVERS",
                            fill=GOLD, font=("Verdana", 8, "bold"))
        bandeau.create_text(w // 2, 79,
                            text=_banner_text(root,"banner_disclaimer"),
                            fill="#8fa5c2", font=("Verdana", 7, "italic"))
    bandeau._redraw = _dessiner_bandeau
    root._bandeau = bandeau
    bandeau.bind("<Configure>", _dessiner_bandeau)
    bandeau.after(50, _dessiner_bandeau)
    return bandeau


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pokemon Showdown Forge")
        self.geometry("1280x800")
        appliquer_theme_showdown(self)
        barre_serveur = ttk.Frame(self); barre_serveur.pack(fill="x")
        ttk.Label(barre_serveur, text="Serveur :").pack(side="left")
        self.barre_serveur = barre_serveur
        self.server_box = ttk.Combobox(barre_serveur, width=24)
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
                    statut = _tr(self,"servers_status",count=len(self.serveurs),time=quand)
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
        actualiser_serveurs()
        # Battle-format filter: official list checked at startup + every 15 min
        barre_format = ttk.Frame(self); barre_format.pack(fill="x")
        ttk.Label(barre_format, text="Format de combat :").pack(side="left")
        self.barre_format = barre_format
        self.format_box = ttk.Combobox(barre_format, width=24)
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
                    statut = _tr(self,"formats_status",count=len(self.formats),time=quand)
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
        self.after(15 * 60 * 1000, boucle_auto_formats)
        actualiser_formats()
        nb = ttk.Notebook(self); nb.pack(fill="both", expand=True)
        self.onglet_joueurs(nb); self.onglet_tableau_bord(nb); self.onglet_tournoi(nb); self.onglet_replays(nb); self.onglet_meta(nb)
        self.onglet_paste(nb); self.onglet_analyseur(nb); self.onglet_calc(nb); self.onglet_meta_tools(nb); self.onglet_serveur(nb); self.onglet_outils(nb)
        self.installer_selecteur_langue(nb)
        # First launch: guided setup (language, server, first username,
        # first download), shown once and skippable; saved language/server
        # are re-applied on later launches. See first_launch.py.
        try:
            import first_launch
            self.after(400, lambda: first_launch.maybe_show(self, core))
        except Exception:
            pass


    # --- i18n : 8 langues, anglais par defaut, selecteur ---
    def installer_selecteur_langue(self, nb):
        import translations as i18n
        self.i18n = i18n; self.lang = "en"
        barre = getattr(self, "barre_format", None) or ttk.Frame(self)
        if barre.master is self and not barre.winfo_ismapped():
            barre.pack(fill="x", side="top", before=nb)
        self.lang_label = ttk.Label(barre, text=i18n.t("language", "en"))
        self.lang_label.pack(side="right", padx=4)
        self.lang_box = ttk.Combobox(barre, state="readonly", width=12,
            values=[i18n.LANG_NAMES[c] for c in i18n.LANGS])
        self.lang_box.set(i18n.LANG_NAMES["en"]); self.lang_box.pack(side="right")
        self.lang_box.bind("<<ComboboxSelected>>", lambda e: self.changer_langue(
            i18n.LANGS[[i18n.LANG_NAMES[c] for c in i18n.LANGS].index(self.lang_box.get())]))
        # Update check lives in the top bar too (not buried in "More").
        def _maj_haut():
            def run():
                try:
                    import update_check
                    res = update_check.check_for_update()
                    self.after(0, lambda: self.server_status.configure(
                        text=update_check.describe(res)))
                except Exception as e:
                    self.after(0, lambda: self.server_status.configure(text=str(e)[:120]))
            threading.Thread(target=run, daemon=True).start()
        ttk.Button(barre, text="Mises à jour", command=_maj_haut).pack(side="right", padx=4)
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
        self._tab_keys = ["players_bank","dashboard_tab","tournament_tab","local_replays","ladders_usage","team_paste","battle_analyzer_tab","damage_speed","meta_tools_tab","my_server_tab","tools"]
        self.changer_langue("en")
    def changer_langue(self, lang):
        self.lang = lang; self._lang = lang
        try: self.title(self.i18n.t("window_title", lang))
        except Exception: pass
        try: self._bandeau._redraw()
        except Exception: pass
        for w, k in getattr(self, "_refs", []):
            try: w.configure(text=self.i18n.t(k, lang))
            except Exception: pass
        for i, k in enumerate(getattr(self, "_tab_keys", [])):
            try: self._nb.tab(i, text=self.i18n.t(k, lang))
            except Exception: pass
        self.lang_label.configure(text=self.i18n.t("language", lang))
        # The "all formats" entry is a translated label, not a format id:
        # follow the language instead of staying in the previous one.
        try:
            if self.format_box.get() in [self.i18n.t("all_formats", c)
                                          for c in self.i18n.LANGS] + \
                    ["Tous les formats de combat"]:
                self.format_box.set(self.i18n.t("all_formats", lang))
        except Exception:
            pass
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
        # Result area is packed at the BOTTOM and bounded: every control
        # packed afterwards stays visible above it, even at 1024x700.
        z = scrolledtext.ScrolledText(parent, wrap="word", height=12,
            font=("Monospace", 10), bg="#0f1219", fg="#d7e3f4",
            insertbackground="#d7e3f4", relief="flat")
        z.pack(side="bottom", fill="both", expand=True); return z

    def afficher(self, zone, obj):
        zone.delete("1.0", "end")
        if isinstance(obj, str):
            texte = obj
        else:
            def sans_null(x):
                if isinstance(x, dict):
                    return {k: sans_null(v) for k, v in x.items() if v is not None}
                if isinstance(x, list):
                    return [sans_null(v) for v in x]
                return x
            propre = sans_null(obj)
            lignes = []
            def resume(x, prefixe=""):
                if isinstance(x, dict):
                    for k, v in list(x.items())[:24]:
                        if isinstance(v, (dict, list)):
                            lignes.append(f"{prefixe}{k} : {len(v)} élément(s)")
                        else:
                            lignes.append(f"{prefixe}{k} : {v}")
                elif isinstance(x, list):
                    for v in x[:24]:
                        lignes.append(f"{prefixe}- {v if not isinstance(v,(dict,list)) else json.dumps(v, ensure_ascii=False)[:160]}")
                    if len(x) > 24:
                        lignes.append(f"{prefixe}… ({len(x)} au total)")
                else:
                    lignes.append(f"{prefixe}{x}")
            resume(propre)
            texte = "\n".join(lignes) + "\n\n— Détails (JSON) —\n" + \
                json.dumps(propre, ensure_ascii=False, indent=1)
        try:
            import translations as _i18n
            texte = _i18n.translate_output(texte, getattr(self, "lang", "en"))
        except Exception: pass
        zone.insert("end", texte)

    def lancer(self, zone, fn):
        self.afficher(zone, _tr(self,"working"))
        def run():
            try: res = fn()
            except Exception as e: res = _tr(self,"obstacle",error=e)
            self.after(0, lambda: self.afficher(zone, res))
        threading.Thread(target=run, daemon=True).start()

    def onglet_joueurs(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Joueurs")
        ttk.Label(f, text="1 · Chercher un joueur").pack(anchor="w")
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
        ttk.Button(finder, text="Replay Finder (filtre Pokémon / move)", style="Primary.TButton",
                   command=lambda: self.lancer(z, lambda: core.rechercher_replays(user=self.pseudo.get().strip() or None, formatid=self.format_choisi(), pokemon=self.finder_pokemon.get().strip() or None, move=self.finder_move.get().strip() or None, maximum=20))).pack(side="left")
        # Collector choice: ALL public rooms in one run (default), or one
        # precise room picked from the refreshed public-room list.
        ttk.Label(f, text="2 · Collecter des pseudos").pack(anchor="w", before=z)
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
            self.afficher(z, _tr(self,"working"))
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
                    self.after(0, lambda: self.afficher(z, _tr(self,"obstacle",error=e)))
            threading.Thread(target=run, daemon=True).start()
        ttk.Button(ligne_collecte, text="Actualiser la liste des salons",
                   command=actualiser_salons).pack(side="left", padx=(6, 0))
        ttk.Button(ligne_collecte, text="Collecter les pseudos", style="Primary.TButton",
                   command=lambda: self.lancer(z, lambda: core.collecter_pseudos_serveur(self.serveur_choisi(), self.collect_selection))).pack(side="left", padx=(6, 0))
        ttk.Label(collecte, text="Par défaut : tous les salons publics en une fois. Actualisez la liste, puis choisissez un salon précis si vous préférez.").pack(anchor="w", pady=(2, 6))
        # Manual entry: one username, several comma-separated, or one per line.
        # The French texts below are translation keys (see translations.py).
        ttk.Label(f, text="3 · Ma liste").pack(anchor="w", before=z)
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

    def onglet_tableau_bord(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Mon tableau de bord")
        haut = ttk.Frame(f); haut.pack(fill="x")
        ttk.Label(haut, text="Pseudo :").pack(side="left")
        self.dashboard_pseudo = ttk.Entry(haut, width=28); self.dashboard_pseudo.pack(side="left")
        z = self.zone(f)
        ttk.Button(haut, text="Construire mon tableau de bord (replays publics)", style="Primary.TButton",
                   command=lambda: self.lancer(z, lambda: core.tableau_de_bord_personnel(self.dashboard_pseudo.get().strip()))).pack(side="left", padx=(6, 0))
        ttk.Label(f, text="Vos replays, rating par format, adversaires fréquents, Pokémon qui performent et erreurs récurrentes — un coach, pas juste une archive.").pack(anchor="w", before=z)
        compte = ttk.Frame(f); compte.pack(fill="x", pady=(6, 0), before=z)
        def connexion_rapide():
            # Doctrine ROADMAP: Forge never asks for, stores or relays a
            # Showdown password. Quick-connect opens the chosen server's
            # own official page; the password is typed there only.
            import webbrowser
            url = core.url_serveur(self.serveur_choisi())
            webbrowser.open(url)
            self.afficher(z, _tr(self, "quick_connect_opened", url=url))
        ttk.Button(compte, text=_tr(self, "quick_connect_button"),
                   style="Battle.TButton", command=connexion_rapide).pack(side="left")
        ttk.Label(f, text=_tr(self, "quick_connect_hint")).pack(anchor="w", before=z)

    def onglet_tournoi(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Tournoi en direct")
        haut = ttk.Frame(f); haut.pack(fill="x")
        ttk.Label(haut, text="Joueurs suivis (séparés par des virgules) :").pack(side="left")
        self.followed_players = ttk.Entry(haut, width=42); self.followed_players.pack(side="left")
        z = self.zone(f)
        self._tournament_proc = None
        def start():
            import pathlib as _pl
            script = _pl.Path(__file__).resolve().parent / "tournament_live.mjs"
            followed = self.followed_players.get().strip()
            gestionnaire = core.GestionnaireTournoi([x.strip() for x in followed.split(",") if x.strip()])
            self._tournament_proc = subprocess.Popen(
                [core.trouver_node(), str(script), "--followed", followed, "--max-battles", "6", "--seconds", "3600", "--server", self.serveur_choisi()],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            self.afficher(z, _tr(self,"tournament_searching"))
            def reader():
                for ligne in self._tournament_proc.stdout:
                    try: evt = json.loads(ligne)
                    except Exception: continue
                    if evt.get("type") == "alerte_joueur_suivi":
                        self.after(0, lambda e=evt: self.afficher(z, e.get("message", "")))
                    elif evt.get("type") == "battle_line":
                        for out in gestionnaire.feed(evt.get("room"), evt.get("line", "")):
                            if out["type"] == "alerte_joueur_suivi":
                                self.after(0, lambda o=out: self.afficher(z, o["message"]))
                            elif out["type"] == "combat_termine":
                                self.after(0, lambda o=out: self.afficher(z, o["resume_automatique"]))
                            elif out["type"] == "tour":
                                etat = gestionnaire.etat()
                                resume = "\n\n".join(
                                    f"{room}\n{snap['resume_usager_moyen']}"
                                    for room, snap in list(etat["en_cours"].items())[:6])
                                if resume:
                                    self.after(0, lambda r=resume: self.afficher(z, r))
                    elif evt.get("type") in ("battles", "status"):
                        self.after(0, lambda e=evt: self.afficher(z, e))
            threading.Thread(target=reader, daemon=True).start()
        def stop():
            if self._tournament_proc:
                self._tournament_proc.terminate(); self._tournament_proc = None
                self.afficher(z, _tr(self,"tournament_stopped"))
        ttk.Button(haut, text="🔴 Suivre les combats en direct", style="Battle.TButton", command=start).pack(side="left", padx=(6, 0))
        ttk.Button(haut, text="Arrêter", command=stop).pack(side="left", padx=(6, 0))
        ttk.Label(f, text="Plusieurs combats publics en même temps (invité lecture seule, aucun compte). Alerte quand un joueur suivi entre en combat ; résumé automatique en langage clair à la fin de chaque combat.").pack(anchor="w", before=z)

    def onglet_replays(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Replays locaux / Entraînement")
        z = self.zone(f)
        barre_plafond = ttk.Frame(f); barre_plafond.pack(fill="x")
        ttk.Label(barre_plafond, text="Plafond de fichiers analysés :").pack(side="left")
        self.replay_cap = ttk.Entry(barre_plafond, width=8)
        self.replay_cap.insert(0, "500"); self.replay_cap.pack(side="left", padx=(4, 8))
        ttk.Label(barre_plafond, text=f"Dossier de données (stable) : {core.DATA_DIR}").pack(side="left")
        def _plafond():
            try: return max(1, int(self.replay_cap.get()))
            except Exception: return 500
        ttk.Button(f, text="Analyser les replays locaux (espèces, moves, leads, vainqueurs)",
                   command=lambda: self.lancer(z, lambda: core.analyser_replays_locaux(maximum=_plafond()))).pack(anchor="w")
        ttk.Label(f, text="Votre liste (vide au départ) : data/usernames.txt — collectez-la avec le collecteur ci-dessus.").pack(anchor="w")
        prog = ttk.Progressbar(f, mode="determinate"); prog.pack(fill="x", pady=4)
        def verifier_tous(file_format="log"):
            import datetime, pathlib
            tele = pathlib.Path.home() / "Téléchargements"
            if not tele.exists(): tele = pathlib.Path.home() / "Downloads"
            dest = filedialog.asksaveasfilename(
                title=_tr(self,"save_zip_title"), initialdir=str(tele),
                initialfile=f"replays-{'html-' if file_format=='html' else ''}{datetime.date.today().isoformat()}.zip",
                defaultextension=".zip", filetypes=[("Zip", "*.zip")])
            if not dest:  # annulation = aucun telechargement, aucun ZIP
                import translations as _i18n
                self.afficher(z, _i18n.t("zip_cancelled", getattr(self, "lang", "en"))); return
            src = pathlib.Path(__file__).resolve().parent
            users_file = src.parent / "data" / "usernames.txt"
            def run():
                proc = subprocess.Popen(
                    [sys.executable, str(src / "ps_replay_downloader.py"), "--verify-all",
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
                        if evt.get("phase") in ("termine", "reprise"):
                            self.after(0, lambda e=evt: self.afficher(z, e))
                    except Exception: pass
                proc.wait()
            self.afficher(z, _tr(self,"verifying_all",dest=dest))
            threading.Thread(target=run, daemon=True).start()
        ttk.Button(f, text="Vérifier TOUS les pseudos → ZIP (destination au choix ; annuler = aucun téléchargement)", style="Primary.TButton",
                   command=verifier_tous).pack(anchor="w")
        ttk.Button(f, text="⬇ Télécharger automatiquement TOUS les replays de TOUS les pseudos (HTML par combat, dédoublonnés) → ZIP", style="Battle.TButton",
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
        profond = ttk.Frame(f); profond.pack(fill="x", pady=(6, 0))
        ttk.Label(profond, text="Pseudo :").pack(side="left")
        self.deep_pseudo = ttk.Entry(profond, width=24); self.deep_pseudo.pack(side="left")
        ttk.Button(profond, text="Analyse profonde des replays locaux",
                   command=lambda: self.lancer(z, lambda: __import__("meta_tools").analyse_profonde_interface(
                       self.deep_pseudo.get().strip(), None, maximum=_plafond()))).pack(side="left", padx=(6, 0))
        ttk.Label(f, text="Téléchargement interrompu ? Relancez-le : un point de reprise visible (download-resume-state.json) reprend où ça s’était arrêté — pseudos déjà vérifiés sautés, replays déjà sur le disque jamais re-téléchargés.").pack(anchor="w", pady=(6, 0))
        ttk.Button(f, text="⚠ Purger TOUS les replays locaux…", style="Danger.TButton",
                   command=purger_tous).pack(anchor="w", pady=(8, 0))

    def onglet_meta(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Ladders / Usage Smogon")
        haut = ttk.Frame(f); haut.pack(fill="x")
        ttk.Label(haut, text="Format :").pack(side="left")
        self.fmt = ttk.Entry(haut, width=22); self.fmt.insert(0, "gen9ou"); self.fmt.pack(side="left")
        ttk.Label(haut, text="Mois usage :").pack(side="left")
        self.mois = ttk.Entry(haut, width=10); self.mois.insert(0, core.mois_usage_defaut()); self.mois.pack(side="left")
        z = self.zone(f)
        ttk.Button(haut, text="Top ladder", command=lambda: self.lancer(z, lambda: core.ladder(self.fmt.get().strip()))).pack(side="left")
        ttk.Button(haut, text="Usage top", command=lambda: self.lancer(z, lambda: core.usage_top(self.mois.get().strip(), self.fmt.get().strip()))).pack(side="left")
        ttk.Button(haut, text="Instantané journal ladder", command=lambda: self.lancer(z, lambda: core.journal_ladder(self.fmt.get().strip()))).pack(side="left")

    def onglet_paste(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Équipe / Paste")
        # Format d'analyse : détection automatique par défaut, forçage
        # manuel Champions / non-Champions (le format retenu est affiché
        # en tête du résultat).
        barre_fmt = ttk.Frame(f); barre_fmt.pack(fill="x")
        ttk.Label(barre_fmt, text="Format de l'équipe :").pack(side="left")
        self.paste_format = ttk.Combobox(
            barre_fmt, state="readonly", width=34,
            values=["Auto (détection)", "Pokémon Champions BSS Reg M-D",
                    "Classique Gen 9 (non-Champions)"])
        self.paste_format.current(0); self.paste_format.pack(side="left", padx=(4, 0))
        entree = scrolledtext.ScrolledText(f, height=8, font=("Monospace", 10), bg="#0f1219", fg="#d7e3f4", insertbackground="#d7e3f4", relief="flat"); entree.pack(fill="x")
        z = self.zone(f)
        def _format_choisi():
            v = self.paste_format.get()
            return ("champions" if v.startswith("Pokémon Champions")
                    else "classique" if v.startswith("Classique") else "auto")
        ttk.Button(f, text="Analyser l'équipe (forces, failles, suggestions)", style="Primary.TButton",
                   command=lambda: self.lancer(z, lambda: core.analyser_paste(entree.get("1.0", "end"), format=_format_choisi()).get("resume", ""))).pack(anchor="w")
        # Générateur de teams : aléatoire en un clic, ou critères imposés.
        gen = ttk.LabelFrame(f, text="Générer une team (tous les formats du main, légale et notée par l'analyseur)")
        gen.pack(fill="x", pady=(6, 0))
        ligne1 = ttk.Frame(gen); ligne1.pack(fill="x")
        ttk.Label(ligne1, text="Format :").pack(side="left")
        self.gen_recherche = ttk.Entry(ligne1, width=16)
        self.gen_recherche.pack(side="left", padx=(4, 4))
        self.gen_format = ttk.Combobox(ligne1, state="readonly", width=44,
                                       values=["Pokémon Champions BSS Reg M-D"])
        self.gen_format.current(0); self.gen_format.pack(side="left", padx=(0, 8))
        self._gen_formats = {}  # libellé -> id
        self._gen_formats_liste = []
        def _remplir_formats(filtre=""):
            filtre = filtre.strip().lower()
            valeurs = []
            self._gen_formats = {}
            for fmt in self._gen_formats_liste:
                libelle = "[%s] %s" % (fmt.get("section", ""), fmt["nom"])
                if fmt.get("type") == "random":
                    libelle += " (aléatoire — pas de team à générer)"
                elif fmt.get("type") == "exclu":
                    libelle += " (non couvert : " + fmt.get("raison", "") + ")"
                if filtre and filtre not in libelle.lower() and \
                        filtre not in fmt["id"]:
                    continue
                valeurs.append(libelle)
                self._gen_formats[libelle] = fmt["id"]
            if valeurs:
                actuel = self.gen_format.get()
                self.gen_format["values"] = valeurs
                if actuel in valeurs:
                    self.gen_format.set(actuel)
                else:
                    defaut = next((v for v in valeurs
                                   if self._gen_formats[v] ==
                                   "gen9championsbssregmd"), valeurs[0])
                    self.gen_format.set(defaut)
        self._remplir_formats_gen = _remplir_formats
        self.gen_recherche.bind(
            "<KeyRelease>",
            lambda e: _remplir_formats(self.gen_recherche.get()))
        def _charger_formats():
            res = core.lister_formats_generateur()
            self._gen_formats_liste = res.get("formats", [])
            self.after(0, lambda: _remplir_formats(
                self.gen_recherche.get()))
        threading.Thread(target=_charger_formats, daemon=True).start()
        ttk.Label(ligne1, text="Archétype :").pack(side="left")
        self.gen_arch = ttk.Combobox(
            ligne1, state="readonly", width=14,
            values=["aleatoire", "balance", "offense", "stall", "pluie",
                    "soleil", "sable"])
        self.gen_arch.current(0); self.gen_arch.pack(side="left", padx=(4, 8))
        ttk.Label(ligne1, text="Méga :").pack(side="left")
        self.gen_mega = ttk.Combobox(
            ligne1, state="readonly", width=16,
            values=["auto", "requise", "interdite"])
        self.gen_mega.current(0); self.gen_mega.pack(side="left", padx=(4, 0))
        ligne2 = ttk.Frame(gen); ligne2.pack(fill="x", pady=(4, 0))
        ttk.Label(ligne2, text="À inclure (virgules) :").pack(side="left")
        self.gen_inclure = ttk.Entry(ligne2, width=24); self.gen_inclure.pack(side="left", padx=(4, 8))
        ttk.Label(ligne2, text="À exclure :").pack(side="left")
        self.gen_exclure = ttk.Entry(ligne2, width=24); self.gen_exclure.pack(side="left", padx=(4, 8))
        ttk.Label(ligne2, text="Types exclus :").pack(side="left")
        self.gen_types = ttk.Entry(ligne2, width=18); self.gen_types.pack(side="left", padx=(4, 0))
        def _generer():
            def travail():
                fmt = self._gen_formats.get(self.gen_format.get(),
                                            "champions")
                liste = lambda champ: [x.strip() for x in
                                       champ.get().split(",") if x.strip()]
                res = core.generer_team(
                    format=fmt, archetype=self.gen_arch.get(),
                    inclure=liste(self.gen_inclure),
                    exclure_especes=liste(self.gen_exclure),
                    exclure_types=liste(self.gen_types),
                    mega=self.gen_mega.get())
                if res.get("paste"):
                    self.after(0, lambda: (
                        entree.delete("1.0", "end"),
                        entree.insert("1.0", res["paste"])))
                return res.get("resume", "")
            self.lancer(z, travail)
        ttk.Button(gen, text="🎲 Générer une team", style="Primary.TButton",
                   command=_generer).pack(anchor="w", pady=(4, 2))
        # Extraction des teams depuis un replay (HTML téléversé ou URL).
        # Un replay ne contient pas les sets complets (sauf team sheet
        # ouverte) : connu vs inféré est affiché, jamais mélangé.
        ext = ttk.LabelFrame(
            f, text="Extraire les teams d'un replay (connu vs inféré, complétion guidée)")
        ext.pack(fill="x", pady=(6, 0))
        ligne_ext = ttk.Frame(ext); ligne_ext.pack(fill="x")
        self.ext_contenu = [""]
        self.ext_analyse = [None]
        def _charger_replay():
            chemin = filedialog.askopenfilename(
                title="Replay HTML Showdown",
                filetypes=[("Replay HTML", "*.html *.htm"),
                           ("Log brut", "*.log *.txt"), ("Tous", "*.*")])
            if not chemin:
                return
            def travail():
                with open(chemin, encoding="utf-8", errors="replace") as fh:
                    self.ext_contenu[0] = fh.read()
                res = core.analyser_replay_teams(self.ext_contenu[0])
                self.ext_analyse[0] = res
                return _resume_extraction(res)
            self.lancer(z, travail)
        def _resume_extraction(res):
            if res.get("erreur"):
                return res.get("resume", res["erreur"])
            lignes = ["Replay : " + (res.get("formatNom") or "format ?") +
                      " — " + str(res.get("tours", 0)) + " tours" +
                      (" — team sheet ouverte (sets complets)"
                       if res.get("openTeamSheet") else
                       " — pas de team sheet : sets partiels seulement")]
            for camp in ("p1", "p2"):
                j = res["joueurs"][camp]
                lignes.append(camp + " " + (j.get("nom") or "") +
                              (" (vainqueur)" if j.get("gagne") else "") +
                              " : " + ", ".join(
                                  m["espece"] for m in j["team"]))
            lignes.append("Choisis la team, le rôle/style de complétion "
                          "par Pokémon ci-dessous, puis exporte en TXT "
                          "(emplacement confirmé avant écriture).")
            self.after(0, _construire_choix_roles)
            return "\n".join(lignes)
        ttk.Button(ligne_ext, text="Téléverser un replay HTML…",
                   command=_charger_replay).pack(side="left")
        ttk.Label(ligne_ext, text="ou URL :").pack(side="left", padx=(8, 2))
        self.ext_url = ttk.Entry(ligne_ext, width=34)
        self.ext_url.pack(side="left")
        def _charger_url():
            url = self.ext_url.get().strip()
            if not url:
                return
            def travail():
                import urllib.request
                log_url = url.split("?")[0].rstrip("/")
                if not log_url.endswith(".log"):
                    log_url += ".log"
                with urllib.request.urlopen(log_url, timeout=20) as rep:
                    self.ext_contenu[0] = rep.read().decode(
                        "utf-8", "replace")
                res = core.analyser_replay_teams(self.ext_contenu[0])
                self.ext_analyse[0] = res
                return _resume_extraction(res)
            self.lancer(z, travail)
        ttk.Button(ligne_ext, text="Charger l'URL",
                   command=_charger_url).pack(side="left", padx=(4, 0))
        ligne_camp = ttk.Frame(ext); ligne_camp.pack(fill="x", pady=(4, 0))
        ttk.Label(ligne_camp, text="Team :").pack(side="left")
        self.ext_camp = ttk.Combobox(
            ligne_camp, state="readonly", width=18,
            values=["p1", "p2", "les deux"])
        self.ext_camp.current(0); self.ext_camp.pack(side="left", padx=(4, 8))
        self.ext_roles_frame = ttk.Frame(ext)
        self.ext_roles_frame.pack(fill="x", pady=(4, 0))
        self.ext_choix = []
        def _construire_choix_roles():
            for enfant in self.ext_roles_frame.winfo_children():
                enfant.destroy()
            self.ext_choix = []
            res = self.ext_analyse[0]
            if not res or res.get("erreur"):
                return
            camp = "p2" if self.ext_camp.get() == "p2" else "p1"
            for i, mon in enumerate(res["joueurs"][camp]["team"]):
                ligne = ttk.Frame(self.ext_roles_frame)
                ligne.pack(fill="x")
                ttk.Label(ligne, text=mon["espece"], width=22).pack(
                    side="left")
                role = ttk.Combobox(
                    ligne, state="readonly", width=12,
                    values=["auto", "sweeper", "wall", "support",
                            "pivot", "breaker", "speed"])
                role.current(0); role.pack(side="left", padx=(2, 4))
                style = ttk.Combobox(
                    ligne, state="readonly", width=12,
                    values=["auto", "offensif", "defensif", "vitesse"])
                style.current(0); style.pack(side="left")
                self.ext_choix.append((role, style))
        self.ext_camp.bind("<<ComboboxSelected>>",
                           lambda e: _construire_choix_roles())
        def _extraire(exporter):
            if not self.ext_contenu[0]:
                self.afficher(z, "Charge d'abord un replay HTML ou une URL.")
                return
            camp = {"p1": "p1", "p2": "p2"}.get(self.ext_camp.get(), "both")
            choix = {str(i): {"role": r.get(), "style": st.get()}
                     for i, (r, st) in enumerate(self.ext_choix)}
            def travail():
                res = core.extraire_team_replay(self.ext_contenu[0], camp,
                                                choix)
                if res.get("erreur"):
                    return res.get("resume", res["erreur"])
                equipes = res.get("equipes", {})
                if exporter:
                    def _ecrire():
                        for c, eq in equipes.items():
                            nom = "team-%s-%s.txt" % (
                                res["analyse"].get("formatId") or "replay", c)
                            chemin = filedialog.asksaveasfilename(
                                title="Enregistrer la team " + c + " (TXT)",
                                initialfile=nom,
                                filetypes=[("Texte", "*.txt")])
                            if not chemin:
                                self.afficher(
                                    z, "Export annulé : rien n'a été écrit.")
                                return
                            with open(chemin, "w", encoding="utf-8") as fh:
                                fh.write(eq["txt"])
                        self.afficher(
                            z, "Team(s) exportée(s) en TXT à "
                               "l'emplacement confirmé.")
                    self.after(0, _ecrire)
                    return "Extraction faite : confirme l'emplacement " \
                           "d'enregistrement."
                premier = next(iter(equipes.values()), {})
                if premier.get("paste"):
                    self.after(0, lambda: (
                        entree.delete("1.0", "end"),
                        entree.insert("1.0", premier["paste"])))
                return premier.get("txt", "")
            self.lancer(z, travail)
        ligne_btn = ttk.Frame(ext); ligne_btn.pack(fill="x", pady=(4, 2))
        ttk.Button(ligne_btn, text="Compléter et afficher",
                   command=lambda: _extraire(False)).pack(side="left")
        ttk.Button(ligne_btn, text="Exporter en TXT…",
                   style="Primary.TButton",
                   command=lambda: _extraire(True)).pack(
                       side="left", padx=(6, 0))
        vault = ttk.Frame(f); vault.pack(fill="x")
        ttk.Label(vault, text="Coffre d’équipes (sauvegarde locale) :").pack(side="left")
        self.vault_name = ttk.Entry(vault, width=24); self.vault_name.pack(side="left")
        def enregistrer_equipe():
            nom = self.vault_name.get().strip()
            paste = entree.get("1.0", "end")
            def travail():
                res = core.coffre_equipes("save", nom, paste)
                if res.get("conflit"):
                    # Never overwrite silently: ask on the UI thread, and
                    # only then retry with confirmation (old version kept
                    # as a timestamped .bak by the core).
                    reponse = {}
                    def demander():
                        reponse["ok"] = messagebox.askyesno(
                            "Équipe déjà au coffre",
                            res["message"] + "\n\nRemplacer ?",
                            icon="warning", default="no")
                    self.after(0, demander)
                    import time as _t
                    for _ in range(600):
                        if "ok" in reponse: break
                        _t.sleep(0.1)
                    if not reponse.get("ok"):
                        return "Enregistrement annulé : rien n'a été écrasé."
                    res = core.coffre_equipes("save", nom, paste, confirmer=True)
                return res
            self.lancer(z, travail)
        ttk.Button(vault, text="Enregistrer l'équipe",
                   command=enregistrer_equipe).pack(side="left")
        ttk.Button(vault, text="Lister mes équipes", command=lambda: self.lancer(z, lambda: core.coffre_equipes())).pack(side="left")
        ttk.Button(vault, text="Page de partage d'équipe (HTML)",
                   command=lambda: self.lancer(z, lambda: __import__("meta_tools").team_share_html(entree.get("1.0", "end")))).pack(side="left", padx=(6, 0))

    def onglet_analyseur(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Analyseur de combat")
        haut = ttk.Frame(f); haut.pack(fill="x")
        ttk.Label(haut, text="ID ou URL de replay public :").pack(side="left")
        self.replay_id = ttk.Entry(haut, width=42); self.replay_id.pack(side="left")
        z = self.zone(f)
        entree = scrolledtext.ScrolledText(f, height=7, font=("Monospace", 10), bg="#0f1219", fg="#d7e3f4", insertbackground="#d7e3f4", relief="flat"); entree.pack(fill="x", before=z)
        ttk.Label(f, text="…ou collez un log, un HTML de replay, ou un paste d’équipe ci-dessus.").pack(anchor="w", before=z)
        def analyser():
            rid = self.replay_id.get().strip()
            texte = entree.get("1.0", "end").strip()
            self.lancer(z, lambda: core.analyser_combat(texte=texte or None, replay_id=rid or None))
        ttk.Button(haut, text="Analyser le combat (niveau, équipe mieux bâtie, forces/faiblesses)", style="Primary.TButton", command=analyser).pack(side="left", padx=(6, 0))
        ttk.Button(haut, text="Rejouer tour par tour (temps réel, langage clair)",
                   command=lambda: self.lancer(z, lambda: core.analyser_temps_reel(
                       texte=entree.get("1.0", "end").strip() or None,
                       replay_id=self.replay_id.get().strip() or None)["resume_usager_moyen"])).pack(side="left", padx=(6, 0))
        ttk.Button(haut, text="Probabilités / hax de ce replay",
                   command=lambda: self.lancer(z, lambda: __import__("meta_tools").probabilites(
                       texte=entree.get("1.0", "end").strip() or None,
                       replay_id=self.replay_id.get().strip() or None))).pack(side="left", padx=(6, 0))
        live = ttk.Frame(f); live.pack(fill="x", before=z)
        ttk.Label(live, text="Combat EN DIRECT (salle publique battle-...) :").pack(side="left")
        self.live_room = ttk.Entry(live, width=34); self.live_room.pack(side="left")
        self._live_proc = None
        def live_start():
            room = self.live_room.get().strip()
            if not room.startswith("battle-"):
                self.afficher(z, _tr(self,"live_invalid")); return
            import pathlib as _pl
            script = _pl.Path(__file__).resolve().parent / "live_battle.mjs"
            self._live_proc = subprocess.Popen([core.trouver_node(), str(script), room, "1800", "--server", self.serveur_choisi()],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            rt = core.AnalyseurTempsReel()
            self.afficher(z, _tr(self,"live_waiting",room=room))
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
                self.afficher(z, _tr(self,"live_stopped"))
        ttk.Button(live, text="🔴 Démarrer l’analyse en direct", style="Battle.TButton", command=live_start).pack(side="left", padx=(6, 0))
        ttk.Button(live, text="Arrêter", command=live_stop).pack(side="left", padx=(6, 0))
        ttk.Label(f, text="En direct : spectateur lecture seule, aucun compte. Résumé clair à chaque tour : qui mène, pourquoi, quoi surveiller.").pack(anchor="w", before=z)


    def onglet_calc(self, nb):
        # Calculateur complet (@smogon/calc) : talents des deux côtés
        # (Guts/Cran inclus), objets, statuts, météo, terrains, écrans,
        # téracristal, boosts, critique, doubles. Défaut = exemple Guts
        # brûlé, pour voir tout de suite que le talent est pris en compte.
        f = ttk.Frame(nb); nb.add(f, text="Damage Calc / Vitesse")
        z = self.zone(f)
        natures = ["", "Adamant", "Bold", "Brave", "Calm", "Careful",
                   "Hasty", "Impish", "Jolly", "Lax", "Lonely", "Mild",
                   "Modest", "Naive", "Naughty", "Quiet", "Rash", "Relaxed",
                   "Sassy", "Serious", "Timid"]
        statuts = ["", "brn", "par", "psn", "tox", "slp", "frz"]
        teras = ["", "Normal", "Fire", "Water", "Electric", "Grass", "Ice",
                 "Fighting", "Poison", "Ground", "Flying", "Psychic", "Bug",
                 "Rock", "Ghost", "Dragon", "Dark", "Steel", "Fairy",
                 "Stellar"]
        def panneau(parent, titre, defauts):
            cadre = ttk.LabelFrame(parent, text=titre); cadre.pack(side="left", fill="both", expand=True, padx=4)
            champs = {}
            lignes = [(_tr(self, "calc_species"), "species", None),
                      (_tr(self, "calc_ability"), "ability", None),
                      (_tr(self, "calc_item"), "item", None),
                      (_tr(self, "calc_nature"), "nature", natures),
                      (_tr(self, "calc_level"), "level", None),
                      (_tr(self, "calc_status"), "status", statuts),
                      (_tr(self, "calc_tera"), "teraType", teras),
                      (_tr(self, "calc_curhp"), "curHPPercent", None)]
            for i, (label, cle, valeurs) in enumerate(lignes):
                ttk.Label(cadre, text=label + " :").grid(row=i, column=0, sticky="e", padx=2, pady=1)
                if valeurs is not None:
                    w = ttk.Combobox(cadre, values=valeurs, width=16)
                else:
                    w = ttk.Entry(cadre, width=18)
                w.insert(0, str(defauts.get(cle, "")))
                w.grid(row=i, column=1, sticky="w", padx=2, pady=1)
                champs[cle] = w
            r = len(lignes)
            ttk.Label(cadre, text="EVs HP/Atk/Def/SpA/SpD/Spe :").grid(row=r, column=0, sticky="e", padx=2)
            ev_frame = ttk.Frame(cadre); ev_frame.grid(row=r, column=1, sticky="w")
            champs["evs"] = {}
            for stat in ("hp", "atk", "def", "spa", "spd", "spe"):
                e = ttk.Entry(ev_frame, width=4)
                e.insert(0, str(defauts.get("evs", {}).get(stat, 0)))
                e.pack(side="left", padx=1); champs["evs"][stat] = e
            ttk.Label(cadre, text="Boosts Atk/Def/SpA/SpD/Spe :").grid(row=r + 1, column=0, sticky="e", padx=2)
            bo_frame = ttk.Frame(cadre); bo_frame.grid(row=r + 1, column=1, sticky="w")
            champs["boosts"] = {}
            for stat in ("atk", "def", "spa", "spd", "spe"):
                e = ttk.Entry(bo_frame, width=4); e.insert(0, "0")
                e.pack(side="left", padx=1); champs["boosts"][stat] = e
            return champs
        haut = ttk.Frame(f); haut.pack(fill="x", before=z)
        self.calc_atk = panneau(haut, _tr(self, "calc_attacker"), {
            "species": "Conkeldurr", "ability": "Guts", "item": "Flame Orb",
            "nature": "Adamant", "level": 100, "status": "brn",
            "curHPPercent": 100, "evs": {"atk": 252}})
        self.calc_def = panneau(haut, _tr(self, "calc_defender"), {
            "species": "Toxapex", "ability": "Regenerator",
            "item": "Black Sludge", "nature": "Bold", "level": 100,
            "curHPPercent": 100, "evs": {"hp": 252, "def": 252}})
        # Compatibilité anciens attributs (tests / autres onglets).
        self.atk = self.calc_atk["species"]; self.defn = self.calc_def["species"]
        milieu = ttk.Frame(f); milieu.pack(fill="x", before=z, pady=4)
        ttk.Label(milieu, text=_tr(self, "calc_move") + " :").pack(side="left")
        self.move = ttk.Entry(milieu, width=18); self.move.insert(0, "Drain Punch"); self.move.pack(side="left")
        ttk.Label(milieu, text="Gen :").pack(side="left", padx=(8, 0))
        self.calc_gen = ttk.Combobox(milieu, values=[str(g) for g in range(1, 10)], width=4, state="readonly")
        self.calc_gen.set("9"); self.calc_gen.pack(side="left")
        ttk.Label(milieu, text=_tr(self, "calc_battle") + " :").pack(side="left", padx=(8, 0))
        self.calc_game = ttk.Combobox(milieu, values=["Singles", "Doubles"], width=9, state="readonly")
        self.calc_game.set("Singles"); self.calc_game.pack(side="left")
        ttk.Label(milieu, text=_tr(self, "calc_weather") + " :").pack(side="left", padx=(8, 0))
        self.calc_weather = ttk.Combobox(milieu, values=["", "Sun", "Rain", "Sand", "Snow", "Hail", "Harsh Sunshine", "Heavy Rain", "Strong Winds"], width=15)
        self.calc_weather.pack(side="left")
        ttk.Label(milieu, text=_tr(self, "calc_terrain") + " :").pack(side="left", padx=(8, 0))
        self.calc_terrain = ttk.Combobox(milieu, values=["", "Electric", "Grassy", "Psychic", "Misty"], width=11)
        self.calc_terrain.pack(side="left")
        self.calc_crit = tk.BooleanVar(value=False)
        ttk.Checkbutton(milieu, text=_tr(self, "calc_crit"), variable=self.calc_crit).pack(side="left", padx=6)
        ttk.Label(milieu, text=_tr(self, "calc_hits") + " :").pack(side="left")
        self.calc_hits = ttk.Entry(milieu, width=4); self.calc_hits.pack(side="left")
        bas = ttk.Frame(f); bas.pack(fill="x", before=z)
        self.calc_flags = {}
        for label, cote, flag in [
                ("Reflect (déf.)", "defenderSide", "isReflect"),
                ("Light Screen (déf.)", "defenderSide", "isLightScreen"),
                ("Aurora Veil (déf.)", "defenderSide", "isAuroraVeil"),
                ("Friend Guard (déf.)", "defenderSide", "isFriendGuard"),
                ("Helping Hand (att.)", "attackerSide", "isHelpingHand")]:
            var = tk.BooleanVar(value=False)
            ttk.Checkbutton(bas, text=label, variable=var).pack(side="left", padx=4)
            self.calc_flags[(cote, flag)] = var
        def lire(champs):
            def entier(w, defaut=0):
                try: return int(float(w.get()))
                except Exception: return defaut
            return {"ability": champs["ability"].get().strip(),
                    "item": champs["item"].get().strip(),
                    "nature": champs["nature"].get().strip(),
                    "level": entier(champs["level"], 100),
                    "status": champs["status"].get().strip(),
                    "teraType": champs["teraType"].get().strip(),
                    "curHPPercent": entier(champs["curHPPercent"], 100),
                    "evs": {s: entier(w) for s, w in champs["evs"].items()},
                    "boosts": {s: entier(w) for s, w in champs["boosts"].items()}}
        def calculer():
            field = {"gameType": self.calc_game.get(),
                     "weather": self.calc_weather.get().strip(),
                     "terrain": self.calc_terrain.get().strip(),
                     "attackerSide": {}, "defenderSide": {}}
            for (cote, flag), var in self.calc_flags.items():
                if var.get(): field[cote][flag] = True
            options = {"attacker": lire(self.calc_atk),
                       "defender": lire(self.calc_def),
                       "field": field, "crit": bool(self.calc_crit.get())}
            if self.calc_hits.get().strip():
                try: options["hits"] = int(self.calc_hits.get())
                except Exception: pass
            res = core.damage_calc(self.atk.get(), self.defn.get(),
                                   self.move.get(),
                                   gen=int(self.calc_gen.get()),
                                   options=options)
            return res.get("resume") or res
        ttk.Button(bas, text="Calculer (@smogon/calc)", style="Primary.TButton",
                   command=lambda: self.lancer(z, calculer)).pack(side="left", padx=6)
        ttk.Button(bas, text="Paliers de vitesse", command=lambda: self.lancer(z, core.speed_tiers)).pack(side="left")
        ttk.Label(f, text=_tr(self, "calc_example"),
                  wraplength=900).pack(anchor="w", before=z)

    def onglet_meta_tools(self, nb):
        import meta_tools
        f = ttk.Frame(nb); nb.add(f, text="Meta / Bo3 / MultiCalc")
        haut = ttk.Frame(f); haut.pack(fill="x")
        ttk.Label(haut, text="Pseudo :").pack(side="left")
        self.mt_pseudo = ttk.Entry(haut, width=20); self.mt_pseudo.pack(side="left")
        ttk.Label(haut, text="Format :").pack(side="left")
        self.mt_fmt = ttk.Entry(haut, width=14); self.mt_fmt.insert(0, "gen9ou"); self.mt_fmt.pack(side="left")
        ttk.Label(haut, text="Mois usage :").pack(side="left")
        self.mt_mois = ttk.Entry(haut, width=10); self.mt_mois.insert(0, core.mois_usage_defaut()); self.mt_mois.pack(side="left")
        ttk.Label(haut, text="ID replay :").pack(side="left")
        self.mt_replay = ttk.Entry(haut, width=26); self.mt_replay.pack(side="left")
        entree = scrolledtext.ScrolledText(f, height=5, font=("Monospace", 10), bg="#0f1219", fg="#d7e3f4", insertbackground="#d7e3f4", relief="flat")
        entree.insert("1.0", "Pikachu|Thunderbolt|Charizard, Garchomp, Toxapex")
        entree.pack(fill="x")
        ttk.Label(f, text="MultiCalc : Attaquant|Move|Défenseur1, Défenseur2 — ou collez un paste d’équipe pour la page visuelle.").pack(anchor="w")
        z = self.zone(f)
        barre = ttk.Frame(f); barre.pack(fill="x", before=z)
        ttk.Button(barre, text="Meta explorer (tendances, archétypes, leads, checks)", style="Primary.TButton",
                   command=lambda: self.lancer(z, lambda: meta_tools.meta_explorer(self.mt_mois.get().strip(), self.mt_fmt.get().strip() or "gen9ou"))).pack(side="left")
        ttk.Button(barre, text="Journal Bo3 (sets, paires de leads, winrate)",
                   command=lambda: self.lancer(z, lambda: meta_tools.journal_bo3(self.mt_pseudo.get().strip()))).pack(side="left", padx=(6,0))
        def _mc():
            parts = (entree.get("1.0","end").strip().split("|") + ["",""])[:3]
            return meta_tools.multicalc(parts[0].strip(), parts[1].strip(),
                                        [d.strip() for d in parts[2].split(",") if d.strip()])
        ttk.Button(barre, text="MultiCalc (dégâts en masse)", command=lambda: self.lancer(z, _mc)).pack(side="left", padx=(6,0))
        barre2 = ttk.Frame(f); barre2.pack(fill="x", before=z)
        ttk.Button(barre2, text="Générer une équipe pondérée par usage",
                   command=lambda: self.lancer(z, lambda: meta_tools.generate_team_usage(self.mt_mois.get().strip(), self.mt_fmt.get().strip() or "gen9ou"))).pack(side="left")
        # Probabilités/hax : onglet Analyseur de combat. Page de partage :
        # onglet Équipe/Paste. Analyse profonde : onglet Replays locaux.
        # (Doublons retirés le 27 déc. 2026 — une fonction, un endroit.)

    def onglet_serveur(self, nb):
        """Temporary self-hosted server: the MIT server is downloaded only
        on first click with explicit consent; guests get Forge's original
        minimal connection page through the host's own outbound tunnel."""
        import temp_server
        f = ttk.Frame(nb); nb.add(f, text="Mon serveur temporaire")
        self._temp_server = None
        z = self.zone(f)
        ttk.Label(f, text="Hébergez un serveur temporaire depuis cette machine : aucun port ouvert sur le routeur, aucune IP maison exposée aux invités, aucun hébergement central. Sans tunnel, il n'est accessible que sur cette machine.").pack(anchor="w", before=z)
        ligne1 = ttk.Frame(f); ligne1.pack(fill="x", before=z)
        ttk.Label(ligne1, text="Nom de l’hôte (réservé pour vous) :").pack(side="left")
        self.ts_host_name = ttk.Entry(ligne1, width=20)
        self.ts_host_name.insert(0, "Hôte"); self.ts_host_name.pack(side="left")
        ttk.Label(ligne1, text="Durée (minutes, arrêt automatique) :").pack(side="left", padx=(10, 0))
        self.ts_duration = ttk.Entry(ligne1, width=8)
        self.ts_duration.insert(0, "120"); self.ts_duration.pack(side="left")
        ligne2 = ttk.Frame(f); ligne2.pack(fill="x", before=z)
        ttk.Label(ligne2, text="Tunnel sortant (aucun = cette machine seulement) :").pack(side="left")
        self.ts_tunnel = ttk.Combobox(ligne2, state="readonly", width=44, values=[
            "Aucun (local seulement)",
            "ngrok (mon compte)",
            "Tailscale Funnel (mon compte)",
            "Cloudflare Quick Tunnel (test/développement seulement)",
            "Personnalisé (commande ci-dessous)"])
        self.ts_tunnel.current(0); self.ts_tunnel.pack(side="left")
        self.ts_ack = tk.BooleanVar(value=False)
        ttk.Checkbutton(ligne2, text="Je confirme : Cloudflare Quick = test/dev seulement",
                        variable=self.ts_ack).pack(side="left", padx=(8, 0))
        ligne3 = ttk.Frame(f); ligne3.pack(fill="x", before=z)
        ttk.Label(ligne3, text="Commande tunnel personnalisée ({port} requis) :").pack(side="left")
        self.ts_tunnel_cmd = ttk.Entry(ligne3, width=52); self.ts_tunnel_cmd.pack(side="left")
        ttk.Label(f, text="Invités sans code d'invitation : lecture seule. Avec le code : discussion et combats. Le code hôte est pour vous seul, ne le partagez jamais.").pack(anchor="w", before=z)

        def tunnel_kind():
            return ["none", "ngrok", "tailscale-funnel", "cloudflare-quick",
                    "custom"][max(0, self.ts_tunnel.current())]

        def ouvrir():
            if self._temp_server is not None:
                self.afficher(z, self._temp_server.status()); return
            consent = False
            if not temp_server.server_install_status()["installed"]:
                consent = messagebox.askyesno(
                    "Télécharger le serveur (premier clic seulement) ?",
                    "Le serveur Pokémon Showdown (licence MIT, "
                    "smogon/pokemon-showdown) n'est pas encore sur cette "
                    "machine.\n\nForge va le télécharger depuis son dépôt "
                    "GitHub officiel, installer ses dépendances sans "
                    "scripts d'installation, puis le construire localement. "
                    "Il n'est pas inclus dans Forge et son attribution "
                    "(LICENSE) est conservée. Le client officiel AGPL n'est "
                    "ni téléchargé ni inclus.\n\nContinuer ?",
                    icon="question", default="no")
                if not consent:
                    self.afficher(z, "Téléchargement refusé : aucun serveur ouvert, rien téléchargé.")
                    return
            try:
                minutes = max(1, min(int(self.ts_duration.get()), 1440))
            except ValueError:
                minutes = 120
            server = temp_server.TemporaryServer(
                node=core.trouver_node(),
                host_name=self.ts_host_name.get().strip() or "Hôte",
                duration_s=minutes * 60, tunnel_kind=tunnel_kind(),
                tunnel_command_text=self.ts_tunnel_cmd.get().strip(),
                acknowledge_test_dev=bool(self.ts_ack.get()))
            self._temp_server = server
            self.afficher(z, "Démarrage du serveur temporaire… (premier clic : téléchargement + construction, quelques minutes)")
            def run():
                try:
                    status = server.start(consent_download=consent)
                    texte = ("Serveur temporaire ouvert.\n"
                             f"Page locale : {status['local_url']}\n"
                             f"Lien public (tunnel) : {status['public_url'] or 'aucun — local seulement'}\n"
                             f"Code d'invitation à partager : {status['invite_code']}\n"
                             f"Code hôte (pour vous seul) : {status['host_code']}\n"
                             f"Arrêt automatique : {status['expires_at']}\n\n"
                             + json.dumps(status, ensure_ascii=False, indent=1))
                except Exception as e:
                    self._temp_server = None
                    texte = _tr(self, "obstacle", error=e)
                self.after(0, lambda: self.afficher(z, texte))
            threading.Thread(target=run, daemon=True).start()

        def arreter():
            server, self._temp_server = self._temp_server, None
            if server is None:
                self.afficher(z, "Aucun serveur temporaire en cours."); return
            def run():
                result = server.stop()
                self.after(0, lambda: self.afficher(
                    z, "Serveur temporaire arrêté proprement.\n"
                    + json.dumps(result, ensure_ascii=False, indent=1)))
            threading.Thread(target=run, daemon=True).start()

        def ouvrir_page():
            if self._temp_server is None:
                self.afficher(z, "Ouvrez d'abord votre serveur."); return
            import webbrowser
            webbrowser.open(self._temp_server.status()["local_url"])

        def sessions():
            if self._temp_server is None:
                self.afficher(z, "Aucun serveur temporaire en cours."); return
            self.afficher(z, self._temp_server.status())

        ligne4 = ttk.Frame(f); ligne4.pack(fill="x", pady=(6, 0), before=z)
        ttk.Button(ligne4, text="Ouvrir mon serveur", style="Battle.TButton",
                   command=ouvrir).pack(side="left")
        ttk.Button(ligne4, text="Arrêter mon serveur", style="Danger.TButton",
                   command=arreter).pack(side="left", padx=(6, 0))
        ttk.Button(ligne4, text="Ouvrir la page locale",
                   command=ouvrir_page).pack(side="left", padx=(6, 0))
        ttk.Button(ligne4, text="Sessions / modération",
                   command=sessions).pack(side="left", padx=(6, 0))
        ligne5 = ttk.Frame(f); ligne5.pack(fill="x", before=z)
        ttk.Label(ligne5, text="ID de session à déconnecter/bannir :").pack(side="left")
        self.ts_session_id = ttk.Entry(ligne5, width=16); self.ts_session_id.pack(side="left")
        def moderer(ban=False):
            if self._temp_server is None:
                self.afficher(z, "Aucun serveur temporaire en cours."); return
            sid = self.ts_session_id.get().strip()
            ok = (self._temp_server.ban_session(sid) if ban
                  else self._temp_server.disconnect_session(sid))
            self.afficher(z, f"Session {sid} : {'bannie' if ban else 'déconnectée'}."
                          if ok else f"Session introuvable : {sid}")
        ttk.Button(ligne5, text="Déconnecter la session",
                   command=lambda: moderer(False)).pack(side="left", padx=(6, 0))
        ttk.Button(ligne5, text="Bannir la session (IP)",
                   command=lambda: moderer(True)).pack(side="left", padx=(6, 0))

        def fermer_proprement():
            if self._temp_server is not None:
                try:
                    self._temp_server.stop()
                except Exception:
                    pass
                self._temp_server = None
            self.destroy()
        self.protocol("WM_DELETE_WINDOW", fermer_proprement)


    def onglet_outils(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="Outils téléchargés")
        z = self.zone(f)
        ttk.Label(f, text="Outils indépendants (libres, depuis leurs propres dépôts) :").pack(anchor="w")
        barre = ttk.Frame(f); barre.pack(fill="x")
        self.outil_box = ttk.Combobox(barre, state="readonly", width=42,
            values=[c["outil"] + " (" + c["licence"] + ")" for c in core.catalogue_outils()])
        if self.outil_box["values"]: self.outil_box.current(1)
        self.outil_box.pack(side="left")
        def outil_choisi():
            return self.outil_box.get().split(" (")[0].strip()
        ttk.Button(barre, text="⬇ Télécharger cet outil", style="Battle.TButton",
                   command=lambda: self.lancer(z, lambda: core.telecharger_outil(outil_choisi()))).pack(side="left", padx=(6, 0))
        def connecter():
            import webbrowser
            info = core.connecter_outil(outil_choisi())
            if info.get("url"): webbrowser.open(info["url"])
            self.afficher(z, info)
        ttk.Button(barre, text="🔗 Se connecter / ouvrir en ligne", style="Primary.TButton",
                   command=connecter).pack(side="left", padx=(6, 0))
        ttk.Label(f, text="Télécharger installe l’outil localement (jamais lancé automatiquement). Se connecter ouvre sa page officielle en ligne. Les licences restent celles de chaque projet.").pack(anchor="w", pady=(2, 6))
        ttk.Button(f, text="Inventaire + licences", command=lambda: self.lancer(z, core.catalogue_outils)).pack(anchor="w")
        maj = ttk.Frame(f); maj.pack(fill="x", pady=(8, 0), before=z)
        self._update_result = {}
        self.update_status = ttk.Label(maj, text="")
        def verifier_maj(manuel=True):
            def run():
                try:
                    import update_check
                    res = update_check.check_for_update()
                except Exception:
                    return  # silent: never bother the user for a failed check
                self._update_result = res
                if manuel or res.get("update_available"):
                    self.after(0, lambda: self.update_status.configure(
                        text=update_check.describe(res)))
            threading.Thread(target=run, daemon=True).start()
        ttk.Button(maj, text="Vérifier les mises à jour (lecture seule, aucun téléchargement automatique)",
                   style="Primary.TButton", command=lambda: verifier_maj(True)).pack(side="left")
        def ouvrir_release():
            import webbrowser, update_check
            webbrowser.open(self._update_result.get("release_url")
                            or update_check.RELEASES_PAGE)
        ttk.Button(maj, text="Ouvrir la page de la release",
                   command=ouvrir_release).pack(side="left", padx=(6, 0))
        self.update_status.pack(side="left", padx=(6, 0))
        ttk.Label(f, text="La vérification lit seulement la dernière release GitHub et compare les versions. Télécharger et installer reste toujours votre décision.").pack(anchor="w", pady=(2, 6), before=z)
        verifier_maj(manuel=False)
        def ouvrir_local(chemin, lancer_python=False):
            import pathlib
            cible = pathlib.Path(chemin)
            if not cible.exists():
                self.afficher(z, f"Introuvable sur cette machine : {cible}\n"
                                 "Téléchargez d'abord l'outil ci-dessus.")
                return
            if lancer_python:
                subprocess.Popen([sys.executable, str(cible)])
                return
            obstacle = ouvrir_chemin(cible)
            if obstacle:
                self.afficher(z, obstacle)
        ttk.Button(f, text="Ouvrir PsReplayDownloader couteau suisse",
                   command=lambda: ouvrir_local(core.BASE / "ps-replay-downloader" / "PsReplayDownloader.py", lancer_python=True)).pack(anchor="w")
        ttk.Button(f, text="Ouvrir le dossier des outils téléchargés",
                   command=lambda: ouvrir_local(core.OUTILS)).pack(anchor="w")
        ttk.Button(f, text="Ouvrir le damage-calc téléchargé (local)",
                   command=lambda: ouvrir_local(core.OUTILS / "smogon_damage-calc" / "index.html")).pack(anchor="w")
        self.lancer(z, core.catalogue_outils)

if __name__ == "__main__":
    App().mainloop()
