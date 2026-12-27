# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SPIKE-FORMAT-BRIDGE — conversion schema validation tests

"""Exercise the pinned conversion schema, offline manifest reference, parser bounds and CLI."""

from __future__ import annotations

import copy
import hashlib
import io
import json
import os
import runpy
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from bridge_validation.conversion_schema import (
    CONVERSION_SCHEMA_ID,
    CONVERSION_SCHEMA_PATH,
    CONVERSION_SCHEMA_RELATIVE,
    CONVERSION_SCHEMA_SHA256,
    CONVERSION_SCHEMA_URI,
    EXIT_INVALID,
    EXIT_UNAVAILABLE,
    EXIT_USAGE,
    EXIT_VALID,
    MANIFEST_SCHEMA_PATH,
    MANIFEST_SCHEMA_RELATIVE,
    MANIFEST_SCHEMA_SHA256,
    MANIFEST_SCHEMA_URI,
    MAX_CONVERSION_BYTES,
    MAX_CONVERSION_DEPTH,
    SchemaIssue,
    SchemaUnavailableError,
    _pointer,
    main,
    pinned_bytes,
    validate_conversion,
)
from tests.native_process import CHILD_SECONDS

EMPTY_DIGEST = "sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
SHAPE_CASES_PATH = Path(__file__).parent / "fixtures" / f"{CONVERSION_SCHEMA_ID}.shape_cases.json"
CASES: list[dict[str, Any]] = json.loads(SHAPE_CASES_PATH.read_text(encoding="utf-8"))[
    "shape_cases"
]
_STATED = "does not meet {0} at schema {1}"
EXPECTED: dict[str, tuple[SchemaIssue, ...]] = {
    "structure-available": (),
    "missing-owned-id": (SchemaIssue("", "required", 'lacks "schema_id"'),),
    "wrong-owned-id": (
        SchemaIssue("/schema_id", "const", _STATED.format("const", "/properties/schema_id/const")),
    ),
    "unknown-top-member": (
        SchemaIssue(
            "",
            "additionalProperties",
            _STATED.format("additionalProperties", "/additionalProperties"),
        ),
    ),
    "bad-reference-digest": (
        SchemaIssue(
            "/source_ref/digest",
            "pattern",
            _STATED.format("pattern", "/properties/source_ref/properties/digest/pattern"),
        ),
    ),
    "unknown-origin": (
        SchemaIssue(
            "/claims/0/origin",
            "enum",
            _STATED.format("enum", "/properties/claims/items/properties/origin/enum"),
        ),
    ),
    "architecture-positive-claim": (
        SchemaIssue(
            "/claims/0/verdict",
            "const",
            _STATED.format(
                "const", "/properties/claims/items/allOf/6/then/properties/verdict/const"
            ),
        ),
    ),
    "independent-record-missing": (
        SchemaIssue(
            "/claims/0/evidence_maturity",
            "const",
            _STATED.format(
                "const", "/properties/claims/items/allOf/1/then/properties/evidence_maturity/const"
            ),
        ),
        SchemaIssue(
            "/claims/0/origin",
            "enum",
            _STATED.format("enum", "/properties/claims/items/allOf/1/then/properties/origin/enum"),
        ),
        SchemaIssue(
            "/claims/0/validation",
            "required",
            'lacks "record_ref", "runner_id", "independent_of_producer"',
        ),
    ),
    "noncanonical-byte-count": (
        SchemaIssue(
            "/source_ref/byte_length",
            "pattern",
            _STATED.format("pattern", "/properties/source_ref/properties/byte_length/pattern"),
        ),
    ),
}
_UNSAFE = "an integer outside the IEEE 754 safe range"


def _audit_ref() -> dict[str, Any]:
    """Return a minimal structurally valid raw-byte audit reference."""
    return {
        "digest": EMPTY_DIGEST,
        "byte_length": "0",
        "media_type": "application/octet-stream",
        "digest_basis": "raw_bytes",
    }


def _case(case_id: str) -> bytes:
    """Serialise one shape case from the fixture file into UTF-8 JSON bytes.

    Parameters
    ----------
    case_id : str
        Identifier of the shape case in the fixture file.

    Returns
    -------
    bytes
        Encoded JSON bytes for the case input.
    """
    selected = next(case for case in CASES if case["case_id"] == case_id)
    return json.dumps(selected["input"], separators=(",", ":")).encode("utf-8")


def _base_conversion() -> dict[str, Any]:
    """Return a fresh copy of the baseline valid conversion shape case."""
    selected = next(case for case in CASES if case["case_id"] == "structure-available")
    document: dict[str, Any] = copy.deepcopy(selected["input"])
    return document


def _encode(document: dict[str, Any]) -> bytes:
    """Serialise a fixture dictionary into compact UTF-8 JSON bytes."""
    return json.dumps(document, separators=(",", ":")).encode("utf-8")


def _copied_root(tmp_path: Path) -> Path:
    """Copy the two pinned schema files into an isolated temporary repository root."""
    root = tmp_path / "root"
    for relative, source in (
        (CONVERSION_SCHEMA_RELATIVE, CONVERSION_SCHEMA_PATH),
        (MANIFEST_SCHEMA_RELATIVE, MANIFEST_SCHEMA_PATH),
    ):
        (root / relative).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, root / relative)
    return root


def _run(arguments: list[str], root: Path | None = None) -> tuple[int, str]:
    """Execute the conversion schema CLI and verify canonical single-line JSON output."""
    out = io.StringIO()
    status = main(arguments, stdout=out) if root is None else main(arguments, stdout=out, root=root)
    printed = out.getvalue()
    assert printed.endswith("\n") and printed.count("\n") == 1
    canonical = json.dumps(json.loads(printed), sort_keys=True, separators=(",", ":"))
    assert printed == canonical + "\n"
    return status, printed


def test_both_schema_files_match_exact_pins_and_emt_079b476_source() -> None:
    """Both pinned schemas match their exact byte lengths, SHA-256 digests and Draft 2020-12."""
    conversion_raw = pinned_bytes(CONVERSION_SCHEMA_PATH, CONVERSION_SCHEMA_SHA256)
    assert len(conversion_raw) == 15765
    assert hashlib.sha256(conversion_raw).hexdigest() == CONVERSION_SCHEMA_SHA256
    conversion_schema = json.loads(conversion_raw)
    Draft202012Validator.check_schema(conversion_schema)
    assert conversion_schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert conversion_schema["$id"] == CONVERSION_SCHEMA_URI
    assert conversion_schema["properties"]["schema_id"]["const"] == CONVERSION_SCHEMA_ID
    assert (
        conversion_schema["properties"]["claims"]["$ref"]
        == MANIFEST_SCHEMA_URI + "#/properties/claims"
    )

    # Exact byte copy of Evidence Manifest Toolkit commit 079b476
    # src/evidence_manifest_toolkit/_schemas/manifest.json.
    manifest_raw = pinned_bytes(MANIFEST_SCHEMA_PATH, MANIFEST_SCHEMA_SHA256)
    assert len(manifest_raw) == 21684
    assert hashlib.sha256(manifest_raw).hexdigest() == MANIFEST_SCHEMA_SHA256
    manifest_schema = json.loads(manifest_raw)
    Draft202012Validator.check_schema(manifest_schema)
    assert manifest_schema["$id"] == "urn:gotm:schema:evidence_manifest_toolkit.manifest.v1"
    assert "claims" in manifest_schema["properties"]


def test_shape_cases_fixture_has_one_accept_and_eight_refuse_cases() -> None:
    """The fixture retains all nine structural cases with exact expectations."""
    expected = {case["case_id"]: case["expected_schema"] for case in CASES}
    assert len(expected) == 9
    assert [cid for cid, outcome in expected.items() if outcome == "accept"] == [
        "structure-available"
    ]
    assert sorted(EXPECTED) == sorted(expected)


@pytest.mark.parametrize("case", CASES, ids=[case["case_id"] for case in CASES])
def test_each_shape_case_yields_exact_expected_issues(case: dict[str, Any]) -> None:
    """Every shape case produces its exact authored issue tuple."""
    issues = validate_conversion(_case(case["case_id"]))
    assert issues == EXPECTED[case["case_id"]]
    assert (issues == ()) is (case["expected_schema"] == "accept")


@pytest.mark.parametrize(
    "pointer",
    [
        "/source_ref/digest",
        "/source_ref/byte_length",
        "/timebase/ticks_per_second",
        "/claims/0/scope/subject_digest",
    ],
)
def test_a_text_that_ends_with_a_line_feed_is_refused(pointer: str) -> None:
    """A line feed after the end that a pattern states is refused in both pinned schemas."""
    document = _base_conversion()
    *path, last = pointer[1:].split("/")
    node: Any = document
    for token in path:
        node = node[int(token) if isinstance(node, list) else token]
    node[last] += "\n"
    issues = validate_conversion(_encode(document))
    assert [(issue.pointer, issue.keyword) for issue in issues] == [(pointer, "pattern")]


def test_every_pinned_pattern_states_one_end_as_its_last_character() -> None:
    """The validator reads a last ``$`` as the end of the text; no pattern has one elsewhere."""
    patterns: list[str] = []
    pending: list[object] = [
        json.loads(pinned_bytes(CONVERSION_SCHEMA_PATH, CONVERSION_SCHEMA_SHA256)),
        json.loads(pinned_bytes(MANIFEST_SCHEMA_PATH, MANIFEST_SCHEMA_SHA256)),
    ]
    while pending:
        node = pending.pop()
        if isinstance(node, dict):
            if isinstance(node.get("pattern"), str):
                patterns.append(node["pattern"])
            assert "patternProperties" not in node
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)
    assert patterns
    assert all(pattern.find("$") == len(pattern) - 1 for pattern in patterns)


def test_valid_loss_quantified_infeasible_and_measured_variants_accept() -> None:
    """All valid structural branches of the conversion and pinned manifest schemas pass."""
    quantified = _base_conversion()
    quantified["parameters"] = [
        {
            "name": "scale",
            "value": {"type": "rational", "value": {"numerator": "1", "denominator": "1000"}},
        },
        {"name": "chunk_limit", "value": {"type": "integer", "value": "1024"}},
        {"name": "strict_order", "value": {"type": "boolean", "value": True}},
        {"name": "mode", "value": {"type": "text", "value": "canonical"}},
        {
            "name": "layout",
            "value": {
                "type": "artifact",
                "reference": {**_audit_ref(), "schema_id": "spike_format_bridge.layout.v1"},
            },
        },
    ]
    quantified["streams"] = [
        {
            "stream_id": "0",
            "input_count": "2",
            "output_count": "2",
            "input_payload_ref": _audit_ref(),
            "output_payload_ref": _audit_ref(),
            "first_tick": "-5",
            "last_tick": "10",
        },
        {
            "stream_id": "1",
            "input_count": "1",
            "output_count": "0",
            "input_payload_ref": _audit_ref(),
            "output_payload_ref": _audit_ref(),
            "first_tick": None,
            "last_tick": None,
        },
    ]
    quantified["loss_ledger"] = [
        {
            "stream_id": "0",
            "class": "timestamp_quantisation",
            "affected_count": "2",
            "maximum_absolute_error": {
                "state": "available",
                "value": {"numerator": "1", "denominator": "1000000"},
                "unit": "s",
                "uncertainty": {"kind": "unavailable", "reason": "bounded rounding step"},
            },
            "residual_distribution_ref": _audit_ref(),
            "explanation": "Quantised timestamps to integer ticks.",
        },
        {
            "stream_id": "1",
            "class": "side_stream_omission",
            "affected_count": "1",
            "maximum_absolute_error": {"state": "unavailable", "reason": "omitted stream"},
            "residual_distribution_ref": _audit_ref(),
            "explanation": "Target codec has no auxiliary stream.",
        },
    ]
    quantified["verdict"] = "loss-quantified"
    quantified["roundtrip_ref"] = None
    quantified["refusal_location"] = None
    assert validate_conversion(_encode(quantified)) == ()

    infeasible = _base_conversion()
    infeasible["target"]["file_ref"] = None
    infeasible["roundtrip_ref"] = None
    infeasible["verdict"] = "infeasible"
    assert validate_conversion(_encode(infeasible)) == ()

    measured = _base_conversion()
    measured["claims"] = [
        {
            **measured["claims"][0],
            "origin": "measured",
            "evidence_maturity": "validated",
            "validation": {
                "status": "independently_reproduced",
                "record_ref": _audit_ref(),
                "runner_id": "independent-runner-1",
                "independent_of_producer": True,
            },
            "verdict": "pass",
            "measurement": {
                "target_ref": _audit_ref(),
                "instrument_ref": _audit_ref(),
                "acceptance_record_ref": _audit_ref(),
                "uncertainty_record_ref": _audit_ref(),
            },
        }
    ]
    assert validate_conversion(_encode(measured)) == ()


@pytest.mark.parametrize(
    ("mutation", "expected_pointer", "expected_keyword"),
    [
        ("empty_claims", "/claims", "minItems"),
        ("measured_missing_measurement", "/claims/0", "required"),
        ("non_measured_with_measurement", "/claims/0", "not"),
        ("zero_output_non_null_first_tick", "/streams/0/first_tick", "type"),
        ("zero_output_non_null_last_tick", "/streams/0/last_tick", "type"),
        ("nonzero_output_null_first_tick", "/streams/0/first_tick", "type"),
        ("nonzero_output_null_last_tick", "/streams/0/last_tick", "type"),
        ("invalid_loss_class", "/loss_ledger/0/class", "enum"),
        ("invalid_verdict", "/verdict", "enum"),
        ("artifact_param_missing_schema_id", "/parameters/0/value", "oneOf"),
        ("null_source_file_ref", "/source/file_ref", "type"),
    ],
)
def test_domain_specific_conversion_invariants_refuse(
    mutation: str, expected_pointer: str, expected_keyword: str
) -> None:
    """Every domain-specific structural invariant refuses with authored messages."""
    doc = _base_conversion()
    if mutation == "empty_claims":
        doc["claims"] = []
    elif mutation == "measured_missing_measurement":
        doc["claims"][0]["origin"] = "measured"
        doc["claims"][0]["evidence_maturity"] = "measured"
    elif mutation == "non_measured_with_measurement":
        doc["claims"][0]["measurement"] = {
            "target_ref": _audit_ref(),
            "instrument_ref": _audit_ref(),
            "acceptance_record_ref": _audit_ref(),
            "uncertainty_record_ref": _audit_ref(),
        }
    elif mutation == "zero_output_non_null_first_tick":
        doc["streams"] = [
            {
                "stream_id": "0",
                "input_count": "1",
                "output_count": "0",
                "input_payload_ref": _audit_ref(),
                "output_payload_ref": _audit_ref(),
                "first_tick": "0",
                "last_tick": None,
            }
        ]
    elif mutation == "zero_output_non_null_last_tick":
        doc["streams"] = [
            {
                "stream_id": "0",
                "input_count": "1",
                "output_count": "0",
                "input_payload_ref": _audit_ref(),
                "output_payload_ref": _audit_ref(),
                "first_tick": None,
                "last_tick": "0",
            }
        ]
    elif mutation == "nonzero_output_null_first_tick":
        doc["streams"] = [
            {
                "stream_id": "0",
                "input_count": "1",
                "output_count": "1",
                "input_payload_ref": _audit_ref(),
                "output_payload_ref": _audit_ref(),
                "first_tick": None,
                "last_tick": "5",
            }
        ]
    elif mutation == "nonzero_output_null_last_tick":
        doc["streams"] = [
            {
                "stream_id": "0",
                "input_count": "1",
                "output_count": "1",
                "input_payload_ref": _audit_ref(),
                "output_payload_ref": _audit_ref(),
                "first_tick": "0",
                "last_tick": None,
            }
        ]
    elif mutation == "invalid_loss_class":
        doc["loss_ledger"] = [
            {
                "stream_id": "0",
                "class": "silent_drop",
                "affected_count": "1",
                "maximum_absolute_error": {"state": "unavailable", "reason": "none"},
                "residual_distribution_ref": _audit_ref(),
                "explanation": "Invalid loss class fixture.",
            }
        ]
    elif mutation == "invalid_verdict":
        doc["verdict"] = "accepted"
    elif mutation == "artifact_param_missing_schema_id":
        doc["parameters"] = [
            {"name": "layout", "value": {"type": "artifact", "reference": _audit_ref()}}
        ]
    else:
        doc["source"]["file_ref"] = None

    issues = validate_conversion(_encode(doc))
    assert any(
        issue.pointer == expected_pointer and issue.keyword == expected_keyword for issue in issues
    )


def test_messages_never_echo_input_and_pointer_escaping_is_deterministic() -> None:
    """Caller text never reaches issue messages and RFC 6901 escaping stays deterministic."""
    assert _pointer(()) == ""
    assert _pointer(("a/b", "c~d", 0)) == "/a~1b/c~0d/0"
    doc = _base_conversion()
    doc["zz-conversion-member-zz"] = "zz-conversion-value-zz"
    doc["schema_id"] = "zz-conversion-id-zz"
    doc["verdict"] = "zz-conversion-verdict-zz"
    raw = _encode(doc)
    first = validate_conversion(raw)
    second = validate_conversion(raw)
    assert first == second
    assert [issue.pointer for issue in first] == ["", "/schema_id", "/verdict"]
    assert {issue.keyword for issue in first} == {"additionalProperties", "const", "enum"}
    assert all("zz-" not in issue.message for issue in first)


@pytest.mark.parametrize(
    ("data", "keyword", "message"),
    [
        (b"\xff", "json", "the bytes are not UTF-8"),
        (b"\xed\xa0\x80", "json", "the bytes are not UTF-8"),
        (b"{", "json", "the bytes are not exactly one JSON value"),
        (b"\xef\xbb\xbf{}", "json", "the bytes are not exactly one JSON value"),
        (b"{}{}", "json", "the bytes are not exactly one JSON value"),
        (b'{"a": 1, "a": 2}', "json", "an object member name repeats"),
        (b'{"a": NaN}', "json", "NaN and Infinity are not JSON"),
        (b'{"a": -Infinity}', "json", "NaN and Infinity are not JSON"),
        (b'{"a": "\\ud800"}', "json", "a string holds a lone surrogate"),
        (b'{"\\udc00": 1}', "json", "a string holds a lone surrogate"),
        (b'{"a": 9007199254740992}', "limit", _UNSAFE),
        (b'{"a": -9007199254740992}', "limit", _UNSAFE),
        (b'{"a": ' + b"9" * 4299 + b"}", "limit", _UNSAFE),
        (b"1" + b"0" * 5000, "limit", _UNSAFE),
        (b'{"a": 1e400}', "limit", "a number outside the binary64 range"),
        (b'{"a": -1e400}', "limit", "a number outside the binary64 range"),
        (b"[" * 70 + b"]" * 70, "limit", "nesting deeper than 64"),
        (b'{"a":' * 995 + b"1" + b"}" * 995, "limit", "nesting deeper than 64"),
        (b"[" * 995 + b"1" + b"]" * 995, "limit", "nesting deeper than 64"),
        (b"[" * 100_000, "limit", "nesting too deep to parse"),
    ],
    ids=[
        "not-utf8",
        "encoded-surrogate",
        "truncated",
        "byte-order-mark",
        "two-values",
        "repeated-member",
        "nan",
        "negative-infinity",
        "lone-surrogate-value",
        "lone-surrogate-name",
        "above-safe",
        "below-safe",
        "digits-4299-pre-int",
        "beyond-conversion",
        "overflow",
        "negative-overflow",
        "too-deep",
        "depth-995-object",
        "depth-995-array",
        "beyond-parser-depth",
    ],
)
def test_adversarial_parse_and_limit_inputs_return_one_authored_root_issue(
    data: bytes, keyword: str, message: str
) -> None:
    """Strict JSON and bound failures yield one root issue and never raise."""
    assert validate_conversion(data) == (SchemaIssue("", keyword, message),)


def test_long_integer_refuses_before_int_and_recursion_boundary_refuses_as_limit() -> None:
    """A 4299-digit integer refuses before int() and recursion boundaries yield a limit issue."""
    previous = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(640)
    try:
        assert validate_conversion(b'{"a":' + b"9" * 4299 + b"}") == (
            SchemaIssue("", "limit", _UNSAFE),
        )
    finally:
        sys.set_int_max_str_digits(previous)

    for depth in (990, 995, 1000, 1005):
        issues = validate_conversion(b'{"a":' * depth + b"1" + b"}" * depth)
        assert len(issues) == 1
        assert issues[0].pointer == ""
        assert issues[0].keyword == "limit"
        assert issues[0].message in ("nesting deeper than 64", "nesting too deep to parse")


def test_in_bounds_primitives_and_non_objects_reach_schema_validation() -> None:
    """Safe scalars, finite floats and non-object JSON pass parsing into schema checks."""
    data = b'{"a": true, "b": 9007199254740991, "c": -9007199254740991, "d": 1.5e300, "e": null}'
    issues = validate_conversion(data)
    assert issues
    assert all(issue.keyword not in ("json", "limit") for issue in issues)
    assert validate_conversion(b"[]") == (SchemaIssue("", "type", _STATED.format("type", "/type")),)


@pytest.mark.parametrize(
    ("max_bytes", "max_depth"),
    [
        (0, 1),
        (MAX_CONVERSION_BYTES + 1, 1),
        (1, 0),
        (1, MAX_CONVERSION_DEPTH + 1),
        (True, 1),
        (1, False),
    ],
    ids=["no-bytes", "more-bytes", "no-depth", "more-depth", "bool-bytes", "bool-depth"],
)
def test_bounds_may_only_be_tightened(max_bytes: int, max_depth: int) -> None:
    """Non-integer, non-positive or loosened bounds raise ValueError."""
    with pytest.raises(ValueError, match="only be tightened"):
        validate_conversion(b"{}", max_bytes=max_bytes, max_depth=max_depth)


def test_tightened_byte_and_depth_bounds_apply() -> None:
    """Tighter caller bounds are enforced cleanly without raising."""
    assert validate_conversion(b"{}", max_bytes=1) == (
        SchemaIssue("", "limit", "more than 1 bytes"),
    )
    assert validate_conversion(b"[[1]]", max_depth=2) == (
        SchemaIssue("", "limit", "nesting deeper than 2"),
    )


def test_pinned_schema_drift_missing_symlink_and_directory_are_unavailable(tmp_path: Path) -> None:
    """Altered, missing, symlinked or nonregular pinned schema files raise unavailable."""
    root = _copied_root(tmp_path)
    assert validate_conversion(_case("structure-available"), root=root) == ()

    (root / CONVERSION_SCHEMA_RELATIVE).write_bytes(CONVERSION_SCHEMA_PATH.read_bytes() + b"\n")
    with pytest.raises(SchemaUnavailableError, match="differs from its pinned digest"):
        validate_conversion(_case("structure-available"), root=root)

    with pytest.raises(SchemaUnavailableError, match="cannot be read"):
        pinned_bytes(tmp_path / "absent.json", CONVERSION_SCHEMA_SHA256)

    linked = tmp_path / "linked.json"
    linked.symlink_to(CONVERSION_SCHEMA_PATH)
    with pytest.raises(SchemaUnavailableError, match="cannot be read"):
        pinned_bytes(linked, CONVERSION_SCHEMA_SHA256)

    directory = tmp_path / "schema_dir"
    directory.mkdir()
    with pytest.raises(SchemaUnavailableError, match="cannot be read"):
        pinned_bytes(directory, CONVERSION_SCHEMA_SHA256)


def test_cli_exits_zero_for_valid_and_one_for_invalid_and_extreme_nesting(tmp_path: Path) -> None:
    """CLI reports valid, invalid, extreme nesting and oversized files as canonical JSON."""
    valid_file = tmp_path / "valid.json"
    valid_file.write_bytes(_case("structure-available"))
    status, output = _run([CONVERSION_SCHEMA_ID, str(valid_file)])
    assert status == EXIT_VALID
    assert json.loads(output) == {"issues": [], "schema_id": CONVERSION_SCHEMA_ID, "valid": True}

    invalid_file = tmp_path / "invalid.json"
    invalid_file.write_bytes(_case("missing-owned-id"))
    status, output = _run([CONVERSION_SCHEMA_ID, str(invalid_file)])
    assert status == EXIT_INVALID
    outcome = json.loads(output)
    assert outcome["valid"] is False
    assert outcome["issues"] == [
        {"keyword": "required", "message": 'lacks "schema_id"', "pointer": ""}
    ]

    deep_file = tmp_path / "deep.json"
    deep_file.write_bytes(b"[" * 100_000)
    status, output = _run([CONVERSION_SCHEMA_ID, str(deep_file)])
    assert status == EXIT_INVALID
    assert json.loads(output)["issues"] == [
        {"keyword": "limit", "message": "nesting too deep to parse", "pointer": ""}
    ]


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["-h"],
        [CONVERSION_SCHEMA_ID, "doc.json", "extra"],
        ["other.schema.v1", "doc.json"],
        [CONVERSION_SCHEMA_ID, "absent.json"],
    ],
    ids=["no-arguments", "no-help", "extra-argument", "unknown-schema", "unreadable-file"],
)
def test_cli_exits_two_on_usage_and_input_errors(arguments: list[str], tmp_path: Path) -> None:
    """Missing args, -h, extra args, unknown schema id and unreadable files exit 2."""
    located = [str(tmp_path / arg) if arg.endswith(".json") else arg for arg in arguments]
    status, output = _run(located)
    assert status == EXIT_USAGE
    assert json.loads(output)["error"] in {
        "usage: conversion_schema.py SCHEMA_ID FILE",
        "unknown schema id",
        "the conversion file cannot be read",
    }


def test_cli_exits_three_on_tampered_vendored_manifest(tmp_path: Path) -> None:
    """A tampered vendored EMT manifest copy exits 3 with canonical JSON error."""
    root = _copied_root(tmp_path)
    manifest = root / MANIFEST_SCHEMA_RELATIVE
    manifest.write_bytes(manifest.read_bytes().replace(b"claims", b"claimz", 1))
    doc = tmp_path / "doc.json"
    doc.write_bytes(_case("structure-available"))
    status, output = _run([CONVERSION_SCHEMA_ID, str(doc)], root=root)
    assert status == EXIT_UNAVAILABLE
    assert "pinned digest" in json.loads(output)["error"]


def test_tool_runs_directly_as_standalone_program(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Running conversion_schema.py directly validates a document and prints canonical JSON."""
    doc = tmp_path / "valid.json"
    doc.write_bytes(_case("structure-available"))
    script = (
        Path(__file__).resolve().parents[1] / "tools" / "bridge_validation" / "conversion_schema.py"
    )
    monkeypatch.setattr(sys, "argv", [str(script), CONVERSION_SCHEMA_ID, str(doc)])
    with pytest.raises(SystemExit) as exited:
        runpy.run_path(str(script), run_name="__main__")
    assert exited.value.code == EXIT_VALID
    captured = capsys.readouterr()
    assert json.loads(captured.out) == {
        "issues": [],
        "schema_id": CONVERSION_SCHEMA_ID,
        "valid": True,
    }

    result = subprocess.run(
        [sys.executable, str(script), CONVERSION_SCHEMA_ID, str(doc)],
        cwd=Path(__file__).resolve().parents[1],
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        timeout=CHILD_SECONDS,
        check=False,
    )
    assert result.returncode == EXIT_VALID, result.stderr
    assert json.loads(result.stdout) == {
        "issues": [],
        "schema_id": CONVERSION_SCHEMA_ID,
        "valid": True,
    }


def _iter_refs(node: object) -> list[str]:
    """Collect every ``$ref`` string present anywhere in a JSON Schema tree."""
    refs: list[str] = []
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str):
            refs.append(ref)
        for value in node.values():
            refs.extend(_iter_refs(value))
    elif isinstance(node, list):
        for item in node:
            refs.extend(_iter_refs(item))
    return refs


def test_restoring_design_prefix_reproduces_reviewed_draft_digest() -> None:
    """Only the urn:gotm:design: -> urn:gotm:schema: prefix changed from the reviewed draft."""
    raw = pinned_bytes(CONVERSION_SCHEMA_PATH, CONVERSION_SCHEMA_SHA256)
    assert b"urn:gotm:design:" not in raw
    restored = raw.replace(b"urn:gotm:schema:", b"urn:gotm:design:")
    assert (
        hashlib.sha256(restored).hexdigest()
        == "731ce58694a4e12216f2e88a339d1955f4178d4d331851fbd572d1adc4c91683"
    )


def test_every_external_ref_target_equals_pinned_dependency_id() -> None:
    """Every external $ref target URI matches the pinned manifest dependency's own $id."""
    conversion_schema = json.loads(pinned_bytes(CONVERSION_SCHEMA_PATH, CONVERSION_SCHEMA_SHA256))
    manifest_schema = json.loads(pinned_bytes(MANIFEST_SCHEMA_PATH, MANIFEST_SCHEMA_SHA256))
    assert conversion_schema["$id"] == "urn:gotm:schema:spike_format_bridge.conversion.v1"
    manifest_id = manifest_schema["$id"]
    assert (
        manifest_id
        == MANIFEST_SCHEMA_URI
        == "urn:gotm:schema:evidence_manifest_toolkit.manifest.v1"
    )
    external_targets = [
        ref.split("#", 1)[0] for ref in _iter_refs(conversion_schema) if not ref.startswith("#")
    ]
    assert external_targets == [manifest_id]


def test_cli_stops_reading_one_byte_beyond_the_bound(tmp_path: Path) -> None:
    """The command line stops at MAX_CONVERSION_BYTES + 1 without waiting for EOF on a named pipe.

    A writer sends one byte past the bound through a FIFO and keeps the write end open while
    the command line runs in a reader thread joined before the writer is released; an unbounded
    ``read()`` or ``read_bytes()`` implementation blocks past the join deadline and fails.
    """
    pipe = tmp_path / "stream.json"
    os.mkfifo(pipe)
    wrote = threading.Event()
    release = threading.Event()
    outcome: list[tuple[int, str]] = []

    def write_and_hold() -> None:
        with pipe.open("wb") as stream:
            stream.write(b" " * (MAX_CONVERSION_BYTES + 1))
            stream.flush()
            wrote.set()
            release.wait(60)

    def read_cli() -> None:
        outcome.append(_run([CONVERSION_SCHEMA_ID, str(pipe)]))

    writer = threading.Thread(target=write_and_hold)
    reader = threading.Thread(target=read_cli)
    writer.start()
    reader.start()
    try:
        reader.join(timeout=10)
        finished_before_eof = not reader.is_alive()
    finally:
        release.set()
        writer.join(timeout=10)
        reader.join(timeout=10)

    assert finished_before_eof
    assert wrote.is_set()
    assert not writer.is_alive()
    status, output = outcome[0]
    assert status == EXIT_INVALID
    assert json.loads(output) == {
        "issues": [
            {
                "keyword": "limit",
                "message": f"more than {MAX_CONVERSION_BYTES} bytes",
                "pointer": "",
            }
        ],
        "schema_id": CONVERSION_SCHEMA_ID,
        "valid": False,
    }
