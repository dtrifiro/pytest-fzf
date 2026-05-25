from unittest.mock import patch


def test_fzf_bat_preview_auto_enables_fzf(pytester):
    pytester.makepyfile(
        test_file="""
        def test_pass():
            pass
        def test_fail():
            assert False
        """,
    )

    # Mock iterfzf to return only test_pass
    # The input to iterfzf is map(fzf_format, items)
    # fzf_format returns f"{line_no:4d} │ {test.nodeid}"
    # So we should return something that split() will give nodeid at index 2
    with patch("pytest_fzf.main.iterfzf") as mock_fzf:
        mock_fzf.return_value = ["   1 │ test_file.py::test_pass"]

        result = pytester.runpytest("--fzf-bat-preview")

        # Check that one test passed and none failed (since test_fail was deselected)
        result.stdout.fnmatch_lines([
            "* 1 passed, 1 deselected *",
        ])

        assert mock_fzf.called


def test_fzf_option_still_works(pytester):
    pytester.makepyfile(
        test_file="""
        def test_pass():
            pass
        """,
    )

    with patch("pytest_fzf.main.iterfzf") as mock_fzf:
        mock_fzf.return_value = ["   1 │ test_file.py::test_pass"]

        result = pytester.runpytest("--fzf")

        result.stdout.fnmatch_lines([
            "* 1 passed *",
        ])
        assert mock_fzf.called


def test_neither_option_does_nothing(pytester):
    pytester.makepyfile(
        test_file="""
        def test_pass():
            pass
        """,
    )

    with patch("pytest_fzf.main.iterfzf") as mock_fzf:
        result = pytester.runpytest()

        result.stdout.fnmatch_lines([
            "* 1 passed *",
        ])
        assert not mock_fzf.called


def test_query_passed_with_bat_preview(pytester):
    pytester.makepyfile(
        test_file="""
        def test_pass():
            pass
        """,
    )

    with patch("pytest_fzf.main.iterfzf") as mock_fzf:
        mock_fzf.return_value = ["   1 │ test_file.py::test_pass"]

        pytester.runpytest("--fzf", "my_query", "--fzf-bat-preview")

        # Check the query argument passed to iterfzf
        assert mock_fzf.call_args.kwargs["query"] == "my_query"


def test_fzf_bat_preview_fallback_when_bat_unavailable(pytester):
    pytester.makepyfile(
        test_file="""
        def test_pass():
            pass
        """,
    )

    with patch("pytest_fzf.main.iterfzf") as mock_fzf, \
            patch("pytest_fzf.main.BAT_AVAILABLE", new=False):
        mock_fzf.return_value = ["   1 │ test_file.py::test_pass"]

        result = pytester.runpytest("--fzf-bat-preview")

        result.stdout.fnmatch_lines([
            "*UserWarning: bat is not installed or not in PATH*",
            "* 1 passed*",
        ])
        assert mock_fzf.called
        assert "pytest-fzf-preview" in mock_fzf.call_args.kwargs["preview"]
