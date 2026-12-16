# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/koejanvok-oss/road-networks-shortest-paths/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/koejanvok-oss/road-networks-shortest-paths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

<sub>Entered on [make.fun](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>

Multi-source Dijkstra over up to 32 directed weighted road networks.
For each map it prints the count of nodes reachable from the nearest hub
and the sum of their shortest distances.

## Approach

- Bulk-parse every integer at once (`map(int, data.split())`).
- Adjacency as packed integers `(v << 20) | w` in per-node lists,
  built with a zip over strided slices; self-loops dropped.
- Heap entries packed as one integer `(distance << 13) | node`, stale
  entries skipped, count and sum accumulated as nodes settle.
- When a map's longest road is at most 128, Dial's algorithm with
  circular buckets replaces the binary heap.

## Run

The grader mounts one test at `/input/<id>.in` and reads
`/output/<id>.out` (directories overridable via `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR`):

```sh
python3 -P -s main.py
```

MIT licensed.
