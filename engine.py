"""English draughts in 4 KB: bitboards, alpha-beta with a table, killers and history."""
import json
import os
import urllib.request as net

BLACK, WHITE = 0, 1
MATE = 100000
INF = 1000000
FILES = "abcdefgh"


def bits(mask):
    while mask:
        low = mask & -mask
        yield low
        mask ^= low


def name(sq):
    return FILES[sq & 7] + str((sq >> 3) + 1)


def targets(sq, dirs):
    r, f = divmod(sq, 8)
    out = 0
    for dr, df in dirs:
        nr, nf = r + dr, f + df
        if 0 <= nr < 8 and 0 <= nf < 8:
            out |= 1 << (nr * 8 + nf)
    return out


FWD = (((1, -1), (1, 1)), ((-1, -1), (-1, 1)))
ALL4 = ((1, -1), (1, 1), (-1, -1), (-1, 1))
DOUBLE = tuple((2 * dr, 2 * df) for dr, df in ALL4)
STEP = tuple(tuple(targets(q, FWD[s]) for q in range(64)) for s in (0, 1))
KSTEP = tuple(targets(q, ALL4) for q in range(64))
LEAP = tuple(tuple(targets(q, tuple((2 * dr, 2 * df) for dr, df in FWD[s])) for q in range(64)) for s in (0, 1))
KLEAP = tuple(targets(q, DOUBLE) for q in range(64))


def parse(text):
    board, side, _ = text.split()
    bm = bk = wm = wk = 0
    for i, ch in enumerate(board):
        r = i >> 2
        bit = 1 << (r * 8 + (i & 3) * 2 + (r & 1))
        if ch == "b":
            bm |= bit
        elif ch == "B":
            bk |= bit
        elif ch == "w":
            wm |= bit
        elif ch == "W":
            wk |= bit
    return (bm, bk, wm, wk, BLACK if side == "b" else WHITE)


def walk(side, start, sq, king, blocked, them, caps, path, out):
    leaps = (KLEAP if king else LEAP[side])[sq] & ~blocked
    more = False
    for land_bit in bits(leaps):
        land = land_bit.bit_length() - 1
        mid = (sq + land) >> 1
        if not (them >> mid) & 1:
            continue
        more = True
        taken = caps | 1 << mid
        route = path + (land,)
        if not king and ((land_bit & 0xFF00000000000000 and side == 0)
                         or (land_bit & 0xFF and side == 1)):
            out.append((start | land << 6 | taken << 12, route))
        else:
            walk(side, start, land, king, blocked ^ 1 << mid, them ^ 1 << mid,
                 taken, route, out)
    if not more and caps:
        out.append((start | sq << 6 | caps << 12, path))


def captures(state):
    bm, bk, wm, wk, side = state
    mine = (wm | wk) if side else (bm | bk)
    them = (bm | bk) if side else (wm | wk)
    occ = bm | bk | wm | wk
    kg = bk | wk
    raw = []
    for b in bits(mine):
        sq = b.bit_length() - 1
        walk(side, sq, sq, kg & b, occ ^ b, them, 0, (sq,), raw)
    seen = set()
    out = []
    for mv, route in raw:
        key = (mv & 63, mv >> 6 & 63, mv >> 12)
        if key not in seen:
            seen.add(key)
            out.append((mv, route))
    return out


def moves(state):
    caps = captures(state)
    if caps:
        return [mv for mv, _ in caps]
    bm, bk, wm, wk, side = state
    mine = (wm | wk) if side else (bm | bk)
    occ = bm | bk | wm | wk
    kg = bk | wk
    out = []
    for b in bits(mine):
        sq = b.bit_length() - 1
        for land in bits((KSTEP[sq] if kg & b else STEP[side][sq]) & ~occ):
            out.append(sq | (land.bit_length() - 1) << 6)
    return out


def play(state, mv):
    bm, bk, wm, wk, side = state
    f, t, c = mv & 63, mv >> 6 & 63, mv >> 12
    src, dst = 1 << f, 1 << t
    if side == 0:
        if bk & src:
            bk ^= src
            bk |= dst
        else:
            bm ^= src
            if t >= 56:
                bk |= dst
            else:
                bm |= dst
        wm &= ~c
        wk &= ~c
    else:
        if wk & src:
            wk ^= src
            wk |= dst
        else:
            wm ^= src
            if t < 8:
                wk |= dst
            else:
                wm |= dst
        bm &= ~c
        bk &= ~c
    return (bm, bk, wm, wk, 1 - side)


def has_capture(state):
    bm, bk, wm, wk, side = state
    mine = (wm | wk) if side else (bm | bk)
    them = (bm | bk) if side else (wm | wk)
    occ = bm | bk | wm | wk
    for b in bits(mine):
        sq = b.bit_length() - 1
        for land in bits(KSTEP[sq] & ~occ):
            if (them >> ((sq + land.bit_length() - 1) >> 1)) & 1:
                return True
    return False


def can_move(state):
    bm, bk, wm, wk, side = state
    mine = (wm | wk) if side else (bm | bk)
    occ = bm | bk | wm | wk
    kg = bk | wk
    for b in bits(mine):
        sq = b.bit_length() - 1
        if (KSTEP[sq] if kg & b else STEP[side][sq]) & ~occ:
            return True
    return False


MAN_T = tuple(r * 2 + (3 if 2 <= r <= 5 and 2 <= f <= 5 else 0)
              + (8 if r == 0 and f in (2, 6) else 4 if r == 0 and f == 4 else 0)
              for r in range(8) for f in range(8))
KING_T = tuple(3 * (min(f, 7 - f) + min(r, 7 - r)) - 6
               for r in range(8) for f in range(8))


def evaluate(state):
    bm, bk, wm, wk, side = state
    mat = 100 * (bm.bit_count() - wm.bit_count()) + 160 * (bk.bit_count() - wk.bit_count())
    pos = 0
    for b in bits(bm):
        pos += MAN_T[b.bit_length() - 1]
    for b in bits(wm):
        pos -= MAN_T[(b.bit_length() - 1) ^ 56]
    for b in bits(bk):
        pos += KING_T[b.bit_length() - 1]
    for b in bits(wk):
        pos -= KING_T[(b.bit_length() - 1) ^ 56]
    val = mat + pos
    val += mat * (24 - (bm | bk | wm | wk).bit_count()) // 96
    return val if side == BLACK else -val


class Cut(Exception):
    pass


class Engine:
    def __init__(self, budget):
        self.budget = budget
        self.nodes = 0
        self.tt = {}
        self.killer = {}
        self.hist = {}

    def order(self, ms, ttm, ply):
        near = self.killer.get(ply, ())

        def key(m):
            if m == ttm:
                return (0, 0)
            c = m >> 12
            if c:
                return (1, -c.bit_count())
            if m in near:
                return (2, near.index(m))
            return (3, -self.hist.get(m & 4095, 0))

        return sorted(ms, key=key)

    def ab(self, state, depth, alpha, beta, ply, quiet):
        self.nodes += 1
        if self.nodes > self.budget:
            raise Cut
        if quiet >= 40:
            return 0
        ttm = None
        e = self.tt.get(state)
        if e is not None:
            ed, flag, val, ttm = e
            if ed >= depth:
                if flag == 0:
                    return val
                if flag == 1 and val <= alpha:
                    return val
                if flag == 2 and val >= beta:
                    return val
        if depth <= 0:
            ms = [m for m, _ in captures(state)]
            if not ms:
                return evaluate(state) if can_move(state) else -MATE + ply
        else:
            ms = moves(state)
            if not ms:
                return -MATE + ply
        ms = self.order(ms, ttm, ply)
        best = -INF
        pick = None
        a0 = alpha
        for i, m in enumerate(ms):
            child = play(state, m)
            q = 0 if m >> 12 else quiet + 1
            if i == 0:
                v = -self.ab(child, depth - 1, -beta, -alpha, ply + 1, q)
            else:
                v = -self.ab(child, depth - 1, -alpha - 1, -alpha, ply + 1, q)
                if alpha < v < beta:
                    v = -self.ab(child, depth - 1, -beta, -alpha, ply + 1, q)
            if v > best:
                best, pick = v, m
            if v > alpha:
                alpha = v
            if alpha >= beta:
                if not (m >> 12):
                    near = self.killer.setdefault(ply, [])
                    if m in near:
                        near.remove(m)
                    near.insert(0, m)
                    del near[2:]
                self.hist[m & 4095] = self.hist.get(m & 4095, 0) + depth * depth
                break
        flag = 0 if a0 < best < beta else (1 if best <= a0 else 2)
        self.tt[state] = (depth, flag, best, pick)
        return best

    def best(self, state, maxd=64, quiet=0):
        self.nodes = 0
        self.tt = {}
        self.killer = {}
        self.hist = {}
        pick = None
        for d in range(1, maxd + 1):
            try:
                v = self.ab(state, d, -INF, INF, 0, quiet)
            except Cut:
                break
            pick = self.tt.get(state, (0, 0, 0, None))[3]
            if abs(v) > MATE - 100:
                break
        if pick is None:
            ms = moves(state)
            pick = ms[0] if ms else 0
        return pick


def move_text(state, mv):
    if mv >> 12:
        for m, route in captures(state):
            if m == mv:
                return "".join(name(sq) for sq in route)
    return name(mv & 63) + name(mv >> 6 & 63)


def call(path, body, base):
    req = net.Request(base + path, data=json.dumps(body).encode(),
                      headers={"content-type": "application/json"})
    with net.urlopen(req) as res:
        return json.load(res)


def serve():
    base = os.environ["MAKEFUN_ENV_URL"]
    fixed = os.environ.get("BOT_BUDGET")
    while True:
        r = call("/game", {}, base)
        if r["status"] == "done":
            return
        while r["status"] == "your_move":
            state = parse(r["position"])
            if fixed:
                budget = int(fixed)
            else:
                pc = 32 - r["position"].count(".")
                budget = 26000 if pc >= 16 else 16000 if pc >= 9 else 9000
            mv = Engine(budget).best(state, quiet=int(r["position"].split()[2]))
            txt = move_text(state, mv)
            if txt not in r["legal_moves"]:
                txt = r["legal_moves"][0]
            r = call("/move", {"game": r["game"], "move": txt}, base)


serve()
