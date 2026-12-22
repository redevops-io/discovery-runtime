"""Synthetic transfer with a disjoint target calibration block. No promotion."""
from random import Random
from statistics import mean

from discovery_runtime.attribution import Cohort, Decision, Observation, attribute, cohort_id


def run(seed, relation):
    rng = Random(seed)
    rates = (.1, .35, .65, .9)
    target = {"shared": rates, "reversed": rates[::-1], "null": (.5,) * 4}[relation]

    def estimates(probs, size):
        return [(1 + sum(rng.random() < p for _ in range(size))) / (2 + size)
                for p in probs]

    source, local = estimates(rates, 200), estimates(target, 12)

    def block():
        return [(x, rng.random() < target[x]) for x in rng.choices(range(4), k=80)]

    calibration, holdout = block(), block()

    def snapshot(data, predictions, label):
        plan = Cohort(f"synthetic/{seed}/{relation}/{label}", "source", "local",
                      ("brier", "absolute"), tuple(Decision(str(i), 0, 1) for i in range(len(data))))
        cid = cohort_id(plan)
        rows = [Observation(cid, str(i), 1, 2 + i % 3, "oracle", str(i),
                            tuple(abs(local[x]-y)**k - abs(predictions[x]-y)**k for k in (2, 1)))
                for i, (x, y) in enumerate(data)]
        return attribute(plan, rows, as_of=4)

    cal = snapshot(calibration, source, "calibration")
    # Experimental selection only. Preserve the unconditional holdout results.
    selected = min(cal["objectives"].values()) > 0
    test = snapshot(holdout, source, "holdout")
    assert test["status"] != "qualified"
    gains = tuple(test["objectives"].values())
    return (int(selected), *gains, *(x if selected else 0 for x in gains))


if __name__ == "__main__":
    print("scenario fraction_selected all_brier all_absolute selective_brier selective_absolute")
    for case in ("shared", "reversed", "null"):
        print(case, *(round(mean(c), 6) for c in zip(*(run(i, case) for i in range(100)))))
