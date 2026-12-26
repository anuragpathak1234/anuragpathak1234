# Study Cache Replay

A study app has room for two pages in memory. You open graphs, stacks, graphs again, then trees. **Which page should the app drop to make room for trees?**

[StudyCache.java](StudyCache.java) replays each visit through two caches. A **hit** means the page was already in memory. A **load** means the app had to fetch it. All page requests are simulated locally.

## Try it

Use JDK 21 in this folder. No dependencies are required.

```sh
java StudyCache.java
```

```text
5 requests | 2 cache slots
Page    FIFO               LRU
graphs  load               load
stacks  load               load
graphs  hit                hit
trees   load, drop graphs  load, drop stacks
graphs  load, drop stacks  hit
Page loads | FIFO 4 | LRU 3
```

- **FIFO** (first in, first out) drops graphs because it arrived first.
- **LRU** (least recently used) drops stacks because graphs was just revisited.

Now change only the last request. The first argument sets the number of slots. The rest are page IDs in visit order.

```sh
java StudyCache.java 2 graphs stacks graphs trees stacks
```

FIFO now needs **3 loads** and LRU needs **4**. The better policy depends on which pages students revisit.

## Implementation and checks

Java’s `LinkedHashMap` keeps keys in insertion order for FIFO and access order for LRU. A successful `get` refreshes the page in access order. When the cache is full, `pollFirstEntry()` removes the oldest entry under the selected policy.

```sh
javac StudyCache.java StudyCacheTest.java
java StudyCacheTest
```

[The tests](StudyCacheTest.java) cover both examples, a one-slot cache, repeated visits and invalid inputs. A separate check uses timestamps to verify each hit, eviction and cumulative load count across 100 synthetic sequences of 25 requests, four capacities and both policies.

**Limits.** Both caches start empty. Each page takes one slot and each miss costs one load. The simulation ignores page size, expiry and network latency.

**10-minute exercise.** Add a line to `replay` that prints how many hits each policy had. Subtract the loads from `requests.length`. The default example should give FIFO 1 hit and LRU 2 hits.

Developed with AI assistance from ChatGPT. All examples are fictional.
