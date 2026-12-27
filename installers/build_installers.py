#!/usr/bin/env python3
"""Build one-click installer ZIPs for Windows, Linux and macOS.

Each ZIP contains the app (src/), an empty data/usernames.txt (users build
their own list), the READMEs, LICENSE, and the OS one-click installer.
No usernames, no personal data, ever.
"""
import pathlib, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
TARGETS = {
    "windows": "installers/install-windows.bat",
    "linux": "installers/install-linux.sh",
    "macos": "installers/install-macos.command",
}
COMMON = ["LICENSE", "THIRD_PARTY.md", "package.json"] + \
         [f"README{s}.md" for s in ("", ".fr", ".es", ".de", ".it", ".pt", ".ja", ".zh")]

def build():
    OUT.mkdir(exist_ok=True)
    made = []
    for os_name, installer in TARGETS.items():
        zpath = OUT / f"pokemon-showdown-forge-{os_name}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted((ROOT / "src").iterdir()):
                if f.is_file() and f.suffix in (".py", ".mjs"):
                    z.write(f, f"pokemon-showdown-forge/src/{f.name}")
            for name in COMMON:
                f = ROOT / name
                if f.exists():
                    z.write(f, f"pokemon-showdown-forge/{name}")
            z.write(ROOT / installer,
                    f"pokemon-showdown-forge/{pathlib.Path(installer).name}")
            z.writestr("pokemon-showdown-forge/data/usernames.txt", "")
            z.writestr("pokemon-showdown-forge/INSTALL.txt",
                       "Pokemon Showdown Forge (unofficial, not affiliated with Pokémon, "
                       "Nintendo, Game Freak, Smogon or Pokémon Showdown).\n"
                       "One-click install: double-click the installer for your OS "
                       f"({pathlib.Path(installer).name}).\n"
                       "Portable edition embeds Python (Tkinter) and Node.js: nothing to install.\n"
                       "Your username list starts empty: build your own in the app.\n")
        made.append(str(zpath))
    return made

if __name__ == "__main__":
    for p in build():
        print(p)
