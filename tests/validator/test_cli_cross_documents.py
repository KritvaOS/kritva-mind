"""Command line: cross-document checks and the default Sense contract pin.

The pair rules themselves are tested in test_semantics.py; these tests show that
the command line reaches them, validates each document on its own as well, and
enforces the Sense pin from contract/COMPATIBILITY.md when no version is given.
"""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import _helpers
from _helpers import edit, valid
from kritva_mind import contract
from kritva_mind.__main__ import main


def run_cli(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main([str(a) for a in args])
    return code, out.getvalue(), err.getvalue()


class TempDocs(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)

    def write(self, name, doc):
        p = Path(self._dir.name) / name
        p.write_text(json.dumps(doc) if not isinstance(doc, str) else doc, encoding="utf-8")
        return p


class SensePinDefault(TempDocs):
    def test_the_pin_is_read_from_compatibility_md(self):
        self.assertEqual(contract.pinned_sense_contract_version(), "0.1.0")

    def test_a_missing_or_ambiguous_pin_fails_closed(self):
        texts = {
            "no pin line": "# Compatibility\n\nSense contract 0.1.0 is mentioned but not pinned.\n",
            "two versions": "**Pin.** Sense contract 0.1.0, later Sense contract 0.2.0.\n",
            "no version": "**Pin.** not decided yet.\n",
            "two pin lines": "**Pin.** Sense contract 0.1.0.\n\n**Pin.** Sense contract 0.1.0.\n",
        }
        for case, text in texts.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory() as d:
                (Path(d) / "COMPATIBILITY.md").write_text(text, encoding="utf-8")
                with self.assertRaises(contract.PinError):
                    contract.pinned_sense_contract_version(d)

    def test_validate_context_enforces_the_pin_without_the_option(self):
        doc = edit(valid("context-with-observations.json"), lambda d: d["observations"][0].update(source_contract="0.2.0"))
        f = self.write("ctx.json", doc)
        code, out, _ = run_cli("validate", "context", f)
        self.assertEqual(code, 1)
        self.assertIn("/observations/0/source_contract: [S-SENSE-CONTRACT-VERSION]", out)
        self.assertIn("Sense contract 0.1.0", out)
        self.assertEqual(run_cli("validate", "context", f, "--sense-contract-version", "0.2.0")[0], 1)  # observation 1 is 0.1.0
        both = edit(doc, lambda d: d["observations"][1].update(source_contract="0.2.0"))
        self.assertEqual(run_cli("validate", "context", self.write("ctx2.json", both), "--sense-contract-version", "0.2.0")[0], 0)

    def test_an_unreadable_pin_is_unusable_input_only_where_a_context_is_checked(self):
        ctx = _helpers.REPO / "examples/valid/context-with-observations.json"
        res = _helpers.REPO / "examples/valid/result-completed.json"
        with mock.patch("kritva_mind.__main__.pinned_sense_contract_version", side_effect=contract.PinError("no pin")):
            code, _, err = run_cli("validate", "context", ctx)
            self.assertEqual(code, 2)
            self.assertIn("no pin", err)
            self.assertEqual(run_cli("validate", "context", ctx, "--sense-contract-version", "0.1.0")[0], 0)
            self.assertEqual(run_cli("validate", "result", res)[0], 0)
            self.assertEqual(run_cli("check", "result-request", _helpers.REPO / "examples/valid/request.json", res)[0], 0)


class CrossDocumentChecks(TempDocs):
    def test_a_matching_request_and_context_pass(self):
        for req in ("request.json", "request-with-freshness.json"):
            with self.subTest(request=req):
                code, out, _ = run_cli("check", "request-context", self.write("r.json", valid(req)), self.write("c.json", valid("context-with-observations.json")))
                self.assertEqual(code, 0, out)
                self.assertIn("request-context: no violation found", out)

    def test_request_context_binding_and_lifecycle(self):
        r = self.write("r.json", valid("request.json"))
        other = self.write("c.json", edit(valid("context-active.json"), lambda d: d.update(revision=3)))
        code, out, _ = run_cli("check", "request-context", r, other)
        self.assertEqual(code, 1)
        self.assertIn("request-context: /context_ref: [S-BINDING]", out)
        closed = self.write("closed.json", edit(valid("context-active.json"), lambda d: d.update(lifecycle_state="CLOSED")))
        code, out, _ = run_cli("check", "request-context", r, closed)
        self.assertEqual(code, 1)
        self.assertIn("[S-CONTEXT-UNUSABLE]", out)

    def test_request_freshness_policy_is_applied_to_the_context(self):
        def stale(d):
            d["constraints"]["freshness"].update(max_age_ns=1, per_sensor_max_age_ns={})
        r = self.write("r.json", edit(valid("request-with-freshness.json"), stale))
        c = self.write("c.json", valid("context-with-observations.json"))
        self.assertEqual(run_cli("validate", "context", c)[0], 0)  # fine on its own
        code, out, _ = run_cli("check", "request-context", r, c)
        self.assertEqual(code, 1)
        self.assertIn("request-context: /context/observations/0/usable: [S-OBSERVATION-USABLE]", out)

    def test_a_violation_of_the_context_alone_is_reported_once(self):
        r = self.write("r.json", valid("request.json"))
        c = self.write("c.json", edit(valid("context-with-observations.json"), lambda d: d["observations"][0].update(source_contract="0.2.0")))
        code, out, _ = run_cli("check", "request-context", r, c)
        self.assertEqual(code, 1)
        self.assertEqual(out.count("S-SENSE-CONTRACT-VERSION"), 1, out)
        self.assertIn(f"{c}: /observations/0/source_contract", out)

    def test_each_document_is_validated_on_its_own(self):
        bad = self.write("r.json", edit(valid("request.json"), lambda d: d.update(extra=True)))
        code, out, _ = run_cli("check", "request-context", bad, self.write("c.json", valid("context-active.json")))
        self.assertEqual(code, 1)
        self.assertIn(f"{bad}: /extra: [additionalProperties]", out)

    def test_result_for_request(self):
        r = self.write("r.json", valid("request.json"))
        self.assertEqual(run_cli("check", "result-request", r, self.write("ok.json", valid("result-completed.json")))[0], 0)
        other = self.write("x.json", edit(valid("result-completed.json"), lambda d: d.update(request_id="req-0002")))
        code, out, _ = run_cli("check", "result-request", r, other)
        self.assertEqual(code, 1)
        self.assertIn("result-request: /request_id: [S-BINDING]", out)

    def test_context_transition(self):
        nxt = valid("context-active.json")
        prev = edit(nxt, lambda d: d.update(revision=1, lifecycle_state="CREATED"))
        p, n = self.write("p.json", prev), self.write("n.json", nxt)
        self.assertEqual(run_cli("check", "context-transition", p, n)[0], 0)
        code, out, _ = run_cli("check", "context-transition", n, p)
        self.assertEqual(code, 1)
        self.assertIn("context-transition: /revision: [S-CONTEXT-TRANSITION]", out)

    def test_cancel_outcome(self):
        cancelled = self.write("c.json", valid("result-cancelled.json"))
        completed = self.write("d.json", valid("result-completed.json"))
        self.assertEqual(run_cli("check", "cancel", cancelled)[0], 0)  # non-terminal request: CANCELLED result
        code, out, _ = run_cli("check", "cancel", completed)
        self.assertEqual(code, 1)
        self.assertIn("cancel: /status: [S-CANCEL]", out)
        self.assertEqual(run_cli("check", "cancel", completed, "--prior", completed)[0], 0)  # late cancel: unchanged
        code, out, _ = run_cli("check", "cancel", cancelled, "--prior", completed)
        self.assertEqual(code, 1)
        self.assertIn("[S-CANCEL] a late cancel never rewrites a terminal result", out)

    def test_unreadable_input_exits_two(self):
        code, _, err = run_cli("check", "result-request", "/nonexistent/r.json", self.write("x.json", valid("result-completed.json")))
        self.assertEqual(code, 2)
        self.assertIn("error:", err)
        code, _, err = run_cli("check", "cancel", self.write("dup.json", '{"a": 1, "a": 2}'))
        self.assertEqual(code, 2)
        self.assertIn("duplicate", err)

    def test_output_is_deterministic(self):
        r = self.write("r.json", valid("request.json"))
        c = self.write("c.json", edit(valid("context-active.json"), lambda d: d.update(revision=5, lifecycle_state="EXPIRED")))
        runs = {run_cli("check", "request-context", r, c)[1] for _ in range(3)}
        self.assertEqual(len(runs), 1)


if __name__ == "__main__":
    unittest.main()
