import hashlib
import io
import json
import re
import unittest
from contextlib import redirect_stderr, redirect_stdout

from variant_judge.cli import PLAN_TEMPLATE, main
from variant_judge.model import parse_plan
from tests.helpers import ROOT, TempDir

import tomllib


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main([str(a) for a in argv])
    return code, out.getvalue(), err.getvalue()


class CliTest(unittest.TestCase):
    def setup_files(self, d):
        (d / "plan.toml").write_text(PLAN_TEMPLATE)
        code, sheet, _ = run("fingerprint", d / "plan.toml")
        self.assertEqual(code, 0)
        return sheet

    def test_fingerprint_sheet_then_judge(self):
        with TempDir() as d:
            sheet = self.setup_files(d)
            self.assertEqual(len(sheet.strip().splitlines()), 5)
            (d / "runs.csv").write_text(sheet)
            code, out, err = run("judge", d / "plan.toml", d / "runs.csv", "--lang", "en")
            self.assertEqual(code, 1)
            self.assertIn("No verdict: insufficient data", out)
            self.assertIn("no verdict", err)

    def test_outputs_never_overwrite_inputs_and_are_deterministic(self):
        with TempDir() as d:
            (d / "runs.csv").write_text(self.setup_files(d))
            before = (d / "runs.csv").read_bytes()
            self.assertEqual(run("judge", d / "plan.toml", d / "runs.csv", "--out", d / "runs.csv")[0], 2)
            self.assertEqual(run("judge", d / "plan.toml", d / "runs.csv", "--json", d / "plan.toml")[0], 2)
            self.assertEqual(run("judge", d / "plan.toml", d / "runs.csv", "--out", d / "r.md", "--json", d / "r.md")[0], 2)
            self.assertEqual((d / "runs.csv").read_bytes(), before)
            run("judge", d / "plan.toml", d / "runs.csv", "--out", d / "1.md", "--json", d / "1.json")
            run("judge", d / "plan.toml", d / "runs.csv", "--out", d / "2.md", "--json", d / "2.json")
            self.assertEqual((d / "1.md").read_bytes(), (d / "2.md").read_bytes())
            self.assertEqual((d / "1.json").read_bytes(), (d / "2.json").read_bytes())
            self.assertIsNone(json.loads((d / "1.json").read_text())["verdict"]["overall_winner"])

    def test_notes_cannot_break_the_report(self):
        with TempDir() as d:
            sheet = self.setup_files(d).splitlines()
            sheet[1] = sheet[1] + '"TEST_FITTIZIO | # x <b>"'
            (d / "runs.csv").write_text("\n".join(sheet) + "\n")
            _, out, _ = run("judge", d / "plan.toml", d / "runs.csv")
        self.assertIn("TEST_FITTIZIO \\| \\# x \\<b\\>", out)

    def test_input_errors(self):
        with TempDir() as d:
            self.assertEqual(run("judge", d / "none.toml", d / "none.csv")[0], 2)
            (d / "plan.toml").write_text("title = 1\n")
            self.assertEqual(run("fingerprint", d / "plan.toml")[0], 2)

    def test_template_is_valid_and_artificial(self):
        parse_plan(tomllib.loads(PLAN_TEMPLATE))
        for value in re.findall(r'= "([^"]*)"', PLAN_TEMPLATE):
            self.assertTrue("TEST_FITTIZIO" in value or re.fullmatch(r"TF-S\d\d", value), value)


class DemoTest(unittest.TestCase):
    def test_demo_reproduces_committed_samples(self):
        with TempDir() as d:
            out = d / "demo"
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(["demo", "--out", str(out)]), 0)
            produced = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
            committed = sorted(p.relative_to(ROOT / "samples").as_posix() for p in (ROOT / "samples").rglob("*") if p.is_file())
            self.assertEqual(produced, committed)
            for rel in produced:
                with self.subTest(file=rel):
                    self.assertEqual((out / rel).read_bytes(), (ROOT / "samples" / rel).read_bytes())

    def test_demo_verdicts(self):
        ins = json.loads((ROOT / "samples" / "TEST_FITTIZIO_dati_insufficienti" / "report.json").read_text())
        suf = json.loads((ROOT / "samples" / "TEST_FITTIZIO_dati_sufficienti" / "report.json").read_text())
        self.assertFalse(ins["verdict"]["reached"])
        self.assertEqual([r.split(":")[0] for r in ins["verdict"]["reasons"]], ["too_few_pairs", "too_many_excluded", "not_clear"])
        self.assertEqual((suf["verdict"]["reached"], suf["verdict"]["leader"], suf["verdict"]["sign_test_p"]), (True, "A", 0.039062))
        # the variant ahead on completion is slower where both completed: results stay separate
        self.assertEqual(suf["separate_results"]["B"]["faster_in"], 4)
        self.assertIsNone(suf["verdict"]["overall_winner"])

    def test_demo_content_is_artificial(self):
        from variant_judge.demo import DEMOS
        for name, (plan, runs) in DEMOS.items():
            self.assertIn("TEST_FITTIZIO", name)
            for value in re.findall(r'"([^"]*)"', plan):
                self.assertTrue("TEST_FITTIZIO" in value or re.fullmatch(r"TF-S\d\d|A|B", value), value)
            for line in runs.splitlines()[1:]:
                notes = line.split(",")[-1]
                self.assertTrue(notes == "" or notes.startswith("TEST_FITTIZIO_"), notes)

    def test_demo_refuses_non_empty_folder(self):
        with TempDir() as d:
            (d / "x").write_text("keep")
            self.assertEqual(run("demo", "--out", d)[0], 2)


class ManifestTest(unittest.TestCase):
    def test_manifest_matches_files(self):
        path = ROOT / "MANIFEST.json"
        if not path.exists():
            self.skipTest("MANIFEST.json is written when the package is built")
        for entry in json.loads(path.read_text(encoding="utf-8"))["files"]:
            with self.subTest(file=entry["path"]):
                self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(), entry["sha256"])


if __name__ == "__main__":
    unittest.main()
