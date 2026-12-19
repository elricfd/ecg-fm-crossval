# ECG models across datasets

On the Shaoxing recordings, ECG-FM scored 0.869 macro AUROC using its last layer and 0.945 using layer 6. That put it ahead of HuBERT-ECG. ST-MEM scored highest either way.

The probes trained on PTB-XL with each encoder frozen. Fold 9 determined which layer to use. All three encoders had seen unlabelled recordings from both Chinese sites during pretraining.

| Layer selected on fold 9 | PTB-XL fold 10 | Shaoxing | Ningbo | CODE-test |
|---|---:|---:|---:|---:|
| ECG-FM layer 6 | 0.972 | 0.945 | 0.943 | 0.952 |
| HuBERT-ECG base layer 4 | 0.934 | 0.923 | 0.916 | 0.944 |
| ST-MEM block 8 | 0.975 | 0.962 | 0.956 | 0.969 |

CODE-test had enough positives for three labels. The other columns average eight. The [three-label comparison](FINDINGS.md#layer-selection) uses the same labels across all four datasets.

[Results by label](results/compare.md) · [Redraw the figures](FINDINGS.md#redraw-the-figures) · [Run the comparison](FINDINGS.md#reproduce-the-comparison)
