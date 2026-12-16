"""32 Road Networks: fastest Python shortest paths.

Multi-source Dijkstra per map.  The choices that matter at 30k-80k
roads per test, all measured locally against plainer variants:

* Parse in bulk: newline->space in C, split on single spaces in C,
  then map(int, ...) -- no per-line Python work.
* Build adjacency by zipping one iterator over the flat int list
  three ways (zip(it, it, it)), which beat index arithmetic by ~20%.
* Heap entries and packed edges are single ints (dist<<13|node,
  weight<<13|node; nodes < 8192), so the C _heapq compares plain
  ints and no tuples are allocated.  Importing _heapq directly
  skips compiling heapq.py on every run.
* When roads are dense enough that parallel roads must abound
  (m > n*n/2), or sparse enough that dict items beat bit unpacking
  (m <= 6n), adjacency is a list of dicts keeping only the shortest
  parallel road per neighbour.
* When a sample of road lengths is small (<= 32) the exact maximum
  is tracked while building; if it stays <= 32 a Dial bucket queue
  (circular, power-of-two size) replaces the heap.
* Reachable count and distance sum accumulate as nodes settle, so
  unreachable nodes need no final scan.
"""
import os
from _heapq import heappop, heappush


def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [n for n in os.listdir(inp) if n.endswith(".in")][0]
    with open(os.path.join(inp, name), "rb") as f:
        parts = f.read().replace(b"\n", b" ").split(b" ")
    if parts[-1] == b"":
        parts.pop()
    a = list(map(int, parts))
    i = 1
    lines = []
    pop = heappop
    push = heappush
    for _ in range(a[0]):
        n, m, s = a[i], a[i + 1], a[i + 2]
        i += 3
        hubs = a[i:i + s]
        i += s
        end = i + 3 * m
        if s == n or m == 0:
            lines.append(f"{s} 0")
            i = end
            continue
        # Small-weight candidate? Sample up to 256 road lengths.
        k = m if m < 256 else 256
        small = max(a[i + 2:i + 2 + 3 * k:3]) <= 32
        mx = 0
        seg = a[i:end]
        i = end
        it = iter(seg)
        if m > n * n // 2 or m <= 6 * n:
            adj = [{} for _ in range(n)]
            if small:
                for u, v, w in zip(it, it, it):
                    if w > mx:
                        mx = w
                    d = adj[u]
                    if w < d.get(v, 1 << 30):
                        d[v] = w
            else:
                mx = 33
                for u, v, w in zip(it, it, it):
                    d = adj[u]
                    if w < d.get(v, 1 << 30):
                        d[v] = w
            dist = [1 << 62] * n
            count = total = 0
            if mx <= 32:
                size = 1
                while size <= mx:
                    size <<= 1
                mask = size - 1
                buckets = [[] for _ in range(size)]
                pending = 0
                for h in hubs:
                    dist[h] = 0
                    buckets[0].append(h)
                    pending += 1
                cur = 0
                while pending:
                    b = buckets[cur & mask]
                    if not b:
                        cur += 1
                        continue
                    u = b.pop()
                    pending -= 1
                    if dist[u] != cur:
                        continue
                    count += 1
                    total += cur
                    for v, w in adj[u].items():
                        nd = cur + w
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd & mask].append(v)
                            pending += 1
            else:
                heap = []
                for h in hubs:
                    dist[h] = 0
                    heap.append(h)
                while heap:
                    x = pop(heap)
                    d = x >> 13
                    u = x & 8191
                    if d != dist[u]:
                        continue
                    count += 1
                    total += d
                    for v, w in adj[u].items():
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            push(heap, (nd << 13) | v)
        else:
            adj = [[] for _ in range(n)]
            if small:
                for u, v, w in zip(it, it, it):
                    if w > mx:
                        mx = w
                    adj[u].append((w << 13) | v)
            else:
                mx = 33
                for u, v, w in zip(it, it, it):
                    adj[u].append((w << 13) | v)
            dist = [1 << 62] * n
            count = total = 0
            if mx <= 32:
                size = 1
                while size <= mx:
                    size <<= 1
                mask = size - 1
                buckets = [[] for _ in range(size)]
                pending = 0
                for h in hubs:
                    dist[h] = 0
                    buckets[0].append(h)
                    pending += 1
                cur = 0
                while pending:
                    b = buckets[cur & mask]
                    if not b:
                        cur += 1
                        continue
                    u = b.pop()
                    pending -= 1
                    if dist[u] != cur:
                        continue
                    count += 1
                    total += cur
                    for e in adj[u]:
                        nd = cur + (e >> 13)
                        v = e & 8191
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd & mask].append(v)
                            pending += 1
            else:
                heap = []
                for h in hubs:
                    dist[h] = 0
                    heap.append(h)
                while heap:
                    x = pop(heap)
                    d = x >> 13
                    u = x & 8191
                    if d != dist[u]:
                        continue
                    count += 1
                    total += d
                    for e in adj[u]:
                        nd = d + (e >> 13)
                        v = e & 8191
                        if nd < dist[v]:
                            dist[v] = nd
                            push(heap, (nd << 13) | v)
        lines.append(f"{count} {total}")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(lines) + "\n")


main()
