import os
import sys
from _heapq import heappush, heappop, heapify

try:
    from _json import make_scanner
except ImportError:  # pragma: no cover - CPython always ships _json
    make_scanner = None


class _ScanCtx:
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None
    strict = True
    memo = {}


_SCAN = make_scanner(_ScanCtx()) if make_scanner is not None else None
_TABLE = bytes.maketrans(b" \n", b",,")


def parse_ints(data):
    """All ints in data, via the C JSON scanner when available.

    The input contract is plain decimal ints separated by single spaces
    and LFs, so turning separators into commas yields a JSON array.
    A trailing 0 element is appended; callers read by index and ignore it.
    """
    if _SCAN is not None:
        text = data.translate(_TABLE).decode("ascii")
        if text and text[-1] == ",":
            return _SCAN("[" + text + "0]", 0)[0]
        return _SCAN("[" + text + ",0]", 0)[0]
    return list(map(int, data.split()))


def solve_flat(a, i, n, m, hubs):
    """Adjacency as interleaved [v, w, v, w, ...] lists + packed heap."""
    adj = [[] for _ in range(n)]
    end = i + 3 * m
    us = a[i:end:3]
    vs = a[i + 1:end:3]
    ws = a[i + 2:end:3]
    for u, v, w in zip(us, vs, ws):
        if u != v:
            lst = adj[u]
            lst.append(v)
            lst.append(w)
    # Small integer weights: bucket (Dial) beats the heap, because many
    # nodes share a distance. The bucket method is exact for any weights,
    # so a strided sample of road lengths is enough to choose it; a full
    # max() scan would cost more than it saves.
    if m and max(ws[::97]) <= 1024:
        return dial(adj, n, hubs)
    dist = [1 << 62] * n
    heap = []
    for h in hubs:
        if dist[h]:
            dist[h] = 0
            heap.append(h)
    heapify(heap)
    push = heappush
    pop = heappop
    cnt = 0
    tot = 0
    while heap:
        code = pop(heap)
        u = code & 8191
        d = code >> 13
        if d != dist[u]:
            continue
        cnt += 1
        tot += d
        if cnt == n:
            break
        it = iter(adj[u])
        for v, w in zip(it, it):
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd << 13) | v)
    return cnt, tot


def dial(adj, n, hubs):
    """Bucket Dijkstra keyed by exact distance (small integer weights)."""
    dist = [1 << 62] * n
    buckets = {0: []}
    keys = [0]
    for h in hubs:
        if dist[h]:
            dist[h] = 0
            buckets[0].append(h)
    push = heappush
    pop = heappop
    cnt = 0
    tot = 0
    while keys:
        d = pop(keys)
        b = buckets.pop(d, None)
        if b is None:
            continue
        while b:
            u = b.pop()
            if dist[u] != d:
                continue
            cnt += 1
            tot += d
            if cnt == n:
                return cnt, tot
            it = iter(adj[u])
            for v, w in zip(it, it):
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    if nd == d:
                        b.append(v)
                    else:
                        bb = buckets.get(nd)
                        if bb is None:
                            buckets[nd] = [v]
                            push(keys, nd)
                        else:
                            bb.append(v)
    return cnt, tot


def solve_matrix(a, i, n, m, hubs):
    """Dense small maps: keep only the cheapest parallel road per pair."""
    inf = 1 << 30
    rows = [[inf] * n for _ in range(n)]
    end = i + 3 * m
    us = a[i:end:3]
    vs = a[i + 1:end:3]
    ws = a[i + 2:end:3]
    for u, v, w in zip(us, vs, ws):
        r = rows[u]
        if w < r[v]:
            r[v] = w
    dist = [1 << 62] * n
    heap = []
    for h in hubs:
        if dist[h]:
            dist[h] = 0
            heap.append(h)
    heapify(heap)
    push = heappush
    pop = heappop
    cnt = 0
    tot = 0
    while heap:
        code = pop(heap)
        u = code & 8191
        d = code >> 13
        if d != dist[u]:
            continue
        cnt += 1
        tot += d
        if cnt == n:
            break
        for v, w in enumerate(rows[u]):
            if w != inf:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
    return cnt, tot


def solve(data):
    if not data.strip():
        return b""
    a = parse_ints(data)
    t = a[0]
    idx = 1
    out = []
    append = out.append
    for _ in range(t):
        n = a[idx]
        m = a[idx + 1]
        s = a[idx + 2]
        idx += 3
        hubs = a[idx:idx + s]
        idx += s
        if m == 0:
            append("%d 0" % len(set(hubs)))
        elif n <= 170 and m * 2 > n * n:
            cnt, tot = solve_matrix(a, idx, n, m, hubs)
            append("%d %d" % (cnt, tot))
        else:
            cnt, tot = solve_flat(a, idx, n, m, hubs)
            append("%d %d" % (cnt, tot))
        idx += 3 * m
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    try:
        names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
    except OSError:
        names = []
    if not names:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    result = solve(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    out_path = os.path.join(out_dir, out_name)
    try:
        with open(out_path, "wb") as f:
            f.write(result)
    except OSError:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(result)


if __name__ == "__main__":
    main()
