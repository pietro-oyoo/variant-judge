"""Classify each run, pair scenarios, and decide whether the data allow a verdict on unaided completion.

Only one measure can produce a verdict: completion without help, compared on paired scenarios with an exact
two-sided sign test. Time, errors and help are reported separately and descriptively; they never enter a
combined score, and no overall winner is computed.
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from math import comb

from .model import Plan, Run

UNAIDED, AIDED, FAILED, MISSING, NON_EQUIVALENT = "unaided", "aided", "failed", "missing", "non_equivalent"
OUTCOMES = (UNAIDED, AIDED, FAILED, MISSING, NON_EQUIVALENT)


@dataclass
class Cell:
    """One variant on one scenario."""
    outcome: str
    run: Run | None = None
    reason: str = ""  # why missing / non-equivalent


@dataclass
class ScenarioResult:
    id: str
    fingerprint: str
    cells: dict[str, Cell]
    paired: bool
    excluded_reason: str = ""


@dataclass
class Verdict:
    reached: bool
    leader: str = ""
    reasons: list[str] = field(default_factory=list)  # codes with values, rendered by the report
    p_value: float | None = None


@dataclass
class Judgement:
    plan: Plan
    scenarios: list[ScenarioResult]
    unplanned: list[Run]
    paired: int
    excluded: int
    discordant: dict[str, int]
    unaided_counts: dict[str, int]
    outcome_counts: dict[str, dict[str, int]]
    aids: dict[str, dict]
    errors: dict[str, dict]
    times: dict
    verdict: Verdict


def sign_test(a: int, b: int) -> float:
    """Exact two-sided sign test (binomial, p = 0.5) on discordant pairs; ties are not counted."""
    n = a + b
    if n == 0:
        return 1.0
    k = min(a, b)
    tail = sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def classify(run: Run | None, fingerprint: str) -> Cell:
    if run is None:
        return Cell(MISSING, None, "no_run")
    if run.fingerprint != fingerprint:
        return Cell(NON_EQUIVALENT, run, "fingerprint_differs")
    if run.completed is None:
        return Cell(MISSING, run, "completed_not_recorded")
    if run.completed is False:
        return Cell(FAILED, run)
    if run.aids is None:
        return Cell(MISSING, run, "aids_not_recorded")
    return Cell(UNAIDED if run.aids == 0 else AIDED, run)


def _describe(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "total": None, "median": None}
    return {"n": len(values), "total": round(sum(values), 3), "median": round(statistics.median(values), 3)}


def judge(plan: Plan, runs: list[Run]) -> Judgement:
    a, b = plan.variants
    by_key = {(r.scenario, r.variant): r for r in runs}
    planned = {s.id for s in plan.scenarios}
    unplanned = sorted((r for r in runs if r.scenario not in planned), key=lambda r: r.line)

    results: list[ScenarioResult] = []
    for s in plan.scenarios:
        cells = {v: classify(by_key.get((s.id, v)), s.fingerprint) for v in plan.variants}
        bad = [v for v in plan.variants if cells[v].outcome in (MISSING, NON_EQUIVALENT)]
        reason = ""
        if bad:
            kinds = sorted({cells[v].outcome for v in bad})
            reason = NON_EQUIVALENT if NON_EQUIVALENT in kinds else MISSING
        results.append(ScenarioResult(s.id, s.fingerprint, cells, not bad, reason))

    paired = [r for r in results if r.paired]
    excluded = len(results) - len(paired)
    disc = {a: 0, b: 0}
    for r in paired:
        ua, ub = r.cells[a].outcome == UNAIDED, r.cells[b].outcome == UNAIDED
        if ua and not ub:
            disc[a] += 1
        elif ub and not ua:
            disc[b] += 1
    unaided = {v: sum(1 for r in paired if r.cells[v].outcome == UNAIDED) for v in plan.variants}
    outcome_counts = {v: {o: sum(1 for r in results if r.cells[v].outcome == o) for o in OUTCOMES} for v in plan.variants}

    aids = {v: _describe([r.cells[v].run.aids for r in paired if r.cells[v].run.aids is not None]) for v in plan.variants}
    errors = {v: _describe([r.cells[v].run.errors for r in paired if r.cells[v].run.errors is not None]) for v in plan.variants}

    both_unaided = [r for r in paired if all(r.cells[v].outcome == UNAIDED for v in plan.variants)]
    timed = [r for r in both_unaided if all(r.cells[v].run.time_s is not None for v in plan.variants)]
    # counts per variant and ties are kept apart: a variant may be labelled "tie" (or anything else)
    faster = {a: 0, b: 0}
    ties = 0
    for r in timed:
        ta, tb = r.cells[a].run.time_s, r.cells[b].run.time_s
        if ta < tb:
            faster[a] += 1
        elif tb < ta:
            faster[b] += 1
        else:
            ties += 1
    times = {
        "pairs_both_unaided": len(both_unaided),
        "pairs_timed": len(timed),
        "median_s": {v: (round(statistics.median(r.cells[v].run.time_s for r in timed), 3) if timed else None) for v in plan.variants},
        "faster_in": faster,
        "ties": ties,
    }

    rules = plan.rules
    reasons: list[str] = []
    p = sign_test(disc[a], disc[b])
    share = excluded / len(results)
    if len(paired) < rules.min_pairs:
        reasons.append(f"too_few_pairs:{len(paired)}:{rules.min_pairs}")
    if share > rules.max_excluded_share:
        reasons.append(f"too_many_excluded:{excluded}:{len(results)}:{rules.max_excluded_share}")
    if disc[a] + disc[b] == 0:
        reasons.append("no_difference")
    elif p > rules.alpha:
        reasons.append(f"not_clear:{p:.4f}:{rules.alpha}")
    if reasons:
        verdict = Verdict(False, "", reasons, p)
    else:
        verdict = Verdict(True, a if disc[a] > disc[b] else b, [], p)
    return Judgement(plan, results, unplanned, len(paired), excluded, disc, unaided, outcome_counts, aids, errors, times, verdict)
