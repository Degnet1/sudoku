"""
Role A: command-line tests (category-partition + pairwise, Lecture 8).

Value classes:
  -a  solve, generate
  -l  easy, medium, hard, not given (default easy)
  -p  true-ish (1, T, True), false-ish (0, F, False), not given (default false)
  -f  valid file (files/sudoku_hard.txt), not given (default files/sudoku_easy.txt)

All combinations would be 2 x 4 x 3 x 2 = 48 tests. The 12 rows below cover every
pair of values (44 pairs) at least once; 12 is the minimum because -l x -p alone has
12 pairs. Invalid values are [error] choices: tested once each, on their own.

-p true prints rows as `1 2 3 ...`; -p false prints them as a Python list `[1, 2, ...]`.
"""
import pytest

from functional_helpers import (
    FILES,
    HIDDEN_PER_ROW,
    givens_obey_rules,
    is_correct_solution,
    keeps_givens,
    parse_grid,
    read_puzzle,
    rejected_clearly,
    run_cli,
)

HARD_FILE = "files/sudoku_hard.txt"
TRUE_ISH = {"1", "T", "True"}

# (test id, -a, -l, -p, -f); None means "option not given"
PAIRWISE = [
    ("CLI-01", "solve", "easy", "1", HARD_FILE),
    ("CLI-02", "generate", "easy", "0", None),
    ("CLI-03", "solve", "easy", None, None),
    ("CLI-04", "generate", "medium", "T", None),
    ("CLI-05", "solve", "medium", "F", HARD_FILE),
    ("CLI-06", "generate", "medium", None, HARD_FILE),
    ("CLI-07", "solve", "hard", "True", None),
    ("CLI-08", "generate", "hard", "False", HARD_FILE),
    ("CLI-09", "solve", "hard", None, HARD_FILE),
    ("CLI-10", "generate", None, "1", HARD_FILE),
    ("CLI-11", "solve", None, "0", None),
    ("CLI-12", "generate", None, None, None),
]


@pytest.mark.parametrize(
    "test_id, action, level, prettify, file", PAIRWISE, ids=[row[0] for row in PAIRWISE]
)
def test_cli_pairwise(test_id, action, level, prettify, file):
    """CLI-01..CLI-12 | R6, R7, R8, R9, R10, R14, R17"""
    args = ["-a", action]
    if level is not None:
        args += ["-l", level]
    if prettify is not None:
        args += ["-p", prettify]
    if file is not None:
        args += ["-f", file]

    result = run_cli(*args)
    assert result.returncode == 0, result.stderr
    assert "Finished in" in result.stdout

    grid, style = parse_grid(result.stdout)
    assert style == ("spaced" if prettify in TRUE_ISH else "list")  # R8

    if action == "solve":
        # -l is ignored when solving; -f defaults to files/sudoku_easy.txt
        puzzle = read_puzzle(FILES.parent / (file or "files/sudoku_easy.txt"))
        assert is_correct_solution(grid)  # R9
        assert keeps_givens(puzzle, grid)  # R10
    else:
        # -f is ignored when generating; -l defaults to easy
        hidden = HIDDEN_PER_ROW[level or "easy"]
        assert len(grid) == 9 and all(len(row) == 9 for row in grid)  # R17
        assert all(0 <= v <= 9 for row in grid for v in row)  # R17
        assert all(row.count(0) in hidden for row in grid)  # R14
        assert givens_obey_rules(grid)  # R17


# --- [error] values, each tested once on its own ------------------------------

def test_cli_e1_bad_action_rejected():
    """CLI-E1 | -a banana | R6, R13"""
    assert rejected_clearly(run_cli("-a", "banana"))


def test_cli_e2_missing_action_rejected():
    """CLI-E2 | -a not given | R6, R13"""
    assert rejected_clearly(run_cli("-l", "easy"))


def test_cli_e3_bad_level_rejected():
    """CLI-E3 | -l banana | R7, R13"""
    assert rejected_clearly(run_cli("-a", "generate", "-l", "banana"))


@pytest.mark.xfail(strict=True, reason="INC-08: -p accepts any value and treats it as True")
def test_cli_e4_bad_prettify_rejected():
    """CLI-E4 | -p banana | R8, R13"""
    assert rejected_clearly(run_cli("-a", "generate", "-p", "banana"))


@pytest.mark.xfail(strict=True, reason="INC-07: missing file ends in a FileNotFoundError traceback")
def test_cli_e5_missing_file_rejected():
    """CLI-E5 | -f names a file that does not exist | R13"""
    assert rejected_clearly(run_cli("-a", "solve", "-f", "no_such_file.txt"))
