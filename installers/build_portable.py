#!/usr/bin/env python3
"""Build fully portable packages: Python (with Tkinter) + Node.js embedded.

The end user downloads ONE zip for their OS, unzips it and double-clicks
the launcher. Nothing to install: no Python, no Tkinter, no Node.js, no
npm on their machine. Runtimes come from official pinned releases:
python-build-standalone (CPython) and nodejs.org. The @smogon/calc
dependency is installed at build time with the bundled npm.

Usage:
  python3 installers/build_portable.py                 # current OS/arch
  python3 installers/build_portable.py --all           # every target
  python3 installers/build_portable.py --target windows-x64
"""
import argparse, hashlib, pathlib, platform, shutil, subprocess, sys
import tarfile, urllib.request, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
CACHE = ROOT / "dist" / ".runtime-cache"
PY_VER, PY_TAG = "3.13.11", "20251217"
NODE_VER = "22.14.0"
PY_BASE = ("https://github.com/astral-sh/python-build-standalone/releases/"
           f"download/{PY_TAG}/cpython-{PY_VER}%2B{PY_TAG}-")
NODE_BASE = f"https://nodejs.org/dist/v{NODE_VER}/node-v{NODE_VER}-"
TARGETS = {
    "linux-x64":   (PY_BASE + "x86_64-unknown-linux-gnu-install_only_stripped.tar.gz",
                    NODE_BASE + "linux-x64.tar.xz"),
    "linux-arm64": (PY_BASE + "aarch64-unknown-linux-gnu-install_only_stripped.tar.gz",
                    NODE_BASE + "linux-arm64.tar.xz"),
    "macos-arm64": (PY_BASE + "aarch64-apple-darwin-install_only_stripped.tar.gz",
                    NODE_BASE + "darwin-arm64.tar.gz"),
    "macos-x64":   (PY_BASE + "x86_64-apple-darwin-install_only_stripped.tar.gz",
                    NODE_BASE + "darwin-x64.tar.gz"),
    "windows-x64": (PY_BASE + "x86_64-pc-windows-msvc-install_only_stripped.tar.gz",
                    NODE_BASE + "win-x64.zip"),
}
COMMON = ["LICENSE", "THIRD_PARTY.md", "package.json"] + \
         [f"README{s}.md" for s in ("", ".fr", ".es", ".de", ".it", ".pt", ".ja", ".zh")]
LAUNCHERS = {
    "windows": ("Pokemon Showdown Forge.bat",
                "@echo off\r\ncd /d \"%~dp0src\"\r\n"
                "start \"\" \"%~dp0runtime\\python\\pythonw.exe\" "
                "showdown_registry_app.py\r\n"),
    "linux": ("Pokemon Showdown Forge.sh",
              "#!/usr/bin/env bash\ncd \"$(dirname \"$0\")/src\"\n"
              "exec \"../runtime/python/bin/python3\" showdown_registry_app.py\n"),
    "macos": ("Pokemon Showdown Forge.command",
              "#!/usr/bin/env bash\ncd \"$(dirname \"$0\")/src\"\n"
              "exec \"../runtime/python/bin/python3\" showdown_registry_app.py\n"),
}

def download(url):
    CACHE.mkdir(parents=True, exist_ok=True)
    name = url.rsplit("/", 1)[-1].replace("%2B", "+")
    dest = CACHE / name
    if not dest.exists() or dest.stat().st_size == 0:
        print("download", url)
        req = urllib.request.Request(url, headers={"User-Agent": "portable-builder"})
        with urllib.request.urlopen(req) as r, open(dest, "wb") as f:
            shutil.copyfileobj(r, f, 1024 * 1024)
    print(name, dest.stat().st_size, hashlib.sha256(dest.read_bytes()).hexdigest()[:16])
    return dest

def extract(archive, dest):
    dest.mkdir(parents=True, exist_ok=True)
    if archive.suffix == ".zip":
        dest_resolved = dest.resolve()
        with zipfile.ZipFile(archive) as z:
            for member in z.infolist():
                target = (dest / member.filename).resolve()
                if dest_resolved not in target.parents and target != dest_resolved:
                    raise ValueError(f"unsafe path in archive: {member.filename}")
            z.extractall(dest)
    else:
        with tarfile.open(archive) as t:
            t.extractall(dest, filter="data")

def single_child(dest):
    kids = [p for p in dest.iterdir()]
    return kids[0] if len(kids) == 1 and kids[0].is_dir() else dest


def prune(stage):
    """Drop build-time bulk the end user never needs (tests, headers, npm)."""
    for rel in ("runtime/node/lib/node_modules/npm",
                "runtime/node/lib/node_modules/corepack",
                "runtime/node/include", "runtime/node/share"):
        shutil.rmtree(stage / rel, ignore_errors=True)
    for lib in (stage / "runtime" / "python" / "lib").glob("python3.*"):
        for name in ("test", "idlelib", "turtledemo", "ensurepip"):
            shutil.rmtree(lib / name, ignore_errors=True)
    for cache in stage.rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)

def build(target):
    py_url, node_url = TARGETS[target]
    os_name = target.split("-")[0]
    stage = OUT / f".stage-{target}" / "pokemon-showdown-forge"
    if stage.parent.exists():
        shutil.rmtree(stage.parent)
    (stage / "src").mkdir(parents=True)
    for f in sorted((ROOT / "src").iterdir()):
        if f.is_file() and f.suffix in (".py", ".mjs"):
            shutil.copy2(f, stage / "src" / f.name)
    for name in COMMON:
        if (ROOT / name).exists():
            shutil.copy2(ROOT / name, stage / name)
    if (ROOT / "mobile").exists():
        shutil.copytree(ROOT / "mobile", stage / "mobile")
    (stage / "data").mkdir()
    (stage / "data" / "usernames.txt").write_text("")
    # Embedded runtimes: runtime/python (Tkinter included), runtime/node.
    extract(download(py_url), stage / "runtime" / ".py")
    shutil.move(str(single_child(stage / "runtime" / ".py")),
                str(stage / "runtime" / "python"))
    shutil.rmtree(stage / "runtime" / ".py", ignore_errors=True)
    extract(download(node_url), stage / "runtime" / ".node")
    shutil.move(str(single_child(stage / "runtime" / ".node")),
                str(stage / "runtime" / "node"))
    shutil.rmtree(stage / "runtime" / ".node", ignore_errors=True)
    # @smogon/calc: pure JS, copy from the repo checkout when present so
    # cross-built packages (e.g. Windows built on Linux) include it too.
    calc_src = ROOT / "node_modules" / "@smogon" / "calc"
    if calc_src.exists():
        shutil.copytree(calc_src, stage / "node_modules" / "@smogon" / "calc",
                        ignore=shutil.ignore_patterns("*.tgz", "src", "test"))
    # Otherwise install at build time with bundled npm when target == host.
    host = current_target()
    if target == host and not calc_src.exists():
        npm = stage / "runtime" / "node" / "bin" / "npm"
        if npm.exists():
            subprocess.run([str(stage / "runtime" / "node" / "bin" / "node"),
                            str(stage / "runtime" / "node" / "lib" /
                                "node_modules" / "npm" / "bin" / "npm-cli.js"),
                            "install", "--ignore-scripts", "--no-audit", "--no-fund"],
                           cwd=stage, check=False)
    if not (stage / "node_modules" / "@smogon" / "calc").exists():
        raise SystemExit("ERROR: @smogon/calc missing from the package; "
                         "run `npm install` in the repo root first. "
                         "Refusing to ship a silently broken build.")
    prune(stage)
    name, body = LAUNCHERS[os_name]
    launcher = stage / name
    launcher.write_text(body, newline="")
    launcher.chmod(0o755)
    (stage / "INSTALL.txt").write_text(
        "Pokemon Showdown Forge (unofficial fan-made tool, not affiliated with\n"
        "Pokémon, Nintendo, Game Freak, Smogon or Pokémon Showdown).\n"
        "Portable edition: Python (with Tkinter) and Node.js are embedded.\n"
        "Nothing to install. Unzip and double-click the launcher:\n"
        f"  {name}\nYour username list starts empty: build your own in the app.\n")
    OUT.mkdir(exist_ok=True)
    zpath = OUT / f"pokemon-showdown-forge-portable-{target}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.parent.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(stage.parent))
    print(zpath, zpath.stat().st_size)
    return zpath

def current_target():
    system = platform.system().lower()
    machine = platform.machine().lower()
    arch = "arm64" if machine in ("arm64", "aarch64") else "x64"
    os_name = {"linux": "linux", "darwin": "macos", "windows": "windows"}[system]
    return f"{os_name}-{arch}"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", choices=sorted(TARGETS))
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    targets = sorted(TARGETS) if a.all else [a.target or current_target()]
    for t in targets:
        build(t)
