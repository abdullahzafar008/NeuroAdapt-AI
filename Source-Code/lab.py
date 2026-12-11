"""One independent session per row. Train transformations only on the past."""

import hashlib
import json
import random
import time
from datetime import datetime, timedelta

names = [
    "Keys/min",
    "Backspaces/key",
    "Travel px/min",
    "Clicks/min",
    "Window changes/min",
]
algos = ["Majority", "Logistic", "Tree", "Forest", "Calibrated logistic", "XGBoost"]
classes = ["Low", "Moderate", "High"]


def explore(x):
    from sklearn.cluster import KMeans
    from sklearn.ensemble import IsolationForest
    from sklearn.preprocessing import StandardScaler

    if len(x) < 15 or len(set(map(tuple, x))) < 3:
        raise ValueError(
            "Need 15 complete sessions with at least 3 different patterns."
        )
    z = StandardScaler().fit_transform(x)
    groups = KMeans(n_clusters=3, random_state=42, n_init=5).fit_predict(z)
    unusual = IsolationForest(random_state=42).fit_predict(z)
    return {
        "group_counts": [int(sum(groups == i)) for i in range(3)],
        "flagged": int(sum(unusual < 0)),
        "latest_group": int(groups[-1]),
        "latest_unusual": bool(unusual[-1] < 0),
    }


def cohort(people):
    """Same future test rows for all models. No target rows in pooled fits."""
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import f1_score
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    if len(people) < 2:
        raise ValueError("Select at least two different participants.")
    ready = []
    seen = set()
    for rows in people:
        rows = [
            r
            for r in rows
            if r[8] and r[2] >= 60 and r[4] and None not in json.loads(r[3])
        ]
        for r in rows:
            key = (r[0], r[2], tuple(json.loads(r[3])))
            if key in seen:
                raise ValueError(
                    "Participant files share a session. Check for duplicated exports."
                )
            seen.add(key)
        x = np.array([json.loads(r[3]) for r in rows])
        y = np.array([int(r[4] >= 3) + int(r[4] >= 4) for r in rows])
        n = len(y) * 4 // 5
        if n < 24 or any(sum(y[:n] == i) < 4 or not sum(y[n:] == i) for i in range(3)):
            raise ValueError(
                "Each participant needs 30 complete rated sessions and all classes in both partitions, with four per class for training."
            )
        deviation = x - np.median(x[:n], axis=0)
        ready.append(([x, np.c_[x, deviation]], y, n, [r[1] for r in rows]))
    results = []
    for i, (views, y, n, tasks) in enumerate(ready):
        others = [z for j, z in enumerate(ready) if j != i]
        scores: dict[str, int | float] = {
            "participant": i + 1,
            "training": n,
            "test": len(y) - n,
            "pooled_training": sum(m for _, _, m, _ in others),
        }
        vocabulary = sorted(set(tasks[:n]))
        for name, k in [
            ("A pooled", 0),
            ("B pooled with deviation", 1),
            ("C personal with task", 0),
            ("D personal", 0),
        ]:
            z = views[k]
            if name.startswith("C"):
                z = np.c_[z, [[int(t == v) for v in vocabulary] for t in tasks]]
            a, b = z[:n], y[:n]
            if name[0] in "AB":
                a = np.concatenate([v[k][:m] for v, _, m, _ in others])
                b = np.concatenate([labels[:m] for _, labels, m, _ in others])
            model = make_pipeline(
                StandardScaler(),
                LogisticRegression(class_weight="balanced", max_iter=500),
            ).fit(a, b)
            scores[name] = float(f1_score(y[n:], model.predict(z[n:]), average="macro"))
        results.append(scores)
    return results


def demo():
    r = random.Random(42)
    for i in range(120):
        z = r.uniform(-1, 1)
        score = max(1, min(5, round(3 + 2 * z + r.gauss(0, 0.55))))
        x = [
            round(max(0, r.gauss(m + z * d, s)), 3)
            for m, d, s in [
                (100, 42, 35),
                (0.08, 0.04, 0.035),
                (4200, -800, 1500),
                (14, 5, 6),
                (3, 2, 1.6),
            ]
        ]
        yield (
            (datetime(2025, 1, 1) + timedelta(hours=i * 8)).isoformat(" "),
            r.choice(["Writing", "Programming", "Research"]),
            r.randint(300, 2700),
            json.dumps(x),
            score,
        )


def fit(recipe):
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.dummy import DummyClassifier
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.tree import DecisionTreeClassifier

    seed = recipe["seed"]
    a = recipe["algorithm"]
    model = {
        "Majority": lambda: DummyClassifier(strategy="prior"),
        "Logistic": lambda: LogisticRegression(class_weight="balanced"),
        "Tree": lambda: DecisionTreeClassifier(max_depth=4, random_state=seed),
        "Forest": lambda: RandomForestClassifier(
            n_estimators=80, class_weight="balanced", random_state=seed
        ),
        "Calibrated logistic": lambda: CalibratedClassifierCV(
            make_pipeline(StandardScaler(), LogisticRegression()), cv=3
        ),
    }
    if a == "XGBoost":
        from xgboost import XGBClassifier

        learner = XGBClassifier(
            n_jobs=1, n_estimators=50, max_depth=3, random_state=seed
        )
    else:
        learner = model[a]()
    if a == "Calibrated logistic":
        return learner.fit(recipe["x"], recipe["y"])
    return make_pipeline(StandardScaler(), learner).fit(recipe["x"], recipe["y"])


def experiment(rows, features, seed=42, stop=lambda: False, progress=lambda a: None):
    if not features:
        raise ValueError("Select at least one measure.")
    if len(set(features)) != len(features) or any(
        type(j) != int or j not in range(len(names)) for j in features
    ):
        raise ValueError("Invalid feature selection")
    for values, rating in rows:
        if rating is not None and (type(rating) != int or rating not in range(1, 6)):
            raise ValueError("Invalid rating")
        if any(
            j >= len(values)
            or (
                values[j] is not None
                and (type(values[j]) not in (float, int) or not 0 <= values[j] < 1e10)
            )
            for j in features
        ):
            raise ValueError("Invalid measurement")
    data = [
        ([x[j] for j in features], int(y >= 3) + int(y >= 4))
        for x, y in rows
        if y and all(x[j] is not None for j in features)
    ]
    n = len(data) * 4 // 5
    x = [i for i, j in data]
    y = [j for i, j in data]
    if n < 24 or any(y[:n].count(i) < 4 or i not in y[n:] for i in range(3)):
        raise ValueError(
            "Need 30+ complete rated sessions, 4 of each class in the first 80% and all classes in the final 20%."
        )
    import sklearn
    from sklearn.inspection import permutation_importance
    from sklearn.metrics import (
        balanced_accuracy_score,
        classification_report,
        confusion_matrix,
        log_loss,
    )

    out = []
    for a in algos:
        if stop():
            return []
        progress(a)
        rec = {
            "algorithm": a,
            "seed": seed,
            "features": features,
            "x": x[:n],
            "y": y[:n],
            "version": sklearn.__version__,
            "dataset": hashlib.sha256(
                json.dumps([features, data]).encode()
            ).hexdigest()[:12],
        }
        if a == "XGBoost":
            import xgboost

            rec["xgb_version"] = xgboost.__version__
        start = time.perf_counter()
        m = fit(rec)
        t = time.perf_counter()
        pred = m.predict(x[n:])
        ms = 1000 * (time.perf_counter() - t) / len(pred)
        report = classification_report(
            y[n:], pred, target_names=classes, output_dict=True, zero_division=0
        )
        rec.update(
            train=n,
            test=len(pred),
            seconds=t - start,
            ms=ms,
            report=report,
            balanced=float(balanced_accuracy_score(y[n:], pred)),
            loss=float(log_loss(y[n:], m.predict_proba(x[n:]))),
            matrix=confusion_matrix(y[n:], pred).tolist(),
            importance=permutation_importance(
                m, x[n:], y[n:], scoring="f1_macro", random_state=seed, n_repeats=3
            ).importances_mean.tolist(),
        )
        out.append(rec)
    return out


def explain(r, x):
    import statistics

    import sklearn

    if r["version"] != sklearn.__version__:
        raise ValueError("Library version changed. Please retrain.")
    if r["algorithm"] == "XGBoost":
        import xgboost

        if r.get("xgb_version") != xgboost.__version__:
            raise ValueError("XGBoost version differs or is missing. Retrain.")
    v = [x[i] for i in r["features"]]
    if None in v:
        raise ValueError("This session lacks a required measure.")
    m = fit(r)
    p = m.predict_proba([v])[0]
    k = int(p.argmax())
    lines = [
        ("Uncertain • " if p[k] < 0.6 else "")
        + classes[k]
        + "   |   "
        + "   ".join("{} {:.1f}%".format(a, b * 100) for a, b in zip(classes, p)),
        "Model scores only. No medical or causal interpretation.",
        "Change in winning score vs replacing one input with its training median",
    ]
    for i, col in enumerate(zip(*r["x"])):
        w = v.copy()
        w[i] = statistics.median(col)
        lines.append(
            "{}    {:+.3f}".format(
                names[r["features"][i]], p[k] - m.predict_proba([w])[0, k]
            )
        )
    return "\n".join(lines)
