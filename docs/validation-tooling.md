<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SPIKE-FORMAT-BRIDGE — repository foundation
-->

# Repository validation interfaces

Run the actual public command from the repository root:

```sh
.venv/bin/python tools/check_repository_metadata.py --root . --json
```

The command accepts the explicit input root or uses the current directory.
Without --json it prints a short human result. Help exits zero; invalid arguments
exit four without reflecting received argument values.

A declaration match exits zero, refused content exits two and missing input
exits three. Reports identify only local declaration scope. Unknown capabilities
and claims cannot be introduced by editing metadata or generated inventory.

The checker is read-only and accepts a complete declaration set before any
inventory exists. It binds the selected schema bytes and lock digest.
Installed dependency alignment, licence provenance and complete repository
acceptance require their separate checks.

## Native Python interfaces

::: bridge_validation.metadata.verify

::: bridge_validation.metadata_cli.main

::: bridge_validation.inputs.CheckFailure

::: bridge_validation.inputs.read_bytes

::: bridge_validation.inputs.read_object

::: bridge_validation.command.run

## Maintained source provenance

The source command validates notices and selected original legal and asset bytes
through the actual Git-maintained cohort:

```sh
.venv/bin/python tools/check_source_provenance.py --root . --json
```

It includes nonignored untracked files and retains unavailable deleted tracked
paths. An ignored sidecar cannot qualify JSON in the maintained source cohort.
The end year of a notice is any year from 2026 to the current one in UTC, the
same in both of its lines and in both records of a sidecar.
Its declaration, source, unavailable-input and argument exits are scoped to
source provenance; they do not qualify recording formats or installed tools.

::: bridge_validation.provenance.verify

::: bridge_validation.provenance_cli.main

## Complete infrastructure commands

The other real commands and result boundaries are described in
the repository-root VALIDATION.md. Inventory creation needs an explicit
new output and never requires its own prior generated file; verification is
read-only. All machine reports use gate/scope/status/reasons with actual native
exit codes and caller-safe authored diagnostics. The original declaration and
source verifiers retain their finding codes and human mode.

## Actual native workflow composition

The coordinator runs eight real native jobs, four complete category gates and
the stable required gate. Exact source bindings compare expanded jobs with their
maintained standalone sources. Missing descendants, changed executable commands,
masked non-success results, workflow calls and job-level secret inheritance
refuse. Both actual native linters inspect the real workflow files.

::: bridge_validation.capabilities

::: bridge_validation.ci_dependencies

::: bridge_validation.cli

::: bridge_validation.conversion_schema

::: bridge_validation.dependencies

::: bridge_validation.dependency_lock

::: bridge_validation.dependency_records

::: bridge_validation.documentation

::: bridge_validation.execution

::: bridge_validation.native_tools

::: bridge_validation.paths

::: bridge_validation.preflight

::: bridge_validation.preflight_cli

::: bridge_validation.provenance_policy

::: bridge_validation.report

::: bridge_validation.structure

::: bridge_validation.validation_profile

::: bridge_validation.workflows

::: bridge_validation.yaml_input

::: bridge_validation.metadata.validate_metadata

::: bridge_validation.inputs.read_file

::: bridge_validation.inputs.read_json

::: bridge_validation.inputs.parse_json

## Runtime package boundary

The admitted runtime package namespace lives under `src/spike_format_bridge` with
`requires-python >=3.13.18,<3.16` and a hash-pinned runtime dependency lock
(`requirements-runtime.in` and `requirements-runtime.txt`) binding the canonical
Evidence Manifest Toolkit (release `v0.2.0`, commit `8a8d8ac`) and Spike Log
(release `v0.2.0`, commit `0fee934`) wheel digests. The toolkit wheel is the one
Spike Log 0.2.0 keeps under `vendor/environment-inputs/` and requires. PyPI does not
know either package, so every declaration names the repository and the commit; the
checks refuse a bare name there and in an installation command of a page. The Spike Log
wheel is built from `git archive v0.2.0` with `poetry-core` 2.5.0 under CPython
3.13.18 and `SOURCE_DATE_EPOCH=1798721279`, the time of that commit; building it
again from its own source distribution gives the same bytes.
`make declared-interpreters` builds that wheel again, holds it to the pinned digest, installs the
runtime lock and this package on Python 3.13.18, 3.14.11 and 3.15.3, and imports all three packages.
The lock names the file of `rpds-py` for each of them; the other packages have one file for all.
The development environment stays at 3.13.18.
No recording readers, writers or converters are admitted yet.

::: spike_format_bridge

## Conversion wire schema

The repository hosts the `spike_format_bridge.conversion.v1` wire schema under
`schemas/`, identified as `urn:gotm:schema:spike_format_bridge.conversion.v1`
(its reviewed design differs only in the draft prefix `urn:gotm:design:` of
that identifier and of its reference to the manifest), together with a SHA-256-pinned vendored copy of the Evidence
Manifest Toolkit manifest schema (`schemas/vendor/`, commit `079b476`) that the
conversion schema's `claims` member refers to. Both files are verified against
their exact SHA-256 digests before use, and every reference resolves offline
from those two pinned resources only. Check a conversion document with:

```sh
.venv/bin/python tools/bridge_validation/conversion_schema.py spike_format_bridge.conversion.v1 conversion.json
```

The command prints exactly one canonical JSON object (sorted members, compact
separators, ASCII) and exits `0` when structurally admissible, `1` with the
located issues when invalid, `2` on a usage error (including `-h`, unknown
schema identifier or unreadable file) and `3` when either pinned schema is
missing, linked, nonregular or altered. There is no help option, so nothing
other than canonical JSON is printed.

Each issue carries an RFC 6901 pointer, a keyword and an authored message; no
parser, library or caller input text reaches a message. Input that fails strict
bounded JSON admission yields one root issue with keyword `json` (not UTF-8,
not one JSON value, repeated member name, `NaN` or `Infinity`, lone surrogate
in a key or value) or `limit` (more than 4 MiB, nesting deeper than 64,
integer outside the IEEE 754 safe range, number outside binary64). Schema
failures name their keyword and schema location, with missing required member
names taken exclusively from the schema. Callers of `validate_conversion` may
tighten `max_bytes` and `max_depth` but never loosen them, and no input makes
validation raise.

The conversion wire schema and its validator remain under `schemas/` and
`tools/` while recording conversion modules are still planned; the admitted
`src/spike_format_bridge` package establishes only the runtime namespace,
install metadata and upstream wheel pins at `architecture_only` maturity.

Structural admission is not acceptance: codec execution, event round-trip
equality, loss-residual bounds, detached seals and scientific claim
qualification remain outside structural validation and are not implemented yet.
