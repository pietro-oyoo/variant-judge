"""Two artificial TEST_FITTIZIO comparisons: one with too little data (no verdict), one with enough data.

All tasks, criteria and notes are TEST_FITTIZIO markers; the numbers are invented to exercise the rules.
"""

from __future__ import annotations

from pathlib import Path

from .model import Scenario


def plan_text(title: str, n: int, min_pairs: int) -> str:
    lines = [f'title = "{title}"', 'variants = ["A", "B"]', "", "[rules]", f"min_pairs = {min_pairs}",
             "max_excluded_share = 0.2", "alpha = 0.05", ""]
    for i in range(1, n + 1):
        lines += ["[[scenario]]", f'id = "TF-S{i:02d}"', f'task = "TEST_FITTIZIO_compito_{i:02d}"',
                  f'criteria = ["TEST_FITTIZIO_criterio_{i:02d}_1", "TEST_FITTIZIO_criterio_{i:02d}_2"]', ""]
    return "\n".join(lines)


def fp(i: int) -> str:
    return Scenario(f"TF-S{i:02d}", f"TEST_FITTIZIO_compito_{i:02d}",
                    [f"TEST_FITTIZIO_criterio_{i:02d}_1", f"TEST_FITTIZIO_criterio_{i:02d}_2"]).fingerprint


# (scenario number, variant, completed, aids, errors, time_s, notes); "" = not recorded, None = no row
INSUFFICIENT = [
    (1, "A", "yes", "0", "0", "40", ""), (1, "B", "yes", "1", "1", "55", ""),
    (2, "A", "yes", "0", "1", "42", ""), (2, "B", "yes", "0", "0", "38", ""),
    (3, "A", "yes", "0", "0", "51", ""), (3, "B", "no", "2", "3", "90", "TEST_FITTIZIO_nota_03"),
    (4, "A", "yes", "0", "0", "47", ""), (4, "B", "yes", "0", "2", "60", ""),
    (5, "A", "yes", "0", "0", "39", ""),                                           # B has no run
    (6, "A", "yes", "", "1", "44", ""), (6, "B", "yes", "0", "0", "41", ""),        # A: help not recorded
    (7, "A", "yes", "0", "0", "45", ""), (7, "B", "yes", "0", "0", "33", "TEST_FITTIZIO_nota_07"),
    (8, "A", "yes", "0", "0", "50", ""), (8, "B", "yes", "0", "0", "36", ""),
]
NON_EQUIVALENT_ROW = (7, "B")  # in the insufficient demo this run was judged with an older version of the criteria

SUFFICIENT = []
_A = {1: ("yes", 0, 0, 40), 2: ("yes", 0, 1, 44), 3: ("yes", 0, 0, 52), 4: ("yes", 0, 0, 47), 5: ("yes", 0, 2, 61),
      6: ("yes", 0, 0, 39), 7: ("yes", 0, 1, 58), 8: ("yes", 0, 0, 43), 9: ("yes", 0, 0, 49), 10: ("yes", 0, 0, 55),
      11: ("yes", 0, 1, 46), 12: ("yes", 0, 0, 50), 13: ("yes", 1, 2, 80), 14: ("no", 2, 3, 120)}
_B = {1: ("yes", 0, 0, 31), 2: ("yes", 1, 1, 37), 3: ("yes", 0, 1, 35), 4: ("no", 1, 3, 90), 5: ("yes", 0, 1, 42),
      6: ("yes", 2, 2, 48), 7: ("yes", 1, 2, 45), 8: ("no", 0, 2, 95), 9: ("yes", 1, 1, 40), 10: ("yes", 0, 0, 36),
      11: ("yes", 2, 1, 51), 12: ("yes", 1, 0, 39), 13: ("yes", 0, 1, 44), 14: ("no", 3, 4, 130)}
for _i in range(1, 15):
    for _v, _d in (("A", _A), ("B", _B)):
        c, a, e, t = _d[_i]
        SUFFICIENT.append((_i, _v, c, str(a), str(e), str(t), f"TEST_FITTIZIO_nota_{_i:02d}" if c == "no" else ""))


def runs_text(rows, wrong_fp=None) -> str:
    out = ["scenario,variant,fingerprint,completed,aids,errors,time_s,notes"]
    for i, v, c, a, e, t, n in rows:
        f = "000000000000" if wrong_fp == (i, v) else fp(i)
        out.append(f"TF-S{i:02d},{v},{f},{c},{a},{e},{t},{n}")
    return "\n".join(out) + "\n"


DEMOS = {
    "TEST_FITTIZIO_dati_insufficienti": (plan_text("TEST_FITTIZIO_confronto_dati_insufficienti", 8, 10),
                                         runs_text(INSUFFICIENT, NON_EQUIVALENT_ROW)),
    "TEST_FITTIZIO_dati_sufficienti": (plan_text("TEST_FITTIZIO_confronto_dati_sufficienti", 14, 10),
                                       runs_text(SUFFICIENT)),
}


def run_demo(out: Path) -> int:
    from .cli import UsageError, _write, build

    if out.exists() and any(out.iterdir()):
        raise UsageError(f"{out}: folder is not empty; choose a new or empty folder")
    out.mkdir(parents=True, exist_ok=True)
    for name, (plan, runs) in DEMOS.items():
        folder = out / name
        folder.mkdir()
        (folder / "plan.toml").write_text(plan, encoding="utf-8", newline="\n")
        (folder / "runs.csv").write_text(runs, encoding="utf-8", newline="\n")
        for lang in ("it", "en"):
            j, md, js = build(folder / "plan.toml", folder / "runs.csv", lang)
            _write(folder / f"report-{lang}.md", md)
        _write(folder / "report.json", js)
        state = f"verdict on completion without help: {j.verdict.leader}" if j.verdict.reached else "no verdict (insufficient data)"
        print(f"{name}: {j.paired} paired of {len(j.scenarios)}; {state}")
    print(f"Demo written to {out}")
    return 0
