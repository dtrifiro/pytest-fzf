import pytest


def test_help_message(testdir):
    result = testdir.runpytest(
        "--help",
    )
    # fnmatch_lines does an assertion internally
    result.stdout.fnmatch_lines(
        [
            "Test selection using fzf:",
            "*--fzf*Select tests to be run using fzf. Optional args provide",
            "*initial query",
        ],
    )


@pytest.mark.parametrize("mode", ["load", "loadgroup"])
def test_xdist_prompts_once_and_runs_only_the_selected_tests(pytester, mode):
    pytester.makeconftest(
        """
import os
from pathlib import Path

from pytest_fzf import main


def select(items, **kwargs):
    process = os.environ.get("PYTEST_XDIST_WORKER", "controller")
    Path("selected-" + process).touch()
    collected = list(items)
    assert len(collected) == 3
    return [item for item in collected if "test_selected" in item]


main.iterfzf = select
""",
    )
    pytester.makepyfile(
        """
import pytest


@pytest.mark.xdist_group("same worker")
def test_selected_one():
    pass


def test_selected_two():
    pass


def test_deselected():
    assert False
""",
    )
    result = pytester.runpytest_subprocess("-n", "2", "--dist", mode, "--fzf")
    result.assert_outcomes(passed=2)
    assert sorted(path.name for path in pytester.path.glob("selected-*")) == [
        "selected-controller",
    ]
