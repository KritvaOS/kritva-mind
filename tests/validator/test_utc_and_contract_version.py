"""Timestamps are UTC and contract_version names the schema version (KCI-MIND-03).

The common schema says "Timestamps are RFC 3339 date-time in UTC", but a
Timestamp with any offset (`+05:30`) used to validate, and `contract_version`
accepted any SemVer string (`9.9.9`), so a document written for another
contract version was reported as valid against this one.
"""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import _helpers
from _helpers import REPO, edit, valid, validator
from kritva_mind import load_json_file
from kritva_mind.__main__ import main

# Every Timestamp field, by example and path (from the request, context and result schemas).
# _set adds a field the example lacks (context expires_at).
TIMESTAMP_FIELDS = {
    ("request", "request-with-freshness.json"): [("created_at",), ("constraints", "deadline")],
    ("request", "request.json"): [("created_at",), ("constraints", "deadline")],
    ("context", "context-active.json"): [("created_at",), ("updated_at",), ("expires_at",)],
    ("result", "result-completed.json"): [("created_at",), ("provenance", "executed_at")],
}

KIND_EXAMPLES = {"request": "request.json", "context": "context-active.json", "result": "result-completed.json"}


def _set(doc, path, value):
    target = doc
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value


class UtcTimestamps(unittest.TestCase):
    def test_every_timestamp_field_of_the_schemas_is_covered(self):
        expected = {
            "request": {("created_at",), ("constraints", "deadline")},
            "context": {("created_at",), ("updated_at",), ("expires_at",)},
            "result": {("created_at",), ("provenance", "executed_at")},
        }
        for kind, paths in expected.items():
            covered = {p for (k, _), ps in TIMESTAMP_FIELDS.items() if k == kind for p in ps}
            with self.subTest(kind=kind):
                self.assertEqual(covered, paths)

    def test_a_timestamp_with_an_offset_is_rejected(self):
        for (kind, name), paths in TIMESTAMP_FIELDS.items():
            for path in paths:
                for offset in ("+05:30", "-08:00", "+00:00", "-00:00"):
                    doc = edit(valid(name), lambda d: _set(d, path, "2026-11-02T10:00:00" + offset))
                    with self.subTest(example=name, path=path, offset=offset):
                        got = [(v.path, v.code) for v in validator().validate(kind, doc)]
                        self.assertIn((path, "pattern"), got)

    def test_a_utc_timestamp_still_passes(self):
        for (kind, name), paths in TIMESTAMP_FIELDS.items():
            for path in paths:
                for value in ("2026-11-02T10:00:00Z", "2026-11-02T10:00:00.250Z", "2026-11-02t10:00:00z"):
                    doc = edit(valid(name), lambda d: _set(d, path, value))
                    with self.subTest(example=name, path=path, value=value):
                        self.assertEqual([str(v) for v in validator().validate(kind, doc)], [])

    def test_a_malformed_time_is_still_a_format_violation(self):
        # The pattern adds the UTC rule; the RFC 3339 format check keeps its own meaning.
        doc = edit(valid("request.json"), lambda d: _set(d, ("created_at",), "2026-11-02T25:00:00Z"))
        got = [v.code for v in validator().validate("request", doc)]
        self.assertIn("format", got)


class ContractVersionIsTheSchemaVersion(unittest.TestCase):
    def test_an_unknown_contract_version_is_rejected(self):
        for kind, name in KIND_EXAMPLES.items():
            for version in ("9.9.9", "0.1.1", "0.2.0", "1.0.0", "0.1.0-draft"):
                doc = edit(valid(name), lambda d: d.__setitem__("contract_version", version))
                with self.subTest(kind=kind, version=version):
                    got = [(v.path, v.code) for v in validator().validate(kind, doc)]
                    self.assertIn((("contract_version",), "const"), got)

    def test_the_schema_version_passes(self):
        for kind, name in KIND_EXAMPLES.items():
            doc = edit(valid(name), lambda d: d.__setitem__("contract_version", validator().contract_version))
            with self.subTest(kind=kind):
                self.assertEqual([str(v) for v in validator().validate(kind, doc)], [])

    def test_the_required_version_is_the_version_in_every_schema_id(self):
        # The const and the $id suffix must change together; a drift fails here.
        for kind in ("request", "context", "result"):
            schema = load_json_file(REPO / "contract" / f"mind-{kind}.schema.json")
            with self.subTest(kind=kind):
                version = schema["$id"].rsplit(":", 1)[-1]
                self.assertEqual(schema["properties"]["contract_version"].get("const"), version)
                self.assertEqual(version, validator().contract_version)

    def test_a_sense_source_contract_is_not_tied_to_the_mind_version(self):
        # source_contract names the Sense contract version, which follows its own numbering.
        doc = valid("context-with-observations.json")
        doc = edit(doc, lambda d: d["observations"][0].__setitem__("source_contract", "9.9.9"))
        got = [v.code for v in validator().validate("context", doc)]
        self.assertNotIn("const", got)


class CommandLine(unittest.TestCase):
    def _run(self, kind, doc):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "doc.json"
            path.write_text(json.dumps(doc), encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = main(["validate", kind, str(path)])
        return code, out.getvalue()

    def test_offset_timestamp_and_unknown_version_exit_1(self):
        cases = [
            ("request", edit(valid("request.json"), lambda d: _set(d, ("created_at",), "2026-11-02T15:30:00+05:30"))),
            ("result", edit(valid("result-completed.json"), lambda d: d.__setitem__("contract_version", "9.9.9"))),
        ]
        for kind, doc in cases:
            with self.subTest(kind=kind):
                code, out = self._run(kind, doc)
                self.assertEqual(code, 1, out)
                self.assertIn("INVALID", out)


if __name__ == "__main__":
    unittest.main()
