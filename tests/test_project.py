import json, hashlib
import numpy as np
from pathlib import Path
from src.train import split, augment


def read(name):
    return json.load(open("reports/" + name + ".json"))


def test_split():
    X, y, a, v, t = split()
    assert (len(a), len(v), len(t)) == (1167, 270, 360)
    assert len(set(np.r_[a, v, t])) == len(y)
    assert all(len(np.unique(y[i])) == 10 for i in (a, v, t))
    assert (
        read("snapshot")["sha256"]
        == hashlib.sha256(X.tobytes() + y.tobytes()).hexdigest()
    )


def test_noise():
    x = split()[0][:5]
    z = augment(x, 0.08)
    assert z.shape == (10, 64) and z.min() >= 0 and z.max() <= 1
    assert np.array_equal(x, z[:5]) and not np.array_equal(x, z[5:])


def test_quality():
    m = read("results")["metrics"]
    assert m["macro_f1"] >= 0.94 and m["accepted_accuracy"] >= 0.98


def test_bundle():
    f = Path("app/model.js")
    assert hashlib.sha256(f.read_bytes()).hexdigest() == read("registry")["sha256"]
    m = json.loads(f.read_text().split("=", 1)[1])
    for e in m["examples"]:
        z = (
            np.maximum(0, np.array(e["x"]) @ m["weights"][0] + m["bias"][0])
            @ m["weights"][1]
            + m["bias"][1]
        )
        p = np.exp(z - max(z))
        assert np.allclose(p / p.sum(), e["p"])


def test_trace():
    r = read("agents")
    assert r["max_delta"] < 1e-10
    assert [i["result"]["route"] for i in r["traces"]] == [
        "accept",
        "review",
        "accept",
        "conflict",
        "blank",
    ]
    assert len(r["queries"]) == 16
