#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
npm run build
python3.12 check.py
cd src-tauri
cargo build --locked --features custom-protocol
cargo test --locked
runner="$PWD/target/debug/engine/runner"
fixture="$(realpath ../runtime/Orbit.lume)"
temp=$(mktemp -d)
cd "$temp"
clean=(env -i PATH=/usr/bin:/bin HOME="$temp" SDL_VIDEODRIVER=invalid)
"${clean[@]}" "$runner" check @ auto
"${clean[@]}" "$runner" inspect "$fixture" auto >/dev/null
"${clean[@]}" "$runner" bench @ cpu
"${clean[@]}" "$runner" bench @ gl || echo 'GL non verificato'
env -i PATH=/usr/bin:/bin HOME="$temp" SDL_VIDEODRIVER=dummy "$runner" test "$fixture" auto
env -i PATH=/usr/bin:/bin HOME="$temp" SDL_VIDEODRIVER=dummy "$runner" test "$fixture" auto 2 0 30 0
