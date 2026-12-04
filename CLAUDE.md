# SEN4013 V&V Project: Sudoku Generator and Solver

This file gives the context, rules, plan and current status of our SEN4013 Software Verification and Validation group project. Keep it in the root of our fork so that teammates and any AI assistant (for example Claude Code in VS Code) start from the same information. Update the **Status** section as work progresses.

**Full details** (teammate onboarding, every step task by task, how the code works, testing tips, approach justification) are in `PLAN.md`, imported here:

@PLAN.md

## Project at a glance

| | |
|---|---|
| Course | SEN4013 Software Verification and Validation |
| Software under test | Sudoku Generator and Solver, https://github.com/datahappy1/sudoku (upstream last commit 2 Nov 2025) |
| Group | Defne Doğan (2202877), Ezgi Doğanözer (2202046), Elif Ceylan (2366191) |
| Final deadline | **11 December 2026, 17:30**: Part 1 PDF, Part 3 report PDF and Part 4 video, as three separate files on Teams |
| Our target | Submit on **10 December**; late work loses 10% per day |
| Grading | Part 1 tools review 35 · Part 2 V&V activities 35 · Part 3 report 20 · Part 4 video 10 |
| Sources | **1. The brief `SEN4013-Project.pdf` is the main authority** (if anything disagrees with it, the brief wins). 2. The lecture notes (Lectures 1–10) are supporting: use their terms, they add no requirements. Both kept locally only (gitignored). Mapping in `PLAN.md` §6 |

**What the software does:** a Python command-line program that generates Sudoku puzzles at three levels (easy, medium, hard) and solves puzzles read from a text file of 9 lines × 9 digits, where 0 is an empty cell.

**Our test oracle:** a solved grid is correct when every row, column and 3×3 box contains 1–9 exactly once, and the original given numbers are unchanged. We can judge any output without knowing the answer in advance.

## Rules for working on this project

### Course AI policy (brief, section 7)
- AI may support the work: summarising documentation, brainstorming test ideas, improving report language.
- The **V&V approach, the test case design and the analysis of results must reflect our own understanding.** Review and validate any AI output before relying on it.
- We are fully responsible for correctness, originality and academic integrity.
- We must submit a **Student AI Declaration** listing every AI tool used and its purpose.

### Instructions for AI assistants working in this repo
- **Explain why**, not just what: why a test is designed a certain way, why something broke.
- Give **one clear recommendation**, not a list of options. If unsure, say so instead of guessing.
- **Before making any change:** read the relevant files first, state the plan, and **wait for approval**.
- **Never install packages, delete files or change the program's design without asking first.**
- Help us understand and review tests; do not write the whole test suite for us. Test designs must be ours (AI policy above).
- Do not modify the code under `sudoku/` unless we have explicitly decided to fix a specific incident (see Step 4).
- Respond in English.

## How to run things

All commands run from the **project root** with the virtual environment active.

```bash
# Setup (once)
python -m venv venv
source venv/bin/activate          # Windows PowerShell: venv\Scripts\Activate.ps1
pip install pytest pytest-cov hypothesis

# Run the program, either way works:
# (a) as a module, no setup needed
python -m sudoku.sudoku_game -a generate -l hard -p 1
python -m sudoku.sudoku_game -a solve -f files/sudoku_hard.txt -p 1
# (b) the README way: set PYTHONPATH to the project root first (see INC-01)
export PYTHONPATH=$(pwd)          # Windows PowerShell: $env:PYTHONPATH = (Get-Location).Path
python sudoku/sudoku_game.py -a generate -l hard -p 1
```

**Existing tests** pass only when run from inside `tests/` (INC-02):

```bash
cd tests
PYTHONPATH=.. python -m pytest                     # Windows: $env:PYTHONPATH=".."; python -m pytest
PYTHONPATH=.. python -m pytest --cov=sudoku --cov-branch --cov-report=term-missing --cov-report=html
```

Command-line options: `-a` action (`solve` / `generate`), `-l` level (`easy` / `medium` / `hard`), `-f` puzzle file (for solve), `-p` prettify output (default `false`).

## Code facts that matter for testing

| Module | What it does | Notes for testers |
|---|---|---|
| `sudoku/sudoku_game.py` | Command-line entry point, option handling, reads the puzzle file | Only ~47% covered at baseline |
| `sudoku/solver.py` | `Solver.solve_sudoku()` | **Prints the solved grid and returns only the number of tries** (or `None` if no solution). Capture output with pytest's `capsys`. Stops with `TooManyTries` after `MAX_ATTEMPTS = 1000000`: monkeypatch it to a small number in tests |
| `sudoku/generator.py` | Builds a full grid, then hides cells per level | Uses `random`: call `random.seed(...)` in tests for repeatable results. Hidden cells per row: easy 3, medium 4–5, hard 5–8 |
| `sudoku/grid.py` | Grid helpers (rows, columns, 3×3 squares) | Has a rarely reached `IndexError` branch |
| `sudoku/exceptions.py` | `InvalidGridItem`, `InvalidGridShape`, `TooManyTries` | |
| `sudoku/level.py`, `action_type.py`, `printer.py` | Enums and output formatting | |

Size: ~25 functions in 7 modules with logic, 37 decision points, 62 branch outcomes measured by coverage. Most complex functions: `_add_row_mask` (generator), `_solve_grid` (solver), `run_sudoku_solver` (game), `get_square_from_position` (grid).

**Baseline (measured 2026-11-25 by Defne, Python 3.14.2, commit `d1b37f1`):** 16 existing tests, all passing when run from `tests/` (9 fail from the root); **82% branch coverage overall (221 statements, 62 branch outcomes), 47% for `sudoku_game.py`**. Full per-module numbers, raw outputs and the HTML report are in `baseline/` (see `baseline/README.md`). Do not overwrite that folder: it is the "before" evidence.

## Incident log

Template: **ID · description · steps to reproduce · expected vs actual · cause · status (open / resolved) · regression test**

| ID | Description | Cause | Status |
|---|---|---|---|
| INC-01 | **Corrected: false positive.** Logged 2026-11-25 as "README run command fails with `ModuleNotFoundError: No module named 'sudoku'`". Re-checked 2026-11-29: following the README fully (set PYTHONPATH first, README line 11) the command works. What remains is a minor documentation issue: setup is shown only for CMD/Linux with the author's hard-coded path `C:\sudoku`, nothing for PowerShell, and no warning that skipping PYTHONPATH gives `ModuleNotFoundError` | Our Step 1 run skipped the README's PYTHONPATH step. Without it, running the file directly puts only `sudoku/` on the import path, not the project root | Corrected (minor doc issue, no code fix or regression test needed). Evidence: `baseline/01_…` (run without PYTHONPATH). Report: example of a false positive caught by re-reproducing |
| INC-02 | 9 of 16 existing tests fail with `FileNotFoundError` when run from the project root | Tests build paths from `os.getcwd()` (`test_functional_solve.py:29` → `files/`, `test_end_to_end.py:25` → `temp/`); those folders exist only inside `tests/` | **Resolved 2026-12-04** (Step 4): both files now build the path from `os.path.dirname(os.path.abspath(__file__))`. Whole suite gives the same result from the root and from `tests/`. Regression test `test_inc02_…` now passes (xfail removed). Reproduced 2026-11-25, `baseline/04_…` |
| INC-03 | A grid of only 1s is reported as "solved" in 1 try: the grid is printed back as the answer. **Re-reproduced 2026-12-04 by Defne** (0.13 s). Regression/functional test: `D1-a` (`tests/functional/test_solver_decision_table.py`, xfail) | Given numbers are never checked against Sudoku rules (requirement R5 is an *assumed* precondition) | Open |
| INC-04 | Two 5s in one row: the symptom depends on how many other numbers are given. **Re-reproduced 2026-12-04 by Defne.** (a) Easy puzzle with row 1 changed to `500500640` (many givens): `Finished … in None tries` after 0.13 s, no message. (b) `550000000` + 8 empty rows (few givens): 1,000,000 tries, then a `TooManyTries` traceback after **30.3 s**. Test: `D1-b` (variant a, xfail); variant b kept out of the suite for run time | Same root cause as INC-03. With many givens every branch dead-ends quickly and the guess queue empties; with few givens the search never runs out of guesses and hits `MAX_ATTEMPTS`. One fault, two failures | Open |
| INC-05 | An unsolvable puzzle prints "Finished in … in None tries" with no error message. **Re-reproduced 2026-12-04 by Defne** with row 1 `123456780` and a 9 in row 2, column 9 (0.07 s). Test: `D2` (xfail) | Solver returns `None`; the caller doesn't handle it | Open |
| INC-06 | A valid puzzle written with spaces (`0 0 0 5 …`) is rejected as `InvalidGridItem` | `sudoku_game.py:37` `row.join(row.split())` uses the row itself as separator (confirmed by reading the code); `"".join(...)` was meant | **Resolved 2026-12-04** (Step 4): `sudoku_game.py:37` changed to `"".join(row.split())`, the only change to `sudoku/`. Regression tests `test_inc06_…` and FI-08 now pass (xfail removed). Fixing it exposed a second defect, in *our* test helper `read_puzzle` (split on spaces as well as lines), hidden until now by the xfail; fixed too. **Re-reproduced 2026-11-29 by Defne** (Role A experiment E3): generated easy puzzle saved with spaces → `InvalidGridItem invalid literal for int() with base 10: ' '`. See `docs/role_a_exploration.md` |
| INC-07 | Invalid puzzle files are rejected correctly, but the user sees a raw Python traceback instead of a plain message saying what is wrong or how to fix it. Wrong number of rows (8) ends in `CustomException: InvalidGridShape` (E2a, 2026-11-29); a letter in place of a digit ends in `CustomException: InvalidGridItem invalid literal for int() with base 10: 'a'`, no row/column given (E2b, 2026-12-04). Found by Defne. Contrast: a bad option (`-l banana`, E4b) gets a clean one-line argparse message. **Formal tests 2026-12-04 widened it:** same traceback for an empty file, 10 rows, rows of 8 or 10 digits, `.` in a cell, a blank line inside the grid, and a `-f` file that does not exist (`FileNotFoundError`). Tests: FI-02 to FI-07, FI-09, FI-10, CLI-E5 (xfail) | The program's own exceptions (`_validate_grid_shape`, `sudoku_game.py:47`; `_validate_row`, `sudoku_game.py:39`) are never caught by `run_sudoku_solver` or `main()`. One fault, two symptoms, so one incident. Minor slip seen on the way: line 39 chains `from ValueError` (the class) instead of the caught error | Open. Validation issue (correct rejection, poor usability), not a wrong result |
| INC-08 | `-p` accepts any value silently: `-p banana` is treated as True and the grid is prettified, whereas `-l banana` is rejected with "invalid choice". Found 2026-11-29 by Defne (E4) | `-p` is parsed by hand: only `no`/`false`/`f`/`n`/`0` mean False, everything else means True (`sudoku_game.py:108`); `-l` uses argparse `choices` | Open. Inconsistent input validation between options |
| INC-09 | A valid puzzle followed by a **blank line at the end of the file** is rejected with `InvalidGridShape` (traceback). Many editors add a trailing blank line automatically, so a real user can hit this. Found 2026-12-04 by Defne (formal test FI-11) | Every line of the file is read as a row; a blank line becomes a row with 0 cells, so the 9×9 shape check fails. Blank lines are never skipped | Open. Validation finding: a reasonable input is refused (our judgement, requirement R1/EC8) |
| INC-10 | The program cannot always solve its own puzzles: 2 of 100 generated **hard** puzzles (seeds 38 and 47) make the solver run 1,000,000 tries (~20 s) and crash with `TooManyTries`, although they have solutions. Found 2026-12-04 by Defne (Role C investigation). Test: `test_inc10_…` (xfail) | Not determined. The puzzles have 59–61 empty cells and many solutions; the search does not reach one within the limit. Possibly related to the `solver.py:86` set bug (Note below), not verified | Open. Violates R15 |
| INC-11 | Generated puzzles often have more than one solution: 11% of easy, 57% of medium, **100% of hard** (100 seeds per level, counted with our own independent solver). Found 2026-12-04 by Defne (Role C). Test: P5 in `tests/property/test_random_oracle.py` (xfail; smallest example medium, seed 0) | The generator hides cells at random (`_add_row_mask`) and never checks that the solution is still unique | Open. Validation finding against R16 |
| Note | The latest upstream commit claims a solver speed-up (list → set in the unknowns count), but tries were identical on three puzzles | `solver.py:86` counts zeros in a *set*, so the count is always 1 and the queue priority never changes (see PLAN.md §3) | Discuss in report |

INC-03 to INC-06 were found during project selection. Each must be **re-reproduced on our own machines** before it goes in the report (all done: INC-06 on 2026-11-29, INC-03, INC-04, INC-05 on 2026-12-04).

## Roles

Each person owns one testing approach end to end: tests, report section, share of Part 1, and 5 minutes of video.

| | Role A: Functional (black-box) + Combinatorial | Role B: Structural (white-box) | Role C: Regression + Random testing with automated oracle |
|---|---|---|---|
| Owner | _TBD_ | _TBD_ | _TBD_ |
| Techniques | Equivalence classes (EC IDs), boundary values (BLB…AUB), cause-effect/decision table for the solver; category-partition + pairwise for CLI options | Statement and branch coverage (pytest-cov), monkeypatching, fixed random seeds | Regression tests (`xfail(strict=True)` for open bugs); random testing whose oracle checks postconditions (Hypothesis is the tool; say "property-based" only as the tool's style) |
| Main targets | File input; solver behaviour on valid/invalid/unsolvable puzzles; CLI combinations | `sudoku_game.py` main and options; `TooManyTries` and no-solution branches; generator masking | Solutions obey the rules; givens preserved; generated puzzles solvable; per-level hidden counts; unique-solution investigation |
| Also owns | Requirements list + traceability table | Test environment; coverage before/after | Incident log |
| Part 1 share | Introduction, unit test frameworks | Coverage tools, static analysis, symbolic execution | Property-based/fuzz, mutation testing, CI, AI trends, conclusion |
| Test folder | `tests/functional/` | `tests/structural/` | `tests/property/`, `tests/regression/` |

Test case template: **ID · requirement · input · expected result · actual result · pass/fail**

## Plan

Summary below; every task, command and "done when" per step is in `PLAN.md` §2.

- **Step 0: Kick-off** (25–26 Nov). Confirm roles, split Part 1, agree on templates, share the fork.
- **Step 1: Setup and baseline** (26–27 Nov, Defne). Fork and clone, venv, run program and tests from both locations, save baseline coverage (terminal output + `htmlcov` copy + date + Python version), log INC-01 and INC-02, create and push test folders.
- **Step 2: Requirements** (27–29 Nov, Role A leads). 12–20 numbered requirements from Sudoku rules, README and CLI options, including "expected" ones the code may not meet (invalid input rejected clearly; unique solution). Traceability table requirement → test IDs.
- **Step 3: Design and run tests** (29 Nov–5 Dec, all in parallel). Each role works in the order listed in Roles. Log incidents as found. **Write Part 1 sections in parallel.**
- **Step 4: Fix, re-test, wrap up** (5–7 Dec). Fix one or two simple incidents (e.g. INC-02, INC-06), re-run everything, final coverage before/after, results written with *why* each failure happened, joint recommendations.
- **Step 5: Report, Part 1, video** (6–9 Dec). Merge Part 1 into one PDF. Assemble the report. Record the video (≤5 min each, English) **by 8 Dec**: no video means a project grade of zero.
- **Step 6: Submit** (10 Dec). Re-run all tests, check video length, upload 3 separate files. 11 Dec is buffer.

### Report outline (Part 3)
The brief requires four parts: introduction (purpose), objectives and scope of the software, test cases and test results, recommendations. Its sample table of contents is "just to give you an idea", so the sections marked *(optional)* below come from that sample, not from a requirement.

1. Introduction: purpose
2. Validation: 2.1 objectives and scope of the software; 2.2 requirements and traceability (A); 2.3 software life cycle: V model, where our tests sit *(optional)*
3. Verification: 3.1 test strategy and why these approaches; 3.2 test environment (B); 3.3 formal verification: pre/postcondition contract for the solver *(optional)*
4. Test results: 4.1 functional and combinatorial (A); 4.2 structural (B); 4.3 regression and random testing (C)
5. Test incidents: 5.1 resolved; 5.2 unresolved (C)
6. Recommendations (all)
7. Appendix: Student AI Declaration

## Status

_Update this section as work progresses: date, who, what._

- 2026-10-16: Group and topic submitted (Sudoku).
- 2026-11-25: Plan agreed. Defne starting Step 1.
- 2026-11-25 (Defne): Step 1 done. Fork `Degnet1/sudoku` (remotes: `origin` = fork, `upstream` = datahappy1). venv with pytest, pytest-cov, hypothesis. Program runs via `-m`; INC-01 and INC-02 logged; baseline saved in `baseline/`; test folders created. Still to do: add Ezgi and Elif as collaborators; each teammate clones and runs the tests once on their own machine (PLAN.md §1).
- 2026-11-25 (Defne): Added `PLAN.md` with the full plan, onboarding, code walkthrough and testing tips, imported into this file.
- 2026-11-29 (Defne): Ezgi (`ezgggi`) and Elif (`elifnons`) invited as collaborators. Defne ran every README step; with PYTHONPATH set the README commands work, so INC-01 corrected to a false positive (minor doc issue). World's hardest puzzle solved in 28,363 tries, matching the README's solution.
- 2026-11-29 (Defne): Checked the plan against the brief (main source) and Lectures 1–10 (supporting). Nothing off-topic. Role A now also covers combinatorial testing (category-partition + pairwise); Role C renamed to regression + random testing with an automated oracle; requirements written as validated/assumed pre- and postconditions; two optional report sections added. Mapping in `PLAN.md` §6. Lecture notes gitignored.
- 2026-11-29 (Defne): Role A exploratory experiments E1, E2a, E3, E4 done and written up in `docs/role_a_exploration.md`. INC-06 re-reproduced; new INC-07 (raw traceback for wrong grid shape) and INC-08 (`-p` accepts any value). Next: E2b (letter in file), then formal test cases.
- 2026-12-04 (Defne): E2b done (letter in file → rejected with traceback; merged into INC-07 as the same fault). Exact `-l banana` output recorded (E4b). Exploratory phase of Role A finished. Behind schedule: Step 3 was due 5 Dec and no formal tests exist yet in any role; roles still to confirm with Ezgi and Elif. Next: requirements list (Step 2), then formal Role A test cases.
- 2026-12-04 (Defne): **Role A complete.** INC-03, INC-04, INC-05 re-reproduced (INC-04 has two symptoms depending on the input). 17 requirements (R1–R17) and the test design (EC1–EC11 with boundary values, decision table D1–D4, CLI category-partition + 12 pairwise rows covering all 44 pairs, 5 [error] tests) are in the shared doc "SEN4013 Requirements (Role A draft)". 35 tests in `tests/functional/`: 20 pass, 15 xfail on known incidents; they run from the root or from `tests/` (whole suite from `tests/`: 36 passed, 15 xfailed). INC-07 widened, new INC-09. Next: teammates review the requirements; Roles B and C.
- 2026-12-04 (Defne): **Role B complete.** 11 structural tests in `tests/structural/test_structural.py` (main() via monkeypatched `sys.argv`, `runpy` for the script entry, `MAX_ATTEMPTS` monkeypatched for both TooManyTries branches, no-solution branch, printer both branches). Coverage before → after: statements 82.8% → **100%**, branch outcomes 49/62 (79.0%) → **60/62 (96.8%)**; `sudoku_game.py` 49% → 100% statements. Two branch outcomes left are unsatisfiable (implicit else of if/elif over the closed sets Level and ActionType). Finding: `grid.py:80-83` IndexError branch is never reached through the program (out-of-date comment). Role A's subprocess tests add no coverage. Write-up: `docs/role_b_coverage.md`. Next: Role C.
- 2026-12-04 (Defne): **Role C complete.** 10 regression tests in `tests/regression/test_incidents.py` (one per open incident INC-02–INC-10, all xfail strict, each confirmed to fail for its own incident). Random testing with Hypothesis in `tests/property/test_random_oracle.py`: P1–P3 pass (generated puzzles well formed; easy/medium and random valid puzzles solved correctly), P4 xfail (Hypothesis shrank its counterexample to a grid of only 1s, i.e. rediscovered INC-03), P5 xfail (INC-11). Investigation over 100 seeds per level (`tests/property/investigate_generator.py`): non-unique solutions easy 11%, medium 57%, hard 100%; median solver tries 5 / 30.5 / 1,163; 2 hard puzzles unsolvable within 1,000,000 tries. New INC-10, INC-11. Write-up: `docs/role_c_investigation.md`. Part 2 (all three roles) done. Next: Step 4 fixes, Part 1, report, video.
- 2026-12-04 (Defne): Part 1 drafted by Claude as `deliverables/SEN4013_Part1_Review_of_Automated_Tools.pdf` (local only; must be declared and reworded). **Step 4 fixes done: INC-02 and INC-06 resolved.** Regression run, the same from the root and from `tests/`: 50 passed / 27 xfailed before the fixes → **53 passed / 24 xfailed** after. The 3 tests that flipped are `test_inc02_…`, `test_inc06_…` and FI-08, and nothing else changed. Coverage unchanged (100% statements, 60/62 branch outcomes). Next: Part 3 report, videos (by 8 Dec).
