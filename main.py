import os
from heapq import heappop, heappush, heapify


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    append = out.append
    pop = heappop
    push = heappush
    inf = 1 << 62
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        end = pos + 3 * m
        ws = nums[pos + 2:end:3]
        cmax = max(ws) if ws else 0
        adj = [[] for _ in range(n)]
        for u, v, w in zip(nums[pos:end:3], nums[pos + 1:end:3], ws):
            if u != v:
                adj[u].append((v << 20) | w)
        pos = end
        dist = [inf] * n
        count = 0
        total = 0
        if cmax <= 128:
            # Dial's algorithm: circular buckets, window is cmax wide.
            size = cmax + 1
            buckets = [[] for _ in range(size)]
            pending = 0
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    buckets[0].append(h)
                    pending += 1
            d = 0
            idx = 0
            while pending:
                b = buckets[idx]
                if not b:
                    d += 1
                    idx += 1
                    if idx == size:
                        idx = 0
                    continue
                while b:
                    u = b.pop()
                    pending -= 1
                    if dist[u] != d:
                        continue
                    count += 1
                    total += d
                    for e in adj[u]:
                        w = e & 1048575
                        nd = d + w
                        v = e >> 20
                        if nd < dist[v]:
                            dist[v] = nd
                            j = idx + w
                            if j >= size:
                                j -= size
                            buckets[j].append(v)
                            pending += 1
                d += 1
                idx += 1
                if idx == size:
                    idx = 0
        else:
            heap = []
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    heap.append(h)
            heapify(heap)
            while heap:
                x = pop(heap)
                d = x >> 13
                u = x & 8191
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    nd = d + (e & 1048575)
                    v = e >> 20
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        append("%d %d" % (count, total))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for f in os.listdir(in_dir):
        if f.endswith(".in"):
            name = f
            break
    if name is None:
        name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    result = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
