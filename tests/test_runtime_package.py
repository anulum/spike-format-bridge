# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SPIKE-FORMAT-BRIDGE — runtime package admission and lock tests

"""Verify the admitted runtime package namespace, Python floor and runtime lock."""

import json
import re
import tomllib
from pathlib import Path

import pytest
from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name

import spike_format_bridge
from bridge_validation.dependencies import RUNTIME_LOCK_EXPECTED, verify_runtime_lock
from bridge_validation.dependency_lock import parse_direct, parse_lock
from bridge_validation.metadata import RUNTIME_DIRECT_DEPS
from bridge_validation.report import Refusal

REPOSITORY = Path(__file__).resolve().parents[1]


def test_runtime_package_boundary_exports() -> None:
    """Expose only the admitted package boundary without unreviewed converters."""
    assert spike_format_bridge.__version__ == "0.1.0"
    assert spike_format_bridge.__all__ == ("__version__",)
    assert (REPOSITORY / "src/spike_format_bridge/py.typed").read_bytes() == b""


def test_pyproject_python_floor_and_upstream_dependencies() -> None:
    """Enforce the >=3.13.18,<3.16 floor and canonical upstream dependency pins."""
    config = tomllib.loads((REPOSITORY / "pyproject.toml").read_text(encoding="utf-8"))
    project = config["project"]
    assert project["name"] == "spike-format-bridge"
    assert project["version"] == "0.1.0"
    assert project["requires-python"] == ">=3.13.18,<3.16"
    spec = SpecifierSet(project["requires-python"])
    assert "3.13.16" not in spec
    assert "3.13.17" not in spec
    assert "3.13.18" in spec
    assert "3.14.0" in spec
    assert "3.15.3" in spec
    assert "3.16.0" not in spec
    assert project["dependencies"] == [
        "evidence-manifest-toolkit @ git+https://github.com/anulum/evidence-manifest-toolkit@8a8d8ace8765b0c092cd11349526819d72dbb837",
        "spike-log @ git+https://github.com/anulum/spike-log@0fee934e09931fbf0bf6ea298a33d382d0f0ee93",
    ]
    assert config["build-system"] == {
        "requires": ["poetry-core==2.5.0"],
        "build-backend": "poetry.core.masonry.api",
    }
    assert config["tool"]["poetry"]["packages"] == [
        {"include": "spike_format_bridge", "from": "src"}
    ]


def test_every_declared_package_states_a_source_that_no_stranger_can_take() -> None:
    """Hold each declared package to its registry record or to a commit of its own repository.

    PyPI gives an unused name to whoever asks for it first. A package that the registry does
    not know therefore has to name its repository and commit in every declaration.
    """
    records = json.loads((REPOSITORY / "dependency-provenance.json").read_bytes())["packages"]
    registry = {
        canonicalize_name(record["name"])
        for record in records
        if record["allowed_artifacts"]
        and all(
            item["url"].startswith("https://files.pythonhosted.org/packages/")
            for item in record["allowed_artifacts"]
        )
    } | {"poetry-core"}  # The build back end is on PyPI but not in the development lock.
    config = tomllib.loads((REPOSITORY / "pyproject.toml").read_text(encoding="utf-8"))
    declared = [
        ("pyproject.toml", Requirement(line))
        for line in config["build-system"]["requires"] + config["project"]["dependencies"]
    ]
    for name in ("requirements-dev.in", "requirements-runtime.in"):
        lines = (REPOSITORY / name).read_text(encoding="utf-8").splitlines()
        stated = [line.split("#", 1)[0].strip() for line in lines]
        declared += [(name, Requirement(line)) for line in stated if line]
    without_source = [
        (location, str(package))
        for location, package in declared
        if not (
            canonicalize_name(package.name) in registry
            if package.url is None
            else re.fullmatch(
                rf"git\+https://github\.com/anulum/{canonicalize_name(package.name)}@[0-9a-f]{{40}}",
                package.url,
            )
        )
    ]
    assert len(declared) > 20 and len(registry) > 90
    assert without_source == []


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

    for drift in (
        f"spike-log @ {RUNTIME_DIRECT_DEPS['spike-log']}\n",
        "evidence-manifest-toolkit==0.2.0\nspike-log==0.2.0\n",
    ):
        (tmp_path / "requirements-runtime.in").write_text(drift, encoding="utf-8")
        assert [item.code for item in verify_runtime_lock(tmp_path)] == ["runtime.direct"]
    (tmp_path / "requirements-runtime.in").write_bytes(
        (REPOSITORY / "requirements-runtime.in").read_bytes()
    )

    tampered = (
        (REPOSITORY / "requirements-runtime.txt")
        .read_text(encoding="utf-8")
        .replace(
            "06ca83d1faeaf1f6693b26248d8cb621fb3475f971a4c824900b71c58a0090b3",
            "0" * 64,
        )
    )
    (tmp_path / "requirements-runtime.txt").write_text(tampered, encoding="utf-8")
    assert [item.code for item in verify_runtime_lock(tmp_path)] == ["runtime.lock"]

    (tmp_path / "requirements-runtime.txt").write_text("spike-log>=0.2.0\n", encoding="utf-8")
    with pytest.raises(Refusal) as caught:
        verify_runtime_lock(tmp_path)
    assert caught.value.finding.code == "dependency.lock"
    assert caught.value.finding.path == "requirements-runtime.txt"
