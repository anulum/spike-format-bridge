# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SPIKE-FORMAT-BRIDGE — actual finite tool execution tests

"""Exercise actual child completion, input, output and configuration boundaries."""

import asyncio
import gc
import os
import sys
import time
from pathlib import Path

import pytest

from bridge_validation.execution import run_tool
from bridge_validation.report import Refusal
from tests.native_process import CHILD_SECONDS


def test_real_exit_stdout_and_stderr(tmp_path: Path) -> None:
    """Preserve a completed interpreter's actual nonzero exit and both streams."""
    result = run_tool(
        [sys.executable, "-c", 'import sys; print("out"); sys.stderr.write("err"); sys.exit(7)'],
        root=tmp_path,
        timeout=CHILD_SECONDS,
    )
    assert result.returncode == 7
    assert result.stdout == b"out\n"
    assert result.stderr == b"err"


def test_literal_input_is_not_shell_interpreted(tmp_path: Path) -> None:
    """Pass received bytes through actual standard input without shell expansion."""
    payload = b"$(not-a-command)\x00finite input\n"
    result = run_tool(
        [sys.executable, "-c", "import sys; sys.stdout.buffer.write(sys.stdin.buffer.read())"],
        root=tmp_path,
        timeout=CHILD_SECONDS,
        payload=payload,
    )
    assert result.returncode == 0
    assert result.stdout == payload


@pytest.mark.parametrize(
    ("arguments", "timeout", "maximum"),
    [
        ([], 1, 100),
        (["relative"], 1, 100),
        ([sys.executable], 0, 100),
        ([sys.executable], 301, 100),
        ([sys.executable], 1, 0),
        ([sys.executable], 1, 8_388_609),
    ],
)
def test_invalid_execution_configuration(
    tmp_path: Path, arguments: list[str], timeout: float, maximum: int
) -> None:
    """Refuse invalid tools or unbounded execution configuration before launch."""
    with pytest.raises(Refusal) as caught:
        run_tool(arguments, root=tmp_path, timeout=timeout, maximum_output=maximum)
    assert caught.value.finding.code == "tool.configuration"


def test_missing_real_executable(tmp_path: Path) -> None:
    """Keep an unavailable executable as a safe authored unavailable result."""
    with pytest.raises(Refusal) as caught:
        run_tool([str(tmp_path / "absent-executable")], root=tmp_path, timeout=CHILD_SECONDS)
    assert caught.value.finding.code == "tool.unavailable"
    assert caught.value.finding.exit_code == 3


def test_completed_output_acceptance_limit(tmp_path: Path) -> None:
    """Reject ordinary completed version output when it exceeds a configured limit."""
    with pytest.raises(Refusal) as caught:
        run_tool(
            [sys.executable, "--version"], root=tmp_path, timeout=CHILD_SECONDS, maximum_output=1
        )
    assert caught.value.finding.code == "tool.output"


def test_existing_event_loop_requires_separate_context(tmp_path: Path) -> None:
    """Refuse synchronous nesting inside a real active event loop before launch."""

    async def invoke() -> None:
        """Call the public synchronous API from a real existing loop."""
        with pytest.raises(Refusal) as caught:
            run_tool([sys.executable, "--version"], root=tmp_path, timeout=CHILD_SECONDS)
        assert caught.value.finding.code == "tool.context"

    asyncio.run(invoke())


def test_a_child_stopped_at_its_deadline_leaves_no_pipe_open(tmp_path: Path) -> None:
    """Close both pipes of a child that still writes when its time ends.

    A pipe that nobody reads to its end would stay open until the garbage collector finds it.
    The child writes only in the last tenth of a second, because the runner holds all it writes.
    """
    started = tmp_path / "started"
    program = (
        "import pathlib, sys, time\n"
        "pathlib.Path(sys.argv[1]).touch()\n"
        "time.sleep(max(0, float(sys.argv[2]) - 0.1 - time.monotonic()))\n"
        "while True:\n"
        "    sys.stdout.write('x' * 65_536)\n"
        "    sys.stderr.write('x' * 65_536)\n"
    )
    command = [sys.executable, "-I", "-c", program, str(started)]
    before = os.listdir("/proc/self/fd")
    gc.disable()
    try:
        for _ in range(3):
            with pytest.raises(Refusal) as caught:
                run_tool([*command, str(time.monotonic() + 2)], root=tmp_path, timeout=2)
            assert caught.value.finding.code == "tool.unavailable"
        after = os.listdir("/proc/self/fd")
    finally:
        gc.enable()
    assert started.exists()
    assert after == before
