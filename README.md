# 32 Road Networks: Fastest Python Shortest Paths

Multi-source Dijkstra over every map in `/input/<id>.in`, writing one
`reachable_count distance_sum` line per map to `/output/<id>.out`.

Approach, chosen by measuring the parse/solve split (they are comparable):

- **Parse in C**: input is digits, spaces and newlines, so a single
  `bytes.translate` turns separators into commas and the C JSON scanner
  (`_json.make_scanner`, without importing the Python `json` package)
  extracts all integers in one C loop. Fallbacks use the C unpickler over
  a transformed stream, then `split`/`map(int)`.
- **Interleaved adjacency**: per-node `[v, w, v, w, ...]` lists built from
  strided slices of the flat integer tuple; no per-edge tuples and no
  packed-edge unpacking in the hot loop.
- **Adaptive solver**: small integer weights use Dial buckets (dict from
  distance to nodes, heap over bucket distances only); large weights use
  a binary heap of packed `(dist << 13 | node)` integers via `_heapq`.
  Count and sum accumulate as nodes settle, with early exit once every
  node has settled.

Standard library only, single file `main.py`.
