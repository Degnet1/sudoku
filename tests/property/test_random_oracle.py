"""
Role C: random testing with an automated oracle (Lectures 7 and 10).

Hypothesis is the tool: it generates many random inputs and, when a check fails,
shrinks the input to the smallest example that still fails. The oracle
(property_oracle.py) checks postconditions and invariants, so no expected answers
need to be stored.

P1-P3 should hold. P4 and P5 are expected to fail because of known incidents and are
marked xfail(strict=True): Hypothesis finds the counterexample on its own.
"""
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from property_oracle import (
    HIDDEN_PER_ROW,
    LEVELS,
    count_solutions,
    generate,
    givens_obey_rules,
    is_correct_solution,
    keeps_givens,
    solve,
)

SEEDS = st.integers(min_value=0, max_value=10**6)
COMMON = dict(deadline=None, suppress_health_check=[HealthCheck.too_slow])


# --- P1: generated puzzles have the right shape and content ---------------------

@settings(max_examples=60, **COMMON)
@given(seed=SEEDS, level=st.sampled_from(LEVELS))
def test_p1_generated_puzzle_is_well_formed(seed, level):
    """P1 | R14, R17 | 9x9, digits 0-9, hidden cells per row match the level,
    and the given numbers obey the Sudoku rules."""
    grid = generate(level, seed)
    assert len(grid) == 9 and all(len(row) == 9 for row in grid)
    assert all(0 <= v <= 9 for row in grid for v in row)
    assert all(row.count(0) in HIDDEN_PER_ROW[level] for row in grid)
    assert givens_obey_rules(grid)


# --- P2: generated easy/medium puzzles are solved correctly ---------------------

@settings(max_examples=40, **COMMON)
@given(seed=SEEDS, level=st.sampled_from(("easy", "medium")))
def test_p2_generated_puzzle_is_solved_correctly(seed, level):
    """P2 | R9, R10, R15 | the solver's answer obeys the rules and keeps the givens.
    Hard puzzles are left out: some make the solver give up (INC-10)."""
    puzzle = generate(level, seed)
    tries, solution = solve(puzzle)
    assert isinstance(tries, int)
    assert is_correct_solution(solution)
    assert keeps_givens(puzzle, solution)


# --- P3: random valid puzzles are solved correctly ------------------------------

BASE = [[(r * 3 + r // 3 + c) % 9 + 1 for c in range(9)] for r in range(9)]


@st.composite
def valid_puzzles(draw):
    """A random valid puzzle: shuffle a solved grid in ways that keep it valid
    (relabel digits, swap rows inside a band, swap whole bands), then hide cells."""
    digits = draw(st.permutations(range(1, 10)))
    bands = draw(st.permutations([0, 1, 2]))
    rows = [b * 3 + i for b in bands for i in draw(st.permutations([0, 1, 2]))]
    solved = [[digits[BASE[r][c] - 1] for c in range(9)] for r in rows]
    hidden = draw(st.sets(st.integers(0, 80), max_size=45))
    puzzle = [[0 if r * 9 + c in hidden else solved[r][c] for c in range(9)] for r in range(9)]
    return puzzle


@settings(max_examples=50, **COMMON)
@given(puzzle=valid_puzzles())
def test_p3_random_valid_puzzle_is_solved_correctly(puzzle):
    """P3 | R9, R10 | up to 45 hidden cells."""
    tries, solution = solve(puzzle)
    assert isinstance(tries, int)
    assert is_correct_solution(solution)
    assert keeps_givens(puzzle, solution)


# --- P4: a claimed solution is always correct (finds INC-03) -------------------

@pytest.mark.xfail(strict=True, reason="INC-03: rule-breaking full grids are 'solved' as they are")
@settings(max_examples=50, **COMMON)
@given(grid=st.lists(st.lists(st.integers(1, 9), min_size=9, max_size=9), min_size=9, max_size=9))
def test_p4_claimed_solution_is_always_correct(grid):
    """P4 | R5, R9 | for any filled-in grid: if the solver reports success,
    the grid it prints must be a correct solution. Hypothesis shrinks the
    counterexample towards a grid of only 1s, which is INC-03."""
    tries, solution = solve(grid)
    if isinstance(tries, int):
        assert is_correct_solution(solution)


# --- P5: every generated puzzle has exactly one solution (finds INC-11) --------

@pytest.mark.xfail(strict=True, reason="INC-11: generated puzzles can have more than one solution")
@settings(max_examples=30, **COMMON)
@given(seed=SEEDS, level=st.sampled_from(LEVELS))
def test_p5_generated_puzzle_has_unique_solution(seed, level):
    """P5 | R16 | counted with our own independent solver."""
    assert count_solutions(generate(level, seed)) == 1
