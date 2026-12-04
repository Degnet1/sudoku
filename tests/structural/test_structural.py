"""
Role B: structural (white-box) tests.

Each test targets lines or branches that the baseline coverage run (82% branch
coverage, baseline/06_baseline_coverage.txt) never executed. The target is named in
each docstring as `module.py:line`. Line numbers refer to upstream commit d1b37f1.

Why these tests call the code directly: Role A's tests start the program as a separate
process, which the coverage tool cannot see. To measure which lines run, the code must
run inside the pytest process.

Techniques (Lectures 6 and 9): statement and branch coverage, monkeypatching limits so
rare branches are reached in milliseconds, fixed random seeds for repeatable runs.
"""
import random
import runpy
import sys
from pathlib import Path

import pytest

from sudoku import generator, grid, printer, solver, sudoku_game
from sudoku.exceptions import CustomException

FILES = Path(__file__).resolve().parents[2] / "files"


def read_grid(path):
    return [[int(ch) for ch in line] for line in Path(path).read_text().split()]


def write_lines(folder, lines):
    path = Path(folder) / "puzzle.txt"
    path.write_text("\n".join(lines) + "\n")
    return str(path)


def set_argv(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["sudoku_game.py", *args])


# --- sudoku_game.py: command line and main() (baseline 47%) --------------------

def test_main_solve_with_prettify_true(monkeypatch, capsys):
    """Targets sudoku_game.py:71-113 (args_handler, '-p' true branch at 108-111)
    and :120-135 (main, SOLVE branch)."""
    set_argv(monkeypatch, "-a", "solve", "-f", str(FILES / "sudoku_easy.txt"), "-p", "1")
    sudoku_game.main()
    out = capsys.readouterr().out
    assert "Finished in" in out
    assert out.splitlines()[0][0].isdigit()  # prettified: "1 2 3 ..."


def test_main_generate_with_prettify_false(monkeypatch, capsys):
    """Targets sudoku_game.py:108-109 ('-p' false branch), main GENERATE branch,
    and printer.py:16 (the non-prettified print)."""
    random.seed(1)
    set_argv(monkeypatch, "-a", "generate", "-l", "medium", "-p", "false")
    sudoku_game.main()
    out = capsys.readouterr().out
    assert out.splitlines()[0].startswith("[")  # not prettified: "[1, 2, ...]"
    assert "Finished in" in out


def test_script_entry_point(monkeypatch, capsys):
    """Targets sudoku_game.py:139, the `if __name__ == "__main__": main()` line,
    which only runs when the file is started as a script."""
    random.seed(2)
    set_argv(monkeypatch, "-a", "generate")
    monkeypatch.delitem(sys.modules, "sudoku.sudoku_game", raising=False)
    runpy.run_module("sudoku.sudoku_game", run_name="__main__")
    assert "Finished in" in capsys.readouterr().out


def test_invalid_character_raises_invalid_grid_item(tmp_path):
    """Targets sudoku_game.py:38-39, the except ValueError path of _validate_row."""
    path = write_lines(tmp_path, ["a00500640"] + ["000000000"] * 8)
    with pytest.raises(CustomException, match="InvalidGridItem"):
        sudoku_game.run_sudoku_solver(path, False)


def test_wrong_shape_raises_invalid_grid_shape(tmp_path):
    """Targets sudoku_game.py:47, the raise in _validate_grid_shape."""
    path = write_lines(tmp_path, ["000000000"] * 8)
    with pytest.raises(CustomException, match="InvalidGridShape"):
        sudoku_game.run_sudoku_solver(path, False)


# --- solver.py: the two exits that normal puzzles never take -------------------

def test_solver_too_many_tries(monkeypatch):
    """Targets solver.py:123. The hard puzzle needs 620 tries; lowering the limit
    to 10 reaches the TooManyTries branch instantly instead of after 1,000,000."""
    monkeypatch.setattr(solver, "MAX_ATTEMPTS", 10)
    with pytest.raises(CustomException, match="TooManyTries"):
        solver.Solver().solve_sudoku(False, read_grid(FILES / "sudoku_hard.txt"))


def test_solver_returns_none_when_no_solution():
    """Targets solver.py:136 (queue empties, return None): the INC-05 puzzle.
    Row 1 holds 1-8, its last cell must be 9, but row 2 has a 9 in that column."""
    unsolvable = [[1, 2, 3, 4, 5, 6, 7, 8, 0], [0] * 8 + [9]] + [[0] * 9 for _ in range(7)]
    assert solver.Solver().solve_sudoku(False, unsolvable) is None


# --- generator.py ---------------------------------------------------------------

def test_generator_too_many_tries(monkeypatch):
    """Targets generator.py:121. With the limit at 0 the first loop already exceeds it."""
    monkeypatch.setattr(generator, "MAX_ATTEMPTS", 0)
    with pytest.raises(CustomException, match="TooManyTries"):
        generator.sudoku_generator(prettify=False, level="easy")


# --- printer.py: both outcomes of the prettify decision ------------------------

@pytest.mark.parametrize("prettify, expected", [(True, "1 2 3\n"), (False, "[1, 2, 3]\n")])
def test_printer_both_branches(capsys, prettify, expected):
    """Targets printer.py:13-16, both outcomes of `if prettify is True`."""
    printer.pretty_printer(prettify, [1, 2, 3])
    assert capsys.readouterr().out == expected


# --- grid.py: the defensive branch ----------------------------------------------

def test_grid_first_index_error_only_reachable_directly():
    """Targets grid.py:80-83, the first `except IndexError`.
    Through the program this branch is unreachable: the generator skips rows 0, 3, 6,
    and for every other row the first related row (1->0, 2->0, 4->3, ...) is already
    built; the solver always has all 9 rows. Only a direct call with an incomplete
    grid reaches it. In the report this is an unsatisfiable obligation for
    program-level tests, and the code comment on it is out of date."""
    assert grid.get_square_from_position([], row_index=1, col_index=0) == set()
