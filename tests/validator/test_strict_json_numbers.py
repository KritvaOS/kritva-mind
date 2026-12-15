"""KCI-MIND-02: strict JSON loading never returns a non-finite number.

A literal such as 1e400 is not NaN or Infinity in the text, but Python's
float() turns it into inf. The contract rejects NaN and Infinity, so the
loader rejects every number whose value is not finite.
"""

import io
import json
import math
import random
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import _helpers  # noqa: F401  (puts src/ on sys.path)
from kritva_mind import StrictJSONError, load_json_text
from kritva_mind.__main__ import main

SEEDS = (0, 1, 2, 20261214, 4242)
CASES_PER_SEED = 400


def non_finite_values(value):
    """Every float in `value` (any depth) that is not finite; iterative, so depth is no concern."""
    found, stack = [], [value]
    while stack:
        v = stack.pop()
        if isinstance(v, float) and not math.isfinite(v):
            found.append(v)
        elif isinstance(v, dict):
            stack.extend(v.keys())
            stack.extend(v.values())
        elif isinstance(v, list):
            stack.extend(v)
    return found


def number_literal(rng):
    """A JSON number literal; exponents reach well past the float range on both sides."""
    sign = rng.choice(("", "-"))
    integer = rng.choice(("0", str(rng.randint(1, 9)) + "".join(rng.choice("0123456789") for _ in range(rng.randint(0, 20)))))
    fraction = rng.choice(("", "." + "".join(rng.choice("0123456789") for _ in range(rng.randint(1, 20)))))
    exponent = ""
    if rng.random() < 0.8:
        exponent = rng.choice("eE") + rng.choice(("", "+", "-")) + str(rng.randint(0, 450))
    return sign + integer + fraction + exponent


def document(rng, depth=0):
    """A random JSON text whose leaves are mostly numbers."""
    roll = rng.random()
    if depth < 4 and roll < 0.25:
        return "[" + ", ".join(document(rng, depth + 1) for _ in range(rng.randint(0, 4))) + "]"
    if depth < 4 and roll < 0.5:
        members = [f'"k{i}": {document(rng, depth + 1)}' for i in range(rng.randint(0, 4))]
        return "{" + ", ".join(members) + "}"
    if roll < 0.55:
        return rng.choice(('"s"', "true", "false", "null"))
    return number_literal(rng)


class NonFiniteNumbers(unittest.TestCase):
    def test_overflowing_literals_are_rejected(self):
        for text in ('{"x": 1e400}', "1e400", "-1e400", "1E+309", "[1.7976931348623159e308]", '{"a": [0, {"b": -2.5e999}]}'):
            with self.subTest(text=text):
                with self.assertRaises(StrictJSONError):
                    load_json_text(text)

    def test_finite_extremes_still_load(self):
        self.assertEqual(load_json_text("1.7976931348623157e308"), 1.7976931348623157e308)
        self.assertEqual(load_json_text("-1.7976931348623157e308"), -1.7976931348623157e308)
        self.assertEqual(load_json_text("5e-324"), 5e-324)
        self.assertEqual(load_json_text("1e-400"), 0.0)  # underflow is finite; JSON has no rule against it
        self.assertEqual(load_json_text("123456789012345678901234567890"), 123456789012345678901234567890)

    def test_fuzz_nothing_non_finite_is_ever_returned(self):
        rejected = loaded = 0
        for seed in SEEDS:
            rng = random.Random(seed)
            for case in range(CASES_PER_SEED):
                text = document(rng)
                try:
                    value = load_json_text(text)
                except StrictJSONError:
                    rejected += 1
                    continue
                loaded += 1
                bad = non_finite_values(value)
                self.assertEqual(bad, [], f"seed {seed}, case {case}: {text!r} loaded with non-finite {bad!r}")
        # The generator must exercise both outcomes, or the test proves nothing.
        self.assertGreater(rejected, 0)
        self.assertGreater(loaded, 0)

    def test_fuzz_agrees_with_the_standard_parser_on_finite_documents(self):
        for seed in SEEDS:
            rng = random.Random(seed)
            for case in range(CASES_PER_SEED):
                text = document(rng)
                plain = json.loads(text)
                if non_finite_values(plain):
                    continue
                self.assertEqual(load_json_text(text), plain, f"seed {seed}, case {case}: {text!r}")

    def test_cli_exits_two_on_an_overflowing_number(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "big.json"
            p.write_text('{"x": 1e400}')
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = main(["validate", "request", str(p)])
        self.assertEqual(code, 2)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("error:", err.getvalue())
        self.assertIn("1e400", err.getvalue())


if __name__ == "__main__":
    unittest.main()
