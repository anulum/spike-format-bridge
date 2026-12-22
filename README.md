<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SPIKE-FORMAT-BRIDGE — repository foundation
-->

<p align="center">
  <img src="docs/assets/spike-format-bridge_header.png" width="1280" alt="Spike Format Bridge: Event-format conversion with round-trip and loss evidence">
</p>

# Spike Format Bridge

[![Repository validation](https://github.com/anulum/spike-format-bridge/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/anulum/spike-format-bridge/actions/workflows/ci.yml)
[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/anulum)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-anulum-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/anulum)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![REUSE status](https://api.reuse.software/badge/github.com/anulum/spike-format-bridge)](https://api.reuse.software/info/github.com/anulum/spike-format-bridge)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17711/badge)](https://www.bestpractices.dev/projects/17711)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25511755.svg)](https://doi.org/10.5281/zenodo.25511755)

Spike Format Bridge is being built to convert neuromorphic recordings with
explicit accounting of timestamp changes, omitted streams and other losses.

Spike Format Bridge is part of the **SC Neuromorphic Computing Systems** group (SC-NEUROMORPHIC-COMPUTING-SYSTEMS). The [group and project map](docs/ecosystem.md), shared by every repository of the group, shows the whole programme and where this repository sits in it.

<p align="center">
  <a href="docs/ecosystem.md"><img src="docs/assets/sc_neurocore_group_map.svg" width="960" alt="Group map of the SC Neuromorphic Computing Systems programme: every repository and where it sits"></a>
</p>

Current maturity is **architecture only**. The repository contains local
repository validation tooling, its tests and the admitted
`src/spike_format_bridge` runtime package boundary with its pinned upstream
runtime lock (`requirements-runtime.txt`). Recording readers, writers and
conversion commands are planned. Version 0.1.0 is the first source
release, archived under [10.5281/zenodo.25511756](https://doi.org/10.5281/zenodo.25511756).
No package is published to a package index.

The intended flow is a source reader, integer event chunks, explicit transforms,
a destination writer and independent round-trip verification. Evidence sealing
belongs to Evidence Manifest Toolkit; native recording containers belong to
Spike Log. Required unrepresentable streams must make a conversion infeasible.

For development, use Python 3.13.18 (`>=3.13.18,<3.14`) and the hash-locked
tools described in [CONTRIBUTING](CONTRIBUTING.md). The metadata and source
commands are:

```sh
.venv/bin/python tools/check_repository_metadata.py --root . --json
.venv/bin/python tools/check_source_provenance.py --root . --json
```

Additional commands validate workflows, exact installed dependencies, rendered documentation and the complete inventory; preflight aggregates actual outcomes. These results concern repository infrastructure. See [VALIDATION](VALIDATION.md) for
scope and exit codes, and [ROADMAP](ROADMAP.md) for planned functionality.

Code is licensed under [AGPL-3.0-or-later](LICENSE). Commercial licensing is
available from Miroslav Šotek through [ANULUM](https://www.anulum.li).
Report sensitive issues through the contact in [SECURITY](SECURITY.md).

<!-- standards:start -->
<!-- tier0v2:hand-written pending-regeneration -->
## Standards

**Implements:** REUSE · CycloneDX 1.6 · CFF 1.2.0 · OpenSSF Best Practices (passing)

**Practices:** typed (mypy strict) · tested with 100 % statement and branch coverage · CodeQL · Bandit · Gitleaks · dependency-audited · hash-locked dependencies · independently reviewed. Details in [PRACTICES.md](PRACTICES.md); full statement with evidence in [COMPLIANCE.md](COMPLIANCE.md).
<!-- standards:end -->

<p align="center">
  <a href="https://www.anulum.li">
    <img src="docs/assets/protoscience_logo.png" height="44" alt="PROTOSCIENCE">
  </a>
  <br><br>
  <a href="https://www.anulum.li">
    <img src="docs/assets/brand/anulum_aaa_transparent.png" height="70" alt="ANULUM">
  </a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://www.anulum.li">
    <img src="docs/assets/fortis_studio_logo.jpg" height="70" alt="Fortis Studio">
  </a>
  <br>
  <em>Developed by <a href="https://www.anulum.li">ANULUM</a> / Fortis Studio under PROTOSCIENCE</em>
</p>

The reservation below was added to this repository on 2026-10-20.

## Text and data mining reservation

The rightsholder, Miroslav Šotek (ANULUM), expressly reserves the use of the
works in this repository for text and data mining, including the collection of
this content for, and its use in, training, fine-tuning or evaluating machine
learning and artificial intelligence models, in accordance with Article 4(3) of
Directive (EU) 2019/790 and the national provisions transposing it.

No permission for such use has been granted beyond what the licence in
`LICENSE` grants. This reservation does not change that licence: uses the
licence permits remain permitted on its terms, including its attribution and
share-alike conditions.

Reservation made on 2026-10-19. Requests for permission: contact the
rightsholder through the contact listed in this repository.
