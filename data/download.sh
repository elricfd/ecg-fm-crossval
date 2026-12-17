#!/bin/sh
# ptb-xl 1.0.3 + ecg-arrhythmia 1.0.0 (chapman-shaoxing/ningbo) from physionet's open s3 mirror, code-test from zenodo; resumable
set -e
mkdir -p "$(dirname "$0")/raw" && cd "$(dirname "$0")/raw"
sha256() { if command -v sha256sum >/dev/null; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }  # fedora ships no shasum
S3=https://physionet-open.s3.amazonaws.com

# ptb-xl: one zip, keep 500 hz records and csvs
if [ ! -f ptb-xl/ptbxl_database.csv ]; then
  curl -fC - -o ptb-xl.zip $S3/ptb-xl/ptb-xl-1.0.3.zip
  unzip -q ptb-xl.zip -x '*/records100/*'
  mv ptb-xl-*/ ptb-xl
  rm ptb-xl.zip
fi

# chapman: per-file, listed in SHA256SUMS
A=$S3/ecg-arrhythmia/1.0.0
mkdir -p ecg-arrhythmia && cd ecg-arrhythmia
curl -fs -o SHA256SUMS.txt $A/SHA256SUMS.txt
awk '{print $2}' SHA256SUMS.txt | while read f; do [ -s "$f" ] || echo "$f"; done |
  xargs -P 32 -I{} curl -fs --create-dirs --retry 5 -o {} $A/{}
awk '{print $1"  "$2}' SHA256SUMS.txt | sha256 -c --quiet - && echo chapman ok

# code-test (ribeiro 2020, zenodo 3765780, cc by 4.0): 827 tracings; data.zip md5 from the zenodo record
mkdir -p ../code-test && cd ../code-test
curl -fC - -L --retry 5 -o data.zip "https://zenodo.org/records/3765780/files/data.zip?download=1"
echo "cef8fe457abf4b8f66a34dc1269b4ced  data.zip" | md5sum -c --quiet - 2>/dev/null || [ "$(md5 -q data.zip 2>/dev/null)" = cef8fe457abf4b8f66a34dc1269b4ced ] || { echo "code-test md5 mismatch"; exit 1; }
[ -f data/ecg_tracings.hdf5 ] || unzip -q data.zip
echo code-test ok
