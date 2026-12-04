# Role A: exploratory experiments (black-box)

Run by Defne Doğan on **2026-11-29** (E2b and the exact E4b output on **2026-12-04**), Windows 11, Python 3.14.2, upstream code `d1b37f1` unchanged.
Commands were run from the project root with `$env:PYTHONPATH = (Get-Location).Path` set.

**What this is:** before writing formal test cases, we tried the program by hand to see how it behaves at
the edges. These experiments are exploratory. They show which equivalence classes and boundaries matter
and they already produced findings. The formal test cases (EC IDs, BLB…AUB, pytest files in
`tests/functional/`) come next and build on this.

The "Why it matters" column is for Defne to fill in, in her own words (course AI policy: the analysis
must reflect our own understanding).

## Summary

| ID | What was tried | Technique | Expected | Actual | Result | Incident | Why it matters (Defne) |
|---|---|---|---|---|---|---|---|
| E1 | Generate several **hard** puzzles and count the 0s in each row | Boundary value analysis on the range 5–8 hidden cells per row (output side) | Every row has between 5 and 8 zeros, and the extremes 5 and 8 can occur | All rows were within 5–8; one generated puzzle had a row with **8** zeros (the upper bound) | Pass | none | |
| E2a | Delete one row of `my_puzzle.txt` (8 rows), then solve | Equivalence partitioning: invalid class "number of rows ≠ 9" | Puzzle rejected with a clear message | Rejected, but with a raw Python traceback ending in `CustomException: InvalidGridShape` | Correct rejection, poor message | INC-07 | |
| E2b | Change one digit in the file to a letter, then solve | Equivalence partitioning: invalid class "non-digit character" | Puzzle rejected with a clear message | Rejected, but with a raw Python traceback ending in `CustomException: InvalidGridItem invalid literal for int() with base 10: 'a'` (names the character, not the row/column) | Correct rejection, poor message | INC-07 (same fault as E2a) | |
| E3 | Generate an easy puzzle and save it **with** spaces between digits, then solve | Equivalence partitioning: valid-content class written in a different format | A valid puzzle is accepted (or the format is documented as not allowed) | Rejected: `InvalidGridItem invalid literal for int() with base 10: ' '` | Fail | INC-06 (re-reproduced) | |
| E4a | Generate with `-p banana` | Catalog-based (Lecture 8): "Enumeration: some value outside the enumerated set" | Invalid value rejected, as for other options | Accepted silently; output was prettified (treated as True) | Fail (inconsistent validation) | INC-08 | |
| E4b | Generate with `-l banana` | Same catalog entry, on `-l` | Invalid value rejected | Rejected with a clean one-line argparse error naming the option, the bad value and the allowed values, plus a usage line; no traceback | Pass (benchmark for a clear error) | none | |

## Commands and raw output

### E1: hard puzzle row counts
```powershell
python sudoku\sudoku_game.py -a generate -l hard -p 1
```
Run several times; each run generates a **new** random puzzle, so counts must be read from one puzzle at a time.
Note: an early count was compared across two different puzzles; saving one puzzle to a file and counting
from it fixed that.

### E2a: 8 rows
```powershell
python sudoku\sudoku_game.py -a solve -f my_puzzle.txt -p 1   # my_puzzle.txt with one row deleted
```
```
Traceback (most recent call last):
  File "...\sudoku\sudoku_game.py", line 139, in <module>
    main()
  File "...\sudoku\sudoku_game.py", line 132, in main
    runs_count = run_sudoku_solver(sudoku_to_solve, pretty)
  File "...\sudoku\sudoku_game.py", line 51, in run_sudoku_solver
    validated_sudoku_grid = _validate_grid_shape(loaded_sudoku_grid)
  File "...\sudoku\sudoku_game.py", line 47, in _validate_grid_shape
    raise CustomException("InvalidGridShape")
sudoku.exceptions.CustomException: InvalidGridShape
```

### E2b: a letter in the file (2026-12-04)
```powershell
python sudoku\sudoku_game.py -a generate -l easy -p 1 | Select-Object -First 9 | ForEach-Object { $_ -replace ' ', '' } | Set-Content my_puzzle.txt
notepad my_puzzle.txt                                        # one digit changed to 'a'
python sudoku\sudoku_game.py -a solve -f my_puzzle.txt -p 1
```
```
ValueError

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "...\sudoku\sudoku_game.py", line 139, in <module>
    main()
  File "...\sudoku\sudoku_game.py", line 132, in main
    runs_count = run_sudoku_solver(sudoku_to_solve, pretty)
  File "...\sudoku\sudoku_game.py", line 50, in run_sudoku_solver
    loaded_sudoku_grid = _open_file(sudoku_to_solve)
  File "...\sudoku\sudoku_game.py", line 29, in _open_file
    sudoku_grid.append(_validate_row(row))
  File "...\sudoku\sudoku_game.py", line 39, in _validate_row
    raise CustomException("InvalidGridItem {}".format(val_err)) from ValueError
sudoku.exceptions.CustomException: InvalidGridItem invalid literal for int() with base 10: 'a'
```
Same cause as E2a: the program's own exception is never caught, so the user gets a traceback. Logged under
INC-07, not as a new incident. Side note: line 39 chains `from ValueError` (the class) instead of the caught
error `val_err`, which is why the output starts with a bare `ValueError` line with no detail.

### E3: puzzle saved with spaces
```powershell
python sudoku\sudoku_game.py -a generate -l easy -p 1 | Select-Object -First 9 | Set-Content my_puzzle.txt
python sudoku\sudoku_game.py -a solve -f my_puzzle.txt -p 1
```
```
ValueError

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  ...
  File "...\sudoku\sudoku_game.py", line 29, in _open_file
    sudoku_grid.append(_validate_row(row))
  File "...\sudoku\sudoku_game.py", line 39, in _validate_row
    raise CustomException("InvalidGridItem {}".format(val_err)) from ValueError
sudoku.exceptions.CustomException: InvalidGridItem invalid literal for int() with base 10: ' '
```
Running the same with `ForEach-Object { $_ -replace ' ', '' }` before `Set-Content` (spaces removed) works,
which confirms the spaces are the only problem.

### E4a: `-p banana`
```powershell
python sudoku\sudoku_game.py -a generate -l easy -p banana
```
```
6 0 0 2 5 8 0 1 7
0 4 2 0 0 1 5 9 8
0 8 5 4 7 0 3 0 2
4 3 6 8 0 0 7 2 0
2 7 9 0 1 4 0 3 0
0 1 8 7 3 0 9 0 6
8 6 0 0 4 3 2 5 0
0 2 4 5 8 6 1 0 0
0 0 1 9 2 7 0 8 4
Finished in 0:00:00.222271 in 112 tries
```

### E4b: `-l banana`
```powershell
python sudoku\sudoku_game.py -a generate -l banana -p 1
```
Exact output (re-run 2026-12-04):
```
usage: sudoku_game.py [-h] -a {generate,solve} [-l {medium,hard,easy}] [-f FILE_WITH_SUDOKU_TO_SOLVE] [-p PRETTIFY_OUTPUT]
sudoku_game.py: error: argument -l/--generate_level: invalid choice: 'banana' (choose from medium, hard, easy)
```
This is the benchmark for a clear error: it names the option, the bad value and the allowed values, and exits
without a traceback. It makes INC-07 (bad file → traceback) and INC-08 (`-p banana` accepted) inconsistencies
within the same program, not missing extras.

Side observation: the first attempt at this re-run, in a new terminal, failed with
`ModuleNotFoundError: No module named 'sudoku'` because PYTHONPATH had not been set again. This is the same
mistake behind the INC-01 false positive, which supports logging INC-01 as a documentation issue: the README
should warn that skipping PYTHONPATH gives this error.

## Next

- Exploratory phase done (E1–E4).
- Turn these into formal test cases: number the equivalence classes (EC1, …), name the boundaries
  (BLB…AUB), and write them as pytest tests in `tests/functional/`.
