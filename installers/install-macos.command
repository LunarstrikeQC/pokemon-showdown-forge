#!/usr/bin/env bash
# Pokemon Showdown Forge — one-click installer for macOS.
# Double-click this file. Copies the app to the existing
# ~/Applications/Showdown Registry Toolkit folder (name kept so your
# username list/settings survive the rename) and creates a double-clickable launcher. No sudo needed.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$SCRIPT_DIR"; [ -d "$SRC/src" ] || SRC="$(cd "$SCRIPT_DIR/.." && pwd)"
DEST="$HOME/Applications/Showdown Registry Toolkit"
echo "Installing Pokemon Showdown Forge to $DEST"
[ -x "$SRC/runtime/python/bin/python3" ] || command -v python3 >/dev/null || { echo "Use the portable edition: Python/Tkinter/Node are embedded, nothing to install."; read -r -p "Press Enter to close"; exit 1; }
[ -x "$SRC/runtime/node/bin/node" ] || command -v node >/dev/null || echo "Warning: Node.js not found; use the portable edition (Node embedded)."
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
cat > "$DEST/Pokemon Showdown Forge.command" <<EOF
#!/usr/bin/env bash
cd "$DEST/src" && if [ -x "$DEST/runtime/python/bin/python3" ]; then exec "$DEST/runtime/python/bin/python3" showdown_registry_app.py; else exec python3 showdown_registry_app.py; fi
EOF
chmod +x "$DEST/Pokemon Showdown Forge.command"
ln -sf "$DEST/Pokemon Showdown Forge.command" "$HOME/Desktop/Pokemon Showdown Forge.command" 2>/dev/null || true
echo "Done. Double-click 'Pokemon Showdown Forge' on your Desktop."
read -r -p "Press Enter to close"
