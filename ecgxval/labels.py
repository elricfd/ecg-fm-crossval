"""shared label set: ptb-xl scp codes and chapman (ecg-arrhythmia) snomed codes per class.

ptb-xl side follows the physionet challenge 2021 scp->snomed mapping (checked in tests/test_labels.py),
except two deliberate deviations, both narrower than the challenge:
  SR: challenge also maps NORM to sinus rhythm (incl. records coded SBRAD); chapman SR is rhythm only
  PAC: challenge also maps SVARR (any supraventricular arrhythmia) to supraventricular premature beats
any listed scp code counts as positive whatever its likelihood value (rhythm codes carry 0.0).
AF_AFL: atrial fibrillation and flutter merged, because chapman's ningbo part codes fibrillation as flutter
  (0 AF codes, 7615 AFL codes; byte-identical recordings are AF in shaoxing and AFL in ningbo)
codetest (Ribeiro 2020 test set) has 6 binary labels, five map onto NAMES (CODETEST_MAP); the other five NAMES are NaN there
  (unannotated, not negative) and LBBB is unused. its AF is mapped to AF_AFL; whether its AF includes flutter is not documented.
excluded: lbbb, chapman gives lbbb, left anterior and left posterior fascicular block the same code 164909002.
"""
import ast
import numpy as np

LABELS = {  # name: (ptb-xl scp codes, chapman snomed codes)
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
    """scp_codes column (str or dict) -> (n, n_labels) uint8"""
    rows = [set(ast.literal_eval(s) if isinstance(s, str) else s) for s in scp_codes]
    return np.array([[bool(r & LABELS[n][0]) for n in NAMES] for r in rows], dtype=np.uint8)


def snomed_targets(code_lists):
    """list of snomed code lists -> (n, n_labels) uint8"""
    rows = [set(c) for c in code_lists]
    return np.array([[bool(r & LABELS[n][1]) for n in NAMES] for r in rows], dtype=np.uint8)


CODETEST_MAP = {"AF": "AF_AFL", "SB": "SB", "ST": "STach", "1dAVb": "IAVB", "RBBB": "RBBB"}  # gold_standard.csv column -> name


def codetest_targets(gold):
    """gold_standard.csv DataFrame -> (n, n_labels) float, NaN for labels codetest does not annotate"""
    y = np.full((len(gold), len(NAMES)), np.nan)
    for src, dst in CODETEST_MAP.items():
        y[:, NAMES.index(dst)] = gold[src].values
    return y
