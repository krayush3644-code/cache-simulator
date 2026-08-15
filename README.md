# CPU Cache Simulator

A configurable CPU cache simulator and performance analysis framework developed in Python to study cache organization, memory locality, replacement policies, and cache performance.

## Features

- 32-bit memory address simulation
- Tag, index, and offset extraction
- Configurable cache size, block size, and associativity
- Direct-mapped and set-associative caches
- LRU and FIFO replacement policies
- Cache hit/miss statistics
- Synthetic memory workload generation
- Automated performance experiments
- CSV result generation
- Performance visualization using Matplotlib

## Project Architecture

The simulator models the basic operation of a CPU cache:

```text
Memory Address
      |
      v
+-----------------------------+
| Tag | Index / Set | Offset |
+-----------------------------+
      |
      v
Select Cache Set
      |
      v
Search Cache Ways
      |
   +--+--+
   |     |
  HIT   MISS
   |     |
   v     v
Return  Fetch block
data    from memory
           |
           v
    Replacement policy
           |
           v
      Store block
       in cache
```

## Cache Configuration

The simulator accepts:

- Cache size
- Block size
- Associativity
- Replacement policy
- Memory trace file

Example:

```bash
python src/cache_sim.py --cache-size 256 --block-size 16 --associativity 4 --replacement-policy lru --trace traces/sequential.txt
```

## Address Decomposition

For a 32-bit address:

```text
+----------------+---------------+--------------+
|      Tag       |     Index     |    Offset    |
+----------------+---------------+--------------+
```

### Offset

```text
Offset bits = log2(Block Size)
```

### Index

```text
Number of Sets =
Cache Size / (Block Size x Associativity)

Index bits = log2(Number of Sets)
```

### Tag

```text
Tag bits =
Address bits - Index bits - Offset bits
```

## Replacement Policies

### LRU — Least Recently Used

LRU replaces the cache block that has not been accessed for the longest time.

The simulator tracks `last_used` for each cache line.

### FIFO — First-In, First-Out

FIFO replaces the block that entered the cache first.

The simulator tracks `inserted_at` for each cache line.

## Workloads

The project contains several synthetic workloads.

### Sequential

Sequential memory accesses demonstrate spatial locality.

### Temporal

A small working set is repeatedly accessed to demonstrate temporal locality.

### Strided

Memory locations are accessed with a fixed stride to study reduced spatial locality.

### Random

Random memory accesses model poor locality.

### Conflict

Multiple memory blocks are deliberately mapped to the same cache set to study conflict misses and associativity.

### Replacement Policy

A specialized workload is used to compare FIFO and LRU replacement.

## Experiments

The project evaluates:

- Cache size
- Block size
- Associativity
- Memory access pattern
- Replacement policy

The experiments automatically generate CSV performance data and graphs.

## Experimental Results

### 1. Workload Comparison

Configuration:

```text
Cache size    : 256 B
Block size    : 16 B
Associativity : 1-way
```

| Workload | Hit Rate |
|---|---:|
| Temporal | 99.96% |
| Sequential | 75.00% |
| Random | 0.07% |
| Strided | 0.00% |
| Conflict | 0.00% |

![Workload Hit Rate](results/workload_vs_hit_rate.png)

These results demonstrate how strongly cache performance depends on memory access locality.

---

### 2. Cache Size / Block Size / Associativity

The configuration experiment evaluates multiple cache sizes, block sizes, and associativities.

![Cache Size vs Hit Rate](results/cache_size_vs_hit_rate.png)

![Associativity vs Hit Rate](results/associativity_vs_hit_rate.png)

![Block Size vs Hit Rate](results/block_size_vs_hit_rate.png)

---

### 3. Associativity and Conflict Misses

Configuration:

```text
Cache size : 256 B
Block size : 16 B
```

| Associativity | Hit Rate |
|---:|---:|
| 1-way | 0.00% |
| 2-way | 0.00% |
| 4-way | 0.00% |
| 8-way | 99.96% |

![Associativity Conflict Experiment](results/associativity_conflict.png)

The conflict workload contains eight blocks competing for the same cache set. Increasing associativity to eight ways allows all eight blocks to coexist, eliminating repeated conflict evictions.

---

### 4. FIFO vs LRU

Configuration:

```text
Cache size    : 256 B
Block size    : 16 B
Associativity : 4-way
```

| Replacement Policy | Hit Rate |
|---|---:|
| FIFO | 9.09% |
| LRU | 18.18% |

![FIFO vs LRU](results/fifo_vs_lru.png)

For this workload, LRU achieved a 9.09 percentage-point improvement over FIFO by retaining recently accessed blocks.

## Running the Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the simulator:

```bash
python src/cache_sim.py --cache-size 256 --block-size 16 --associativity 4 --replacement-policy lru --trace traces/sequential.txt
```

Generate workloads:

```bash
python experiments/generate_trace.py
```

Generate the replacement-policy workload:

```bash
python experiments/generate_replacement_trace.py
```

Run cache configuration experiments:

```bash
python experiments/experiment.py
```

Run workload comparison:

```bash
python experiments/workload_experiment.py
```

Run associativity experiment:

```bash
python experiments/associativity_experiment.py
```

Run FIFO vs LRU experiment:

```bash
python experiments/replacement_experiment.py
```

## Results

Generated CSV data and graphs are stored in:

```text
results/
```

## Technologies

- Python
- Computer Architecture
- Cache Memory
- Data Structures
- Matplotlib
- CSV-based performance analysis

## Key Takeaways

1. Temporal locality can produce very high hit rates when the working set fits inside the cache.
2. Sequential accesses benefit from spatial locality.
3. Random accesses generally provide poor cache locality.
4. Increasing associativity can reduce conflict misses.
5. LRU can outperform FIFO when recent access patterns contain useful temporal locality.

## Future Improvements

- Multi-level L1/L2 cache simulation
- Write-through and write-back policies
- Write-allocate and no-write-allocate policies
- AMAT calculation
- Multi-core cache simulation
- Cache coherence protocols
- More realistic CPU memory traces
