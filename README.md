# 64-Grid Sudoku Sprint — Solver

A fast Sudoku solver in pure Python (3.13, standard library only) built for
the make.fun bounty **"The 64-Grid Sudoku Sprint"**.

Built on make.fun for this bounty: https://make.fun/bounty/u-ziyang-jin-the-64-grid-sudoku-sprint-3dd6ea5a

## What it does

`main.py` reads the single input file in `/input` (`<id>.in`): the first line
is N (1–64), followed by N lines of 81 digits each (`0` = blank). It solves
every grid and writes the completed grids, one 81-digit line each, to
`/output/<id>.out`.

## Approach

Two exact-cover engines, chosen per puzzle:

1. **Bitmask Algorithm X (primary).** Sudoku is encoded as an exact cover
   problem with 729 candidate rows (row, column, digit) and 324 constraints.
   Candidate sets are Python integer bitsets, so set operations run in C.
   The search always branches on the constraint with the fewest remaining
   candidates. This solves typical grids in well under a millisecond.
2. **DLX fallback.** If the bitmask search exceeds a node budget (250 nodes),
   the puzzle is handed to a classic dancing-links (DLX) implementation with
   array-based links, which keeps worst-case behaviour bounded on very hard
   grids (e.g. 17-clue puzzles).

The solver is deterministic: the same input always produces the same output.

Local benchmark (CPython, 1 core): a batch of 64 hard grids (24–45 givens)
solves in ~30 ms total; the official sample grid from the bounty page
produces the expected output.

## License

MIT — see `LICENSE`.
