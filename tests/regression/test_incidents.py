"""
Role C: regression tests, one per open incident (see the incident log in CLAUDE.md).

Each test recreates its incident with the smallest input we know and states the
behaviour we expect once it is fixed. While the incident is open the test fails and is
marked xfail(strict=True). When a fix lands the test passes, strict mode turns that
into a red "XPASS", and we remove the marker: from then on the test guards against the
bug coming back. That is regression testing.

These tests call the code inside the pytest process, so they are quick to re-run after
every fix. INC-11 (puzzles without a unique solution) is guarded by P5 in
tests/property/test_random_oracle.py, which needs the independent solution counter.
"""
import subprocess
import sys
from pathlib import Path

import pytest

from sudoku import solver, sudoku_game
from sudoku.exceptions import CustomException

ROOT = Path(__file__).resolve().parents[2]
EASY = [
    "000500640", "009630018", "061409200", "000001803", "700305001",
    "203900000", "002806450", "670054300", "054003000",
]


def write(folder, lines, end="\n"):
    path = Path(folder) / "puzzle.txt"
    path.write_text("\n".join(lines) + end)
    return str(path)


def set_argv(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["sudoku_game.py", *args])


@pytest.mark.xfail(strict=True, reason="INC-02")
def test_inc02_original_tests_pass_from_project_root():
    """INC-02: the original solve tests should pass wherever pytest is started."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "tests/test_functional_solve.py"],
        cwd=ROOT, capture_output=True,
    )
    assert result.returncode == 0


@pytest.mark.xfail(strict=True, reason="INC-03")
def test_inc03_grid_of_ones_is_rejected(tmp_path):
    """INC-03: a grid of only 1s breaks every rule and must not be 'solved'."""
    with pytest.raises(CustomException):
        sudoku_game.run_sudoku_solver(write(tmp_path, ["111111111"] * 9), False)


@pytest.mark.xfail(strict=True, reason="INC-04 (variant a)")
def test_inc04a_duplicate_given_is_rejected(tmp_path):
    """INC-04a: two 5s in row 1 of the easy puzzle (many givens). Today: None, silently."""
    with pytest.raises(CustomException):
        sudoku_game.run_sudoku_solver(write(tmp_path, ["500500640"] + EASY[1:]), False)


@pytest.mark.xfail(strict=True, reason="INC-04 (variant b)")
def test_inc04b_duplicate_given_is_rejected_before_searching(tmp_path, monkeypatch):
    """INC-04b: two 5s in an otherwise empty grid. Today the search runs to the try
    limit and fails with TooManyTries (30 s at the real limit). The limit is lowered
    here only to keep the test fast: a fix must reject the grid before searching."""
    monkeypatch.setattr(solver, "MAX_ATTEMPTS", 1000)
    with pytest.raises(CustomException) as err:
        sudoku_game.run_sudoku_solver(write(tmp_path, ["550000000"] + ["000000000"] * 8), False)
    assert "TooManyTries" not in str(err.value)


@pytest.mark.xfail(strict=True, reason="INC-05")
def test_inc05_unsolvable_puzzle_says_so(tmp_path, monkeypatch, capsys):
    """INC-05: an unsolvable puzzle must produce a message saying there is no solution."""
    path = write(tmp_path, ["123456780", "000000009"] + ["000000000"] * 7)
    set_argv(monkeypatch, "-a", "solve", "-f", path)
    sudoku_game.main()
    assert "no solution" in capsys.readouterr().out.lower()


@pytest.mark.xfail(strict=True, reason="INC-06")
def test_inc06_spaces_between_digits_are_accepted(tmp_path):
    """INC-06: the same puzzle written with spaces (as the generator prints it)."""
    path = write(tmp_path, [" ".join(line) for line in EASY])
    assert isinstance(sudoku_game.run_sudoku_solver(path, False), int)


@pytest.mark.xfail(strict=True, reason="INC-07")
def test_inc07_invalid_file_exits_cleanly(tmp_path, monkeypatch):
    """INC-07: an invalid file should end the program with a clean exit and message
    (SystemExit with an error code, as argparse does), not an uncaught exception."""
    set_argv(monkeypatch, "-a", "solve", "-f", write(tmp_path, EASY[:8]))
    with pytest.raises(SystemExit) as err:
        sudoku_game.main()
    assert err.value.code != 0


@pytest.mark.xfail(strict=True, reason="INC-08")
def test_inc08_invalid_prettify_value_is_rejected(monkeypatch):
    """INC-08: -p banana should be rejected like -l banana is."""
    set_argv(monkeypatch, "-a", "generate", "-p", "banana")
    with pytest.raises(SystemExit):
        sudoku_game.args_handler()


@pytest.mark.xfail(strict=True, reason="INC-09")
def test_inc09_trailing_blank_line_is_accepted(tmp_path):
    """INC-09: a valid puzzle followed by one blank line at the end of the file."""
    path = write(tmp_path, EASY + [""])
    assert isinstance(sudoku_game.run_sudoku_solver(path, False), int)


@pytest.mark.xfail(strict=True, reason="INC-10 (takes about 20 s: needs the real limit)")
def test_inc10_solver_solves_generated_hard_puzzle():
    """INC-10: a hard puzzle made by the program's own generator (random.seed(38)).
    It has solutions, but the solver gives up after 1,000,000 tries."""
    puzzle = [[int(ch) for ch in row] for row in [
        "601000003", "780000000", "403000001", "064005000", "000000050",
        "070000030", "000700012", "507000000", "000900705",
    ]]
    assert isinstance(solver.Solver().solve_sudoku(False, puzzle), int)
