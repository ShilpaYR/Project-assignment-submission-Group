"""Run from the repository root with python -m src.train."""

import json, hashlib
from pathlib import Path
import numpy as np
import optuna, mlflow
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import *
from tensorboardX import SummaryWriter
import matplotlib.pyplot as plt

C = json.load(open("configs/train.json"))
S = C["seed"]
R = Path("reports")


def save(name, data):
    Path(name).write_text(json.dumps(data, indent=2))


def split():
    X, y = load_digits(return_X_y=True)
    X = X / 16
    a, t = train_test_split(
        np.arange(len(y)), test_size=0.2, stratify=y, random_state=S
    )
    a, v = train_test_split(a, test_size=0.1875, stratify=y[a], random_state=S)
    return X, y, a, v, t


def augment(x, noise):
    return np.vstack(
        [x, np.clip(x + np.random.default_rng(S).normal(0, noise, x.shape), 0, 1)]
    )


def fit(x, y, width, lr, noise):
    return MLPClassifier(
        hidden_layer_sizes=(width,),
        learning_rate_init=lr,
        max_iter=C["epochs"],
        random_state=S,
    ).fit(augment(x, noise) if noise else x, np.tile(y, 2) if noise else y)


def chart(name):
    plt.tight_layout()
    plt.savefig(R / "figures" / f"{name}.png", dpi=145)
    plt.close()


def train():
    X, y, a, v, t = split()
    save(
        R / "snapshot.json",
        dict(
            sha256=hashlib.sha256(X.tobytes() + y.tobytes()).hexdigest(),
            train=a.tolist(),
            validation=v.tolist(),
            test=t.tolist(),
        ),
    )
    plt.figure(figsize=(8, 4))
    for i, idx in enumerate([a, v, t]):
        plt.bar(
            np.arange(10) + 0.25 * (i - 1),
            np.bincount(y[idx]),
            0.24,
            label=["Train", "Validation", "Test"][i],
        )
    plt.xticks(range(10))
    plt.ylabel("Images")
    plt.legend()
    chart("balance")
    mlflow.set_tracking_uri("sqlite:///work/runs.sqlite")
    mlflow.set_experiment("InkCheck")
    tb = SummaryWriter("reports/tensorboard")
    trials = []

    def objective(q):
        p = dict(
            width=q.suggest_categorical("width", [48, 96, 128]),
            lr=q.suggest_categorical("lr", [0.002, 0.005, 0.01]),
            noise=q.suggest_categorical("noise", [0.0, 0.08, 0.15]),
        )
        model = fit(X[a], y[a], **p)
        f = f1_score(y[v], model.predict(X[v]), average="macro")
        with mlflow.start_run(run_name=f"trial-{q.number}"):
            mlflow.log_params(p)
            mlflow.log_metric("validation_f1", f)
        tb.add_scalar("validation/macro_F1", f, q.number)
        trials.append(dict(**p, f1=f))
        return f

    study = optuna.create_study(
        direction="maximize", sampler=optuna.samplers.RandomSampler(seed=S)
    )
    study.optimize(objective, n_trials=C["trials"])
    best = study.best_params
    models = {
        "Linear": LogisticRegression(max_iter=500).fit(X[a], y[a]),
        "Noise contrast": fit(
            X[a], y[a], **{**best, "noise": 0 if best["noise"] else 0.08}
        ),
        "Selected": fit(X[a], y[a], **best),
    }
    scores = {}
    for name, m in models.items():
        z = m.predict(X[t])
        scores[name] = dict(
            accuracy=accuracy_score(y[t], z),
            macro_f1=f1_score(y[t], z, average="macro"),
            loss=log_loss(y[t], m.predict_proba(X[t])),
        )
    p = m.predict_proba(X[t])
    conf = p.max(1)
    good = z == y[t]
    ok = conf >= C["threshold"]
    err = np.flatnonzero(~good)
    save(
        R / "errors.json",
        [
            dict(
                id=int(t[i]),
                true=int(y[t[i]]),
                prediction=int(z[i]),
                confidence=conf[i],
            )
            for i in err
        ],
    )
    save(R / "classes.json", classification_report(y[t], z, output_dict=True))
    fig, ax = plt.subplots(figsize=(6, 5))
    ConfusionMatrixDisplay.from_predictions(
        y[t], z, ax=ax, cmap="Blues", colorbar=False
    )
    chart("confusion")
    fig, axs = plt.subplots(1, 2, figsize=(10, 4))
    for k in range(10):
        b = y[t] == k
        f, r, _ = roc_curve(b, p[:, k])
        axs[0].plot(f, r, label=str(k))
        prec, rec, _ = precision_recall_curve(b, p[:, k])
        axs[1].plot(rec, prec)
    axs[0].set(
        xlabel="False positive rate",
        ylabel="True positive rate",
        title="One vs rest ROC",
    )
    axs[0].legend(ncol=2, fontsize=7)
    axs[1].set(xlabel="Recall", ylabel="Precision", title="Precision vs recall")
    chart("curves")
    fig, axs = plt.subplots(1, 2, figsize=(10, 4))
    axs[0].plot(m.loss_curve_)
    axs[0].set(xlabel="Epoch", ylabel="Training loss")
    axs[1].plot([0, 1], [0, 1], "--", color="gray")
    ece = 0
    for j in range(10):
        mask = np.minimum((conf * 10).astype(int), 9) == j
        if mask.any():
            xx, yy = conf[mask].mean(), good[mask].mean()
            ece += mask.mean() * abs(xx - yy)
            axs[1].scatter(xx, yy, s=20 + mask.sum() / 3, color="teal")
            axs[1].annotate(
                str(mask.sum()), (xx, yy), xytext=(4, -10), textcoords="offset points"
            )
    axs[1].set(
        xlabel="Confidence", ylabel="Accuracy", title="Reliability • labels show counts"
    )
    chart("learning")
    plt.figure(figsize=(8, 4))
    bars = plt.bar(
        list(scores),
        [i["macro_f1"] for i in scores.values()],
        color=["#577080", "#5799ac", "#018778"],
    )
    plt.bar_label(bars, fmt="%.4f")
    plt.ylim(0, 1.09)
    plt.ylabel("Test macro F1")
    chart("comparison")
    stress = X[t] * 0.45
    metrics = dict(
        **scores["Selected"],
        ece=ece,
        coverage=ok.mean(),
        accepted_accuracy=good[ok].mean(),
        accepted_errors=int((ok & ~good).sum()),
        accepted=int(ok.sum()),
        dim_accuracy=accuracy_score(y[t], m.predict(stress)),
        mean_ink_train=X[a].mean(),
        mean_ink_dim=stress.mean(),
        auc=roc_auc_score(y[t], p, multi_class="ovr"),
    )
    save(
        R / "results.json",
        dict(metrics=metrics, scores=scores, trials=trials, best=best),
    )
    for i, l in enumerate(m.loss_curve_):
        tb.add_scalar("training/loss", l, i)
    for k, val in metrics.items():
        tb.add_scalar("test/" + k, val, 0)
    tb.close()
    ids = [np.flatnonzero((y[t] == i) & good & ok)[0] for i in range(10)] + [
        conf.argmin(),
        err[conf[err].argmax()],
    ]
    payload = dict(
        weights=[w.tolist() for w in m.coefs_],
        bias=[w.tolist() for w in m.intercepts_],
        threshold=C["threshold"],
        examples=[
            dict(x=X[t[i]].tolist(), truth=int(y[t[i]]), id=int(t[i]), p=p[i].tolist())
            for i in ids
        ],
        scores=scores,
    )
    Path("app/model.js").write_text("const MODEL=" + json.dumps(payload))
    with mlflow.start_run(run_name="selected") as run:
        mlflow.log_params(best)
        mlflow.log_metrics(metrics)
        mlflow.log_artifact("app/model.js")
        client = mlflow.MlflowClient()
        if not client.search_registered_models(filter_string="name='InkCheck'"):
            client.create_registered_model("InkCheck")
        version = client.create_model_version(
            "InkCheck", mlflow.get_artifact_uri("model.js"), run.info.run_id
        )
        save(
            R / "registry.json",
            dict(
                run=run.info.run_id,
                version=str(version.version),
                sha256=hashlib.sha256(Path("app/model.js").read_bytes()).hexdigest(),
            ),
        )
    print(metrics)


if __name__ == "__main__":
    Path("work").mkdir(exist_ok=True)
    train()
