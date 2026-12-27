#!/usr/bin/env python3
"""First-launch guided setup (shown once, skippable).

Five simple screens: language, server, your own temporary server,
first username, first download.
Choices persist in ``data/settings.json`` (git-ignored local data, next to
``usernames.txt``); the wizard never shows again once finished or skipped,
and the saved language/server are re-applied on later launches.

Set ``SHOWDOWN_SETTINGS_FILE`` to use another settings file (tests,
screenshots, portable layouts).
"""
import json
import os
from pathlib import Path

DEFAULT_SETTINGS = Path(__file__).resolve().parent.parent / "data" / "settings.json"
STEPS = ("language", "server", "myserver", "username", "download")
REPLAYS_TAB_INDEX = 3  # Players, Dashboard, Tournament, Local replays, ...
SERVER_TAB_INDEX = 9  # ..., Meta, Mon serveur temporaire, Outils


def settings_path(path=None):
    if path:
        return Path(path)
    env = os.environ.get("SHOWDOWN_SETTINGS_FILE")
    return Path(env) if env else DEFAULT_SETTINGS


def load_settings(path=None):
    """Saved settings as a dict; {} when missing or unreadable/corrupt."""
    try:
        data = json.loads(settings_path(path).read_text(encoding="utf-8"))
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def save_settings(settings, path=None):
    """Write settings atomically (tmp file + replace); returns the path."""
    target = settings_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + ".tmp")
    tmp.write_text(json.dumps(settings, ensure_ascii=False, indent=1) + "\n",
                   encoding="utf-8")
    tmp.replace(target)
    return target


def needs_wizard(settings):
    return not bool(settings.get("first_launch_done"))


def mark_done(settings, language=None, server=None):
    """Return updated settings with the wizard marked done (shows once)."""
    updated = dict(settings)
    updated["first_launch_done"] = True
    if language:
        updated["language"] = language
    if server:
        updated["server"] = server
    return updated


def apply_saved(app, settings):
    """Re-apply the saved language/server to the main window, if any."""
    language = settings.get("language")
    if language:
        try:
            app.changer_langue(language)
            app.lang_box.set(app.i18n.LANG_NAMES[language])
        except Exception:
            pass
    server = settings.get("server")
    if server:
        try:
            app.server_box.set(server)
        except Exception:
            pass


def maybe_show(app, core, path=None):
    """Startup hook: apply saved choices, then show the wizard once."""
    settings = load_settings(path)
    apply_saved(app, settings)
    if needs_wizard(settings):
        show_wizard(app, core, settings=settings, path=path)
    return settings


def show_wizard(app, core, settings=None, path=None):
    """The 5-screen guided setup. Every screen can be skipped."""
    import tkinter as tk
    from tkinter import ttk
    import translations as i18n

    settings = dict(settings or {})
    state = {"step": 0, "username": ""}

    win = tk.Toplevel(app)
    win.title(i18n.t("wizard_title", app.lang))
    win.geometry("560x380+320+180")
    win.transient(app)
    try:
        win.configure(bg="#101623")
    except Exception:
        pass

    body = ttk.Frame(win, padding=16, style="Panel.TFrame")
    body.pack(fill="both", expand=True)
    footer = ttk.Frame(win, padding=(16, 0, 16, 16), style="Panel.TFrame")
    footer.pack(fill="x")

    def finish(open_tab=None):
        username = state["username"].strip()
        if username:
            try:
                core.ajouter_pseudos(username)
            except Exception:
                pass
            for field in ("pseudo", "dashboard_pseudo"):
                try:
                    entry = getattr(app, field)
                    entry.delete(0, "end")
                    entry.insert(0, username)
                except Exception:
                    pass
        save_settings(mark_done(settings, language=app.lang,
                                server=app.serveur_choisi()), path)
        win.destroy()
        if open_tab is not None:
            try:
                app._nb.select(open_tab)
            except Exception:
                pass

    # Closing the window counts as skipping: it must show only once.
    win.protocol("WM_DELETE_WINDOW", finish)

    def render():
        for child in body.winfo_children() + footer.winfo_children():
            child.destroy()
        step = STEPS[state["step"]]
        lang = app.lang
        ttk.Label(body, text=i18n.t("wizard_step", lang).format(
            step=state["step"] + 1, total=len(STEPS)),
            style="PanelMuted.TLabel").pack(anchor="w")
        title_key = {"language": "wizard_title",
                     "server": "wizard_server_title",
                     "myserver": "wizard_myserver_title",
                     "username": "wizard_username_title",
                     "download": "wizard_download_title"}[step]
        ttk.Label(body, text=i18n.t(title_key, lang),
                  font=("Verdana", 14, "bold"),
                  style="Panel.TLabel").pack(anchor="w", pady=(4, 8))
        hint_key = {"language": "wizard_welcome",
                    "server": "wizard_server_hint",
                    "myserver": "wizard_myserver_hint",
                    "username": "wizard_username_hint",
                    "download": "wizard_download_hint"}[step]
        ttk.Label(body, text=i18n.t(hint_key, lang), wraplength=500,
                  justify="left", style="Panel.TLabel").pack(anchor="w", pady=(0, 14))

        if step == "language":
            box = ttk.Combobox(body, state="readonly", width=24,
                               values=[i18n.LANG_NAMES[c] for c in i18n.LANGS])
            box.set(i18n.LANG_NAMES[app.lang])
            box.pack(anchor="w")

            def pick(_event=None):
                code = i18n.LANGS[[i18n.LANG_NAMES[c]
                                   for c in i18n.LANGS].index(box.get())]
                app.changer_langue(code)
                try:
                    app.lang_box.set(i18n.LANG_NAMES[code])
                except Exception:
                    pass
                render()  # rest of the wizard follows the new language
            box.bind("<<ComboboxSelected>>", pick)
        elif step == "server":
            known = ["main"] + [s["id"] for s in getattr(app, "serveurs", [])
                                if s.get("id") and s["id"] != "showdown"]
            box = ttk.Combobox(body, width=44, values=known)
            box.set(app.serveur_choisi())
            box.pack(anchor="w")
            state["server_box"] = box
        elif step == "myserver":
            ttk.Button(body, text=i18n.t("wizard_open_myserver", lang),
                       style="Battle.TButton",
                       command=lambda: finish(open_tab=SERVER_TAB_INDEX)
                       ).pack(anchor="w")
        elif step == "username":
            entry = ttk.Entry(body, width=36)
            entry.insert(0, state["username"])
            entry.pack(anchor="w")
            entry.focus_set()
            state["username_entry"] = entry
        elif step == "download":
            ttk.Button(body, text=i18n.t("wizard_open_downloads", lang),
                       style="Battle.TButton",
                       command=lambda: finish(open_tab=REPLAYS_TAB_INDEX)
                       ).pack(anchor="w")

        def advance():
            if step == "server":
                value = state["server_box"].get().strip()
                if value:
                    app.server_box.set(value)
            elif step == "username":
                state["username"] = state["username_entry"].get()
            if state["step"] < len(STEPS) - 1:
                state["step"] += 1
                render()
            else:
                finish()

        def back():
            if step == "username":
                state["username"] = state["username_entry"].get()
            state["step"] = max(0, state["step"] - 1)
            render()

        ttk.Button(footer, text=i18n.t("wizard_skip", lang),
                   command=finish).pack(side="left")
        if state["step"] > 0:
            ttk.Button(footer, text=i18n.t("wizard_back", lang),
                       command=back).pack(side="right", padx=(0, 6))
        last = state["step"] == len(STEPS) - 1
        ttk.Button(footer,
                   text=i18n.t("wizard_finish" if last else "wizard_next",
                               lang),
                   style="Primary.TButton",
                   command=advance).pack(side="right")

    render()
    win.focus_set()
    return win
