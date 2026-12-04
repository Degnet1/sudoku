"""
Role A: file input tests (equivalence classes and boundary values, Lecture 7).

Test IDs FI-01 to FI-11 and classes EC1-EC11 match "Test design: file input" in the
requirements doc. For rows and for digits per row the valid range is 9..9, so the six
boundary names collapse to three values: BLB = BUB = 8, LB = UB = 9, ALB = AUB = 10.

Tests for known open incidents are marked xfail(strict=True): the test states the
behaviour we expect, it fails today because of the incident, and it will turn red
("XPASS") once the incident is fixed, reminding us to remove the marker.
"""
import pytest

from functional_helpers import (
    VALID_PUZZLE,
    is_correct_solution,
    keeps_givens,
    parse_grid,
    read_puzzle,
    rejected_clearly,
    run_cli,
    write_puzzle,
)

INC07 = "INC-07: invalid file is rejected, but with a raw traceback"


def solve_file(path):
    return run_cli("-a", "solve", "-f", path, "-p", "1")


def test_fi01_valid_9x9_is_solved(tmp_path):
    """FI-01 | EC2, EC4, EC10, LB/UB | R1, R2, R3, R9, R10"""
    path = write_puzzle(tmp_path, VALID_PUZZLE)
    result = solve_file(path)
    assert result.returncode == 0
    grid, _ = parse_grid(result.stdout)
    assert is_correct_solution(grid)
    assert keeps_givens(read_puzzle(path), grid)


@pytest.mark.xfail(strict=True, reason=INC07)
def test_fi02_8_rows_rejected_clearly(tmp_path):
    """FI-02 | EC1, BLB/BUB | R1, R13"""
    path = write_puzzle(tmp_path, VALID_PUZZLE[:8])
    assert rejected_clearly(solve_file(path))


@pytest.mark.xfail(strict=True, reason=INC07)
def test_fi03_10_rows_rejected_clearly(tmp_path):
    """FI-03 | EC3, ALB/AUB | R1, R13"""
    path = write_puzzle(tmp_path, VALID_PUZZLE + ["000000000"])
    assert rejected_clearly(solve_file(path))


@pytest.mark.xfail(strict=True, reason=INC07)
def test_fi04_empty_file_rejected_clearly(tmp_path):
    """FI-04 | EC1 extreme (0 rows) | R1, R13"""
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")
    assert rejected_clearly(solve_file(str(path)))


@pytest.mark.xfail(strict=True, reason=INC07)
def test_fi05_row_of_8_digits_rejected_clearly(tmp_path):
    """FI-05 | EC9, BLB/BUB | R2, R13"""
    lines = [VALID_PUZZLE[0][:8]] + VALID_PUZZLE[1:]
    assert rejected_clearly(solve_file(write_puzzle(tmp_path, lines)))


@pytest.mark.xfail(strict=True, reason=INC07)
def test_fi06_row_of_10_digits_rejected_clearly(tmp_path):
    """FI-06 | EC11, ALB/AUB | R2, R13"""
    lines = [VALID_PUZZLE[0] + "0"] + VALID_PUZZLE[1:]
    assert rejected_clearly(solve_file(write_puzzle(tmp_path, lines)))


@pytest.mark.xfail(strict=True, reason=INC07)
def test_fi07_letter_rejected_clearly(tmp_path):
    """FI-07 | EC5 | R3, R13"""
    lines = ["a" + VALID_PUZZLE[0][1:]] + VALID_PUZZLE[1:]
    assert rejected_clearly(solve_file(write_puzzle(tmp_path, lines)))


@pytest.mark.xfail(strict=True, reason="INC-06: valid puzzle written with spaces is rejected")
def test_fi08_spaces_between_digits_accepted(tmp_path):
    """FI-08 | EC6 | R4, R9, R10"""
    lines = [" ".join(line) for line in VALID_PUZZLE]
    path = write_puzzle(tmp_path, lines)
    result = solve_file(path)
    assert result.returncode == 0
    grid, _ = parse_grid(result.stdout)
    assert is_correct_solution(grid)
    assert keeps_givens(read_puzzle(path), grid)


@pytest.mark.xfail(strict=True, reason=INC07)
def test_fi09_symbol_dot_rejected_clearly(tmp_path):
    """FI-09 | EC7 ('.' as many Sudoku sites write an empty cell) | R3, R13"""
    lines = ["." + VALID_PUZZLE[0][1:]] + VALID_PUZZLE[1:]
    assert rejected_clearly(solve_file(write_puzzle(tmp_path, lines)))


@pytest.mark.xfail(strict=True, reason=INC07)
def test_fi10_blank_line_in_middle_rejected_clearly(tmp_path):
    """FI-10 | EC8 inside the grid | R1, R13"""
    lines = VALID_PUZZLE[:4] + [""] + VALID_PUZZLE[4:]
    assert rejected_clearly(solve_file(write_puzzle(tmp_path, lines)))


@pytest.mark.xfail(strict=True, reason="INC-09 (candidate): trailing blank line makes a valid puzzle fail")
def test_fi11_trailing_blank_line_accepted(tmp_path):
    """FI-11 | EC8 at the end of the file | R1, R9"""
    path = write_puzzle(tmp_path, VALID_PUZZLE + [""])
    result = solve_file(path)
    assert result.returncode == 0
    grid, _ = parse_grid(result.stdout)
    assert is_correct_solution(grid)
