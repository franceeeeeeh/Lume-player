#!/bin/bash
# Developer bootstrap. Nothing is installed outside this project by the script
# apart from the normal npm, pip and Cargo caches.
set -euo pipefail
cd "$(dirname "$0")"
[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]] || { echo "Usa Terminale nativo su Mac Apple Silicon."; exit 1; }
xcode-select -p
for tool in python3.12 node npm rustc cargo; do
  command -v "$tool" >/dev/null || { echo "Manca $tool. Consulta README.md"; exit 1; }
done
python3.12 -c 'import platform,sys; sys.exit(0 if platform.machine()=="arm64" else "Serve Python 3.12 arm64")'
node -e 'const [major,minor]=process.versions.node.split(".").map(Number); if (process.arch!=="arm64" || major<22 || (major===22 && minor<12)) throw Error("Serve Node 22.12+ arm64")'
rustc -vV | grep 'host: aarch64-apple-darwin'
for cover in signal gridline drift; do
  test -s "public/$cover.jpg" || { echo "Missing demo cover: $cover"; exit 1; }
done
npm ci
bash runtime/prepare.sh
python3.12 check.py
npm run tauri build -- --bundles app
root="$PWD"
app="$root/src-tauri/target/release/bundle/macos/Lume Player.app"
mkdir -p "$root/output"
dmg="$root/output/Lume-Player-0.2.2-arm64.dmg"
runner="$app/Contents/Resources/engine/runner"
test -x "$runner" || { echo "Runner mancante: $runner"; exit 1; }
codesign --force --sign - "$runner"
codesign --force --sign - "$app"
codesign --verify --deep --strict --verbose=2 "$app"
runtime/.env/bin/python audit_bundle.py "$app" >output/otool.txt
tmp=$(mktemp -d)
mkdir -p "$tmp/image" "$tmp/mounted" "$tmp/install" "$tmp/profile" "$tmp/temp"
ditto "$app" "$tmp/image/Lume Player.app"
ln -s /Applications "$tmp/image/Applications"
hdiutil create -ov -volname "Lume Player" -srcfolder "$tmp/image" -format UDZO "$dmg"
hdiutil verify "$dmg"
hdiutil attach -readonly -nobrowse -mountpoint "$tmp/mounted" "$dmg"
trap 'hdiutil detach "$tmp/mounted" >/dev/null || true' EXIT
test "$(readlink "$tmp/mounted/Applications")" = /Applications
installed="$tmp/install/Lume Player.app"
ditto "$tmp/mounted/Lume Player.app" "$installed"
hdiutil detach "$tmp/mounted"
trap - EXIT
codesign --verify --deep --strict "$installed"
runner="$installed/Contents/Resources/engine/runner"
exe=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleExecutable' "$installed/Contents/Info.plist")
printf 'App: %s\nDMG: %s\nAudit: %s/output/otool.txt\nTest: %s\n' "$app" "$dmg" "$root" "$tmp"
shasum -a 256 "$dmg"
clean=(/usr/bin/env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin HOME="$tmp/profile" CFFIXED_USER_HOME="$tmp/profile" TMPDIR="$tmp/temp/" LANG=en_US.UTF-8)
cd /
"${clean[@]}" "$runner" check @ auto
for demo in signal gridline drift; do
  "${clean[@]}" "$runner" signal-test "builtin:$demo" cpu || { echo "Bundled demo failed: $demo"; exit 1; }
done
"${clean[@]}" "$runner" inspect "$root/runtime/Orbit.lume" auto >/dev/null
"${clean[@]}" "$runner" bench @ cpu
"${clean[@]}" "$runner" bench @ gl || echo "OpenGL offscreen non verificato. Rimane CPU."
"${clean[@]}" "$installed/Contents/MacOS/$exe" >"$root/output/launch.log" 2>&1 &
pid=$!
sleep 6
kill -0 "$pid" || { cat "$root/output/launch.log"; exit 1; }
grep -q 'frontend ready' "$root/output/launch.log" || { echo 'Avvio frontend non confermato. Controlla output/launch.log'; exit 1; }
echo "Processo attivo dopo 6 secondi. Controlla la finestra e chiudi la copia di prova prima di installare."
