#!/usr/bin/env python3
"""Build NATIVE one-click installers - simple for the user, nothing else
to download (Python/Tkinter/Node.js are embedded via build_portable.py):

  Windows : Pokemon-Showdown-Forge-Setup.exe   (double-click, per-user install,
            Desktop + Start Menu launchers, username list preserved)
  macOS   : Pokemon-Showdown-Forge-macOS-arm64.zip / -x64.zip containing
            "Pokemon Showdown Forge.app" (drag to Applications); a signed .pkg
            is built by CI on a macOS runner (pkgbuild) when available
  Linux   : pokemon-showdown-forge_amd64.deb   (double-click / apt install,
            /opt/showdown-toolkit kept for existing user data + menu entry
            + pokemon-showdown-forge command, showdown-toolkit alias kept)
  Mobile  : Pokemon-Showdown-Forge-Mobile-PWA.zip + install instructions
            (Android Chrome "Install app", iOS Safari "Add to Home Screen";
            no APK/IPA: Play/App Store accounts are the owner's step)

Usage:
  python3 installers/build_native_installers.py            # all possible here
  python3 installers/build_native_installers.py windows linux macos mobile

Build-time only tools: the Windows stub is compiled with zig cc
(downloaded pinned into dist/.runtime-cache if absent) or a system
x86_64-w64-mingw32-gcc. End users need none of this.
"""
import io, os, pathlib, platform, shutil, struct, subprocess, sys
import tarfile, urllib.request, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
CACHE = DIST / ".runtime-cache"
sys.path.insert(0, str(ROOT / "installers"))
import build_portable  # noqa: E402

sys.path.insert(0, str(ROOT / "src"))
from version import VERSION  # single source of truth: src/version.py
ZIG_VER = "0.14.1"
ZIG_URL = f"https://ziglang.org/download/{ZIG_VER}/zig-x86_64-linux-{ZIG_VER}.tar.xz"


def stage_of(target):
    return DIST / f".stage-{target}" / "pokemon-showdown-forge"


def portable_zip(target):
    return build_portable.build(target)


# ---------------------------------------------------------------- Windows
def windows_compiler():
    cc = shutil.which("x86_64-w64-mingw32-gcc")
    if cc:
        return [cc]
    zig = shutil.which("zig")
    if not zig:
        CACHE.mkdir(parents=True, exist_ok=True)
        dest = CACHE / f"zig-{ZIG_VER}"
        exe = dest / f"zig-x86_64-linux-{ZIG_VER}" / "zig"
        if not exe.exists():
            print("download", ZIG_URL)
            tar_path = CACHE / "zig.tar.xz"
            req = urllib.request.Request(ZIG_URL, headers={"User-Agent": "builder"})
            with urllib.request.urlopen(req) as r, open(tar_path, "wb") as f:
                shutil.copyfileobj(r, f, 1024 * 1024)
            dest.mkdir(parents=True, exist_ok=True)
            with tarfile.open(tar_path) as t:
                t.extractall(dest, filter="data")
        zig = str(exe)
    return [zig, "cc", "-target", "x86_64-windows-gnu"]


def build_windows():
    payload = portable_zip("windows-x64")
    stub = DIST / ".setup-stub.exe"
    cmd = windows_compiler() + [
        "-O2", "-s", "-Wl,--subsystem,windows",
        str(ROOT / "installers" / "windows" / "setup_stub.c"),
        "-o", str(stub)]
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)
    out = DIST / "Pokemon-Showdown-Forge-Setup.exe"
    stub_bytes, payload_bytes = stub.read_bytes(), payload.read_bytes()
    with open(out, "wb") as f:
        f.write(stub_bytes)
        f.write(payload_bytes)
        f.write(b"STKSETP1" + struct.pack("<QQ", len(stub_bytes),
                                           len(payload_bytes)))
    print(out, out.stat().st_size)
    return out


# ------------------------------------------------------------------ Linux
def _tar_gz(files):
    """files: list of (arcname, bytes_or_path, mode). Returns gz bytes."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for arc, src, mode in files:
            if isinstance(src, (bytes, str)):
                data = src.encode() if isinstance(src, str) else src
                info = tarfile.TarInfo(arc)
                info.size, info.mode = len(data), mode
                t.addfile(info, io.BytesIO(data))
            else:
                t.add(src, arcname=arc, recursive=True)
    return buf.getvalue()


def build_linux():
    portable_zip("linux-x64")
    stage = stage_of("linux-x64")
    # data.tar.gz: /opt/showdown-toolkit/** + desktop entry + wrapper.
    data_files = []
    for p in sorted(stage.rglob("*")):
        if p.is_file():
            data_files.append((f"./opt/showdown-toolkit/{p.relative_to(stage)}",
                               p, 0o755 if os.access(p, os.X_OK) else 0o644))
    desktop = ("[Desktop Entry]\nType=Application\nName=Pokemon Showdown Forge\n"
               "Comment=Unofficial Pokémon Showdown toolkit (not affiliated with Pokémon, Nintendo, Game Freak, Smogon or Pokémon Showdown)\n"
               "Exec=/opt/showdown-toolkit/runtime/python/bin/python3 "
               "/opt/showdown-toolkit/src/showdown_registry_app.py\n"
               "Terminal=false\nCategories=Game;Utility;\n")
    wrapper = ("#!/bin/sh\ncd /opt/showdown-toolkit/src\n"
               "exec /opt/showdown-toolkit/runtime/python/bin/python3 "
               "showdown_registry_app.py \"$@\"\n")
    # /opt/showdown-toolkit is kept on purpose: existing installs keep
    # their data/usernames.txt and settings across the rename. The old
    # showdown-toolkit command stays as an alias.
    data_files += [("./usr/share/applications/pokemon-showdown-forge.desktop",
                    desktop, 0o644),
                   ("./usr/bin/pokemon-showdown-forge", wrapper, 0o755),
                   ("./usr/bin/showdown-toolkit", wrapper, 0o755)]
    # Preserve exec bits inside the payload tree.
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for arc, src, mode in data_files:
            if isinstance(src, str):
                data = src.encode()
                info = tarfile.TarInfo(arc)
                info.size, info.mode = len(data), mode
                t.addfile(info, io.BytesIO(data))
            else:
                info = t.gettarinfo(str(src), arcname=arc)
                info.mode = 0o755 if os.access(src, os.X_OK) else 0o644
                with open(src, "rb") as fh:
                    t.addfile(info, fh)
    control = (f"Package: pokemon-showdown-forge\n"
               f"Conflicts: showdown-toolkit\nReplaces: showdown-toolkit\nVersion: {VERSION}\n"
               "Section: games\nPriority: optional\nArchitecture: amd64\n"
               "Maintainer: LunarStrikeQC <https://github.com/LunarstrikeQC>\n"
               "Description: Pokemon Showdown Forge (unofficial Pokémon Showdown toolkit,\n"
               " not affiliated with Pokémon, Nintendo, Game Freak, Smogon or\n"
               " Pokémon Showdown)\n"
               " Python, Tkinter and Node.js are embedded: nothing else to install.\n"
               " Your username list starts empty.\n")
    control_tar = _tar_gz([("./control", control, 0o644)])
    out = DIST / f"pokemon-showdown-forge_{VERSION}_amd64.deb"
    # ar archive: debian-binary, control.tar.gz, data.tar.gz
    with open(out, "wb") as f:
        f.write(b"!<arch>\n")
        for name, data in (("debian-binary", b"2.0\n"),
                           ("control.tar.gz", control_tar),
                           ("data.tar.gz", buf.getvalue())):
            header = (f"{name:<16}{0:<12}{0:<6}{0:<6}{0o100644:<8}"
                      f"{len(data):<10}`\n").encode()
            f.write(header); f.write(data)
            if len(data) % 2:
                f.write(b"\n")
    print(out, out.stat().st_size)
    return out


# ------------------------------------------------------------------ macOS
INFO_PLIST = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
 "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Pokemon Showdown Forge</string>
<key>CFBundleDisplayName</key><string>Pokemon Showdown Forge</string>
<key>CFBundleIdentifier</key><string>io.github.lunarstrikeqc.showdown-toolkit</string>
<key>CFBundleVersion</key><string>{v}</string>
<key>CFBundleShortVersionString</key><string>{v}</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleExecutable</key><string>Pokemon Showdown Forge</string>
<key>LSMinimumSystemVersion</key><string>11.0</string>
<key>NSHighResolutionCapable</key><true/>
</dict></plist>
"""


def build_macos(arch="arm64"):
    target = f"macos-{arch}"
    portable_zip(target)
    stage = stage_of(target)
    app_root = DIST / f".app-{arch}" / "Pokemon Showdown Forge.app"
    if app_root.parent.exists():
        shutil.rmtree(app_root.parent)
    macos_dir = app_root / "Contents" / "MacOS"
    res_dir = app_root / "Contents" / "Resources" / "app"
    macos_dir.mkdir(parents=True)
    shutil.copytree(stage, res_dir, symlinks=True,
                    ignore=lambda d, names: [n for n in names
                        if (pathlib.Path(d) / n).is_symlink()
                        and not (pathlib.Path(d) / n).exists()])
    (app_root / "Contents" / "Info.plist").write_text(
        INFO_PLIST.format(v=VERSION))
    launcher = macos_dir / "Pokemon Showdown Forge"
    launcher.write_text(
        "#!/bin/bash\n"
        'HERE="$(cd "$(dirname "$0")/../Resources/app" && pwd)"\n'
        'cd "$HERE/src"\n'
        'exec "$HERE/runtime/python/bin/python3" showdown_registry_app.py\n')
    launcher.chmod(0o755)
    out = DIST / f"Pokemon-Showdown-Forge-macOS-{arch}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(app_root.parent.rglob("*")):
            if p.is_file():
                info = zipfile.ZipInfo(str(p.relative_to(app_root.parent)))
                info.external_attr = (0o755 if os.access(p, os.X_OK)
                                      else 0o644) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, p.read_bytes())
        z.writestr("INSTALL.txt",
                   "Drag 'Pokemon Showdown Forge.app' into Applications, then open it.\n"
                   "First launch: right-click the app > Open (unsigned build).\n"
                   "Python, Tkinter and Node.js are embedded: nothing to install.\n")
    # .pkg when building on a Mac (CI): pkgbuild + productbuild.
    if platform.system() == "Darwin" and shutil.which("pkgbuild"):
        comp = DIST / f".component-{arch}.pkg"
        subprocess.run(["pkgbuild", "--component", str(app_root),
                        "--install-location", "/Applications",
                        "--identifier",
                        "io.github.lunarstrikeqc.showdown-toolkit",
                        "--version", VERSION, str(comp)], check=True)
        pkg = DIST / f"Pokemon-Showdown-Forge-macOS-{arch}.pkg"
        subprocess.run(["productbuild", "--package", str(comp), str(pkg)],
                       check=True)
        print(pkg, pkg.stat().st_size)
    print(out, out.stat().st_size)
    return out


# ----------------------------------------------------------------- Mobile
def build_mobile():
    out = DIST / "Pokemon-Showdown-Forge-Mobile-PWA.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted((ROOT / "mobile").rglob("*")):
            if p.is_file():
                z.write(p, f"mobile/{p.relative_to(ROOT / 'mobile')}")
        z.writestr("INSTALL-MOBILE.txt",
                   "Pokemon Showdown Forge on your phone (installable web app, PWA)\n"
                   "==========================================================\n"
                   "1. Open https://lunarstrikeqc.github.io/showdown-registry-toolkit/\n"
                   "   on your phone.\n"
                   "2. Android (Chrome): menu > Install app.\n"
                   "   iPhone (Safari): Share > Add to Home Screen.\n"
                   "3. Launch it from the home-screen icon, full screen.\n\n"
                   "No Play Store / App Store build yet: those need the\n"
                   "owner's developer accounts. The PWA is the mobile app:\n"
                   "8 languages, servers/formats auto-updated, empty username\n"
                   "bank you build yourself.\n")
    print(out, out.stat().st_size)
    return out


BUILDERS = {"windows": build_windows, "linux": build_linux,
            "macos": lambda: [build_macos("arm64"), build_macos("x64")],
            "mobile": build_mobile}

if __name__ == "__main__":
    DIST.mkdir(exist_ok=True)
    names = sys.argv[1:] or ["windows", "linux", "macos", "mobile"]
    for name in names:
        BUILDERS[name]()
