"""
Role C: validation investigation of the generator (not a test file; run it directly).

Questions:
  1. Do generated puzzles have exactly one solution (R16)?
  2. Do harder levels need more solver tries?
  3. Can the program's solver always solve the program's own puzzles (R15)?

Run from the project root:
    python tests/property/investigate_generator.py [puzzles_per_level]

Seeds 0..N-1 are used, so the numbers are reproducible. To keep the run short the
solver limit is lowered to 200,000 tries; any puzzle that hits it is re-checked at the
real limit of 1,000,000.
"""
import io
import statistics
import sys
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from property_oracle import LEVELS, count_solutions, generate, solve  # noqa: E402
from sudoku import solver  # noqa: E402
from sudoku.exceptions import CustomException  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100

for level in LEVELS:
    multiple, tries, gave_up = 0, [], []
    for seed in range(N):
        puzzle = generate(level, seed)
        if count_solutions(puzzle) > 1:
            multiple += 1
        solver.MAX_ATTEMPTS = 200_000
        try:
            tries.append(solve(puzzle)[0])
        except CustomException:
            solver.MAX_ATTEMPTS = 1_000_000
            try:
                with redirect_stdout(io.StringIO()):
                    tries.append(solve(puzzle)[0])
            except CustomException:
                gave_up.append(seed)
    print(
        f"{level:6} puzzles={N}  more than one solution: {multiple} ({100 * multiple / N:.0f}%)  "
        f"solver tries median={statistics.median(tries):g} max={max(tries)}  "
        f"solver gave up (1,000,000 tries): {len(gave_up)} seeds={gave_up}"
    )
