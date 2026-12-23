<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SPIKE-FORMAT-BRIDGE — repository foundation
-->
<!-- tier0v2:hand-written pending-regeneration -->

# Engineering practices

**Repository:** Spike Format Bridge. **Written:** 2026-12-08, by hand from measured facts, as the rights holder decided on 2026-12-06
(decision record sha256:6c2bcf36491ad424836860706d2c30f301b1649e7bbd8d1c423e87b103527cf0); it will be replaced by a generated document that reads the configuration and the CI results. Status is `implements`
(the practice runs, with the evidence named) or `planned`, with the condition that brings it in. Repository-level practices
are introduced in waves; practices that need runtime code, a package or a release arrive with them.

| Area | Practice | Status | Evidence |
|---|---|---|---|
| Correctness | Static typing: mypy in strict mode over the tooling and the tests | implements | `make types`; the quality job of the Repository validation workflow |
| Correctness | Linting and formatting: Ruff | implements | `make lint`; the quality job of the Repository validation workflow |
| Correctness | Tests of every repository control through real entry points | implements | `tests/`; the infrastructure job of the Repository validation workflow |
| Correctness | Statement and branch coverage gated at 100 % | implements | `pyproject.toml` (`fail_under = 100`, branch coverage) |
| Correctness | Mutation testing | planned | with the first runtime code |
| Correctness | Property-based testing | planned | with the first runtime code |
| Correctness | Fuzzing | planned | with the first runtime code that reads external input |
| Correctness | Benchmarks with tracked results | planned | with the first runtime code |
| Security | Code scanning: CodeQL on every push | implements | the analysis job of the Repository validation workflow |
| Security | Static security analysis: Bandit | implements | the audit job of the Repository validation workflow |
| Security | Secret scanning: Gitleaks | implements | the audit job of the Repository validation workflow (check `secret-scan`) |
| Security | Dependency advisories: pip-audit over the development lock; Dependabot | implements | the audit job of the Repository validation workflow, `.github/dependabot.yml` |
| Security | Hash-pinned dependency locks | implements | `requirements-dev.txt` installed with `--require-hashes`; `requirements-runtime.txt` hash-pinned |
| Security | Software bill of materials (CycloneDX) | implements | the sbom job of the Repository validation workflow |
| Security | Signed releases and build provenance | planned | with the first release |
| Security | Signed commits | planned | when the signing keys are issued |
| Security | Hardened CI runners, OSV vulnerability scanning and dependency review of changes | planned | repository-level; introduced in the current practice waves |
| Security | Published OpenSSF Scorecard results | planned | repository-level; introduced in the current practice waves |
| Reproducibility | Pinned toolchain and locked environments, rebuilt as in CI | implements | `workflow-provenance.json`, `dependency-provenance.json` |
| Reproducibility | Byte-identical rebuilds of distributions | planned | with the first distribution |
| Reproducibility | Reproducible development environment (dev container) | planned | repository-level; introduced in the current practice waves |
| Review and process | Author's review of every change against the written rules before it lands | implements | records kept by the maintainers |
| Review and process | Pre-commit hooks | implements | `.pre-commit-config.yaml`; the hooks job of the Repository validation workflow |
| Review and process | Licence and copyright on every file (REUSE) | implements | `reuse lint` in the quality job of the Repository validation workflow |
| Documentation | Documentation site built with link and content checks | implements | `make docs` (`tools/check_documentation.py`) |
| Documentation | Changelog with an `[Unreleased]` section | implements | [CHANGELOG.md](CHANGELOG.md) |
| Documentation | Citation metadata | implements | [CITATION.cff](CITATION.cff) |
| Process | OpenSSF Best Practices criteria | implements | [project 17711](https://www.bestpractices.dev/projects/17711), passing level |
