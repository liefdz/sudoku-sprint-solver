"""Solver Sudoku hibrida:
1) Exact cover bitmask (Algorithm X dengan int bitset) dengan batas node —
   sangat cepat untuk puzzle tipikal.
2) Fallback DLX (dancing links berbasis array) untuk puzzle keras.
Interface: solve(grid_str) -> grid_str 81 char / None.
"""
import sys

# ---------- Bagian 1: bitmask exact cover ----------
_ROW_COLS = []
_COL_ROWS = [0] * 324
for r in range(9):
    for c in range(9):
        for d in range(9):
            rid = r * 81 + c * 9 + d
            cols = (r * 9 + c, 81 + r * 9 + d, 162 + c * 9 + d,
                    243 + (r // 3 * 3 + c // 3) * 9 + d)
            _ROW_COLS.append(cols)
            bit = 1 << rid
            for col in cols:
                _COL_ROWS[col] |= bit
_ROW_CONFLICT = []
_ROW_COLMASK = []
for cols in _ROW_COLS:
    conf = 0
    cm = 0
    for col in cols:
        conf |= _COL_ROWS[col]
        cm |= 1 << col
    _ROW_CONFLICT.append(conf)
    _ROW_COLMASK.append(cm)
_ALL_ROWS = (1 << 729) - 1
_ALL_COLS = (1 << 324) - 1
_NODE_LIMIT = 250


class _TooHard(Exception):
    pass


def _solve_bitmask(puzzle):
    avail = _ALL_ROWS
    need = _ALL_COLS
    sol = []
    for i, ch in enumerate(puzzle):
        if ch != "0" and ch != ".":
            rid = i * 9 + (ord(ch) - 49)
            if not (avail >> rid) & 1:
                return None
            sol.append(rid)
            avail &= ~_ROW_CONFLICT[rid]
            need &= ~_ROW_COLMASK[rid]
    COL_ROWS = _COL_ROWS
    ROW_CONFLICT = _ROW_CONFLICT
    ROW_COLMASK = _ROW_COLMASK
    nodes = [0]

    def search(avail, need):
        if not need:
            return True
        nodes[0] += 1
        if nodes[0] > _NODE_LIMIT:
            raise _TooHard
        best_m = 0
        best_n = 1000
        m = need
        while m:
            b = m & -m
            m ^= b
            cand = COL_ROWS[b.bit_length() - 1] & avail
            n = cand.bit_count()
            if n < best_n:
                best_n = n
                best_m = cand
                if n <= 1:
                    break
        if best_n == 0:
            return False
        m = best_m
        while m:
            b = m & -m
            m ^= b
            rid = b.bit_length() - 1
            sol.append(rid)
            if search(avail & ~ROW_CONFLICT[rid], need & ~ROW_COLMASK[rid]):
                return True
            sol.pop()
        return False

    if not search(avail, need):
        return None
    out = ["0"] * 81
    for rid in sol:
        out[(rid // 81) * 9 + (rid % 81) // 9] = str(rid % 9 + 1)
    return "".join(out)


# ---------- Bagian 2: DLX array (fallback) ----------
def _build_dlx():
    L = [0] * 325
    R = [0] * 325
    U = [0] * 325
    D = [0] * 325
    C = [0] * 325
    S = [0] * 325
    ROWID = [-1] * 325
    for i in range(325):
        L[i] = i - 1
        R[i] = i + 1
        U[i] = D[i] = i
        C[i] = i
    L[0] = 324
    R[324] = 0
    row_first = []
    n = 325
    for r in range(9):
        for c in range(9):
            for d in range(9):
                cols = (r * 9 + c, 81 + r * 9 + d, 162 + c * 9 + d,
                        243 + (r // 3 * 3 + c // 3) * 9 + d)
                first = n
                for j, col0 in enumerate(cols):
                    col = col0 + 1
                    L.append(n - 1 if j else n + 3)
                    R.append(n + 1 if j < 3 else first)
                    U.append(U[col])
                    D.append(col)
                    C.append(col)
                    ROWID.append(r * 81 + c * 9 + d)
                    D[U[col]] = n
                    U[col] = n
                    S[col] += 1
                    n += 1
                row_first.append(first)
    return L, R, U, D, C, S, ROWID, row_first


_DL, _DR, _DU, _DD, _DC, _DS, _DROWID, _DROW_FIRST = _build_dlx()


def _solve_dlx(puzzle):
    L = _DL[:]; R = _DR[:]; U = _DU[:]; D = _DD[:]; C = _DC[:]; S = _DS[:]
    ROWID = _DROWID
    sol_rows = []

    def cover(c):
        L[R[c]] = L[c]
        R[L[c]] = R[c]
        i = D[c]
        while i != c:
            j = R[i]
            while j != i:
                D[U[j]] = D[j]
                U[D[j]] = U[j]
                S[C[j]] -= 1
                j = R[j]
            i = D[i]

    def uncover(c):
        i = U[c]
        while i != c:
            j = L[i]
            while j != i:
                S[C[j]] += 1
                D[U[j]] = j
                U[D[j]] = j
                j = L[j]
            i = U[i]
        L[R[c]] = c
        R[L[c]] = c

    for i, ch in enumerate(puzzle):
        if ch != "0" and ch != ".":
            node = _DROW_FIRST[i * 9 + (ord(ch) - 49)]
            sol_rows.append(ROWID[node])
            j = node
            while True:
                cover(C[j])
                j = R[j]
                if j == node:
                    break

    def search():
        if R[0] == 0:
            return True
        c = R[0]
        best = S[c]
        j = R[c]
        while j != 0:
            if S[j] < best:
                best = S[j]
                c = j
                if best <= 1:
                    break
            j = R[j]
        if best == 0:
            return False
        cover(c)
        r = D[c]
        while r != c:
            sol_rows.append(ROWID[r])
            j = R[r]
            while j != r:
                cover(C[j])
                j = R[j]
            if search():
                return True
            j = L[r]
            while j != r:
                uncover(C[j])
                j = L[j]
            sol_rows.pop()
            r = D[r]
        uncover(c)
        return False

    if not search():
        return None
    out = ["0"] * 81
    for rid in sol_rows:
        out[(rid // 81) * 9 + (rid % 81) // 9] = str(rid % 9 + 1)
    return "".join(out)


def solve(puzzle):
    if len(puzzle) != 81:
        return None
    try:
        return _solve_bitmask(puzzle)
    except _TooHard:
        return _solve_dlx(puzzle)


# ---------- Entry point untuk grader make.fun ----------
import os


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    if not names:
        names = os.listdir(in_dir)
    name = names[0]
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(in_dir, name), "r", encoding="utf-8") as f:
        lines = [ln.strip() for ln in f.read().splitlines()]
    lines = [ln for ln in lines if ln]
    n = int(lines[0])
    puzzles = lines[1:1 + n]
    out_lines = []
    for p in puzzles:
        sol = solve(p)
        out_lines.append(sol if sol else p)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
