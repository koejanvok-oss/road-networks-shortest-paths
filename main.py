"""Fastest multi-source shortest paths over up to 32 road maps.

Design (measured, parse and solve are comparable halves):
- Parse: the input is digits, spaces and newlines only, so one C-level
  bytes.translate turns separators into commas and the C JSON scanner
  (_json.make_scanner, avoiding the Python json package and its compile
  cost) extracts every integer in one C loop. Fallbacks: the C unpickler
  over a transformed byte stream, then split/map(int).
- Build: per-node interleaved [v, w, v, w, ...] lists, filled from three
  strided slices of the flat integer tuple (all slicing in C). No tuples,
  no packed-edge unpacking in the hot loop; the weight slice doubles as
  the wmax probe.
- Solve: adaptive. Small integer weights (wmax <= 2048) use Dial buckets
  keyed by distance in a dict, with a heap over bucket keys only, so most
  relaxations are a dict lookup instead of a heap push. Large weights use
  a binary heap of packed (dist << 13 | node) integers via _heapq.
  Both accumulate count/sum when a node settles and stop as soon as every
  node has settled, skipping stale heap/bucket entries.
"""
from os import listdir
from _heapq import heappush, heappop

_INF = 1 << 62
_COMMA = bytes.maketrans(b" \n", b",,")


class _Ctx:
    pass


def _parse(data):
    try:
        from _json import make_scanner

        ctx = _Ctx()
        ctx.object_hook = None
        ctx.object_pairs_hook = None
        ctx.parse_int = int
        ctx.parse_float = float
        ctx.parse_constant = int
        ctx.strict = True
        ctx.memo = {}
        scan = make_scanner(ctx)
        # ascii decode measured ~10% faster than utf-8/latin-1 here; the
        # translated stream is digits and commas only.
        return scan("[" + data[:-1].translate(_COMMA).decode("ascii") + "]", 0)[0]
    except Exception:
        pass
    try:
        from _pickle import loads

        return loads(
            b"(I" + data[:-1].replace(b"\n", b"\nI").replace(b" ", b"\nI") + b"\nt."
        )
    except Exception:
        return list(map(int, data.split()))


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    a = _parse(data)
    push = heappush
    pop = heappop
    inf = _INF
    out = []
    p = 1
    for _ in range(a[0]):
        n = a[p]
        m = a[p + 1]
        s = a[p + 2]
        p += 3
        hubs = a[p:p + s]
        p += s
        end = p + 3 * m
        ws = a[p + 2:end:3]
        adj = [[] for _ in range(n)]
        for u, v, w in zip(a[p:end:3], a[p + 1:end:3], ws):
            au = adj[u]
            au.append(v)
            au.append(w)
        p = end
        dist = [inf] * n
        cnt = 0
        tot = 0
        if m and max(ws) <= 2048:
            # Dial buckets: dict distance -> nodes, heap over distances.
            buckets = {0: list(hubs)}
            for h in hubs:
                dist[h] = 0
            keys = [0]
            get = buckets.get
            bpop = buckets.pop
            while keys and cnt < n:
                d = pop(keys)
                bucket = bpop(d, None)
                if bucket is None:
                    continue
                for u in bucket:
                    if d != dist[u]:
                        continue
                    cnt += 1
                    tot += d
                    it = iter(adj[u])
                    for v in it:
                        nd = d + next(it)
                        if nd < dist[v]:
                            dist[v] = nd
                            bb = get(nd)
                            if bb is None:
                                buckets[nd] = [v]
                                push(keys, nd)
                            else:
                                bb.append(v)
        else:
            heap = []
            for h in hubs:
                dist[h] = 0
                push(heap, h)
            while heap:
                x = pop(heap)
                d = x >> 13
                u = x & 8191
                if d != dist[u]:
                    continue
                cnt += 1
                tot += d
                if cnt == n:
                    break
                it = iter(adj[u])
                for v in it:
                    nd = d + next(it)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        out.append(f"{cnt} {tot}")
    with open("/output/" + name.rsplit(".", 1)[0] + ".out", "w") as fh:
        fh.write("\n".join(out) + "\n")


main()
