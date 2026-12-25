#!/usr/bin/env bash
# Showdown Registry Toolkit — one-click installer for macOS.
# Double-click this file. Copies the app to ~/Applications/Showdown Registry
# Toolkit and creates a double-clickable launcher. No sudo needed.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$SCRIPT_DIR"; [ -d "$SRC/src" ] || SRC="$(cd "$SCRIPT_DIR/.." && pwd)"
DEST="$HOME/Applications/Showdown Registry Toolkit"
echo "Installing Showdown Registry Toolkit to $DEST"
command -v python3 >/dev/null || { echo "Python 3 is required: https://www.python.org/downloads/"; read -r -p "Press Enter to close"; exit 1; }
command -v node >/dev/null || echo "Warning: Node.js not found (needed for username collection / live battles): https://nodejs.org/"
mkdir -p "$DEST"
cp -R "$SRC/src" "$DEST/"
cp "$SRC/package.json" "$DEST/" 2>/dev/null || true
command -v npm >/dev/null && (cd "$DEST" && npm install --ignore-scripts --no-audit --no-fund >/dev/null 2>&1 || echo "Warning: @smogon/calc install failed; damage calc may be unavailable")
mkdir -p "$DEST/data"
[ -f "$DEST/data/usernames.txt" ] || : > "$DEST/data/usernames.txt"
cat > "$DEST/Showdown Registry Toolkit.command" <<EOF
#!/usr/bin/env bash
cd "$DEST/src" && exec python3 showdown_registry_app.py
EOF
chmod +x "$DEST/Showdown Registry Toolkit.command"
ln -sf "$DEST/Showdown Registry Toolkit.command" "$HOME/Desktop/Showdown Registry Toolkit.command" 2>/dev/null || true
echo "Done. Double-click 'Showdown Registry Toolkit' on your Desktop."
read -r -p "Press Enter to close"
