"""Plan (TOML) and runs (CSV). Strict: unknown keys or columns, bad values and duplicate runs are errors."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
RUN_COLUMNS = ("scenario", "variant", "fingerprint", "completed", "aids", "errors", "time_s", "notes")
REQUIRED_COLUMNS = RUN_COLUMNS[:-1]


class InputError(Exception):
    pass


@dataclass
class Scenario:
    id: str
    task: str
    criteria: list[str]

    @property
    def fingerprint(self) -> str:
        """Identity of what is being judged: the task text and the criteria, in order."""
        canon = json.dumps({"task": self.task, "criteria": self.criteria}, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(canon.encode("utf-8")).hexdigest()[:12]


@dataclass
class Rules:
    min_pairs: int = 10
    max_excluded_share: float = 0.2
    alpha: float = 0.05


@dataclass
class Plan:
    title: str
    variants: tuple[str, str]
    scenarios: list[Scenario]
    rules: Rules = field(default_factory=Rules)


@dataclass
class Run:
    line: int
    scenario: str
    variant: str
    fingerprint: str
    completed: bool | None      # None = not recorded
    aids: int | None            # None = not recorded
    errors: int | None
    time_s: float | None
    notes: str = ""


def _keys(table: dict, allowed: set[str], where: str) -> None:
    unknown = sorted(set(table) - allowed)
    if unknown:
        raise InputError(f"{where}: unknown key(s) {', '.join(unknown)}")


def parse_plan(data: dict) -> Plan:
    _keys(data, {"title", "variants", "rules", "scenario"}, "plan")
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        raise InputError("plan.title: required text")
    variants = data.get("variants")
    if (not isinstance(variants, list) or len(variants) != 2 or not all(isinstance(v, str) and ID_RE.match(v) for v in variants)
            or variants[0] == variants[1]):
        raise InputError('plan.variants: exactly two different labels, e.g. ["A", "B"]')
    rules_data = data.get("rules", {})
    if not isinstance(rules_data, dict):
        raise InputError("plan.rules: must be a table")
    _keys(rules_data, {"min_pairs", "max_excluded_share", "alpha"}, "plan.rules")
    rules = Rules()
    if "min_pairs" in rules_data:
        v = rules_data["min_pairs"]
        if not isinstance(v, int) or isinstance(v, bool) or v < 6:
            raise InputError("rules.min_pairs: whole number >= 6 (with fewer pairs a sign test can never reach 0.05)")
        rules.min_pairs = v
    for key, low, high in (("max_excluded_share", 0.0, 0.5), ("alpha", 0.001, 0.1)):
        if key in rules_data:
            v = rules_data[key]
            if not isinstance(v, (int, float)) or isinstance(v, bool) or not low <= v <= high:
                raise InputError(f"rules.{key}: number between {low} and {high}")
            setattr(rules, key, float(v))
    raw = data.get("scenario", [])
    if not isinstance(raw, list) or not raw or not all(isinstance(s, dict) for s in raw):
        raise InputError("plan: at least one [[scenario]] table")
    scenarios, seen = [], set()
    for i, s in enumerate(raw, 1):
        _keys(s, {"id", "task", "criteria"}, f"scenario[{i}]")
        sid, task, criteria = s.get("id"), s.get("task"), s.get("criteria")
        if not isinstance(sid, str) or not ID_RE.match(sid) or sid in seen:
            raise InputError(f"scenario[{i}].id: missing, invalid or repeated")
        if not isinstance(task, str) or not task.strip():
            raise InputError(f"scenario[{i}].task: required text")
        if not isinstance(criteria, list) or not criteria or not all(isinstance(c, str) and c.strip() for c in criteria):
            raise InputError(f"scenario[{i}].criteria: a non-empty list of texts")
        seen.add(sid)
        scenarios.append(Scenario(sid, task, list(criteria)))
    return Plan(title.strip(), (variants[0], variants[1]), scenarios, rules)


def load_plan(path: Path) -> Plan:
    try:
        return parse_plan(tomllib.loads(path.read_bytes().decode("utf-8")))
    except OSError as exc:
        raise InputError(f"{path}: cannot read ({exc.strerror or exc})") from None
    except UnicodeDecodeError:
        raise InputError(f"{path}: not UTF-8 text") from None
    except tomllib.TOMLDecodeError as exc:
        raise InputError(f"{path}: invalid TOML ({exc})") from None


_YES = {"yes", "y", "true", "1", "si", "sì"}
_NO = {"no", "n", "false", "0"}


def _bool(value: str, where: str) -> bool | None:
    v = value.strip().lower()
    if not v:
        return None
    if v in _YES:
        return True
    if v in _NO:
        return False
    raise InputError(f"{where}: use yes/no or leave empty when not recorded")


def _count(value: str, where: str) -> int | None:
    v = value.strip()
    if not v:
        return None
    if not v.isdigit():
        raise InputError(f"{where}: a whole number >= 0, or empty when not recorded")
    return int(v)


def _seconds(value: str, where: str) -> float | None:
    v = value.strip()
    if not v:
        return None
    try:
        f = float(v)
    except ValueError:
        raise InputError(f"{where}: seconds as a number, or empty") from None
    if not math.isfinite(f) or f < 0:
        raise InputError(f"{where}: seconds must be a finite number >= 0")
    return f


def parse_runs(text: str, plan: Plan) -> list[Run]:
    reader = csv.reader(io.StringIO(text))
    try:
        header = [h.strip() for h in next(reader)]
    except StopIteration:
        raise InputError("runs: empty file") from None
    dupes = sorted({h for h in header if header.count(h) > 1})
    if dupes:
        where = "; ".join(f"'{h}' in columns {', '.join(str(i + 1) for i, x in enumerate(header) if x == h)}" for h in dupes)
        raise InputError(f"runs: duplicate column names ({where}); each column may appear only once")
    unknown = [h for h in header if h not in RUN_COLUMNS]
    missing = [h for h in REQUIRED_COLUMNS if h not in header]
    if unknown or missing:
        raise InputError(f"runs: columns must be {', '.join(RUN_COLUMNS)} (notes optional); "
                         f"unknown: {', '.join(unknown) or '-'}; missing: {', '.join(missing) or '-'}")
    runs, seen = [], {}
    for line_no, row in enumerate(reader, 2):
        if not any(cell.strip() for cell in row):
            continue
        if len(row) != len(header):
            raise InputError(f"runs line {line_no}: {len(row)} values, {len(header)} columns")
        r = dict(zip(header, row))
        where = f"runs line {line_no}"
        variant = r["variant"].strip()
        if variant not in plan.variants:
            raise InputError(f"{where}: variant '{variant}' is not one of {', '.join(plan.variants)}")
        key = (r["scenario"].strip(), variant)
        if key in seen:
            raise InputError(f"{where}: second run for scenario '{key[0]}' and variant '{variant}' "
                             f"(first on line {seen[key]}); v0.1 takes exactly one run per scenario and variant")
        seen[key] = line_no
        runs.append(Run(line_no, key[0], variant, r["fingerprint"].strip(),
                        _bool(r["completed"], f"{where} completed"), _count(r["aids"], f"{where} aids"),
                        _count(r["errors"], f"{where} errors"), _seconds(r["time_s"], f"{where} time_s"),
                        r.get("notes", "").strip()))
    return runs


def load_runs(path: Path, plan: Plan) -> tuple[list[Run], bytes]:
    try:
        raw = path.read_bytes()
        text = raw.decode("utf-8-sig")
    except OSError as exc:
        raise InputError(f"{path}: cannot read ({exc.strerror or exc})") from None
    except UnicodeDecodeError:
        raise InputError(f"{path}: not UTF-8 text") from None
    try:
        return parse_runs(text, plan), raw
    except csv.Error as exc:
        raise InputError(f"{path}: invalid CSV ({exc})") from None
