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

- The source release 0.1.0 is archived on Zenodo. The README shows its DOI (10.5281/zenodo.25511755, all versions), `CITATION.cff` carries the version, the release date and both DOIs, and `COMPLIANCE.md` marks Semantic Versioning as implemented. The documentation check admits these two DOI links and still refuses every other.

## [0.1.0] - 2026-12-22

The first archived source release: the repository validation tooling, the conversion wire schema and the runtime package boundary. Recording readers, writers and converters are planned. No package is published to a package index, and no capability is qualified.

- Declare version 0.1.0 instead of the development placeholder 0.0.0.dev0.
- Require Spike Log 0.1.0, its first source release, instead of its development placeholder. The runtime lock binds the wheel built from `git archive v0.1.0`; `docs/validation-tooling.md` records how to build the same bytes. Evidence Manifest Toolkit stays at the build that Spike Log 0.1.0 requires.

- Add local repository metadata validation and dedicated public-command tests.
- Add maintained-source notice, JSON-sidecar and original-byte provenance checks.
- Establish development tool locking and architecture-only repository metadata.
- Move virtualenv to 21.14.13 in the development lock, which fixes PYSEC-2026-4402 (GHSA-cx6f-vjhg-g3cc, CVE-2026-115586): its bash activation script could copy an unescaped `--prompt` value into PS1. virtualenv is a transitive development tool only. The dependency receipt records the new installation and release artifacts, its third-party notices differ from the previous release only in the names of the bundled pip and setuptools wheels, and every pinned digest follows the changed files. No other package moves.

- Complete workflow, installed-tool, documentation, inventory and preflight controls.
- Align initial machine reports with the shared canonical repository protocol.
- Pin the existing development graph and update the audited uv patch to 0.13.4.
- Host the `spike_format_bridge.conversion.v1` wire schema under `schemas/` in the `urn:gotm:schema:` namespace (matching its pinned manifest dependency and differing from its reviewed design only in the `urn:gotm:design:` prefix) with a SHA-256-pinned vendored copy of the Evidence Manifest Toolkit manifest schema (commit `079b476`), the nine structural shape-case fixtures under `tests/fixtures/` and the offline structural validator and canonical JSON command line in `tools/bridge_validation/conversion_schema.py` (structural validation only; no codec, round-trip or claim qualification is implemented).
- The open Dependabot updates are adopted: the development lock moves coverage to 7.17.5, cyclonedx-bom to 9.0.0, markdown to 3.11.3, mypy to 2.4.1 and uv to 0.13.10 and adds ast-serialize 0.13.1; the workflows pin actions/setup-python at v7.1.0, astral-sh/setup-uv at v10.4.0 and github/codeql-action at v4.39.5; CI installs uv 0.13.10, the locked version. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
- Title the archive record "SC NEUROMORPHIC COMPUTING SYSTEMS Spike Format Bridge", so it names the group the repository belongs to; only the title changes.
- The development lock moves filelock from 4.2.4 to 4.3.0, which fixes the 30 security advisories pip-audit reports for 4.2.4 (filelock is a development tool dependency). The dependency receipt records what moved, and every pinned digest follows the changed files.
- The README shows the repository's header image, one badge block (CI, GitHub Sponsors, Buy Me a Coffee, the licence, REUSE, OpenSSF Best Practices), the group map linking `docs/ecosystem.md`, the page the group shares, a Standards section, and the PROTOSCIENCE, ANULUM and Fortis Studio logos at fixed heights; the brand marks are kept in `docs/assets/brand/`. `COMPLIANCE.md` and `PRACTICES.md` state, from measured facts, the standards and practices the repository implements and those planned.
- The brand marks and logos are the shared brand kit's files: their metadata is the house set (title, author, description, copyright, comment) with no tool name, and every repository of every group carries the same bytes. The decoded images are unchanged. The ANULUM logo, the Fortis Studio logo and the ANULUM company logo are owner-supplied marks like the others: `REUSE.toml` places them under `LicenseRef-Owner-Supplied-Emblem` instead of the repository licence, and that licence text names them. Every pinned size and digest follows.
- The open Dependabot updates are adopted: the development lock moves cyclonedx-bom to 9.0.2, markdown to 3.11.4, packaging to 26.4, ruff to 0.17.6 and zizmor to 1.33.1; the workflows pin astral-sh/setup-uv at v10.4.2. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
