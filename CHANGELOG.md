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

- Add local repository metadata validation and dedicated public-command tests.
- Add maintained-source notice, JSON-sidecar and original-byte provenance checks.
- Establish development tool locking and architecture-only repository metadata.
- Move virtualenv to 21.14.13 in the development lock, which fixes PYSEC-2026-4402 (GHSA-cx6f-vjhg-g3cc, CVE-2026-115586): its bash activation script could copy an unescaped `--prompt` value into PS1. virtualenv is a transitive development tool only. The dependency receipt records the new installation and release artifacts, its third-party notices differ from the previous release only in the names of the bundled pip and setuptools wheels, and every pinned digest follows the changed files. No other package moves.

- Complete workflow, installed-tool, documentation, inventory and preflight controls.
- Align initial machine reports with the shared canonical repository protocol.
- Pin the existing development graph and update the audited uv patch to 0.13.4.
- Host the `spike_format_bridge.conversion.v1` wire schema under `schemas/` in the `urn:gotm:schema:` namespace (matching its pinned manifest dependency and differing from its reviewed design only in the `urn:gotm:design:` prefix) with a SHA-256-pinned vendored copy of the Evidence Manifest Toolkit manifest schema (commit `079b476`), the nine structural shape-case fixtures under `tests/fixtures/` and the offline structural validator and canonical JSON command line in `tools/bridge_validation/conversion_schema.py` (structural validation only; no codec, round-trip or claim qualification is implemented).
