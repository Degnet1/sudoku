"""
Role A: solver behaviour tests (cause-effect graph / decision table, Lecture 7).

Causes: C1 the givens obey the Sudoku rules, C2 at least one solution exists,
        C3 the grid has empty cells.
Effects: E1 prints a correct solution, E2 says clearly there is no solution,
         E3 rejects the puzzle as invalid.

| Rule | C1  | C2  | C3  | Expected |
| D1   | No  | -   | -   | E3       |
| D2   | Yes | No  | Yes | E2       |
| D3   | Yes | Yes | Yes | E1       |
| D4   | Yes | Yes | No  | E1 (same grid back) |

C1 = Yes, C2 = No, C3 = No is impossible: a full grid that obeys the rules is its own
solution. The slow D1 variant (two 5s in an empty grid: 30 s, then TooManyTries) is
INC-04 evidence but is kept out of this suite because of its run time.
"""
import pytest

from functional_helpers import (
    FILES,
    VALID_PUZZLE,
    is_correct_solution,
    keeps_givens,
    parse_grid,
    read_puzzle,
    rejected_clearly,
    run_cli,
    write_puzzle,
)


def solve_file(path):
    return run_cli("-a", "solve", "-f", str(path), "-p", "1")


# --- D1: givens break the rules -> expected E3 (rejected) -----------------------

@pytest.mark.xfail(strict=True, reason="INC-03: grid of only 1s is reported as solved")
def test_d1a_grid_of_ones_rejected(tmp_path):
    """D1-a | C1 = No, no empty cells | R5, R13"""
    path = write_puzzle(tmp_path, ["111111111"] * 9)
    assert rejected_clearly(solve_file(path))


@pytest.mark.xfail(strict=True, reason="INC-04: rule-breaking givens are not rejected")
def test_d1b_two_fives_in_a_row_rejected(tmp_path):
    """D1-b | C1 = No, many givens (fails fast with 'None tries') | R5, R13"""
    lines = ["5" + VALID_PUZZLE[0][1:]] + VALID_PUZZLE[1:]  # row 1 becomes 500500640
    assert rejected_clearly(solve_file(write_puzzle(tmp_path, lines)))


# --- D2: valid givens, no solution -> expected E2 (says so clearly) ------------

@pytest.mark.xfail(strict=True, reason="INC-05: unsolvable puzzle prints 'None tries', no message")
def test_d2_unsolvable_says_no_solution(tmp_path):
    """D2 | C1 = Yes, C2 = No | R11
    Row 1 holds 1-8, so its last cell must be 9, but row 2 has a 9 in that column."""
    lines = ["123456780", "000000009"] + ["000000000"] * 7
    result = solve_file(write_puzzle(tmp_path, lines))
    assert "no solution" in (result.stdout + result.stderr).lower()


# --- D3: valid, solvable, empty cells -> expected E1 (correct solution) --------

@pytest.mark.parametrize(
    "puzzle_file",
    ["sudoku_easy.txt", "sudoku_hard.txt", "sudoku_worlds_hardest.txt"],
)
def test_d3_valid_puzzle_solved_correctly(puzzle_file):
    """D3 | C1 = Yes, C2 = Yes, C3 = Yes | R9, R10, R12
    The world's hardest puzzle has exactly one solution, so a correct grid that keeps
    the givens is the README's solution (R12)."""
    path = FILES / puzzle_file
    result = solve_file(path)
    assert result.returncode == 0
    grid, _ = parse_grid(result.stdout)
    assert is_correct_solution(grid)
    assert keeps_givens(read_puzzle(path), grid)


# --- D4: valid, already solved -> expected E1 (the same grid back) -------------

def test_d4_already_solved_grid_returned_unchanged(tmp_path):
    """D4 | C1 = Yes, C2 = Yes, C3 = No (boundary: zero empty cells) | R9, R10"""
    solved = [
        "".join(str((r * 3 + r // 3 + c) % 9 + 1) for c in range(9)) for r in range(9)
    ]
    path = write_puzzle(tmp_path, solved)
    result = solve_file(path)
    assert result.returncode == 0
    grid, _ = parse_grid(result.stdout)
    assert grid == read_puzzle(path)
    assert is_correct_solution(grid)
