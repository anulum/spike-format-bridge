# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SPIKE-FORMAT-BRIDGE — runtime package admission and lock tests

"""Verify the admitted runtime package namespace, Python floor and runtime lock."""

import tomllib
from pathlib import Path

import pytest
from packaging.specifiers import SpecifierSet

import spike_format_bridge
from bridge_validation.dependencies import (
    RUNTIME_DIRECT_DEPS,
    RUNTIME_LOCK_EXPECTED,
    verify_runtime_lock,
)
from bridge_validation.dependency_lock import parse_direct, parse_lock
from bridge_validation.report import Refusal

REPOSITORY = Path(__file__).resolve().parents[1]


def test_runtime_package_boundary_exports() -> None:
    """Expose only the admitted package boundary without unreviewed converters."""
    assert spike_format_bridge.__version__ == "0.0.0.dev0"
    assert spike_format_bridge.__all__ == ("__version__",)
    assert (REPOSITORY / "src/spike_format_bridge/py.typed").read_bytes() == b""


def test_pyproject_python_floor_and_upstream_dependencies() -> None:
    """Enforce the >=3.13.18,<3.14 floor and canonical upstream dependency pins."""
    config = tomllib.loads((REPOSITORY / "pyproject.toml").read_text(encoding="utf-8"))
    project = config["project"]
    assert project["name"] == "spike-format-bridge"
    assert project["version"] == "0.0.0.dev0"
    assert project["requires-python"] == ">=3.13.18,<3.14"
    spec = SpecifierSet(project["requires-python"])
    assert "3.13.16" not in spec
    assert "3.13.17" not in spec
    assert "3.13.18" in spec
    assert "3.14.0" not in spec
    assert project["dependencies"] == [
        "evidence-manifest-toolkit==0.0.0.dev0",
        "spike-log==0.0.0.dev0",
    ]
    assert config["build-system"] == {
        "requires": ["poetry-core==2.5.0"],
        "build-backend": "poetry.core.masonry.api",
    }
    assert config["tool"]["poetry"]["packages"] == [
        {"include": "spike_format_bridge", "from": "src"}
    ]


def test_runtime_lock_matches_canonical_upstream_wheel_digests() -> None:
    """Reconcile requirements-runtime.in and requirements-runtime.txt with pinned digests."""
    assert verify_runtime_lock(REPOSITORY) == []
    direct = parse_direct(
        (REPOSITORY / "requirements-runtime.in").read_bytes(),
        location="requirements-runtime.in",
    )
    lock = parse_lock(
        (REPOSITORY / "requirements-runtime.txt").read_bytes(),
        location="requirements-runtime.txt",
    )
    assert direct == RUNTIME_DIRECT_DEPS
    assert lock == RUNTIME_LOCK_EXPECTED


def test_runtime_lock_refuses_drift_and_malformed_entries(tmp_path: Path) -> None:
    """Reject altered direct inputs, tampered wheel digests and malformed lock syntax."""
    for name in ("requirements-runtime.in", "requirements-runtime.txt"):
        (tmp_path / name).write_bytes((REPOSITORY / name).read_bytes())
    assert verify_runtime_lock(tmp_path) == []

    (tmp_path / "requirements-runtime.in").write_text("spike-log==0.0.0.dev0\n", encoding="utf-8")
    assert [item.code for item in verify_runtime_lock(tmp_path)] == ["runtime.direct"]
    (tmp_path / "requirements-runtime.in").write_bytes(
        (REPOSITORY / "requirements-runtime.in").read_bytes()
    )

    tampered = (
        (REPOSITORY / "requirements-runtime.txt")
        .read_text(encoding="utf-8")
        .replace(
            "7676559e5672ddab03e36d3fe47e4647ad2f51784752a3b38d52b0db5c08d98b",
            "0" * 64,
        )
    )
    (tmp_path / "requirements-runtime.txt").write_text(tampered, encoding="utf-8")
    assert [item.code for item in verify_runtime_lock(tmp_path)] == ["runtime.lock"]

    (tmp_path / "requirements-runtime.txt").write_text("spike-log>=0.0.0.dev0\n", encoding="utf-8")
    with pytest.raises(Refusal) as caught:
        verify_runtime_lock(tmp_path)
    assert caught.value.finding.code == "dependency.lock"
    assert caught.value.finding.path == "requirements-runtime.txt"
