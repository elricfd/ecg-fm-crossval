#!/bin/sh
# ptb-xl 1.0.3 + ecg-arrhythmia 1.0.0 (chapman-shaoxing/ningbo) from physionet's open s3 mirror; resumable
set -e
cd "$(dirname "$0")/raw"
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
awk '{print $1"  "$2}' SHA256SUMS.txt | shasum -a 256 -c --quiet - && echo chapman ok
