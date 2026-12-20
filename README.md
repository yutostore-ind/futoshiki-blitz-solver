# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/yutostore-ind/futoshiki-blitz-solver/rank.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/yutostore-ind/futoshiki-blitz-solver/reward.svg)](https://make.fun/c/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the Make.fun bounty "Futoshiki Blitz: Fastest Inequality Grid
Solver" (yutostore-ind/futoshiki-blitz-solver). Pure Python 3.13
standard library, single file `main.py`.

## Approach

Each cell's possible values are a bitmask. A work queue drives
propagation to a fixed point:

- a singleton value is removed from its row and column;
- for `x < y`, `y` is trimmed to values above `min(x)` and `x` to values
  below `max(y)`, so inequality bounds travel through chains of empty
  cells instead of only checking filled neighbours;
- hidden singles: a value that fits in exactly one cell of a row or
  column forces that cell — only units touched since the last sweep
  are re-checked.

Search branches on the open cell with the fewest values (ties: most
inequalities), copying the 64-int domain list per branch. Input is read
as one `map(int, ...)` over the file bytes; peer/unit structures are
cached per grid size across the batch.

## Tests

- All 3 public examples (`ex1-brief`, `ex2-edges`, `p1-practice`)
  reproduce the reference output byte-for-byte, each run well under
  0.05 s wall including interpreter start (cap: 1.9 s).
- Differential test vs a brute-force oracle: 300 random 4x4/5x5
  puzzles, all solutions valid, the 250 unique ones matched exactly.
- Random 6x6–8x8 batches (sparse givens, dense inequalities): worst
  single puzzle 2.4 ms.
- 24 generated minimal 8x8 puzzles (clues removed one at a time while
  the solution stayed unique, like the hidden tests): whole batch
  solved in about 35 ms, worst puzzle about 14 ms, all grids equal to
  the generating solution.

## Run

```sh
python3 -P -s main.py   # reads /input/<id>.in, writes /output/<id>.out
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```
