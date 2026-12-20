"""Map PTB-XL SCP and Chapman SNOMED codes to shared labels.

The Challenge 2021 mapping differs in two places (tests/test_labels.py).
SR excludes NORM alone because even SBRAD records can carry NORM. PAC
excludes SVARR, which covers other supraventricular arrhythmias too.
Presence of a code counts regardless of likelihood. Rhythm codes can have 0.0.

Ningbo has 7,615 AFL codes and no AF codes. Identical tracings labelled AF
in Shaoxing carry AFL in Ningbo, so AF_AFL combines both. Chapman uses
164909002 for LBBB and both left fascicular blocks, so LBBB is excluded.

Five of the six CODE-test labels map to NAMES. AF maps to AF_AFL, although
flutter coverage is unknown. The five unannotated targets remain NaN.
"""
import ast
import numpy as np

LABELS = {  # shared label mapped to (PTB-XL SCP codes, Chapman SNOMED codes)
    "AF_AFL": ({"AFIB", "AFLT"}, {"164889003", "164890007"}),
    "SR":    ({"SR"}, {"426783006"}),
    "SB":    ({"SBRAD"}, {"426177001"}),
    "STach": ({"STACH"}, {"427084000"}),
    "SA":    ({"SARRH"}, {"427393009"}),
    "IAVB":  ({"1AVB"}, {"270492004"}),
    "RBBB":  ({"CRBBB"}, {"59118001", "713427006"}),
    "LVH":   ({"LVH", "VCLVH"}, {"164873001"}),
    "PVC":   ({"PVC"}, {"17338001", "427172004"}),
    "PAC":   ({"PAC"}, {"284470004"}),
}
NAMES = list(LABELS)


def ptbxl_targets(scp_codes):
    """Convert SCP dictionaries or their string representations to uint8 targets in NAMES order."""
    rows = [set(ast.literal_eval(s) if isinstance(s, str) else s) for s in scp_codes]
    return np.array([[bool(r & LABELS[n][0]) for n in NAMES] for r in rows], dtype=np.uint8)


def snomed_targets(code_lists):
    """Convert per-record SNOMED code lists to a uint8 matrix in NAMES order."""
    rows = [set(c) for c in code_lists]
    return np.array([[bool(r & LABELS[n][1]) for n in NAMES] for r in rows], dtype=np.uint8)


CODETEST_MAP = {"AF": "AF_AFL", "SB": "SB", "ST": "STach", "1dAVb": "IAVB", "RBBB": "RBBB"}


def codetest_targets(gold):
    """Map gold_standard.csv to float targets in NAMES order, with NaN for unannotated labels."""
    y = np.full((len(gold), len(NAMES)), np.nan)
    for src, dst in CODETEST_MAP.items():
        y[:, NAMES.index(dst)] = gold[src].values
    return y
