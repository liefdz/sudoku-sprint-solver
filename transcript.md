# Build transcript — The 64-Grid Sudoku Sprint (make.fun)

Session summary of the AI-agent session that produced this entry
(2026-12-05, Asia/Jakarta). The entrant (Arif Rahman Hakim) directed the
session; the agent (Muse) wrote and tested the code.

## Session flow

1. Entrant asked what make.fun is; agent researched the platform and listed
   open bounties with prizes, deadlines and tasks.
2. Entrant chose **The 64-Grid Sudoku Sprint** ($20.50 USDC pool at the time,
   deadline 2026-12-07T06:00:00Z).
3. Agent read the full bounty brief: `main.py` at repo root, Python 3.13,
   reads `/input/<id>.in` (first line N, then N 81-digit grids), writes
   `/output/<id>.out`; 10 hidden batches, 0.75 s per batch, 1 CPU;
   fastest entry that passes all hidden tests wins.
4. Solver iterations (all benchmarked locally):
   - v1: bitmask MRV backtracking — worst case 20 s on a 17-clue puzzle. Rejected.
   - v2: candidate propagation (naked singles) + MRV — worst case 8.8 s. Rejected.
   - v3: + hidden singles per node — slower overall. Rejected.
   - v4: DLX (dancing links, array-based) — hard set solved in ~42 ms total,
     worst single puzzle ~16 ms. Kept as fallback.
   - v5: bitmask exact cover (integer bitsets, min-candidate constraint
     choice) — 0.18 ms/puzzle on easy grids, weaker on very hard ones.
   - Final: hybrid — bitmask exact cover with a 250-node budget, DLX fallback.
5. Verification:
   - Official sample from the bounty page reproduces the expected output.
   - 455 generated grids (25/35/45 givens) all solved and validated.
   - Simulated hidden batches [1,2,64,64,60,56,64,62,24,58]: ~20–29 ms per
     64-grid batch, far under the 750 ms limit.
   - End-to-end test of `main.py` with the real `/input` → `/output` file
     interface: correct output, 69 ms wall time including interpreter start.
6. Package assembled: `main.py`, `README.md`, `LICENSE` (MIT), this transcript.

## Key decisions

- Pure standard-library Python; no compiled or packed code (per bounty rules).
- Deterministic output; no randomness, no network, no stdin/stdout use.
- Hybrid engines so typical grids take the fast bitmask path while
  pathological grids stay bounded by DLX.
