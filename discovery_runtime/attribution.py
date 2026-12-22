"""Compare predeclared paired outcomes with a fixed decision horizon.

Callers supply the complete frozen cohort, verified observation provenance and
authenticated review. This module neither verifies identities nor installs policy.
Each outcome reports paired improvements in comparable higher-is-better units.
"""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from math import isfinite
from statistics import mean

from .learn import Outcome, eligible, mine, observe, propose, review


@dataclass(frozen=True)
class Decision:
    key: str
    started: int
    due: int


@dataclass(frozen=True)
class Cohort:
    scope: str
    candidate: str
    baseline: str
    objectives: tuple[str, ...]
    decisions: tuple[Decision, ...]


@dataclass(frozen=True)
class Observation:
    cohort_id: str
    key: str
    observed: int
    available: int
    verifier: str
    reference: str
    gains: tuple[float, ...]
    violation: bool = False


@dataclass(frozen=True)
class Review:
    evidence_id: str
    reviewer: str
    accepted: bool


def _digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, allow_nan=False,
                             separators=(",", ":")).encode()).hexdigest()


def _label(x):
    return isinstance(x, str) and x.strip() == x and bool(x)


def cohort_id(plan: Cohort) -> str:
    if (not plan.decisions or plan.candidate == plan.baseline or len(plan.objectives) < 2
            or not all(_label(x) for x in (plan.scope, plan.candidate, plan.baseline, *plan.objectives))
            or len(set(plan.objectives)) != len(plan.objectives)):
        raise ValueError("invalid cohort or objectives")
    for d in plan.decisions:
        if (not _label(d.key) or type(d.started) is not int or type(d.due) is not int
                or not 0 <= d.started < d.due):
            raise ValueError("invalid decision window")
    if len({d.key for d in plan.decisions}) != len(plan.decisions):
        raise ValueError("duplicate decision")
    return _digest(asdict(plan))


def dominates(values):
    return all(x >= 0 for x in values) and sum(x > 0 for x in values) >= 2


def attribute(plan: Cohort, observations: list[Observation], *, as_of: int,
              approval: Review | None = None) -> dict:
    """One independent terminal observation per decision. Missing stays pending.

    A visible violation or aggregate regression rejects. Mean improvements alone
    cannot override the existing pattern eligibility and independent review gates.
    """
    cid = cohort_id(plan)
    decisions = {d.key: d for d in plan.decisions}
    if type(as_of) is not int or as_of < max(d.started for d in decisions.values()):
        raise ValueError("snapshot predates decisions")
    visible = {}
    refs = set()
    for row in observations:
        if type(row.available) is not int:
            raise ValueError("invalid availability")
        if row.available > as_of:
            continue
        d = decisions.get(row.key)
        if (row.cohort_id != cid or not d or row.key in visible
                or not _label(row.reference) or row.reference in refs
                or not _label(row.verifier) or row.verifier in (plan.candidate, plan.baseline)
                or type(row.observed) is not int or not d.due <= row.observed <= row.available
                or type(row.violation) is not bool or len(row.gains) != len(plan.objectives)
                or any(type(x) not in (float, int) or not isfinite(x) for x in row.gains)):
            raise ValueError("unmatched, duplicate, immature or invalid observation")
        visible[row.key] = row
        refs.add(row.reference)

    rows = [visible[k] for k in decisions if k in visible]
    eid = _digest([cid, as_of, [asdict(row) for row in rows]])
    scores = {k: float(mean(row.gains[i] for row in rows))
              for i, k in enumerate(plan.objectives)} if rows else {}
    violations = sum(row.violation for row in rows)
    pending = len(decisions) - len(rows)
    status = "experimental"
    reviewer = ""
    if approval is not None:
        if (approval.evidence_id != eid or type(approval.accepted) is not bool
                or not _label(approval.reviewer) or approval.reviewer in
                {plan.candidate, plan.baseline, *(row.verifier for row in rows)}):
            raise ValueError("review must be independent and match the snapshot")
        reviewer = approval.reviewer
    if violations or any(x < 0 for x in scores.values()) or (approval and not approval.accepted):
        status = "rejected"
    elif not pending and dominates(scores.values()):
        experiences = [observe(plan.scope, r.key, plan.candidate,
                               Outcome.GOOD if dominates(r.gains) else Outcome.BAD,
                               produced_by=r.verifier) for r in rows]
        pattern, = mine(experiences)
        if not eligible(pattern):
            status = "rejected"
        elif approval and review(propose(pattern, eid), accepted=True, reviewer=reviewer).is_active:
            status = "qualified"
    return dict(schema="discovery.learning.v1", evidence_id=eid, scope=plan.scope,
                candidate=plan.candidate, baseline=plan.baseline, objectives=scores,
                support=len(rows), pending=pending, violations=violations,
                as_of=as_of, status=status, reviewer=reviewer)
