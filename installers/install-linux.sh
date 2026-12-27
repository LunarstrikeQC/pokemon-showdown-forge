#!/usr/bin/env bash
# Pokemon Showdown Forge — one-click installer for Linux.
# Copies the app to ~/.local/share/showdown-registry-toolkit, creates a
# desktop/menu launcher, and checks Python 3 + Node.js. No sudo needed.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$SCRIPT_DIR"; [ -d "$SRC/src" ] || SRC="$(cd "$SCRIPT_DIR/.." && pwd)"
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/showdown-registry-toolkit"
echo "Installing Pokemon Showdown Forge to $DEST"
[ -x "$SRC/runtime/python/bin/python3" ] || command -v python3 >/dev/null || { echo "Use the portable edition: Python/Tkinter/Node are embedded, nothing to install."; exit 1; }
[ -x "$SRC/runtime/node/bin/node" ] || command -v node >/dev/null || echo "Warning: Node.js not found; use the portable edition (Node embedded)."
python3 -c "import tkinter" 2>/dev/null || echo "Warning: Tkinter missing. On Debian/Ubuntu: sudo apt install python3-tk"
mkdir -p "$DEST"
cp -R "$SRC/src" "$DEST/"
[ -d "$SRC/runtime" ] && cp -R "$SRC/runtime" "$DEST/"
[ -d "$SRC/node_modules" ] && cp -R "$SRC/node_modules" "$DEST/"
[ -d "$SRC/runtime" ] && cp -R "$SRC/runtime" "$DEST/"
[ -d "$SRC/node_modules" ] && cp -R "$SRC/node_modules" "$DEST/"
cp "$SRC/package.json" "$DEST/" 2>/dev/null || true
command -v npm >/dev/null && (cd "$DEST" && npm install --ignore-scripts --no-audit --no-fund >/dev/null 2>&1 || echo "Warning: @smogon/calc install failed; damage calc may be unavailable")
mkdir -p "$DEST/data"
[ -f "$DEST/data/usernames.txt" ] || : > "$DEST/data/usernames.txt"
cat > "$DEST/run.sh" <<EOF
#!/usr/bin/env bash
cd "$DEST/src" && if [ -x "$DEST/runtime/python/bin/python3" ]; then exec "$DEST/runtime/python/bin/python3" showdown_registry_app.py; else exec python3 showdown_registry_app.py; fi
EOF
chmod +x "$DEST/run.sh"
APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$APPS"
cat > "$APPS/pokemon-showdown-forge.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Pokemon Showdown Forge
Comment=Unofficial tool, not affiliated with Pokémon, Nintendo, Game Freak, Smogon or Pokémon Showdown. Public replays, dashboard, live tournament, battle analyzer
Exec=$DEST/run.sh
Terminal=false
Categories=Game;Utility;
EOF
chmod +x "$APPS/pokemon-showdown-forge.desktop"
rm -f "$APPS/showdown-registry-toolkit.desktop"  # pre-rename menu entry
cp "$APPS/pokemon-showdown-forge.desktop" "$HOME/Desktop/Pokemon Showdown Forge.desktop" 2>/dev/null || true
chmod +x "$HOME/Desktop/Pokemon Showdown Forge.desktop" 2>/dev/null || true
echo "Done. Launch it from your applications menu or desktop: Pokemon Showdown Forge"
