#!/bin/sh
set -e

REPO="StevensXD/osint-npax"
DEST="${NPAX_HOME:-$HOME/.local/share/osint-npax}"
CACHE="$HOME/.npax/cache"

NC=''; GRN=''; RED=''; CYN=''; PRI=''
if [ -t 1 ]; then
    NC='\033[0m'; GRN='\033[38;5;34m'; RED='\033[38;5;196m'
    CYN='\033[38;5;39m'; PRI='\033[38;5;208m'
fi
ok()   { printf "  ${GRN}✔${NC}  %s\n" "$1"; }
err()  { printf "  ${RED}✖${NC}  %s\n" "$1" >&2; }
info() { printf "  ${CYN}ℹ${NC}  %s\n" "$1"; }
run()  { printf "  ${PRI}❯${NC}  %s\n" "$1"; }

run "NPAX OSINT Installer"

if [ ! -d /data/data/com.termux ]; then
    err "Harus jalan di Termux."
    exit 1
fi

mkdir -p "$CACHE"

if command -v curl >/dev/null 2>&1; then
    DL_CURL=1
elif command -v wget >/dev/null 2>&1; then
    DL_CURL=0
else
    err "curl/wget tidak ada. Jalankan: pkg install curl"
    exit 1
fi

fetch() {
    if [ "$DL_CURL" = 1 ]; then
        curl -fsSL --max-time 60 -o "$2" "$1"
    else
        wget -q -T 60 -O "$2" "$1"
    fi
}

run "Ambil release terbaru dari GitHub..."
rel="$CACHE/latest.json"
fetch "https://api.github.com/repos/$REPO/releases/latest" "$rel" || {
    err "Gagal akses GitHub API."
    exit 1
}

tag=$(sed -n 's/.*"tag_name"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$rel" | head -1)
tb_url=$(sed -n 's/.*"browser_download_url"[[:space:]]*:[[:space:]]*"\(.*\.tar\.gz\)".*/\1/p' "$rel" | head -1)
sh_url=$(sed -n 's/.*"browser_download_url"[[:space:]]*:[[:space:]]*"\(.*\.sha256\)".*/\1/p' "$rel" | head -1)

[ -z "$tag" ] && { err "Tag release tidak ketemu."; exit 1; }
if [ -z "$tb_url" ] || [ -z "$sh_url" ]; then
    err "Tarball/checksum tidak ada."
    exit 1
fi

info "Release: $tag"
tb="$CACHE/$(basename "$tb_url")"
shf="$CACHE/$(basename "$sh_url")"

fetch "$tb_url" "$tb" || { err "Download tarball gagal."; exit 1; }
fetch "$sh_url" "$shf" || { err "Download checksum gagal."; exit 1; }

if command -v sha256sum >/dev/null 2>&1; then
    actual=$(sha256sum "$tb" | awk '{print $1}')
else
    actual=$(shasum -a 256 "$tb" | awk '{print $1}')
fi
expected=$(awk '{print $1}' "$shf")
if [ "$actual" != "$expected" ]; then
    err "SHA-256 tidak cocok."
    exit 1
fi
ok "SHA-256 verified"

tmp="$CACHE/.install.$$"
rm -rf "$tmp"; mkdir -p "$tmp"
tar -xzf "$tb" -C "$tmp" || { err "Extract gagal."; exit 1; }

if [ ! -f "$tmp/bin/npax-install" ]; then
    err "Tarball tidak valid (bin/npax-install tidak ada)."
    rm -rf "$tmp"
    exit 1
fi

rm -rf "$DEST.old"
[ -d "$DEST" ] && mv "$DEST" "$DEST.old"
mkdir -p "$(dirname "$DEST")"
mv "$tmp" "$DEST"
rm -rf "$DEST.old"
chmod +x "$DEST/bin/npax-install"
ok "NPAX OSINT $tag terpasang di $DEST"

run "Menjalankan installer..."
exec sh "$DEST/bin/npax-install"
