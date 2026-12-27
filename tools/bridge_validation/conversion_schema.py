# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SPIKE-FORMAT-BRIDGE — packaged conversion schema validation

"""Validate conversion report bytes against the pinned ``spike_format_bridge.conversion.v1`` schema.

The conversion schema refers to one external resource, the claims part of the
Evidence Manifest Toolkit manifest schema. This repository's Python range
cannot install that package, so it carries one byte-pinned copy taken from
Evidence Manifest Toolkit commit ``079b476``. Both files are pinned by SHA-256
and verified before use. The offline registry binds only the conversion schema
and the pinned manifest copy; unknown references are refused and never fetched.

Every refusal is an authored, stable message located by an RFC 6901 pointer: a
parse failure or bound overrun yields one root issue, and a schema failure
names its keyword and schema location without echoing input values or library
exception text. Validation never raises for any input bytes.

A valid conversion report is structurally admissible only. Codec execution,
event round-trip equality, loss-residual bounds, detached seals and scientific
claim qualification remain outside structural schema validation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import stat
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final, NoReturn, TextIO, cast

from jsonschema import Draft202012Validator, ValidationError
from referencing import Registry
from referencing.jsonschema import DRAFT202012, Schema

CONVERSION_SCHEMA_ID: Final = "spike_format_bridge.conversion.v1"
CONVERSION_SCHEMA_URI: Final = "urn:gotm:schema:spike_format_bridge.conversion.v1"
CONVERSION_SCHEMA_SHA256: Final = "724699f6707d47734cc6ce9f305c96e642c066330365e7e9f594933296461ffb"
MANIFEST_SCHEMA_URI: Final = "urn:gotm:schema:evidence_manifest_toolkit.manifest.v1"
MANIFEST_SCHEMA_SHA256: Final = "06028ae6f76b8be9ef313827ed384bb9412e75b04fb33365d572c7e784282f9d"
REPOSITORY_ROOT: Final = Path(__file__).resolve().parents[2]
CONVERSION_SCHEMA_RELATIVE: Final = Path("schemas") / f"{CONVERSION_SCHEMA_ID}.schema.json"
MANIFEST_SCHEMA_RELATIVE: Final = (
    Path("schemas") / "vendor" / "evidence_manifest_toolkit.manifest.v1.schema.json"
)
CONVERSION_SCHEMA_PATH: Final = REPOSITORY_ROOT / CONVERSION_SCHEMA_RELATIVE
MANIFEST_SCHEMA_PATH: Final = REPOSITORY_ROOT / MANIFEST_SCHEMA_RELATIVE
MAX_CONVERSION_BYTES: Final = 4_194_304
MAX_CONVERSION_DEPTH: Final = 64
SAFE_INTEGER: Final = (1 << 53) - 1
EXIT_VALID: Final = 0
EXIT_INVALID: Final = 1
EXIT_USAGE: Final = 2
EXIT_UNAVAILABLE: Final = 3


@dataclass(frozen=True, slots=True)
class SchemaIssue:
    """Record one located reason a conversion document is not admissible.

    Attributes
    ----------
    pointer : str
        RFC 6901 pointer into the document, or the empty string at root.
    keyword : str
        The failing JSON Schema keyword, or ``json`` / ``limit`` before validation.
    message : str
        Authored description of the failure without echoed input values.
    """

    pointer: str
    keyword: str
    message: str


class SchemaUnavailableError(Exception):
    """A pinned schema file is missing, nonregular, linked or altered."""


class _RepeatedMemberError(ValueError):
    """An object member name repeats."""


class _ConstantError(ValueError):
    """The input contains NaN or Infinity."""


class _IntegerRangeError(ValueError):
    """An integer lies outside the IEEE 754 binary64 safe range."""


class _NumberRangeError(ValueError):
    """A number overflows IEEE 754 binary64."""


class _Parser(argparse.ArgumentParser):
    """An argument parser that reports usage errors without exiting directly."""

    def error(self, message: str) -> NoReturn:
        """Raise the usage error so the caller selects the canonical JSON exit.

        Parameters
        ----------
        message : str
            Parser diagnostic message, never echoed to callers.

        Raises
        ------
        argparse.ArgumentError
            Always raised on invalid command-line arguments.
        """
        raise argparse.ArgumentError(None, message)


def _pointer(tokens: Iterable[str | int]) -> str:
    """Encode a path of object keys and array indices as an RFC 6901 pointer.

    Parameters
    ----------
    tokens : Iterable[str | int]
        Path segments from the document root.

    Returns
    -------
    str
        Canonical RFC 6901 JSON pointer, empty for the root.
    """
    return "".join("/" + str(token).replace("~", "~0").replace("/", "~1") for token in tokens)


def pinned_bytes(path: Path, digest: str) -> bytes:
    """Read a bounded regular schema file and enforce its exact SHA-256 digest.

    Parameters
    ----------
    path : Path
        Regular schema file path.
    digest : str
        Expected lowercase hexadecimal SHA-256 digest.

    Returns
    -------
    bytes
        Exact verified schema bytes.

    Raises
    ------
    SchemaUnavailableError
        The file is missing, symlinked, nonregular or differs from ``digest``.
    """
    try:
        if path.is_symlink() or not stat.S_ISREG(path.stat().st_mode):
            raise SchemaUnavailableError(f"{path.name} cannot be read")
        with path.open("rb") as stream:
            data = stream.read(MAX_CONVERSION_BYTES + 1)
    except OSError as error:
        raise SchemaUnavailableError(f"{path.name} cannot be read") from error
    if hashlib.sha256(data).hexdigest() != digest:
        raise SchemaUnavailableError(f"{path.name} differs from its pinned digest")
    return data


def _refuse_constant(_name: str) -> None:
    """Refuse nonstandard JSON constants such as NaN and Infinity.

    Parameters
    ----------
    _name : str
        Nonstandard constant literal, never echoed.

    Raises
    ------
    _ConstantError
        Always raised.
    """
    raise _ConstantError


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Construct a JSON object while refusing repeated member names.

    Parameters
    ----------
    pairs : list[tuple[str, object]]
        Object members in document order.

    Returns
    -------
    dict[str, object]
        Object with unique member names.

    Raises
    ------
    _RepeatedMemberError
        A member name appears more than once.
    """
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _RepeatedMemberError
        result[key] = value
    return result


def _safe_integer(text: str) -> int:
    """Parse an integer literal only when it lies inside the IEEE 754 safe range.

    Parameters
    ----------
    text : str
        Raw JSON integer literal.

    Returns
    -------
    int
        Parsed safe integer.

    Raises
    ------
    _IntegerRangeError
        The literal exceeds safe digit length or exact safe integer bounds.
    """
    if len(text.removeprefix("-")) > len(str(SAFE_INTEGER)) or abs(int(text)) > SAFE_INTEGER:
        raise _IntegerRangeError
    return int(text)


def _finite_number(text: str) -> float:
    """Parse a JSON fractional or exponent literal only when finite in binary64.

    Parameters
    ----------
    text : str
        Raw JSON number literal.

    Returns
    -------
    float
        Finite IEEE 754 binary64 value.

    Raises
    ------
    _NumberRangeError
        The number overflows binary64 to infinity.
    """
    value = float(text)
    if not math.isfinite(value):
        raise _NumberRangeError
    return value


def _structure_issue(document: object, max_depth: int) -> SchemaIssue | None:
    """Check nesting depth and lone surrogates using an explicit heap stack.

    Parameters
    ----------
    document : object
        Parsed JSON value.
    max_depth : int
        Deepest nesting admitted, with 1 for a scalar document.

    Returns
    -------
    SchemaIssue | None
        Single root refusal issue, or None when within depth and valid Unicode.
    """
    stack: list[tuple[object, int]] = [(document, 1)]
    while stack:
        value, depth = stack.pop()
        if depth > max_depth:
            return SchemaIssue("", "limit", f"nesting deeper than {max_depth}")
        strings: list[str] = []
        if isinstance(value, dict):
            strings = list(value)
            stack.extend((child, depth + 1) for child in value.values())
        elif isinstance(value, list):
            stack.extend((child, depth + 1) for child in value)
        elif isinstance(value, str):
            strings = [value]
        for text in strings:
            try:
                text.encode("utf-8")
            except UnicodeEncodeError:
                return SchemaIssue("", "json", "a string holds a lone surrogate")
    return None


def _parse(data: bytes, max_depth: int) -> object | SchemaIssue:
    """Parse strict UTF-8 JSON bytes and enforce nesting and Unicode bounds.

    Parameters
    ----------
    data : bytes
        Raw input bytes.
    max_depth : int
        Maximum admitted nesting depth.

    Returns
    -------
    object | SchemaIssue
        Parsed JSON value, or one authored root refusal issue.
    """
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return SchemaIssue("", "json", "the bytes are not UTF-8")
    try:
        document: object = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_constant=_refuse_constant,
            parse_int=_safe_integer,
            parse_float=_finite_number,
        )
    except _RepeatedMemberError:
        return SchemaIssue("", "json", "an object member name repeats")
    except _ConstantError:
        return SchemaIssue("", "json", "NaN and Infinity are not JSON")
    except _IntegerRangeError:
        return SchemaIssue("", "limit", "an integer outside the IEEE 754 safe range")
    except _NumberRangeError:
        return SchemaIssue("", "limit", "a number outside the binary64 range")
    except ValueError:
        return SchemaIssue("", "json", "the bytes are not exactly one JSON value")
    except RecursionError:
        return SchemaIssue("", "limit", "nesting too deep to parse")
    issue = _structure_issue(document, max_depth)
    return document if issue is None else issue


def _schema_issue(error: ValidationError) -> SchemaIssue:
    """Describe one Draft 2020-12 refusal in fixed authored words.

    Parameters
    ----------
    error : ValidationError
        Validation error produced by ``Draft202012Validator``.

    Returns
    -------
    SchemaIssue
        Located refusal naming the keyword and schema location; missing required
        member names are taken exclusively from the pinned schema.
    """
    keyword = str(error.validator)
    pointer = _pointer(error.absolute_path)
    if keyword == "required":
        present = cast(dict[str, object], error.instance)
        names = [name for name in cast(list[str], error.validator_value) if name not in present]
        return SchemaIssue(pointer, keyword, "lacks " + ", ".join(json.dumps(n) for n in names))
    location = _pointer(error.absolute_schema_path)
    return SchemaIssue(pointer, keyword, f"does not meet {keyword} at schema {location or '/'}")


def _exact_pattern(node: dict[str, Any]) -> dict[str, Any]:
    r"""Let the pattern of one decoded schema object end where the text ends.

    The schemas take their patterns from ECMA-262, where a last ``$`` is the end of the
    text. In Python it also matches before a final line feed; ``\Z`` does not.

    Parameters
    ----------
    node : dict[str, Any]
        One decoded object of a pinned schema.

    Returns
    -------
    dict[str, Any]
        The same object, its own pattern ending with the text.
    """
    pattern = node.get("pattern")
    if isinstance(pattern, str) and pattern.endswith("$"):
        node["pattern"] = pattern[:-1] + r"\Z"
    return node


def _validator(root: Path) -> Draft202012Validator:
    """Construct the offline Draft 2020-12 validator from the two pinned schemas.

    Parameters
    ----------
    root : Path
        Repository root containing ``schemas/``.

    Returns
    -------
    Draft202012Validator
        Offline validator bound solely to the conversion and vendored manifest pins.
    """
    conversion = json.loads(
        pinned_bytes(root / CONVERSION_SCHEMA_RELATIVE, CONVERSION_SCHEMA_SHA256),
        object_hook=_exact_pattern,
    )
    manifest = json.loads(
        pinned_bytes(root / MANIFEST_SCHEMA_RELATIVE, MANIFEST_SCHEMA_SHA256),
        object_hook=_exact_pattern,
    )
    registry: Registry[Schema] = Registry().with_resources(
        [
            (CONVERSION_SCHEMA_URI, DRAFT202012.create_resource(conversion)),
            (MANIFEST_SCHEMA_URI, DRAFT202012.create_resource(manifest)),
        ]
    )
    return Draft202012Validator(conversion, registry=registry)


def validate_conversion(
    data: bytes,
    *,
    root: Path = REPOSITORY_ROOT,
    max_bytes: int = MAX_CONVERSION_BYTES,
    max_depth: int = MAX_CONVERSION_DEPTH,
) -> tuple[SchemaIssue, ...]:
    """Validate conversion report bytes against the pinned conversion schema.

    Parameters
    ----------
    data : bytes
        Complete conversion report UTF-8 JSON bytes.
    root : Path
        Repository root holding the pinned ``schemas/`` files.
    max_bytes : int
        Maximum admitted byte count, positive and at most ``MAX_CONVERSION_BYTES``.
    max_depth : int
        Maximum admitted nesting depth, positive and at most ``MAX_CONVERSION_DEPTH``.

    Returns
    -------
    tuple[SchemaIssue, ...]
        Deterministic sorted structural issues; empty when structurally admissible.

    Raises
    ------
    ValueError
        A configured bound is non-integer, non-positive or loosens the default.
    SchemaUnavailableError
        Either pinned schema file is missing, nonregular, linked or altered.
    """
    if (
        type(max_bytes) is not int
        or type(max_depth) is not int
        or not 0 < max_bytes <= MAX_CONVERSION_BYTES
        or not 0 < max_depth <= MAX_CONVERSION_DEPTH
    ):
        raise ValueError("the bounds may only be tightened")
    validator = _validator(root)
    if len(data) > max_bytes:
        return (SchemaIssue("", "limit", f"more than {max_bytes} bytes"),)
    document = _parse(data, max_depth)
    if isinstance(document, SchemaIssue):
        return (document,)
    issues = {_schema_issue(error) for error in validator.iter_errors(document)}
    return tuple(sorted(issues, key=lambda issue: (issue.pointer, issue.keyword, issue.message)))


def _emit(out: TextIO, outcome: dict[str, object]) -> None:
    """Write one canonical JSON object line with sorted keys and compact separators.

    Parameters
    ----------
    out : TextIO
        Output text stream.
    outcome : dict[str, object]
        Structured outcome object to serialise.
    """
    print(json.dumps(outcome, sort_keys=True, separators=(",", ":")), file=out)


def main(
    argv: Sequence[str] | None = None,
    stdout: TextIO | None = None,
    root: Path = REPOSITORY_ROOT,
) -> int:
    """Validate one conversion file and print one canonical JSON outcome line.

    Parameters
    ----------
    argv : Sequence[str] | None
        Command-line arguments: schema identifier and input file path.
    stdout : TextIO | None
        Destination stream, defaulting to ``sys.stdout``.
    root : Path
        Repository root holding the pinned ``schemas/`` files.

    Returns
    -------
    int
        0 valid, 1 invalid, 2 usage error, 3 pinned schema unavailable.
    """
    out = stdout if stdout is not None else sys.stdout
    parser = _Parser(add_help=False)
    parser.add_argument("schema_id")
    parser.add_argument("file", type=Path)
    try:
        arguments = parser.parse_args(argv)
    except argparse.ArgumentError:
        _emit(out, {"error": "usage: conversion_schema.py SCHEMA_ID FILE"})
        return EXIT_USAGE
    schema_id = cast(str, arguments.schema_id)
    if schema_id != CONVERSION_SCHEMA_ID:
        _emit(out, {"error": "unknown schema id"})
        return EXIT_USAGE
    input_path = cast(Path, arguments.file)
    try:
        with input_path.open("rb") as handle:
            data = handle.read(MAX_CONVERSION_BYTES + 1)
    except OSError:
        _emit(out, {"error": "the conversion file cannot be read"})
        return EXIT_USAGE
    try:
        issues = validate_conversion(data, root=root)
    except SchemaUnavailableError as error:
        _emit(out, {"error": str(error)})
        return EXIT_UNAVAILABLE
    _emit(
        out,
        {
            "issues": [
                {"keyword": issue.keyword, "message": issue.message, "pointer": issue.pointer}
                for issue in issues
            ],
            "schema_id": schema_id,
            "valid": not issues,
        },
    )
    return EXIT_VALID if not issues else EXIT_INVALID


if __name__ == "__main__":
    raise SystemExit(main())
