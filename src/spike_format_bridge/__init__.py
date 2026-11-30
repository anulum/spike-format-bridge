# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SPIKE-FORMAT-BRIDGE — runtime package admission boundary

"""Installable runtime package boundary for Spike Format Bridge.

Notes
-----
This package establishes the admitted runtime namespace, Python 3.13.18+
compatibility floor and pinned upstream contracts against Evidence Manifest
Toolkit and Spike Log. Recording readers, writers and format converters are
not implemented yet; maturity remains ``architecture_only``.
"""

from typing import Final

__version__: Final[str] = "0.0.0.dev0"
__all__: Final[tuple[str, ...]] = ("__version__",)
