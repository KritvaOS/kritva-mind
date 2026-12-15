"""Command line: python3 -m kritva_mind validate <request|context|result> FILE
              python3 -m kritva_mind check <pair> FILE FILE

`validate` checks one document. `check` validates each document on its own and
then applies the cross-document rules of SEMANTICS.md (semantics.py) to the
pair: request-context REQUEST CONTEXT, result-request REQUEST RESULT,
context-transition PREVIOUS NEXT, cancel AFTER [--prior PRIOR] (without
--prior the request had no terminal result when it was cancelled).

Observations are checked against the Sense contract version pinned in
contract/COMPATIBILITY.md unless --sense-contract-version names another one.

Exit status: 0 no violation found, 1 violations found, 2 unusable input
(unreadable file, bad JSON, unsupported schema, no readable Sense pin). Input
that is not strict JSON is reported with the code MIND_INPUT_INVALID. Output
order is deterministic.
"""

from __future__ import annotations

import argparse
import sys

from . import semantics
from .contract import KINDS, ContractValidator, PinError, StrictJSONError, load_json_file, pinned_sense_contract_version
from .jsonschema_lite import SchemaError, Violation

_PIN_HELP = "Sense contract version observations must follow (default: the pin in contract/COMPATIBILITY.md)"

# pair -> the (argument name, document kind) of its two documents, in command-line order
_PAIRS = {
    "request-context": (("request", "request"), ("context", "context")),
    "result-request": (("request", "request"), ("result", "result")),
    "context-transition": (("previous", "context"), ("next", "context")),
}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kritva_mind", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("validate", help="validate one JSON document against the draft contract")
    v.add_argument("kind", choices=KINDS)
    v.add_argument("file")
    v.add_argument("--sense-contract-version", help=_PIN_HELP)

    c = sub.add_parser("check", help="validate two documents and the cross-document rules between them")
    pairs = c.add_subparsers(dest="pair", required=True)
    for pair, docs in _PAIRS.items():
        p = pairs.add_parser(pair, help=f"{docs[0][0]} and {docs[1][0]}")
        for name, _ in docs:
            p.add_argument(name)
        p.add_argument("--sense-contract-version", help=_PIN_HELP)
    p = pairs.add_parser("cancel", help="the result held after cancel(request_id)")
    p.add_argument("after")
    p.add_argument("--prior", help="the terminal result the request had before the cancel, if any")
    return parser


def _pin(args, needed: bool):
    """The Sense contract version to enforce, or None when no context is involved."""
    if not needed:
        return None
    explicit = getattr(args, "sense_contract_version", None)
    return explicit if explicit is not None else pinned_sense_contract_version()


def _prefixed(label: str, violations) -> list:
    return [f"{label}: {v}" for v in violations]


def _check(args, validator: ContractValidator) -> tuple:
    """(output lines, whether any violation was found, Sense pin used) for `check`."""
    if args.pair == "cancel":
        files = ([("prior", args.prior)] if args.prior is not None else []) + [("after", args.after)]
        kinds = {"prior": "result", "after": "result"}
    else:
        files = [(name, getattr(args, name)) for name, _ in _PAIRS[args.pair]]
        kinds = dict(_PAIRS[args.pair])
    pin = _pin(args, "context" in kinds.values())
    docs = {name: load_json_file(path) for name, path in files}

    lines, own = [], {}
    for name, path in files:
        own[name] = validator.validate(kinds[name], docs[name], sense_contract_version=pin)
        lines += _prefixed(path, own[name])

    if args.pair == "request-context":
        cross = semantics.check_request_context(docs["request"], docs["context"], pin)
        # Drop what the context's own validation already reported; keep what the request's freshness policy adds.
        known = set(own["context"])
        cross = [x for x in cross if not (x.path[:1] == ("context",) and Violation(x.path[1:], x.code, x.message) in known)]
    elif args.pair == "result-request":
        cross = semantics.check_result_for_request(docs["request"], docs["result"])
    elif args.pair == "context-transition":
        cross = semantics.check_context_transition(docs["previous"], docs["next"])
    else:
        cross = semantics.check_cancel_outcome(docs.get("prior"), docs["after"])
    lines += _prefixed(args.pair, cross)
    return lines, bool(cross) or any(own.values()), pin


def main(argv=None) -> int:
    args = _parser().parse_args(argv)
    try:
        validator = ContractValidator()
        if args.command == "validate":
            pin = _pin(args, args.kind == "context")
            document = load_json_file(args.file)
            lines = [str(v) for v in validator.validate(args.kind, document, sense_contract_version=pin)]
            found = bool(lines)
        else:
            lines, found, pin = _check(args, validator)
    except StrictJSONError as exc:
        print(f"error: {exc.code}: {exc}", file=sys.stderr)
        return 2
    except (OSError, SchemaError, PinError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for line in lines:
        print(line)
    verdict = "INVALID" if found else "no violation found"
    subject = f"{args.file}: {verdict} as {args.kind}" if args.command == "validate" else f"{args.pair}: {verdict}"
    versions = f"contract {validator.contract_version}-draft" + (f", Sense contract {pin}" if pin is not None else "")
    print(f"{subject} ({versions})")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
