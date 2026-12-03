#!/bin/bash
# Odtwarza katalog data/ (jest w .gitignore) z publicznych źródeł i sprawdza sumy kontrolne z laptopa, na którym liczono wyniki.
# Użycie (z dowolnego miejsca):  bash scripts/fetch_data.sh          # PY=python — inny interpreter niż .venv/bin/python
# Wymaga: curl, unzip, git oraz Pythona z numpy i torch (requirements.txt). Ponowne uruchomienie pomija to, co już jest.
#
# NIE da się odtworzyć z sieci (zbudowane lokalnie; potrzebne tylko do powtórek Iteracji 1–15 i 54–56) — skopiować z laptopa:
#   data/corpus.bin  strony man z macOS, 24 308 705 B, sha256 6332a4d907d3e0e1…
#   data/code.bin    źródła biblioteki standardowej Pythona, 12 735 525 B, sha256 9c29d9ec84506c4b…
#   data/ckpt68/     punkty kontrolne sondy z Iteracji 68
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
HF=https://huggingface.co/datasets/BabyLM-community
sha() { if command -v sha256sum >/dev/null; then sha256sum "$@"; else shasum -a 256 "$@"; fi | cut -c1-64; }
check() { if [ "$2" = "$3" ]; then echo "OK        $1"; else echo "ZŁA SUMA  $1: $2 (oczekiwana $3)"; exit 1; fi; }

# 1. enwik8 — pierwsze 100 MB Wikipedii (arena „bity na bajt”)
mkdir -p data/dl_enwik8
[ -f data/dl_enwik8/enwik8 ] || { curl -fsSL -o data/dl_enwik8/enwik8.zip https://mattmahoney.net/dc/enwik8.zip; unzip -o -q data/dl_enwik8/enwik8.zip -d data/dl_enwik8; }
check enwik8 "$(sha data/dl_enwik8/enwik8)" 2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8

# 2. BabyLM 2026 Strict-Small — dokładnie 10 mln słów (licencja MIT) → train.bin
mkdir -p data/babylm10m
for f in bnc_spoken childes gutenberg open_subtitles simple_wiki switchboard; do
  [ -s "data/babylm10m/$f.train.txt" ] || curl -fsSL -o "data/babylm10m/$f.train.txt" "$HF/BabyLM-2026-Strict-Small/resolve/main/$f.train.txt"
done
check "BabyLM (6 plików)" "$(cat data/babylm10m/*.train.txt | sha)" d2bbe16e7ed6478307ce619df76f1e27b315cf9b80a230ba60dd31f1699b81a6
[ -f data/babylm10m/train.bin ] || "$PY" -I scripts/build_babylm.py
check train.bin "$(sha data/babylm10m/train.bin)" 51d12ceedb840d2a2c0d7a972b926716f4b37e1b6dd2b339b390a29624a95f3d

# 3. BLiMP w wersji filtrowanej BabyLM — 67 zestawów; plik <zestaw>/<coś>.parquet zapisywany jako data/blimp/<zestaw>.parquet
mkdir -p data/blimp
curl -fsSL "https://huggingface.co/api/datasets/BabyLM-community/BabyLM-BLIMP-Filtered" |
  "$PY" -I -c "import json, sys; print('\n'.join(s['rfilename'] for s in json.load(sys.stdin)['siblings'] if s['rfilename'].endswith('.parquet')))" |
  while read -r f; do
    o="data/blimp/$(dirname "$f").parquet"
    [ -s "$o" ] || curl -fsSL -o "$o" "$HF/BabyLM-BLIMP-Filtered/resolve/main/$f"
  done
check "BLiMP (67 zestawów)" "$(cat $(ls data/blimp/*.parquet | LC_ALL=C sort) | sha)" 62caaea8339920c76abdd3930511334f398284d877d49a3bcf4ebe577d66c59a

# 4. Korpus klas słów (Iteracje 74–80); bez sumy — skupienia liczone w float32 mogą się różnić między platformami
[ -f data/babylm10m/cls254_meta.npz ] || "$PY" scripts/build_class_corpus.py

# 5. Model ramienia SO-ARM100 z mujoco_menagerie (ta sama rewizja co w Iteracjach 17–25); tylko symulacja
if [ ! -d data/dl_menagerie/repo/trs_so_arm100 ]; then
  mkdir -p data/dl_menagerie
  git clone -q --filter=blob:none --sparse https://github.com/google-deepmind/mujoco_menagerie.git data/dl_menagerie/repo
  git -C data/dl_menagerie/repo sparse-checkout set trs_so_arm100
  git -C data/dl_menagerie/repo checkout -q 79a68d43c43bf2a2b281495be4c0fe7759506db2
fi
echo "OK        SO-ARM100 ($(git -C data/dl_menagerie/repo rev-parse --short HEAD))"
echo "Gotowe. Brakuje tylko plików lokalnych z nagłówka tego skryptu (potrzebne do powtórek starych iteracji)."
