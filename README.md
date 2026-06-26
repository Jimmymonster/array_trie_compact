# array_trie_compact

A **cache-friendly array trie** for multi-keyword matching. Children are packed into a
single contiguous array with **zero fragmentation**, so traversal stays in flat,
locality-friendly memory instead of chasing pointers across objects.

## What it is

`CompressedArrayTrie` builds a temporary dict-trie from a keyword set, then flattens it
into three arrays:

| Array | Holds |
|---|---|
| `end`         | is this node the end of a keyword? |
| `child_index` | `(start, end)` slice into `children` for each node |
| `children`    | `(char, child_id)` pairs, sorted by char |

The trick is the **DFS id assignment**: by numbering nodes depth-first, all children of a
node receive *consecutive* ids, so they can be packed into `children` with no gaps.
`print_detailed_stats()` verifies this — utilization is always 100% (`ZERO FRAGMENTATION`).

Lookups binary-search the sorted child slice:

```python
start, end = self.child_index[node]   # this node's children
# binary search children[start:end] for the target character
```

The structure is **immutable by design** — build (or rebuild) from a fixed keyword set;
no per-key insert/delete. Giving up mutability is what allows the gap-free packing.

## Why it's interesting

- **Memory locality.** A pointer trie scatters nodes across the heap; this packs the whole
  structure into flat arrays, which is far friendlier to the CPU cache during traversal.
- **Zero fragmentation by construction.** DFS ordering guarantees contiguous child blocks —
  no wasted slots, no compaction pass. The trie self-checks this.
- **Binary-searched children.** Children are kept char-sorted, so each step is
  `O(log k)` over a node's `k` children rather than a linear scan.
- **Practical target: dictionary matching.** Finds every occurrence of any keyword in a
  text — e.g. matching a list of names/terms inside Thai text that has no word boundaries.

## Run it

No dependencies beyond the standard library, so any Python 3 works.

Run the demo:

```bash
python use.py
```

Run the test suite (correctness, integrity check, fragmentation/stats across several cases):

```bash
python test.py
```

## API

```python
from Trie_dict import CompressedArrayTrie

trie = CompressedArrayTrie()
trie.build(['cat', 'car', 'card', 'care'])

trie.search_positions(text)    # -> [start, ...] where any keyword begins
trie.search_all_matches(text)  # -> [(start, end, matched_text), ...]

trie.verify_integrity(keywords)  # confirm the packed trie == the original key set
trie.print_detailed_stats()      # node/children counts + fragmentation report
```

## Status

A learning project focused on cache-friendly trie layout and zero-fragmentation packing.
Working and runnable, with a small test suite covering prefixes, single chars, empty/no-match,
and a larger keyword set. Immutable once built.
