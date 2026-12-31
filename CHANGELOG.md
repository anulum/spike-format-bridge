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

- Every declaration of `evidence-manifest-toolkit` and `spike-log` names the repository and commit
  of the package. PyPI does not know these names, so an installation without the hashed lock could
  have taken the packages of whoever registers them. Release 0.1.0 declares the bare names; do not
  install it without a lock.
- The dependency check accepts, besides an exact version, only the full commit of the package's own
  repository. The documentation check refuses a command that installs `spike-format-bridge`,
  `spike-log` or `evidence-manifest-toolkit` by the bare name.
- The advisory check covers the runtime lock too, and with it `pycryptodome`. Before, it covered the
  development lock alone. The three packages that no public index carries remain unknown to the
  database: `evidence-manifest-toolkit`, `spike-log` and the maintained build of `rfc8785`.
- The CodeQL actions move from 4.39.5 to 4.39.7, which fixes GHSA-r4rr-x8p7-qv2x.
  No workflow sets either affected input.
- The CodeQL analyses use the command-line tool 2.27.7 instead of 2.27.2, which fixes
  GHSA-xxjw-29hm-5vc9. They download the Python bundle instead of the complete one.

### Added

- `make declared-interpreters` builds the wheel of the pinned Spike Log again, holds it to its digest,
  and installs the runtime lock and this package on Python 3.13.18, 3.14.11 and 3.15.3. The hosted
  tests run it.
- The README shows the DOI of the archived 0.1.0 release, 10.5281/zenodo.25511755
  for all versions. `CITATION.cff` carries the version, the release date and both
  DOIs, and the documentation check accepts only these two.

### Changed

- `COMPLIANCE.md` marks Semantic Versioning as implemented.
- The README, `PRACTICES.md` and `COMPLIANCE.md` state that the author reviews every
  change; they no longer promise an independent reader.
- The dependency chain is up to date: the development lock moves babel to 2.19.0, backrefs to 8.3.3, cachecontrol to 0.15.0, certifi to 2026.11.20, charset-normalizer to 3.5.3, click to 8.5.1, coverage to 7.18.0, cyclonedx-python-lib to 11.14.0, distlib to 0.4.5, filelock to 4.7.0, griffelib to 2.5.0, idna to 3.22, jsonpointer to 3.12, librt to 0.17.0, lxml to 6.2.1, markdown-it-py to 4.4.0, mkdocs-autorefs to 1.4.5, mkdocs-material to 9.8.3, mkdocstrings-python to 2.0.12, msgpack to 1.2.4, mypy to 2.5.0, mypy-extensions to 1.2.0, nodeenv to 1.12.0, pip to 26.3.1, platformdirs to 4.16.0, py-serializable to 2.2.0, pymdown-extensions to 14.0.1, pyparsing to 3.3.4, pytest to 9.2.0, python-dateutil to 4.0.0, python-discovery to 1.9.15, pyyaml to 6.0.5, reuse to 6.3.0, ruff to 0.17.8, stevedore to 5.10.0, tomlkit to 0.15.3, types-jsonschema to 4.26.0.20261220, types-markdown to 3.11.4.20261217, types-pyyaml to 6.0.12.20261220, tzdata to 2026.6, urllib3 to 2.8.1, uv to 0.14.0, virtualenv to 21.19.0 and watchdog to 7.1.1; CI installs uv 0.14.0, the locked version. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
- The dependency chain is up to date: the development lock moves pygments to 2.21.1. The dependency receipt records what moved, and every pinned digest follows the changed files.
- The package declares Python 3.13.18 up to 3.15 instead of Python 3.13 alone. The runtime lock names
  the file of rpds-py for each version. The development environment stays at 3.13.18.
- The package requires the released Evidence Manifest Toolkit 0.2.0 instead of the development
  version 0.0.0.dev0, and Spike Log 0.2.0 instead of 0.1.0. The runtime lock moves both, and with
  them pycryptodome from 3.24.0 to 4.8.1 and rpds-py from 2026.6.3 to 2026.12.2.
- The source check accepts a notice whose end year is any year from 2026 to the
  current one, in UTC.
- The dependency chain is up to date: the development lock moves chardet to 7.8.0, jsonpointer to 3.13, markdown to 3.11.5, python-discovery to 1.9.16, rpds-py to 2026.12.2, types-jsonschema to 4.26.0.20261224, types-markdown to 3.11.4.20261223 and types-pyyaml to 6.0.12.20261226. The dependency receipt records what moved, and every pinned digest follows the changed files.
- A check whose tool is stopped at its time limit closes the pipes of that tool.
- Downloads of the native tools and of the CodeQL bundle are repeated when a server does not
  answer or is unavailable for a moment.
- The licence badge of the README leads to the SPDX page of the licence.
- The dependency chain is up to date: the development lock moves coverage to 7.18.1. The dependency receipt records what moved, and every pinned digest follows the changed files.
- The dependency chain is up to date: the development lock moves webcolors to 26.12.1. The dependency receipt records what moved, and every pinned digest follows the changed files.
- The dependency chain is up to date: the development lock moves pymdown-extensions to 14.1. The dependency receipt records what moved, and every pinned digest follows the changed files.
- The dependency chain is up to date: the development lock moves types-markdown to 3.11.5.20261229 and types-pyyaml to 6.0.12.20261229. The dependency receipt records what moved, and every pinned digest follows the changed files.
- `REUSE.toml` says why a path has another licence than the repository, and cites the recorded decision of the rights holder for the marks, the emblem and the logos.
- The dependency chain is up to date: the development lock moves python-debian to 1.2.0, types-jsonschema to 4.26.0.20261230, types-pyyaml to 6.0.12.20261230 and zizmor to 1.34.0. The dependency receipt records what moved, and every pinned digest follows the changed files.

### Fixed

- The weekly update of the Python packages no longer fails. Dependabot cannot resolve
  `evidence-manifest-toolkit` and `spike-log`, which are pinned to a commit, and now leaves both to
  the maintainer.
- The check of a conversion report refuses a number or a digest that ends with a line feed, and so
  does the check of the dependency receipt for its digests. The schemas allow none, but both checks
  read the end of a pattern as the end of the last line.
- The tests give each child process 120 seconds before they count it as hung. The former limits of 5
  to 90 seconds were shorter than a build of the documentation on a busy machine.

### Repository hygiene

- The section for 0.1.0 lists its changes as categorised points.
- The prose of the tools and tests uses British spelling.
- `repository-domain.json` and its schema no longer have the field `validation_profile`. It named a document that is not published, so no reader could check it. A descriptor that still carries the field is refused.
- Downloads of the native tools and of the CodeQL bundle are repeated after a refused connection too.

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
