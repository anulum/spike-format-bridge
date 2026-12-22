<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SPIKE-FORMAT-BRIDGE — repository foundation
-->

# Changelog

## [Unreleased]

### Security

- The CodeQL actions move from 4.39.5 to 4.39.7, which fixes GHSA-r4rr-x8p7-qv2x.
  No workflow sets either affected input.
- The CodeQL analyses use the command-line tool 2.27.7 instead of 2.27.2, which fixes
  GHSA-xxjw-29hm-5vc9. They download the Python bundle instead of the complete one.

### Added

- The README shows the DOI of the archived 0.1.0 release, 10.5281/zenodo.25511755
  for all versions. `CITATION.cff` carries the version, the release date and both
  DOIs, and the documentation check accepts only these two.

### Changed

- `COMPLIANCE.md` marks Semantic Versioning as implemented.

### Repository hygiene

- The section for 0.1.0 lists its changes as categorised points.
- The prose of the tools and tests uses British spelling.

## [0.1.0] - 2026-12-22

First archived source release: the repository validation tooling, the conversion
wire schema and the runtime package boundary. Recording readers, writers and
converters are planned. No package is published to a package index, and no
capability is qualified.

### Security

- `virtualenv` moves to 21.14.13 in the development lock, which fixes
  PYSEC-2026-4402 (GHSA-cx6f-vjhg-g3cc, CVE-2026-115586).
- `filelock` moves from 4.2.4 to 4.3.0 in the development lock, which fixes the 30
  advisories that pip-audit reports for 4.2.4.

### Added

- The `spike_format_bridge.conversion.v1` wire schema under `schemas/`, with a
  SHA-256-pinned copy of the Evidence Manifest Toolkit manifest schema from commit
  `079b476` and nine structural fixtures under `tests/fixtures/`.
- An offline structural validator and a canonical JSON command in
  `tools/bridge_validation/conversion_schema.py`. They check structure only.
- Local repository metadata validation with tests of its public command.
- Checks of source notices, JSON sidecars and original-byte provenance.
- Workflow, installed-tool, documentation, inventory and preflight controls.
- The development tool lock and the architecture-only repository metadata.
- `COMPLIANCE.md` and `PRACTICES.md`, which state the standards and practices that
  the repository implements and those that are planned.
- The header image, badges, group map, Standards section and house logos in the
  README, with the brand marks in `docs/assets/brand/`.

### Changed

- The package declares version 0.1.0 instead of the placeholder 0.0.0.dev0.
- The package requires Spike Log 0.1.0. The runtime lock binds the wheel built from
  `git archive v0.1.0`, and `docs/validation-tooling.md` records how to build it.
- The development lock moves coverage to 7.17.5, cyclonedx-bom to 9.0.2, markdown
  to 3.11.4, mypy to 2.4.1, packaging to 26.4, ruff to 0.17.6, uv to 0.13.10 and
  zizmor to 1.33.1, and adds ast-serialize 0.13.1.
- The workflows pin actions/setup-python 7.1.0, astral-sh/setup-uv 10.4.2 and
  github/codeql-action 4.39.5.
- The archive metadata titles the record "SC NEUROMORPHIC COMPUTING SYSTEMS Spike
  Format Bridge".
- The initial machine reports follow the shared repository protocol.
- The brand marks are the files of the shared brand kit. `REUSE.toml` places the
  owner-supplied logos under `LicenseRef-Owner-Supplied-Emblem`.
