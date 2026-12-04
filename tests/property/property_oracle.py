"""
Role C: the automated oracle and small helpers for random testing.

The oracle decides whether a result is right without knowing the answer in advance:
a solved grid is correct when every row, column and 3x3 box holds 1-9 exactly once
and the given numbers are unchanged.

count_solutions() is our own independent backtracking solver. It is deliberately
separate from the program's solver, so the program is never used to mark its own work.
"""
import ast
import io
import random
from contextlib import redirect_stdout

from sudoku import generator, solver

LEVELS = ("easy", "medium", "hard")
HIDDEN_PER_ROW = {"easy": range(3, 4), "medium": range(4, 6), "hard": range(5, 9)}


def _units(grid):
    rows = [list(r) for r in grid]
    cols = [[grid[r][c] for r in range(9)] for c in range(9)]
    boxes = [
        [grid[r][c] for r in range(br, br + 3) for c in range(bc, bc + 3)]
        for br in (0, 3, 6)
        for bc in (0, 3, 6)
    ]
    return rows + cols + boxes


def is_correct_solution(grid):
    """Postcondition R9: 9x9 and every row, column and box holds 1-9 exactly once."""
    if len(grid) != 9 or any(len(r) != 9 for r in grid):
        return False
    return all(sorted(unit) == list(range(1, 10)) for unit in _units(grid))


def keeps_givens(puzzle, solution):
    """Postcondition R10: every non-zero number of the puzzle is unchanged."""
    return all(
        puzzle[r][c] == 0 or puzzle[r][c] == solution[r][c]
        for r in range(9)
        for c in range(9)
    )


def givens_obey_rules(grid):
    """Precondition R5 / postcondition R17: no non-zero digit repeats in a unit."""
    return all(
        len([v for v in u if v]) == len({v for v in u if v}) for u in _units(grid)
    )


def count_solutions(grid, limit=2):
    """Count solutions of a puzzle, stopping at `limit` (2 is enough for uniqueness)."""
    g = [row[:] for row in grid]
    found = 0

    def candidates(r, c):
        used = set(g[r]) | {g[i][c] for i in range(9)}
        br, bc = r // 3 * 3, c // 3 * 3
        used |= {g[i][j] for i in range(br, br + 3) for j in range(bc, bc + 3)}
        return [v for v in range(1, 10) if v not in used]

    def search():
        nonlocal found
        best = None
        for r in range(9):
            for c in range(9):
                if g[r][c] == 0:
                    cands = candidates(r, c)
                    if best is None or len(cands) < len(best[2]):
                        best = (r, c, cands)
        if best is None:
            found += 1
            return
        r, c, cands = best
        for v in cands:
            g[r][c] = v
            search()
            g[r][c] = 0
            if found >= limit:
                return

    search()
    return found


def generate(level, seed):
    """Generate one puzzle with a fixed seed; return it as a list of 9 lists."""
    random.seed(seed)
    buf = io.StringIO()
    with redirect_stdout(buf):
        generator.sudoku_generator(prettify=False, level=level)
    return [ast.literal_eval(line) for line in buf.getvalue().splitlines()]


def solve(grid):
    """Run the program's solver. Returns (tries, printed grid or None)."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        tries = solver.Solver().solve_sudoku(False, [row[:] for row in grid])
    lines = buf.getvalue().splitlines()
    return tries, ([ast.literal_eval(line) for line in lines] if lines else None)
