#!/bin/sh
set -e

HERE="$(cd "$(dirname "$0")/.." && pwd)"
echo "Installing NPAX OSINT from $HERE"

pkg update -y >/dev/null 2>&1 || true
pkg install -y python curl >/dev/null 2>&1 || true
pip install phonenumbers rich pyfiglet --break-system-packages >/dev/null 2>&1 || true

cp "$HERE/npax_osint.py" "$HOME/npax_osint.py"
chmod +x "$HOME/npax_osint.py"

echo "✔ Instalasi selesai"
echo "Jalankan dengan: python ~/npax_osint.py"
