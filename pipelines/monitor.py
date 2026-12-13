"""Local drift report on 64 normalized features per row, or a built-in stress test."""

import sys, json, hashlib
import numpy as np
from pathlib import Path
from sklearn.datasets import load_digits
from scipy.spatial.distance import jensenshannon

X = load_digits().data / 16
snap = json.load(open("reports/snapshot.json"))
ref = X[snap["train"]]
incoming = (
    np.load(sys.argv[1], allow_pickle=False)
    if len(sys.argv) > 1
    else X[snap["test"]] * 0.45
)
if (
    incoming.ndim != 2
    or incoming.shape[1] != 64
    or len(incoming) == 0
    or not np.all(np.isfinite(incoming) & (incoming >= 0) & (incoming <= 1))
):
    raise ValueError("Expected normalized rows of 64 finite intensities")


def hist(z):
    return np.histogram(z.mean(axis=1), bins=np.linspace(0, 1, 21))[0] + 1


dist = float(jensenshannon(hist(ref), hist(incoming), base=2))
report = dict(
    mode="window" if len(sys.argv) > 1 else "synthetic brightness stress",
    reference=float(ref.mean()),
    window=float(incoming.mean()),
    count=len(incoming),
    js_distance=dist,
    provisional_threshold=0.15,
    investigate=dist > 0.15,
)
print(report)
Path("reports/drift.json").write_text(json.dumps(report, indent=2))
