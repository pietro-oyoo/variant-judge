"""Command line: fingerprint, judge, template, demo. Exit 0 = verdict reached, 1 = no verdict, 2 = input error."""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import tempfile
from pathlib import Path

from . import __version__
from .judge import judge
from .model import InputError, load_plan, load_runs
from .render import as_json, markdown

PLAN_TEMPLATE = '''# variant-judge plan. Every value here is an artificial TEST_FITTIZIO marker: replace them.
title = "TEST_FITTIZIO_confronto"
variants = ["A", "B"]

[rules]
min_pairs = 10            # paired scenarios needed before any verdict (>= 6)
max_excluded_share = 0.2  # at most this share of planned scenarios may be excluded
alpha = 0.05              # sign-test threshold for the verdict on completion without help

[[scenario]]
id = "TF-S01"
task = "TEST_FITTIZIO_compito_01"
criteria = ["TEST_FITTIZIO_criterio_01", "TEST_FITTIZIO_criterio_02"]

[[scenario]]
id = "TF-S02"
task = "TEST_FITTIZIO_compito_02"
criteria = ["TEST_FITTIZIO_criterio_01"]
'''
RUNS_HEADER = "scenario,variant,fingerprint,completed,aids,errors,time_s,notes\n"


class UsageError(Exception):
    pass


def _write(path: Path, text: str) -> None:
    fd, tmp = tempfile.mkstemp(prefix=".variant-judge-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def build(plan_path: Path, runs_path: Path, lang: str):
    plan = load_plan(plan_path)
    runs, raw = load_runs(runs_path, plan)
    j = judge(plan, runs)
    plan_sha = hashlib.sha256(plan_path.read_bytes()).hexdigest()
    runs_sha = hashlib.sha256(raw).hexdigest()
    md = markdown(j, plan_path.name, plan_sha, runs_path.name, runs_sha, lang)
    js = as_json(j, plan_path.name, plan_sha, runs_path.name, runs_sha)
    return j, md, js


def cmd_judge(args) -> int:
    inputs = {Path(args.plan).resolve(), Path(args.runs).resolve()}
    outs = [Path(p) for p in (args.out, args.json) if p]
    for out in outs:
        if out.resolve() in inputs:
            raise UsageError(f"{out}: output must not overwrite an input")
        if not out.parent.is_dir():
            raise UsageError(f"{out.parent}: folder does not exist")
    if len({o.resolve() for o in outs}) != len(outs):
        raise UsageError("--out and --json must be different files")
    j, md, js = build(Path(args.plan), Path(args.runs), args.lang)
    if args.out:
        _write(Path(args.out), md)
    else:
        sys.stdout.write(md)
    if args.json:
        _write(Path(args.json), js)
    state = f"verdict on completion without help: {j.verdict.leader}" if j.verdict.reached else "no verdict: insufficient data"
    print(f"variant-judge: {j.paired} paired of {len(j.scenarios)} planned; {state}", file=sys.stderr)
    return 0 if j.verdict.reached else 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="variant-judge", description="A/B comparison on identical scenarios; measures kept separate.")
    p.add_argument("--version", action="version", version=f"variant-judge {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fingerprint", help="print each scenario's fingerprint and an empty runs sheet")
    f.add_argument("plan")
    j = sub.add_parser("judge", help="compare the runs of the two variants")
    j.add_argument("plan")
    j.add_argument("runs")
    j.add_argument("--out", help="Markdown report (default: standard output)")
    j.add_argument("--json", help="also write a JSON report")
    j.add_argument("--lang", choices=("it", "en"), default="it")
    sub.add_parser("template", help="print a starter plan")
    d = sub.add_parser("demo", help="build the TEST_FITTIZIO demos in an empty folder")
    d.add_argument("--out", required=True)
    args = p.parse_args(argv)
    try:
        if args.cmd == "judge":
            return cmd_judge(args)
        if args.cmd == "fingerprint":
            plan = load_plan(Path(args.plan))
            rows = [f"{s.id},{v},{s.fingerprint},,,,," for s in plan.scenarios for v in plan.variants]
            sys.stdout.write(RUNS_HEADER + "\n".join(rows) + "\n")
            return 0
        if args.cmd == "template":
            sys.stdout.write(PLAN_TEMPLATE)
            return 0
        from .demo import run_demo
        return run_demo(Path(args.out))
    except (InputError, UsageError) as exc:
        print(f"variant-judge: error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"variant-judge: error: {exc}", file=sys.stderr)
        return 2
