# Role B: structural (white-box) testing, coverage before and after

Run on **2026-12-04**, Windows 11, Python 3.14.2, pytest 9.2.0, pytest-cov 7.1.0, upstream code `d1b37f1`
unchanged. Commands run from `tests/` with `PYTHONPATH=..`:

```bash
python -m pytest --cov=sudoku --cov-branch --cov-report=term-missing
```

"Before" is the 16 original tests (same numbers as `baseline/06_baseline_coverage.txt`). "After" is the
whole suite: 16 original + 35 Role A functional + 11 Role B structural tests (47 passed, 15 xfailed).

## Result

Statement and branch coverage are reported separately (Lecture 9). Branch coverage subsumes statement
coverage: every branch outcome taken means every statement was run, but not the other way round.

| | Statements before | Statements after | Branch outcomes before | Branch outcomes after |
|---|---|---|---|---|
| **Whole program** | 183/221 = **82.8%** | 221/221 = **100%** | 49/62 = **79.0%** | 60/62 = **96.8%** |
| `sudoku_game.py` | 49.2% | 100% | 4/12 | 11/12 |
| `solver.py` | 96.0% | 100% | 18/20 | 20/20 |
| `generator.py` | 98.5% | 100% | 26/28 | 27/28 |
| `printer.py` | 75.0% | 100% | 1/2 | 2/2 |
| `grid.py` | 92.6% | 100% | – | – |

(pytest-cov's single "Cover" figure combines both: 82% before, 99% after.)

## Why Role A's 35 tests did not change coverage

With only the original tests plus Role A's, coverage stayed at exactly 82%. Role A's tests start the program
as a **separate process**, as a user would, and the coverage tool only measures code running inside the pytest
process. Black-box tests and structural measurement need different set-ups: Role B's tests call the code
directly (`main()` with a faked command line, the solver and generator functions, the printer).

## What each structural test reaches

All in `tests/structural/test_structural.py`.

| Test | Target (line numbers at `d1b37f1`) | How |
|---|---|---|
| `test_main_solve_with_prettify_true` | `sudoku_game.py:71-113` option handling, `-p` true branch; `:120-135` `main()` solve branch | `monkeypatch` on `sys.argv`, `capsys` |
| `test_main_generate_with_prettify_false` | `-p` false branch; `main()` generate branch; `printer.py:16` | same, `random.seed(1)` |
| `test_script_entry_point` | `sudoku_game.py:139` (`if __name__ == "__main__"`) | `runpy.run_module` |
| `test_invalid_character_raises_invalid_grid_item` | `sudoku_game.py:38-39` | letter in file, `pytest.raises` |
| `test_wrong_shape_raises_invalid_grid_shape` | `sudoku_game.py:47` | 8 rows, `pytest.raises` |
| `test_solver_too_many_tries` | `solver.py:123` | `MAX_ATTEMPTS` monkeypatched from 1,000,000 to 10 |
| `test_solver_returns_none_when_no_solution` | `solver.py:136` | INC-05 puzzle |
| `test_generator_too_many_tries` | `generator.py:121` | `MAX_ATTEMPTS` monkeypatched to 0 |
| `test_printer_both_branches` (×2) | `printer.py:13-16` both outcomes | direct call |
| `test_grid_first_index_error_only_reachable_directly` | `grid.py:80-83` | direct call with an empty grid |

## The two branch outcomes left uncovered: unsatisfiable obligations

Lecture 9: some coverage targets cannot be reached by any input. These are justified instead of tested.

1. **`generator.py:51 → 64`**: the "false" outcome of `elif level == Level.HARD`, meaning the level is
   neither easy, medium nor hard. `Level` has exactly three values and the command line only accepts those
   three (argparse `choices`), so no input reaches it.
2. **`sudoku_game.py:131 → 134`**: the "false" outcome of `elif action == ActionType.SOLVE`, meaning the
   action is neither generate nor solve. `ActionType` has exactly two values and argparse only accepts those,
   so no input reaches it. This gap only became visible once `main()` was covered at all.

Both are the implicit "else" of an `if / elif` chain over a closed set of values: defensive structure, not
missing tests.

## Finding: a defensive branch that the program never uses

`grid.py:80-83` (first `except IndexError` in `get_square_from_position`) carries the comment *"this is
expected when generating grid"*. Tracing the code shows it is **never reached through the program**:

- the generator skips the square lookup for rows 0, 3 and 6 (`ROW_INDEXES_SKIP_SQUARE_CALC`);
- for every other row, the first related row is an earlier one (1→0, 2→0, 4→3, 5→3, 7→6, 8→6), which is
  already built;
- the solver always works on a full 9-row grid.

Only the second `except IndexError` (lines 84-90) is actually used during generation. The first one is reached
only by calling the function directly with an incomplete grid, which our test does to show it behaves safely.
The comment is out of date. It is an unsatisfiable obligation for program-level tests.

## Limits

Coverage measures how **thoroughly** the code was exercised, not whether it is **correct**. 100% statement
coverage did not stop INC-03 to INC-09 from existing: those bugs sit in code that runs on every test but is
missing a check (for example, the solver never validates the given numbers). Finding them needed the
requirements and the oracle, which is why Role A's functional tests and Role B's coverage complement each
other.

## Raw output (after)

```
Name                  Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------------------
sudoku\__init__.py        0      0      0      0   100%
sudoku\action_type.py     4      0      0      0   100%
sudoku\exceptions.py      1      0      0      0   100%
sudoku\generator.py      67      0     28      1    99%   51->64
sudoku\grid.py           27      0      0      0   100%
sudoku\level.py           5      0      0      0   100%
sudoku\printer.py         4      0      2      0   100%
sudoku\solver.py         50      0     20      0   100%
sudoku\sudoku_game.py    63      0     12      1    99%   131->134
-----------------------------------------------------------------
TOTAL                   221      0     62      2    99%
47 passed, 15 xfailed in 18.26s
```
(Paths shortened; full paths in the terminal.)
