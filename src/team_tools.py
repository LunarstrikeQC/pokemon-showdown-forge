#!/usr/bin/env python3
"""Team download/upload + direct Showdown team validation.

Validation uses the real Showdown server protocol as a guest:
|/utm <packed team> then |/vtm <format> -> |popup|Your team is valid...
No account, no password. Works on main and side servers (ws url parameter).
"""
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
                   "level": "", "happiness": "", "tera": ""}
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
        misc = ",".join([s["happiness"], "", "", "", s["tera"]])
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
    req = urllib.request.Request(url, headers={"User-Agent": "showdown-registry-toolkit"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        texte = resp.read().decode("utf-8", "replace")
    return {"url": url, "paste": texte, "pokemon": [s["species"] for s in parse_paste(texte)]}

def upload_team(texte, title="Team", author=""):
    """Upload a team to Pokepaste; returns the public URL. Explicit user action only."""
    data = urllib.parse.urlencode({"paste": texte, "title": title, "author": author, "notes": ""}).encode()
    req = urllib.request.Request("https://pokepast.es/create", data=data,
                                 headers={"User-Agent": "showdown-registry-toolkit"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return {"url": resp.geturl()}

def export_team_file(texte, path):
    Path(path).write_text(texte, encoding="utf-8")
    return {"saved": str(path), "pokemon": [s["species"] for s in parse_paste(texte)]}

def import_team_file(path):
    texte = Path(path).read_text(encoding="utf-8", errors="replace")
    return {"paste": texte, "pokemon": [s["species"] for s in parse_paste(texte)]}

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validate"
    if cmd == "validate":
        fmt = sys.argv[2] if len(sys.argv) > 2 else "gen9ou"
        print(json.dumps(validate_team(sys.stdin.read(), fmt), ensure_ascii=False, indent=1))
    elif cmd == "pack":
        print(pack_team(sys.stdin.read()))
    elif cmd == "download":
        print(json.dumps(download_team(sys.argv[2]), ensure_ascii=False, indent=1))
