from dataclasses import replace
import pytest

from discovery_runtime.attribution import Cohort, Decision, Observation, Review, attribute, cohort_id


PLAN = Cohort("target", "candidate", "baseline", ("utility", "cost"),
              tuple(Decision(str(i), 1, 10) for i in range(20)))
ROWS = [Observation(cohort_id(PLAN), d.key, 10, 11, "oracle", d.key, (1, 1))
        for d in PLAN.decisions]


def reviewed(rows):
    result = attribute(PLAN, rows, as_of=11)
    assert result["status"] != "qualified"
    return attribute(PLAN, rows, as_of=11,
                     approval=Review(result["evidence_id"], "reviewer", True))


def test_lag():
    assert attribute(PLAN, ROWS, as_of=10) == attribute(PLAN, [], as_of=10)
    assert reviewed(ROWS[:-1])["pending"] == 1
    assert reviewed(ROWS)["status"] == "qualified"
    assert reviewed(ROWS[::-1]) == reviewed(ROWS)


@pytest.mark.parametrize("update", [dict(violation=True), dict(gains=(20,-100))])
def test_regression(update):
    assert reviewed([replace(ROWS[0], **update), *ROWS[1:]])["status"] == "rejected"


def test_single_metric_and_outlier():
    assert reviewed([replace(r, gains=(2,0)) for r in ROWS])["status"] != "qualified"
    assert reviewed([replace(r, gains=(-1,-1)) for r in ROWS[:-1]]
                    + [replace(ROWS[-1], gains=(200,200))])["status"] == "rejected"


@pytest.mark.parametrize("update", [dict(key="1"), dict(reference="1"), dict(observed=9),
                                    dict(observed=12), dict(verifier="candidate"),
                                    dict(cohort_id="wrong"), dict(gains=(1,float("nan")))])
def test_reject_invalid(update):
    with pytest.raises(ValueError):
        reviewed([replace(ROWS[0], **update), *ROWS[1:]])


def test_no_stale_review():
    with pytest.raises(ValueError):
        attribute(PLAN, ROWS, as_of=12,
                  approval=Review(reviewed(ROWS)["evidence_id"], "reviewer", True))
