#!/bin/sh
# PTB-XL 1.0.3 and ecg-arrhythmia 1.0.0 from PhysioNet S3, CODE-test from Zenodo
set -e
mkdir -p "$(dirname "$0")/raw" && cd "$(dirname "$0")/raw"
sha256() { if command -v sha256sum >/dev/null; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
S3=https://physionet-open.s3.amazonaws.com

# only 500 Hz records and metadata needed
if [ ! -f ptb-xl/ptbxl_database.csv ]; then
  curl -fC - -o ptb-xl.zip $S3/ptb-xl/ptb-xl-1.0.3.zip
  unzip -q ptb-xl.zip -x '*/records100/*'
  mv ptb-xl-*/ ptb-xl
  rm ptb-xl.zip
fi

A=$S3/ecg-arrhythmia/1.0.0
mkdir -p ecg-arrhythmia && cd ecg-arrhythmia
curl -fs -o SHA256SUMS.txt $A/SHA256SUMS.txt
awk '{print $2}' SHA256SUMS.txt | while read f; do [ -s "$f" ] || echo "$f"; done |
  xargs -P 32 -I{} curl -fs --create-dirs --retry 5 -o {} $A/{}
awk '{print $1"  "$2}' SHA256SUMS.txt | sha256 -c --quiet - && echo chapman ok

# data.zip MD5 from Zenodo 3765780 (Ribeiro 2020, CC BY 4.0, 827 tracings)
mkdir -p ../code-test && cd ../code-test
curl -fC - -L --retry 5 -o data.zip "https://zenodo.org/records/3765780/files/data.zip?download=1"
echo "cef8fe457abf4b8f66a34dc1269b4ced  data.zip" | md5sum -c --quiet - 2>/dev/null || [ "$(md5 -q data.zip 2>/dev/null)" = cef8fe457abf4b8f66a34dc1269b4ced ] || { echo "code-test md5 mismatch"; exit 1; }
[ -f data/ecg_tracings.hdf5 ] || unzip -q data.zip
echo code-test ok
