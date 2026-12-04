"""
Shared helpers for the Role A functional (black-box) tests.

Every test runs the program the way a user does, `python -m sudoku.sudoku_game ...`
from the project root, and judges only what it prints and its exit code. No test
looks inside the code: that is what makes these tests black-box.

The oracle (how we decide a result is right) is the one in CLAUDE.md: a solved grid
is correct when every row, column and 3x3 box holds 1-9 exactly once and the given
numbers are unchanged. It needs no stored answer.
"""
import ast
import os
import subprocess
import sys
from pathlib import Path

# Paths are built from this file's own location, not the current folder, so the
# tests work wherever pytest is started from (we do not want to repeat INC-02).
PROJECT_ROOT = Path(__file__).resolve().parents[2]
FILES = PROJECT_ROOT / "files"

# A valid puzzle (files/sudoku_easy.txt), used as the base for file-input tests.
VALID_PUZZLE = [
    "000500640",
    "009630018",
    "061409200",
    "000001803",
    "700305001",
    "203900000",
    "002806450",
    "670054300",
    "054003000",
]

HIDDEN_PER_ROW = {"easy": range(3, 4), "medium": range(4, 6), "hard": range(5, 9)}


def run_cli(*args, timeout=120):
    """Run the program with the given command-line arguments, from the project root."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "sudoku.sudoku_game", *args],
        cwd=PROJECT_ROOT,
        capture_output=True,
        env=env,
        timeout=timeout,
    )
    result.stdout = result.stdout.decode("utf-8", errors="replace")
    result.stderr = result.stderr.decode("utf-8", errors="replace")
    return result


def write_puzzle(folder, lines, name="puzzle.txt"):
    """Write puzzle lines to a temporary file and return its path as text."""
    path = Path(folder) / name
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


def read_puzzle(path):
    """Read a 9x9 puzzle file into a list of 9 lists of ints."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [[int(ch) for ch in line.replace(" ", "")] for line in lines if line.strip()]


def parse_grid(stdout):
    """
    Read the grid the program printed. Returns (rows, style):
    style "spaced" for `1 2 3 ...` (prettify on) or "list" for `[1, 2, 3, ...]` (prettify off).
    """
    lines = [l for l in stdout.splitlines() if l.strip() and not l.startswith("Finished")]
    if lines and lines[0].startswith("["):
        return [ast.literal_eval(l) for l in lines], "list"
    return [[int(x) for x in l.split()] for l in lines], "spaced"


def _units(grid):
    """All 27 units of a grid: 9 rows, 9 columns, 9 boxes."""
    rows = [list(r) for r in grid]
    cols = [[grid[r][c] for r in range(9)] for c in range(9)]
    boxes = [
        [grid[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)]
        for br in (0, 3, 6)
        for bc in (0, 3, 6)
    ]
    return rows + cols + boxes


def is_correct_solution(grid):
    """R9: 9x9, and every row, column and box holds 1-9 exactly once."""
    if len(grid) != 9 or any(len(r) != 9 for r in grid):
        return False
    return all(sorted(unit) == list(range(1, 10)) for unit in _units(grid))


def keeps_givens(puzzle, solution):
    """R10: every non-zero number of the puzzle is unchanged in the solution."""
    return all(
        puzzle[r][c] == 0 or puzzle[r][c] == solution[r][c]
        for r in range(9)
        for c in range(9)
    )


def givens_obey_rules(grid):
    """R5 / R17: no non-zero digit repeats in any row, column or box."""
    for unit in _units(grid):
        given = [v for v in unit if v != 0]
        if len(given) != len(set(given)):
            return False
    return True


def rejected_clearly(result):
    """R13: the program stops with an error code and shows no Python traceback."""
    return result.returncode != 0 and "Traceback" not in result.stdout + result.stderr
