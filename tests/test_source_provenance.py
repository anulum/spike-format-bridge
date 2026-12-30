# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SPIKE-FORMAT-BRIDGE — source provenance command tests

"""Exercise source notices, original-byte identities and native Git cohort boundaries."""

import itertools
import json
import os
import re
import shutil
import subprocess
import tomllib
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from bridge_validation.inputs import CheckFailure
from bridge_validation.provenance import verify
from tests.native_process import CHILD_SECONDS

from .provenance_support import SOURCE, check, invoke, prepare

LAST_OF_2026 = datetime(2026, 12, 31, 23, 59, 59, tzinfo=UTC)
FIRST_OF_2027 = datetime(2027, 1, 1, tzinfo=UTC)
NOTICES = ("README.md", "tools/check_repository_metadata.py", "repository-domain.json.license")


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """Prepare a complete mutable source cohort from the actual repository.

    Parameters
    ----------
    tmp_path : Path
        Owned Samsung test directory.

    Returns
    -------
    Path
        Original source copy with independent native Git administration.
    """
    return prepare(tmp_path)


def test_actual_complete_source_passes_without_rewriting(root: Path) -> None:
    """Validate every maintained source while preserving its exact original bytes.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    before = {
        str(p.relative_to(root)): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and ".git" not in p.parts
    }
    check(invoke(root), 0)
    after = {
        str(p.relative_to(root)): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and ".git" not in p.parts
    }
    assert after == before


@pytest.mark.parametrize("field", range(7))
def test_each_notice_field_is_enforced(root: Path, field: int) -> None:
    """Refuse altered provenance fields on a newly maintained Python file.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    field : int
        Header field being altered.
    """
    lines = (root / "tools/check_repository_metadata.py").read_text().splitlines()
    lines[field] = "# incorrect received field"
    (root / "additional.py").write_text("\n".join(lines) + "\n")
    check(invoke(root), 2, "source_notice_mismatch", "additional.py")


def test_module_description_cannot_be_empty(root: Path) -> None:
    """The project identity alone cannot replace a source module description.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    lines = (root / "tools/check_repository_metadata.py").read_text().splitlines()
    lines[6] = "# SPIKE-FORMAT-BRIDGE — "
    (root / "additional.py").write_text("\n".join(lines) + "\n")
    check(invoke(root), 2, "source_notice_mismatch", "additional.py")


@pytest.mark.parametrize("raw", [b"", b"# only one line\n", b"plain text\n"])
def test_short_or_uncommented_source_refuses(root: Path, raw: bytes) -> None:
    """Missing fields and non-native source notices stay refused.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    raw : bytes
        Received source bytes.
    """
    (root / "additional.py").write_bytes(raw)
    check(invoke(root), 2, "source_notice_mismatch", "additional.py")


@pytest.mark.parametrize("line", [0, 8])
def test_markdown_notice_must_be_invisible(root: Path, line: int) -> None:
    """Malformed comment delimiters cannot expose a Markdown licence header.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    line : int
        Received delimiter position.
    """
    path = root / "README.md"
    lines = path.read_text().splitlines()
    lines[line] = "visible notice"
    path.write_text("\n".join(lines) + "\n")
    check(invoke(root), 2, "markdown_notice_visible", "README.md")


def test_short_markdown_and_non_utf8_text_refuse(root: Path) -> None:
    """Actual invalid text bytes and incomplete Markdown get locating refusals.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    path = root / "additional.md"
    path.write_bytes(b"short")
    check(invoke(root), 2, "markdown_notice_visible", "additional.md")
    path.unlink()
    (root / "additional.py").write_bytes(b"\xff")
    check(invoke(root), 2, "source_not_utf8", "additional.py")


def test_later_conflicting_licence_refuses(root: Path) -> None:
    """A later declaration cannot override the actual source licence.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    path = root / "tools/check_repository_metadata.py"
    path.write_text(path.read_text() + "\n# SPDX-" + "License-Identifier: MIT\n")
    check(invoke(root), 2, "conflicting_licence", "tools/check_repository_metadata.py")


@pytest.mark.parametrize("name", ["LICENSE", "LICENSES/AGPL-3.0-or-later.txt"])
def test_original_gnu_text_is_unchanged(root: Path, name: str) -> None:
    """Edited standard licence bytes cannot be relabelled with a project notice.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    name : str
        Selected original licence path.
    """
    (root / name).write_bytes(b"replaced original")
    check(invoke(root), 2, "original_licence_changed", name)


def test_emblem_licence_text_is_unchanged(root: Path) -> None:
    """Edited owner-supplied emblem licence bytes are refused like the GNU texts.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    name = "LICENSES/LicenseRef-Owner-Supplied-Emblem.txt"
    (root / name).write_bytes(b"replaced original")
    check(invoke(root), 2, "original_licence_changed", name)


def test_annotation_policy_is_source_bound(root: Path) -> None:
    """A changed REUSE policy cannot authorise different source ownership.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    path = root / "REUSE.toml"
    path.write_bytes(path.read_bytes() + b"\n")
    check(invoke(root), 2, "reuse_policy_changed", "REUSE.toml")


@pytest.mark.parametrize(
    "name", ["anulum_logo_company.jpg", "anulum_logo.png", "fortis_studio_logo.jpg"]
)
def test_every_original_asset_is_bound(root: Path, name: str) -> None:
    """Actual branding bytes are checked separately from source text.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    name : str
        Selected original asset.
    """
    path = root / "docs/assets" / name
    raw = bytearray(path.read_bytes())
    raw[-1] ^= 1
    path.write_bytes(raw)
    check(invoke(root), 2, "original_asset_changed", "docs/assets/" + name)


def test_asset_length_and_read_bound_are_enforced(root: Path) -> None:
    """Truncated and oversized actual assets receive distinct locating refusals.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    path = root / "docs/assets/fortis_studio_logo.jpg"
    raw = path.read_bytes()
    path.write_bytes(raw[:-1])
    check(invoke(root), 2, "original_asset_changed", "docs/assets/fortis_studio_logo.jpg")
    path.write_bytes(raw + b"x")
    check(invoke(root), 2, "input_too_large", "docs/assets/fortis_studio_logo.jpg")


def test_json_must_be_a_strict_object(root: Path) -> None:
    """Source JSON receives the real duplicate-key parser before sidecar admission.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    (root / "repository-domain.json").write_bytes(b'{"same":1,"same":2}')
    check(invoke(root), 2, "input_invalid", "repository-domain.json")


@pytest.mark.parametrize("ignored", [False, True])
def test_json_sidecar_must_be_in_the_same_cohort(root: Path, ignored: bool) -> None:
    """A missing or merely ignored sidecar cannot qualify a JSON source.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    ignored : bool
        Whether to retain the physical sidecar but exclude it through Git.
    """
    name = "repository-domain.json.license"
    if ignored:
        path = root / ".gitignore"
        path.write_text(path.read_text() + "\n" + name + "\n")
    else:
        (root / name).unlink()
    check(invoke(root), 2, "json_sidecar_missing", "repository-domain.json")


@pytest.mark.parametrize("kind", ["short", "copyright", "encoding", "project"])
def test_sidecar_fields_are_exact(root: Path, kind: str) -> None:
    """Wrong copyright, project, length or encoding cannot qualify JSON ownership.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    kind : str
        Received sidecar defect.
    """
    path = root / "repository-domain.json.license"
    lines = path.read_text().splitlines()
    if kind == "short":
        path.write_text("\n".join(lines[:-1]) + "\n")
    elif kind == "copyright":
        lines[-1] = "incorrect copyright"
        path.write_text("\n".join(lines) + "\n")
    elif kind == "project":
        lines[6] = "OTHER — input"
        path.write_text("\n".join(lines) + "\n")
    else:
        path.write_bytes(b"\xff")
    code = "source_notice_mismatch" if kind == "project" else "sidecar_invalid"
    check(invoke(root), 2, code, "repository-domain.json.license")


@pytest.mark.parametrize("name", ["orphan.json.license", "orphan.txt.license"])
def test_orphan_or_non_json_sidecars_refuse(root: Path, name: str) -> None:
    """Sidecars cannot hide unrelated source types or absent payloads.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    name : str
        Orphan sidecar name.
    """
    (root / name).write_bytes((root / "repository-domain.json.license").read_bytes())
    check(invoke(root), 2, "orphan_sidecar", name)


@pytest.mark.parametrize(
    "name",
    [
        "LICENSE",
        "repository-domain.json",
        "repository-domain.json.license",
        "src/spike_format_bridge/py.typed.license",
    ],
)
def test_source_links_are_refused_before_reading_targets(root: Path, name: str) -> None:
    """Symlink entries and JSON sidecar links cannot substitute foreign source bytes.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    name : str
        Source entry replaced by a link to an owned ignored stash.
    """
    path = root / name
    stash = root / ".tool-cache/stash"
    stash.parent.mkdir()
    stash.write_bytes(path.read_bytes())
    path.unlink()
    path.symlink_to(stash)
    check(invoke(root), 2, "source_symlink", name)


@pytest.mark.parametrize("ignored", [False, True])
def test_typed_marker_must_be_empty_with_same_cohort_sidecar(root: Path, ignored: bool) -> None:
    """Require exact zero bytes and a maintained sidecar for PEP 561 py.typed.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    ignored : bool
        Whether to exclude the sidecar via Git ignore rather than deleting it.
    """
    marker = root / "src/spike_format_bridge/py.typed"
    marker.write_bytes(b"x")
    check(invoke(root), 2, "input_too_large", "src/spike_format_bridge/py.typed")
    marker.write_bytes(b"")
    sidecar = "src/spike_format_bridge/py.typed.license"
    if ignored:
        ignore_file = root / ".gitignore"
        ignore_file.write_text(ignore_file.read_text() + "\n" + sidecar + "\n")
    else:
        (root / sidecar).unlink()
    check(invoke(root), 2, "typed_sidecar_missing", "src/spike_format_bridge/py.typed")


def test_missing_required_and_deleted_tracked_sources_remain_visible(root: Path) -> None:
    """Required untracked absence and deleted tracked content cannot shrink the cohort.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    path = root / "docs/assets/anulum_logo.png"
    raw = path.read_bytes()
    path.unlink()
    check(invoke(root), 2, "required_source_missing", "docs/assets/anulum_logo.png")
    path.write_bytes(raw)
    subprocess.run(
        ["git", "-C", str(root), "add", "docs/assets/anulum_logo.png"],
        check=True,
        capture_output=True,
        timeout=CHILD_SECONDS,
    )
    path.unlink()
    check(invoke(root), 3, "input_unavailable", "docs/assets/anulum_logo.png")


def test_native_git_dependency_and_root_failures_are_explicit(
    root: Path, tmp_path_factory: pytest.TempPathFactory
) -> None:
    """Missing native Git, missing administration and invalid Git state are unavailable.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    tmp_path_factory : pytest.TempPathFactory
        Owned factory for an empty native repository.
    """
    check(invoke(root, environment={"PATH": ""}), 3, "git_unavailable", ".")
    shutil.rmtree(root / ".git")
    check(invoke(root), 3, "git_unavailable", ".")
    (root / ".git").write_text("invalid native Git administration\n")
    check(invoke(root), 3, "git_unavailable", ".")
    empty = tmp_path_factory.mktemp("empty-source-cohort")
    subprocess.run(
        ["git", "init", "--initial-branch=main", str(empty)],
        check=True,
        capture_output=True,
        timeout=CHILD_SECONDS,
    )
    check(invoke(empty), 2, "source_cohort_empty", ".")


def test_non_utf8_git_name_has_a_safe_unavailable_report(root: Path) -> None:
    """Real native Git filename bytes cannot leak through a Unicode failure.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    with open(os.fsencode(root) + b"/non_utf8_\xff.py", "wb") as stream:
        stream.write(b"received file")
    check(invoke(root), 3, "git_names_invalid", ".")


def test_text_and_sidecar_byte_limits_are_inclusive(root: Path) -> None:
    """Real text and sidecar inputs accept their exact bound and refuse the next byte.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    text = root / "README.md"
    raw = text.read_bytes()
    text.write_bytes(raw + b" " * (1048576 - len(raw)))
    check(invoke(root), 0)
    text.write_bytes(text.read_bytes() + b" ")
    check(invoke(root), 2, "input_too_large", "README.md")
    text.write_bytes(raw)
    sidecar = root / "repository-domain.json.license"
    data = sidecar.read_bytes()
    lines = data.decode().splitlines()
    lines[6] += "x" * (8192 - len(data))
    sidecar.write_text("\n".join(lines) + "\n")
    assert sidecar.stat().st_size == 8192
    check(invoke(root), 0)
    lines[6] += "x"
    sidecar.write_text("\n".join(lines) + "\n")
    check(invoke(root), 2, "input_too_large", "repository-domain.json.license")


def test_public_human_help_and_argument_contracts(root: Path) -> None:
    """Both public output modes and authored argument failures remain reachable.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    result = invoke(root, machine=False)
    assert result.returncode == 0 and result.stdout == "source_provenance: passed\n"
    assert result.stderr == ""
    help_result = invoke(root, "--help")
    assert help_result.returncode == 0 and "Spike Format Bridge" in help_result.stdout
    assert help_result.stderr == ""
    bad = invoke(root, "--unknown-received-value")
    assert bad.returncode == 4 and bad.stderr == ""
    data = json.loads(bad.stdout)
    assert data["gate"] == "source_provenance" and data["status"] == "invalid"
    assert data["reasons"][0]["code"] == "cli.invalid"
    assert "unknown-received-value" not in bad.stdout


def _write_end_year(path: Path, concepts: int, code: int) -> None:
    """Give both parts of an actual notice, and of its copyright records, the named end years."""
    text = path.read_text()
    for start, year in (("1996", concepts), ("2020", code)):
        text, count = re.subn(rf"\b{start}([–-])20\d\d\b", rf"{start}\g<1>{year}", text)
        assert count
    path.write_text(text)


@pytest.mark.parametrize("name", NOTICES)
@pytest.mark.parametrize(
    ("now", "year", "accepted"),
    [
        (LAST_OF_2026, 2026, True),
        (LAST_OF_2026, 2027, False),
        (FIRST_OF_2027, 2025, False),
        (FIRST_OF_2027, 2026, True),
        (FIRST_OF_2027, 2027, True),
        (FIRST_OF_2027, 2028, False),
    ],
)
def test_end_year_runs_from_2026_to_the_current_utc_year(
    root: Path, name: str, now: datetime, year: int, accepted: bool
) -> None:
    """Accept an unchanged 2026 notice and one of the running year on both sides of a new year.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    name : str
        Maintained file whose notice is changed.
    now : datetime
        Instant given to the check.
    year : int
        End year written into the notice.
    accepted : bool
        Whether the check admits that year.
    """
    _write_end_year(root / name, year, year)
    if accepted:
        verify(root, now=now)
        return
    with pytest.raises(CheckFailure) as refusal:
        verify(root, now=now)
    assert refusal.value.exit_code == 2
    assert refusal.value.location in (name, name.removesuffix(".license"))


@pytest.mark.parametrize("name", NOTICES)
def test_both_parts_of_a_notice_carry_the_same_end_year(root: Path, name: str) -> None:
    """Refuse a notice of which only one line was brought to the new year.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    name : str
        Maintained file whose notice is changed.
    """
    _write_end_year(root / name, 2027, 2026)
    with pytest.raises(CheckFailure) as refusal:
        verify(root, now=FIRST_OF_2027)
    assert refusal.value.location in (name, name.removesuffix(".license"))


def test_copyright_records_carry_the_end_year_of_their_notice(root: Path) -> None:
    """Refuse a sidecar whose records stayed behind the notice above them.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    path = root / "repository-domain.json.license"
    records = path.read_text().splitlines(keepends=True)[7:]
    _write_end_year(path, 2027, 2027)
    path.write_text("".join(path.read_text().splitlines(keepends=True)[:7] + records))
    with pytest.raises(CheckFailure, match="sidecar_invalid"):
        verify(root, now=FIRST_OF_2027)


def test_end_year_is_counted_in_utc(root: Path) -> None:
    """Refuse the new year while it has begun in one zone only.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    _write_end_year(root / "README.md", 2027, 2027)
    early = datetime(2027, 1, 1, 0, 30, tzinfo=timezone(timedelta(hours=1)))
    with pytest.raises(CheckFailure, match="source_notice_mismatch"):
        verify(root, now=early)
    verify(root, now=early + timedelta(hours=1))


def test_the_clock_is_read_when_no_time_is_given(root: Path) -> None:
    """Accept the running year from the public command and refuse the year after it.

    Parameters
    ----------
    root : Path
        Complete actual-source fixture.
    """
    year = datetime.now(UTC).year
    _write_end_year(root / "README.md", year, year)
    assert invoke(root).returncode == 0
    _write_end_year(root / "README.md", year + 1, year + 1)
    assert invoke(root).returncode == 2


def uncited_licences(text: str) -> list[str]:
    """Return the first path of each entry whose other licence lacks its reason or its decision.

    Parameters
    ----------
    text : str
        Content of ``REUSE.toml``.

    Returns
    -------
    list[str]
        Paths of the entries that a reader cannot trace to a reason.
    """
    found = []
    pieces = text.split("[[annotations]]\n")
    for before, entry in itertools.pairwise(pieces):
        table = tomllib.loads(entry)
        if table["SPDX-License-Identifier"] == "AGPL-3.0-or-later":
            continue
        reason = before.rpartition("\n\n")[2]
        own = "Miroslav Šotek" in table["SPDX-FileCopyrightText"]
        cited = re.search(r"^# Decision record: sha256:[0-9a-f]{64}$", reason, re.M)
        if not reason.startswith("# ") or (own and not cited):
            found.append(table["path"][0])
    return found


def test_every_other_licence_gives_its_reason_and_the_decision_of_the_owner() -> None:
    """An entry of the owner cites a recorded decision, one of somebody else only says why."""
    text = (SOURCE / "REUSE.toml").read_text(encoding="utf-8")
    assert uncited_licences(text) == []
    without = re.sub(r"^# Decision record: .*\n", "", text, flags=re.M)
    owned = uncited_licences(without)
    assert "docs/assets/brand/**" in owned
    bare = uncited_licences(re.sub(r"^#.*\n", "", text, flags=re.M))
    assert bare == owned
