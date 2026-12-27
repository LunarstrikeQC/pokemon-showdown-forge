#!/usr/bin/env python3
"""Team download/upload + direct Showdown team validation.

Validation uses the real Showdown server protocol as a guest:
|/utm <packed team> then |/vtm <format> -> |popup|Your team is valid...
No account, no password. Works on main and side servers (ws url parameter).
"""
import html as _html
import json, re, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATS = ["hp", "atk", "def", "spa", "spd", "spe"]
STAT_ALIAS = {"hp": "hp", "atk": "atk", "def": "def", "spa": "spa", "spd": "spd", "spe": "spe"}

def _id(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())

def parse_paste(texte):
    sets, cur = [], None
    for raw in (texte or "").splitlines():
        line = raw.strip()
        if not line:
            if cur: sets.append(cur); cur = None
            continue
        if cur is None:
            cur = {"name": "", "species": "", "item": "", "ability": "", "moves": [],
                   "nature": "", "evs": {}, "ivs": {}, "gender": "", "shiny": False,
                   "level": "", "happiness": "", "tera": "", "dynamax": "",
                   "gigantamax": False, "alpha": False}
            head = line
            if "@" in head:
                head, cur["item"] = [p.strip() for p in head.split("@", 1)]
            m = re.match(r"^(.*?)\s*\(([^)]+)\)\s*(?:\((M|F)\))?$", head)
            if m and m.group(2) not in ("M", "F"):
                cur["name"], cur["species"] = m.group(1).strip(), m.group(2).strip()
                if m.group(3): cur["gender"] = m.group(3)
            else:
                m2 = re.match(r"^(.*?)\s*\((M|F)\)$", head)
                if m2: head, cur["gender"] = m2.group(1).strip(), m2.group(2)
                cur["species"] = head
            continue
        low = line.lower()
        if line.startswith("-"):
            cur["moves"].append(line[1:].strip())
        elif low.startswith("ability:"):
            cur["ability"] = line.split(":", 1)[1].strip()
        elif low.startswith("level:"):
            cur["level"] = line.split(":", 1)[1].strip()
        elif low.startswith("shiny:"):
            cur["shiny"] = line.split(":", 1)[1].strip().lower() in ("yes", "true")
        elif low.startswith("happiness:"):
            cur["happiness"] = line.split(":", 1)[1].strip()
        elif low.startswith("tera type:"):
            cur["tera"] = line.split(":", 1)[1].strip()
        elif low.startswith("dynamax level:"):
            cur["dynamax"] = line.split(":", 1)[1].strip()
        elif low.startswith("gigantamax:"):
            cur["gigantamax"] = line.split(":", 1)[1].strip().lower() in ("yes", "true")
        elif low.startswith("alpha:"):
            cur["alpha"] = line.split(":", 1)[1].strip().lower() in ("yes", "true")
        elif low.startswith(("evs:", "ivs:")):
            target = cur["evs"] if low.startswith("evs:") else cur["ivs"]
            for part in line.split(":", 1)[1].split("/"):
                m = re.match(r"\s*(\d+)\s+(\w+)", part)
                if m and m.group(2).lower() in STAT_ALIAS:
                    target[STAT_ALIAS[m.group(2).lower()]] = m.group(1)
        elif low.endswith("nature"):
            cur["nature"] = line[:-6].strip()
    if cur: sets.append(cur)
    return [s for s in sets if s["species"]]

def pack_team(texte):
    """Showdown packed team format from a paste."""
    out = []
    for s in parse_paste(texte):
        evs = ",".join(s["evs"].get(k, "") for k in STATS).rstrip(",")
        ivs = ",".join(s["ivs"].get(k, "") for k in STATS).rstrip(",")
        misc = ",".join([s["happiness"], "", "", "G" if s.get("gigantamax") else "", s.get("dynamax", ""), s["tera"]]).rstrip(",")
        fields = [s["name"] or s["species"], "" if not s["name"] or _id(s["name"]) == _id(s["species"]) else s["species"],
                  _id(s["item"]), _id(s["ability"]), ",".join(_id(m) for m in s["moves"]),
                  s["nature"], evs, s["gender"], ivs, "S" if s["shiny"] else "",
                  s["level"], misc]
        out.append("|".join(fields))
    return "]".join(out)

def validate_team(texte, formatid="gen9ou", server_ws="wss://sim3.psim.us/showdown/websocket"):
    """Validate directly on a Showdown server (guest). Returns valid + reasons."""
    packed = pack_team(texte)
    if not packed:
        return {"valid": False, "format": formatid, "reasons": ["No Pokémon found in the paste."]}
    payload = json.dumps({"packed": packed, "format": _id(formatid), "ws": server_ws})
    try:
        r = subprocess.run(["node", str(HERE / "validate_team.mjs")], input=payload,
                           capture_output=True, text=True, timeout=30)
        data = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception as e:
        return {"valid": False, "format": formatid, "reasons": [f"Validation unavailable: {e}"]}
    data["packed"] = packed
    return data

def download_team(url):
    """Download a team paste from a Pokepaste URL (or any raw paste URL)."""
    url = url.strip()
    m = re.match(r"^(https://pokepast\.es/[0-9a-f]+)(?:/raw)?$", url)
    if m: url = m.group(1) + "/raw"
    req = urllib.request.Request(url, headers={"User-Agent": "pokemon-showdown-forge"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        texte = resp.read().decode("utf-8", "replace")
    return {"url": url, "paste": texte, "pokemon": [s["species"] for s in parse_paste(texte)]}

def upload_team(texte, title="Team", author=""):
    """Upload a team to Pokepaste; returns the public URL. Explicit user action only."""
    data = urllib.parse.urlencode({"paste": texte, "title": title, "author": author, "notes": ""}).encode()
    req = urllib.request.Request("https://pokepast.es/create", data=data,
                                 headers={"User-Agent": "pokemon-showdown-forge"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return {"url": resp.geturl()}

def export_team_file(texte, path):
    Path(path).write_text(texte, encoding="utf-8")
    return {"saved": str(path), "pokemon": [s["species"] for s in parse_paste(texte)]}

def import_team_file(path):
    texte = Path(path).read_text(encoding="utf-8", errors="replace")
    return {"paste": texte, "pokemon": [s["species"] for s in parse_paste(texte)]}


# --- Compatibility: packed format, Showdown team backup JSON, replay HTML ---
# Formats other tools speak: pokepaste/Showdown export (paste, above),
# Showdown packed teams (teambuilder storage / /utm), the teambuilder
# backup JSON ([{"name", "format", "folder", "team": "<packed>"}]),
# damage-calc set imports (same paste), and replay .html/.log/.json.

def _blank_set():
    return {"name": "", "species": "", "item": "", "ability": "", "moves": [],
            "nature": "", "evs": {}, "ivs": {}, "gender": "", "shiny": False,
            "level": "", "happiness": "", "tera": "", "dynamax": "",
            "gigantamax": False, "alpha": False}

def unpack_team(packed):
    """Showdown packed team -> list of set dicts (ids kept as-is)."""
    sets = []
    for chunk in (packed or "").strip().split("]"):
        if not chunk.strip():
            continue
        f = (chunk.split("|") + [""] * 12)[:12]
        s = _blank_set()
        s["name"], s["species"] = f[0], f[1] or f[0]
        if _id(s["name"]) == _id(s["species"]):
            s["name"] = ""
        s["item"], s["ability"] = f[2], f[3]
        s["moves"] = [m for m in f[4].split(",") if m]
        s["nature"], s["gender"] = f[5], f[7]
        for target, raw in (("evs", f[6]), ("ivs", f[8])):
            for stat, value in zip(STATS, raw.split(",")):
                if value.strip():
                    s[target][stat] = value.strip()
        s["shiny"] = f[9] == "S"
        s["level"] = f[10]
        misc = (f[11].split(",") + [""] * 6)[:6]
        s["happiness"] = misc[0]
        s["gigantamax"] = misc[3] == "G"
        # Older packs put tera in slot 4; newer ones: dynamax slot 4, tera slot 5.
        if misc[5]:
            s["dynamax"], s["tera"] = misc[4], misc[5]
        elif misc[4] and not misc[4].isdigit():
            s["tera"] = misc[4]
        else:
            s["dynamax"] = misc[4]
        sets.append(s)
    return sets

def sets_to_paste(sets):
    """Set dicts -> Showdown export / pokepaste text."""
    blocks = []
    for s in sets:
        head = s["species"]
        if s.get("name"):
            head = f"{s['name']} ({s['species']})"
        if s.get("gender"):
            head += f" ({s['gender']})"
        if s.get("item"):
            head += f" @ {s['item']}"
        lines = [head]
        if s.get("ability"):
            lines.append(f"Ability: {s['ability']}")
        if s.get("level") and str(s["level"]) != "100":
            lines.append(f"Level: {s['level']}")
        if s.get("shiny"):
            lines.append("Shiny: Yes")
        if s.get("happiness"):
            lines.append(f"Happiness: {s['happiness']}")
        if s.get("tera"):
            lines.append(f"Tera Type: {s['tera']}")
        if s.get("dynamax"):
            lines.append(f"Dynamax Level: {s['dynamax']}")
        if s.get("gigantamax"):
            lines.append("Gigantamax: Yes")
        for label, key in (("EVs", "evs"), ("IVs", "ivs")):
            labels = {"hp": "HP", "atk": "Atk", "def": "Def",
                      "spa": "SpA", "spd": "SpD", "spe": "Spe"}
            parts = [f"{s[key][k]} {labels[k]}"
                     for k in STATS if s.get(key, {}).get(k)]
            if parts:
                lines.append(f"{label}: " + " / ".join(parts))
        if s.get("nature"):
            lines.append(f"{s['nature']} Nature")
        lines += [f"- {m}" for m in s.get("moves", [])]
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + ("\n" if blocks else "")

def packed_to_paste(packed):
    return sets_to_paste(unpack_team(packed))

def import_any_team(texte):
    """Detect and import a team in any common format.

    Returns {"format": paste|packed|backup-json, "teams": [{name, format,
    paste, packed, pokemon}]}. Raises ValueError on unrecognized input.
    """
    texte = (texte or "").strip()
    if not texte:
        raise ValueError("Empty team input.")
    if texte.startswith(("[", "{")):
        try:
            data = json.loads(texte)
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict):
            data = [data]
        if isinstance(data, list) and data and all(
                isinstance(t, dict) and "team" in t for t in data):
            teams = []
            for t in data:
                sets = unpack_team(t["team"])
                teams.append({"name": t.get("name", ""), "format": t.get("format", ""),
                              "paste": sets_to_paste(sets), "packed": t["team"],
                              "pokemon": [x["species"] for x in sets]})
            return {"format": "backup-json", "teams": teams}
    if "|" in texte and "\n-" not in texte and "Ability:" not in texte:
        sets = unpack_team(texte)
        if sets and all(x["species"] for x in sets):
            return {"format": "packed", "teams": [
                {"name": "", "format": "", "paste": sets_to_paste(sets),
                 "packed": texte, "pokemon": [x["species"] for x in sets]}]}
    sets = parse_paste(texte)
    structural = re.search(r"(?m)^(- |Ability:|EVs:|IVs:|Level:|Tera Type:|\w+ Nature$)", texte)
    if sets and structural:
        return {"format": "paste", "teams": [
            {"name": "", "format": "", "paste": texte,
             "packed": pack_team(texte),
             "pokemon": [x["species"] for x in sets]}]}
    raise ValueError("Unrecognized team format (expected Showdown export/pokepaste, packed team, or teambuilder backup JSON).")

def export_backup_json(texte, name="Team", formatid="gen9ou"):
    """Paste/packed -> Showdown teambuilder backup JSON (importable there)."""
    team = import_any_team(texte)["teams"][0]
    return json.dumps([{"name": name, "format": formatid, "folder": "",
                        "team": team["packed"]}], ensure_ascii=False)

def extract_replay_log(texte):
    """Replay .html (battle-log-data), replay .json ({"log": ...}) or raw
    .log -> the plain battle log. Raises ValueError if none is found."""
    texte = texte or ""
    m = re.search(r'class="battle-log-data"[^>]*>(.*?)</script>', texte, re.S)
    if m:
        return _html.unescape(m.group(1)).strip() + "\n"
    stripped = texte.strip()
    if stripped.startswith("{"):
        try:
            data = json.loads(stripped)
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict) and isinstance(data.get("log"), str):
            return data["log"]
    if re.search(r"^\|(player|tier|gametype|poke|switch|move)\|", texte, re.M):
        return texte
    raise ValueError("No battle log found (expected replay HTML, replay JSON, or raw log).")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validate"
    if cmd == "validate":
        fmt = sys.argv[2] if len(sys.argv) > 2 else "gen9ou"
        print(json.dumps(validate_team(sys.stdin.read(), fmt), ensure_ascii=False, indent=1))
    elif cmd == "pack":
        print(pack_team(sys.stdin.read()))
    elif cmd == "unpack":
        print(packed_to_paste(sys.stdin.read()))
    elif cmd == "import-any":
        print(json.dumps(import_any_team(sys.stdin.read()), ensure_ascii=False, indent=1))
    elif cmd == "export-json":
        name = sys.argv[2] if len(sys.argv) > 2 else "Team"
        fmt = sys.argv[3] if len(sys.argv) > 3 else "gen9ou"
        print(export_backup_json(sys.stdin.read(), name, fmt))
    elif cmd == "replay-log":
        sys.stdout.write(extract_replay_log(sys.stdin.read()))
    elif cmd == "download":
        print(json.dumps(download_team(sys.argv[2]), ensure_ascii=False, indent=1))
