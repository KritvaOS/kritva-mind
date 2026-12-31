"""Load the Mind contract schemas and validate documents against them.

Validation = schema keywords (jsonschema_lite) + semantic rules (semantics).
The schemas are the proposed 0.1.0 contract under contract/; they are proposed,
not accepted. A valid document is not thereby correct or safe.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Optional

from . import semantics
from .jsonschema_lite import SchemaError, Validator, Violation, sort_violations

KINDS = ("request", "context", "result")

_COMMON_ID = "urn:kritva:mind:contract:common:0.1.0"
_SCHEMA_FILES = {
    "common": "mind-common.schema.json",
    "request": "mind-request.schema.json",
    "context": "mind-context.schema.json",
    "result": "mind-result.schema.json",
}


# Deepest array or object nesting load_json_text accepts. The contract's own
# schemas and examples nest at most 10 deep; the bound keeps Python's recursive
# parser and the validator well inside the interpreter's recursion limit.
MAX_NESTING_DEPTH = 64

# A JSON string (skipped whole, so brackets inside it do not count) or a bracket.
_STRING_OR_BRACKET = re.compile(r'"[^"\\]*(?:\\.[^"\\]*)*"|[\[\]{}]', re.DOTALL)


class StrictJSONError(ValueError):
    """The text is not acceptable JSON for the contract (see load_json_text)."""

    code = "MIND_INPUT_INVALID"


class PinError(ValueError):
    """COMPATIBILITY.md does not name exactly one pinned Sense contract version."""


def _no_duplicates(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise StrictJSONError(f"duplicate object key {k!r}")
        seen[k] = v
    return seen


def _finite_float(literal):
    # float() turns a literal outside the double range, such as 1e400, into
    # inf (a JSON number literal cannot give NaN); the contract rejects
    # Infinity, so such a number is rejected too.
    value = float(literal)
    if value in (float("inf"), float("-inf")):
        raise StrictJSONError(f"number {literal} is not finite as a double")
    return value


def _no_constant(name):
    raise StrictJSONError(f"{name} is not valid JSON")


def _check_nesting(text: str) -> None:
    depth = 0
    for m in _STRING_OR_BRACKET.finditer(text):
        token = m.group()
        if token in "[{":
            depth += 1
            if depth > MAX_NESTING_DEPTH:
                raise StrictJSONError(f"JSON nesting is deeper than {MAX_NESTING_DEPTH} levels")
        elif token in "]}":
            depth -= 1


def load_json_text(text: str) -> Any:
    """Parse JSON, rejecting duplicate keys, NaN and Infinity, and nesting
    deeper than MAX_NESTING_DEPTH.

    Python's default parser silently keeps the last duplicate key, which would
    let two readers see different documents.
    """
    _check_nesting(text)
    try:
        return json.loads(text, object_pairs_hook=_no_duplicates, parse_constant=_no_constant, parse_float=_finite_float)
    except json.JSONDecodeError as exc:
        raise StrictJSONError(str(exc)) from exc
    except RecursionError as exc:
        raise StrictJSONError("JSON nesting is too deep to parse") from exc


def load_json_file(path) -> Any:
    return load_json_text(Path(path).read_text(encoding="utf-8"))


def default_contract_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "contract"


_PIN_LINE = re.compile(r"^\*\*Pin\.\*\*(.*)$", re.MULTILINE)
_SENSE_VERSION = re.compile(r"\bSense contract ([0-9]+\.[0-9]+\.[0-9]+)\b")


def pinned_sense_contract_version(contract_dir: Optional[Path] = None) -> str:
    """The Sense contract version pinned in contract/COMPATIBILITY.md ("**Pin.**" line).

    Fails closed: raises PinError (or OSError if the file is unreadable) unless
    the file has exactly one "**Pin.**" line naming exactly one version.
    """
    d = Path(contract_dir) if contract_dir else default_contract_dir()
    text = (d / "COMPATIBILITY.md").read_text(encoding="utf-8")
    lines = _PIN_LINE.findall(text)
    if len(lines) != 1:
        raise PinError(f"{d / 'COMPATIBILITY.md'}: expected one '**Pin.**' line, found {len(lines)}")
    versions = sorted(set(_SENSE_VERSION.findall(lines[0])))
    if len(versions) != 1:
        raise PinError(f"{d / 'COMPATIBILITY.md'}: the '**Pin.**' line must name exactly one Sense contract version, found {versions}")
    return versions[0]


class ContractValidator:
    def __init__(self, contract_dir: Optional[Path] = None):
        d = Path(contract_dir) if contract_dir else default_contract_dir()
        schemas = {name: load_json_file(d / fn) for name, fn in _SCHEMA_FILES.items()}
        self._ids = {name: s["$id"] for name, s in schemas.items()}
        self._validator = Validator(schemas.values())  # fails closed on an unsupported keyword
        self.contract_version = schemas["common"]["$id"].rsplit(":", 1)[-1]

    def validate(
        self,
        kind: str,
        document: Any,
        *,
        freshness: Optional[dict] = None,
        sense_contract_version: Optional[str] = None,
    ) -> list:
        """Every violation of `document` as a `kind`, sorted; [] means none found.

        `freshness` and `sense_contract_version` are optional consumer inputs
        for the observation rules of SEMANTICS.md section 6.
        """
        if kind not in KINDS:
            raise ValueError(f"kind must be one of {KINDS}, got {kind!r}")
        found = list(self._validator.validate(document, self._ids[kind]))
        if kind == "result":
            found += semantics.check_result(document)
        elif kind == "context":
            found += semantics.check_context(document, freshness, sense_contract_version)
        # A request alone has no observation to judge; cross-document rules
        # (request with context, result with request) are in semantics.py and
        # reachable from the command line as `check`.
        return sort_violations(found)


__all__ = [
    "ContractValidator",
    "KINDS",
    "PinError",
    "SchemaError",
    "StrictJSONError",
    "Violation",
    "load_json_file",
    "load_json_text",
    "pinned_sense_contract_version",
]
