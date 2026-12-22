#!/usr/bin/env bash
set -eu -o pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
if [ "$#" -ne 2 ] || [ -e "$2" ]; then echo "Usage: $0 PINNED_PRECIOUS_GIT_DIR NEW_OUTPUT_DIR" >&2; exit 2; fi
src=$(cd "$1" && pwd); mkdir "$2"; out=$(cd "$2" && pwd)
stage=$(mktemp -d); trap 'rm -rf "$stage"' EXIT
python3 "$ROOT/tools/stage_precious.py" "$src" "$stage/TamaPoke" --relay "${K151_TLS_RELAY:-}"
python3 "$ROOT/tools/generate_zh_tw_font.py" --u8g2 "${U8G2_SOURCE_DIR:-$ROOT/.deps/u8g2}" --out "$stage/TamaPoke/tpk_zh_tw_font.h"
python3 "$ROOT/tools/check_stackchan_partitions.py"
libs="$(arduino-cli config get directories.user)/libraries"
python3 "$ROOT/tools/patch_stackchan_m5gfx.py" "$libs/M5GFX" --check
python3 "$ROOT/tools/patch_stackchan_boot_trace.py" "$libs" --check
# The generic Arduino preset uses 3 MiB. Read *both* slots of the independently
# checked K151 layout; never use the board's 16 MiB generic upload ceiling.
slot=$(PYTHONPATH="$ROOT/tools" python3 -c 'from stackchan_review import expected_layout; a=[r["size"] for r in expected_layout() if r["type"]==0]; assert a==[0x4f0000,0x4f0000]; print(min(a))')
arduino-cli compile --build-property "upload.maximum_size=$slot" --fqbn 'esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=16M,PSRAM=enabled,PartitionScheme=app3M_fat9M_16MB' \
 --build-property 'compiler.cpp.extra_flags=-DBOARD_STACKCHAN=1 -DTPK_BOOT_TRACE=1' \
 --build-property 'compiler.c.elf.extra_flags=-Wl,--wrap=nvs_flash_init' --build-path "$stage/work" --output-dir "$stage/bin" "$stage/TamaPoke"
# No bootloader, merged image, partition binary or uploader in this deliverable.
srcbin="$stage/bin/TamaPoke.ino.bin"
PYTHONPATH="$ROOT/tools" python3 - "$stage/bin" "$slot" <<'CHECK'
from pathlib import Path
import sys
from stackchan_review import expected_layout,parse_table,validate_esp_image
d=Path(sys.argv[1]); contents=(d/"TamaPoke.ino.bin").read_bytes()
if parse_table((d/"TamaPoke.ino.partitions.bin").read_bytes())!=expected_layout():
    sys.exit("Compiler binary partition table differs from observed K151")
if not 0 < len(contents) <= int(sys.argv[2]):sys.exit("Image exceeds the physical app slot")
validate_esp_image(contents)
print("Verified ESP32-S3 image and all seven original partition entries.")
CHECK
cp "$srcbin" "$out/K151-Precious-1.63-app-NOT-FOR-FLASH.bin"
cp "$ROOT/boards/stackchan/precious/README.md" "$ROOT/boards/stackchan/precious/UNIFONT-OFL.txt" "$ROOT/THIRD_PARTY_NOTICES.md" "$stage"/TamaPoke/PRECIOUS-* "$out/"
printf 'K151=%s\nPrecious=%s\nslot_bytes=%s\nimage_bytes=%s\n' "$(git -C "$ROOT" rev-parse HEAD)" "$(git -C "$src" rev-parse HEAD)" "$((0x4f0000))" "$(wc -c < "$srcbin")" > "$out/BUILD.txt"
(cd "$out" && sha256sum ./* > SHA256SUMS && sha256sum -c SHA256SUMS)
