# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun bounty](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rorkyendo/road-networks-fastest-shortest-paths/rank.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rorkyendo/road-networks-fastest-shortest-paths/reward.svg)](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Entry for the make.fun competition
[32 Road Networks: Fastest Python Shortest Paths](https://make.fun/c/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5):
for each of up to 32 directed weighted maps, print the number of nodes
reachable from the dispatch hubs and the sum of their shortest
distances, as fast as possible in Python within 0.75 s per test.

## Approach

Multi-source Dijkstra per map, with the constant factors squeezed
where local measurement showed they matter (30k-80k roads per test):

- **Bulk parse.** Newlines become spaces and the input splits on
  single spaces, both in C, then `map(int, ...)` converts. No
  per-line Python work.
- **Zip-iterator adjacency build.** `zip(it, it, it)` over one
  iterator of the flat int list reads each road's `u v w` without
  index arithmetic (about 20% faster than a `while` index loop in
  local benchmarks).
- **Packed ints, C heap.** Heap entries are `dist<<13|node` and
  packed edges are `weight<<13|node` (nodes < 8192), so `_heapq`
  compares plain ints and no tuples are allocated. Importing
  `_heapq` directly skips compiling `heapq.py` on every run.
- **Dict adjacency where it wins.** When parallel roads must abound
  (`m > n*n/2`) or the map is sparse (`m <= 6n`), adjacency is a
  list of dicts keeping only the shortest parallel road per
  neighbour; dense 50-node/25,000-road maps ran about 30% faster.
- **Dial buckets for small weights.** If a sample of road lengths
  is at most 32, the exact maximum is tracked while building; when
  it stays at most 32, a circular Dial bucket queue replaces the
  heap (zero-length-road maps are the target).
- **Settle-time accounting.** Reachable count and distance sum
  accumulate as nodes settle, so unreachable nodes need no scan.
  All-hub and no-road maps answer immediately.

## Verification

- All three public examples (`ex1-brief`, `ex2-edges`,
  `p1-practice`) match the kit's reference outputs byte for byte.
- 30 randomized suites (1-8 maps each: 1-300 nodes, zero/small/large
  weights, parallel and self roads, unreachable parts, no roads,
  every node a hub) match an independent plain Dijkstra.
- Synthetic hidden-sized tests run well inside the cap locally
  (wall time including interpreter start): two near-largest maps
  (5,000 nodes / 25,000 roads each) about 135 ms, dense maps about
  100 ms, fifteen zero-heavy maps about 135 ms, 32 maps about
  155 ms.

## Run

The grader mounts one test at `/input/<id>.in`; the answer goes to
`/output/<id>.out`, one `count sum` line per map. Locally the
directories come from the environment:

```sh
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```

Standard library only, no network.

## Layout

```
main.py               entrypoint: parse, solve, write answers
.makefun/owner.json   make.fun wallet claim file
LICENSE               MIT
```

## License

MIT -- see `LICENSE`.
