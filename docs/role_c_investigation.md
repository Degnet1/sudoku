# Role C: regression testing and random testing with an automated oracle

Run on **2026-12-04**, Windows 11, Python 3.14.2, pytest 9.2.0, Hypothesis 6.170.17, upstream code `d1b37f1`
unchanged.

## 1. Regression tests (`tests/regression/test_incidents.py`)

One test per open incident, recreating it with the smallest input we know and stating the behaviour expected
once it is fixed. While the incident is open the test fails and is marked `xfail(strict=True)`. When a fix
lands, strict mode turns the pass into a red "XPASS", the marker is removed, and from then on the test guards
against the bug coming back.

Each xfail was re-run with `--runxfail` to confirm it fails for its own incident, not a mistake in the test:

| Test | Incident | Actual failure today |
|---|---|---|
| `test_inc02_original_tests_pass_from_project_root` | INC-02 | **resolved 2026-12-04: now passes** (before: original solve tests exited with code 1 from the root) |
| `test_inc03_grid_of_ones_is_rejected` | INC-03 | did not raise: the grid of 1s is "solved" |
| `test_inc04a_duplicate_given_is_rejected` | INC-04 | did not raise: returns `None` silently |
| `test_inc04b_duplicate_given_is_rejected_before_searching` | INC-04 | raises only `TooManyTries` after the search |
| `test_inc05_unsolvable_puzzle_says_so` | INC-05 | output is `Finished in … in None tries` |
| `test_inc06_spaces_between_digits_are_accepted` | INC-06 | **resolved 2026-12-04: now passes** (before: `InvalidGridItem … ' '`) |
| `test_inc07_invalid_file_exits_cleanly` | INC-07 | uncaught `CustomException: InvalidGridShape` |
| `test_inc08_invalid_prettify_value_is_rejected` | INC-08 | did not exit: `-p banana` accepted |
| `test_inc09_trailing_blank_line_is_accepted` | INC-09 | `InvalidGridShape` |
| `test_inc10_solver_solves_generated_hard_puzzle` | INC-10 | `TooManyTries` after ~20 s (needs the real limit) |

INC-11 is guarded by P5 below, which needs the independent solution counter.

## 2. Random testing with an automated oracle (`tests/property/test_random_oracle.py`)

Hypothesis generates the random inputs; when a check fails it **shrinks** the input to the smallest example
that still fails. The oracle (`tests/property/property_oracle.py`) checks postconditions and invariants, so no
expected answers are stored. Solution counting uses our own backtracking solver, independent of the program's,
so the program never marks its own work.

| Property | Requirement | Random inputs | Result |
|---|---|---|---|
| P1 generated puzzle is 9×9, digits 0–9, hidden cells per row match the level, givens obey the rules | R14, R17 | 60 (seed, level) | **pass** |
| P2 easy/medium generated puzzle is solved correctly, givens kept | R9, R10, R15 | 40 | **pass** |
| P3 random valid puzzle (a solved grid shuffled by digit relabelling, row swaps within bands and band swaps, then up to 45 cells hidden) is solved correctly | R9, R10 | 50 | **pass** |
| P4 whenever the solver reports success on a filled grid, the grid is a correct solution | R5, R9 | up to 50 | **fails (xfail, INC-03)**. Hypothesis shrank the counterexample to a **grid of only 1s**: it rediscovered INC-03 with no hint |
| P5 every generated puzzle has exactly one solution | R16 | up to 30 | **fails (xfail, INC-11)**. Smallest example: medium, seed 0, two solutions |

Hard puzzles are left out of P2 because of INC-10 (see below).

## 3. Validation investigation of the generator (`tests/property/investigate_generator.py`)

Seeds 0–99 per level, so the numbers are reproducible:

```bash
python tests/property/investigate_generator.py 100
```

| Level | Puzzles | More than one solution | Solver tries (median) | Solver tries (max) | Solver gave up (1,000,000 tries) |
|---|---|---|---|---|---|
| easy | 100 | 11 (11%) | 5 | 12 | 0 |
| medium | 100 | 57 (57%) | 30.5 | 349 | 0 |
| hard | 100 | **100 (100%)** | 1,163 | 145,238 | **2 (seeds 38, 47)** |

(Run time about 2 minutes. The solver limit is lowered to 200,000 for speed; the two puzzles that hit it were
re-run at the real limit of 1,000,000 and still failed, each after about 20 s.)

### What this tells us

- **Unique solutions (R16, INC-11).** A proper Sudoku has exactly one answer. The generator hides cells at
  random and never checks uniqueness, so the more it hides, the more alternative answers appear: 11% of easy,
  57% of medium and every hard puzzle have at least two solutions. A player can reach a correct-looking grid
  that differs from the program's answer.
- **Does "hard" mean harder? Yes, for the solver.** Median tries rise from 5 (easy) to 30.5 (medium) to 1,163
  (hard). The levels track solver effort, even though the puzzles are not proper Sudokus.
- **The program cannot always solve its own puzzles (R15, INC-10).** 2 of 100 hard puzzles exhausted the
  1,000,000-try limit and crashed with `TooManyTries`, although they have solutions (they were made by hiding
  cells of a full grid). Both have 59–61 empty cells. A possible contributor, not verified by us, is the upstream bug
  noted in the incident log: `solver.py:86` counts empty cells in a *set*, so the queue priority is constant and the solver
  cannot prefer the most promising partial grids.

## Limits

Random testing samples the input space; passing P1–P3 on 40–60 inputs each raises confidence but proves
nothing for all inputs. The investigation numbers come from 100 seeds per level and are estimates of the rates,
not exact values.
