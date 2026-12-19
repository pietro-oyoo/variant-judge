import unittest

from variant_judge.judge import AIDED, FAILED, MISSING, NON_EQUIVALENT, UNAIDED, classify, judge, sign_test
from variant_judge.model import InputError, Plan, Rules, Run, Scenario, parse_plan, parse_runs


def plan(n=10, **rules):
    return Plan("TEST_FITTIZIO", ("A", "B"),
                [Scenario(f"S{i}", f"TEST_FITTIZIO_task_{i}", [f"TEST_FITTIZIO_c_{i}"]) for i in range(1, n + 1)],
                Rules(**rules))


def run(p, i, v, completed=True, aids=0, errors=0, time_s=10.0, fp=None):
    s = p.scenarios[i - 1]
    return Run(0, s.id, v, fp or s.fingerprint, completed, aids, errors, time_s)


class SignTestTest(unittest.TestCase):
    def test_known_values(self):
        self.assertEqual(sign_test(0, 0), 1.0)
        self.assertAlmostEqual(sign_test(6, 0), 0.03125)
        self.assertAlmostEqual(sign_test(5, 0), 0.0625)
        self.assertAlmostEqual(sign_test(8, 1), 20 / 512)
        self.assertAlmostEqual(sign_test(1, 8), 20 / 512)
        self.assertEqual(sign_test(3, 3), 1.0)


class ClassifyTest(unittest.TestCase):
    def test_outcomes(self):
        p = plan(1)
        fp = p.scenarios[0].fingerprint
        self.assertEqual(classify(None, fp).outcome, MISSING)
        self.assertEqual(classify(run(p, 1, "A"), fp).outcome, UNAIDED)
        self.assertEqual(classify(run(p, 1, "A", aids=2), fp).outcome, AIDED)
        self.assertEqual(classify(run(p, 1, "A", completed=False, aids=0), fp).outcome, FAILED)
        self.assertEqual(classify(run(p, 1, "A", completed=None), fp).reason, "completed_not_recorded")
        self.assertEqual(classify(run(p, 1, "A", aids=None), fp).reason, "aids_not_recorded")
        self.assertEqual(classify(run(p, 1, "A", fp="x" * 12), fp).outcome, NON_EQUIVALENT)

    def test_fingerprint_covers_task_and_criteria_in_order(self):
        a = Scenario("S", "TEST_FITTIZIO_t", ["c1", "c2"]).fingerprint
        self.assertNotEqual(a, Scenario("S", "TEST_FITTIZIO_t", ["c2", "c1"]).fingerprint)
        self.assertNotEqual(a, Scenario("S", "TEST_FITTIZIO_t2", ["c1", "c2"]).fingerprint)
        self.assertEqual(a, Scenario("other-id", "TEST_FITTIZIO_t", ["c1", "c2"]).fingerprint)


class VerdictTest(unittest.TestCase):
    def test_clear_difference_with_enough_pairs(self):
        p = plan(10)
        runs = [run(p, i, "A") for i in range(1, 11)] + [run(p, i, "B", completed=i > 7) for i in range(1, 11)]
        j = judge(p, runs)
        self.assertTrue(j.verdict.reached)
        self.assertEqual((j.verdict.leader, j.discordant), ("A", {"A": 7, "B": 0}))

    def test_help_counts_against_unaided_completion(self):
        p = plan(10)
        runs = [run(p, i, "A") for i in range(1, 11)] + [run(p, i, "B", aids=1) for i in range(1, 11)]
        j = judge(p, runs)
        self.assertEqual(j.verdict.leader, "A")
        self.assertEqual(j.outcome_counts["B"][AIDED], 10)

    def test_too_few_pairs(self):
        p = plan(8)
        runs = [run(p, i, "A") for i in range(1, 9)] + [run(p, i, "B", completed=False) for i in range(1, 9)]
        j = judge(p, runs)  # 8 discordant pairs, p = 0.0078, but the plan wants 10 pairs
        self.assertFalse(j.verdict.reached)
        self.assertEqual(j.verdict.reasons, ["too_few_pairs:8:10"])

    def test_too_many_excluded(self):
        p = plan(14)
        runs = [run(p, i, "A") for i in range(1, 15)] + [run(p, i, "B", completed=False) for i in range(1, 12)]
        j = judge(p, runs)  # 11 pairs, 3 of 14 excluded (21%)
        self.assertFalse(j.verdict.reached)
        self.assertTrue(j.verdict.reasons[0].startswith("too_many_excluded:3:14"))

    def test_non_equivalent_criteria_are_excluded_not_compared(self):
        p = plan(10)
        runs = [run(p, i, "A") for i in range(1, 11)] + [run(p, i, "B", fp="0" * 12, completed=False) for i in range(1, 11)]
        j = judge(p, runs)
        self.assertEqual((j.paired, j.discordant), (0, {"A": 0, "B": 0}))
        self.assertFalse(j.verdict.reached)

    def test_no_difference_and_unclear(self):
        p = plan(10)
        same = [run(p, i, v) for i in range(1, 11) for v in "AB"]
        self.assertEqual(judge(p, same).verdict.reasons, ["no_difference"])
        mixed = [run(p, i, "A", completed=i % 2 == 0) for i in range(1, 11)] + [run(p, i, "B", completed=i % 2 == 1) for i in range(1, 11)]
        self.assertTrue(judge(p, mixed).verdict.reasons[0].startswith("not_clear"))

    def test_time_is_compared_only_where_both_completed_unaided(self):
        p = plan(10)
        runs = [run(p, i, "A", time_s=50) for i in range(1, 11)] + [run(p, i, "B", time_s=20, aids=1 if i > 5 else 0) for i in range(1, 11)]
        j = judge(p, runs)
        self.assertEqual((j.times["pairs_timed"], j.times["faster_in"]["B"]), (5, 5))

    def test_unplanned_runs_are_ignored(self):
        p = plan(10)
        extra = Run(99, "S99", "A", "x", True, 0, 0, 1.0)
        j = judge(p, [extra])
        self.assertEqual([r.scenario for r in j.unplanned], ["S99"])


class InputTest(unittest.TestCase):
    PLAN = {"title": "TEST_FITTIZIO", "variants": ["A", "B"],
            "scenario": [{"id": "S1", "task": "TEST_FITTIZIO_t", "criteria": ["TEST_FITTIZIO_c"]}]}

    def test_plan_validation(self):
        p = parse_plan(dict(self.PLAN))
        self.assertEqual((p.variants, p.rules.min_pairs), (("A", "B"), 10))
        bad = [{"variants": ["A"]}, {"variants": ["A", "A"]}, {"rules": {"min_pairs": 3}}, {"rules": {"alpha": 0.5}},
               {"rules": {"max_excluded_share": 0.9}}, {"rules": {"minpairs": 10}}, {"scenario": []},
               {"scenario": [{"id": "S1", "task": "t", "criteria": []}]}, {"extra": 1},
               {"scenario": [{"id": "S1", "task": "t", "criteria": ["c"]}, {"id": "S1", "task": "u", "criteria": ["c"]}]}]
        for extra in bad:
            with self.subTest(extra=extra), self.assertRaises(InputError):
                parse_plan({**self.PLAN, **extra})

    def test_runs_validation(self):
        p = parse_plan(dict(self.PLAN))
        fp = p.scenarios[0].fingerprint
        head = "scenario,variant,fingerprint,completed,aids,errors,time_s,notes\n"
        ok = parse_runs(head + f"S1,A,{fp},sì,0,,12.5,\n\nS1,B,{fp},,,,,\n", p)
        self.assertEqual([(r.completed, r.aids, r.errors, r.time_s) for r in ok], [(True, 0, None, 12.5), (None, None, None, None)])
        bad = [
            "scenario,variant\nS1,A\n",
            head.replace("notes", "comment"),
            head + f"S1,C,{fp},yes,0,0,1,\n",
            head + f"S1,A,{fp},maybe,0,0,1,\n",
            head + f"S1,A,{fp},yes,-1,0,1,\n",
            head + f"S1,A,{fp},yes,0,0,nan,\n",
            head + f"S1,A,{fp},yes,0,0,1,\nS1,A,{fp},yes,0,0,2,\n",
            head + f"S1,A,{fp},yes,0,0\n",
        ]
        for text in bad:
            with self.subTest(text=text), self.assertRaises(InputError):
                parse_runs(text, p)


if __name__ == "__main__":
    unittest.main()


class ReviewRegression011Test(unittest.TestCase):
    """Defects found by the independent review of 0.1.0, fixed in 0.1.1."""

    HEADER = "scenario,variant,fingerprint,completed,aids,errors,time_s,notes"

    def test_duplicate_csv_header_is_refused(self):
        p = plan(1)
        fp = p.scenarios[0].fingerprint
        text = ("scenario,variant,fingerprint,completed,aids,errors,time_s,completed\n"
                f"S1,A,{fp},yes,0,0,10,no\n")
        with self.assertRaises(InputError) as cm:
            parse_runs(text, p)
        self.assertIn("duplicate column names", str(cm.exception))
        self.assertIn("'completed' in columns 4, 8", str(cm.exception))

    def test_duplicate_header_is_refused_even_when_values_agree(self):
        p = plan(1)
        fp = p.scenarios[0].fingerprint
        with self.assertRaises(InputError):
            parse_runs(self.HEADER + ",notes\n" + f"S1,A,{fp},yes,0,0,10,,\n", p)

    def test_variant_called_tie_does_not_share_the_tie_counter(self):
        p = Plan("TEST_FITTIZIO", ("tie", "B"),
                 [Scenario(f"S{i}", f"TEST_FITTIZIO_task_{i}", [f"TEST_FITTIZIO_c_{i}"]) for i in range(1, 6)], Rules())
        runs = []
        for i, (ta, tb) in enumerate([(5, 9), (5, 9), (9, 5), (7, 7), (7, 7)], 1):
            runs += [run(p, i, "tie", time_s=ta), run(p, i, "B", time_s=tb)]
        j = judge(p, runs)
        self.assertEqual(j.times["faster_in"], {"tie": 2, "B": 1})
        self.assertEqual(j.times["ties"], 2)

    def test_tie_variant_json_and_report_keep_fields_apart(self):
        import json
        from variant_judge.render import as_json, markdown
        p = Plan("TEST_FITTIZIO", ("A", "tie"),
                 [Scenario(f"S{i}", f"TEST_FITTIZIO_task_{i}", [f"TEST_FITTIZIO_c_{i}"]) for i in range(1, 4)], Rules())
        runs = []
        for i, (ta, tb) in enumerate([(9, 5), (9, 5), (6, 6)], 1):
            runs += [run(p, i, "A", time_s=ta), run(p, i, "tie", time_s=tb)]
        j = judge(p, runs)
        data = json.loads(as_json(j, "plan.toml", "0" * 64, "runs.csv", "0" * 64))
        self.assertEqual(data["separate_results"]["tie"]["faster_in"], 2)
        self.assertEqual(data["separate_results"]["A"]["faster_in"], 0)
        self.assertEqual(data["time_pairs"]["ties"], 1)
        self.assertIn("| 0 | 2 (ties 1) |", markdown(j, "plan.toml", "0" * 64, "runs.csv", "0" * 64, lang="en"))
