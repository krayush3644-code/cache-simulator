import subprocess
import re
import csv
import os
import matplotlib.pyplot as plt


# ============================================================
# EXPERIMENT CONFIGURATION
# ============================================================

CACHE_SIZES = [
    64,
    128,
    256,
    512,
    1024
]

BLOCK_SIZES = [
    8,
    16,
    32
]

ASSOCIATIVITIES = [
    1,
    2,
    4
]


# ============================================================
# CREATE RESULTS DIRECTORY
# ============================================================

RESULTS_DIR = "results"

os.makedirs(RESULTS_DIR, exist_ok=True)


# ============================================================
# RUN ONE CACHE SIMULATION
# ============================================================

def run_simulation(cache_size, block_size, associativity):

    command = [
        "python",
        "src/cache_sim.py",

        "--cache-size",
        str(cache_size),

        "--block-size",
        str(block_size),

        "--associativity",
        str(associativity)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:

        print("Simulation failed:")
        print(result.stderr)

        return None

    output = result.stdout

    hits_match = re.search(
        r"Cache hits\s*:\s*(\d+)",
        output
    )

    misses_match = re.search(
        r"Cache misses\s*:\s*(\d+)",
        output
    )

    hit_rate_match = re.search(
        r"Hit rate\s*:\s*([\d.]+)%",
        output
    )

    miss_rate_match = re.search(
        r"Miss rate\s*:\s*([\d.]+)%",
        output
    )

    if not hits_match:
        print("Could not parse simulator output.")
        return None

    hits = int(hits_match.group(1))

    misses = int(misses_match.group(1))

    hit_rate = float(
        hit_rate_match.group(1)
    )

    miss_rate = float(
        miss_rate_match.group(1)
    )

    return {
        "cache_size": cache_size,
        "block_size": block_size,
        "associativity": associativity,
        "hits": hits,
        "misses": misses,
        "hit_rate": hit_rate,
        "miss_rate": miss_rate
    }


# ============================================================
# RUN ALL EXPERIMENTS
# ============================================================

results = []

print()
print("========================================")
print("       RUNNING CACHE EXPERIMENTS")
print("========================================")
print()


for cache_size in CACHE_SIZES:

    for block_size in BLOCK_SIZES:

        for associativity in ASSOCIATIVITIES:

            if cache_size % block_size != 0:
                continue

            num_lines = cache_size // block_size

            if num_lines % associativity != 0:
                continue

            print(
                f"Testing: "
                f"Cache={cache_size}B, "
                f"Block={block_size}B, "
                f"Assoc={associativity}-way"
            )

            result = run_simulation(
                cache_size,
                block_size,
                associativity
            )

            if result is not None:
                results.append(result)


# ============================================================
# SAVE RESULTS TO CSV
# ============================================================

csv_file = os.path.join(
    RESULTS_DIR,
    "results.csv"
)

with open(
    csv_file,
    "w",
    newline=""
) as file:

    fieldnames = [
        "cache_size",
        "block_size",
        "associativity",
        "hits",
        "misses",
        "hit_rate",
        "miss_rate"
    ]

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()

    writer.writerows(results)


print()
print(f"Results saved to: {csv_file}")


# ============================================================
# PRINT RESULTS TABLE
# ============================================================

print()
print("========================================")
print("             EXPERIMENT RESULTS")
print("========================================")

print(
    f"{'Cache':>8} "
    f"{'Block':>8} "
    f"{'Assoc':>8} "
    f"{'Hits':>8} "
    f"{'Misses':>8} "
    f"{'Hit Rate':>10}"
)

print("-" * 60)

for result in results:

    print(
        f"{result['cache_size']:>8} "
        f"{result['block_size']:>8} "
        f"{result['associativity']:>8} "
        f"{result['hits']:>8} "
        f"{result['misses']:>8} "
        f"{result['hit_rate']:>9.2f}%"
    )


# ============================================================
# GRAPH 1
# CACHE SIZE VS HIT RATE
# ============================================================

plt.figure()

for associativity in ASSOCIATIVITIES:

    hit_rates = []

    cache_sizes_used = []

    for cache_size in CACHE_SIZES:

        matching = [
            r for r in results
            if r["cache_size"] == cache_size
            and r["block_size"] == 16
            and r["associativity"] == associativity
        ]

        if matching:

            cache_sizes_used.append(cache_size)

            hit_rates.append(
                matching[0]["hit_rate"]
            )

    if hit_rates:

        plt.plot(
            cache_sizes_used,
            hit_rates,
            marker="o",
            label=f"{associativity}-way"
        )


plt.xlabel("Cache Size (bytes)")
plt.ylabel("Hit Rate (%)")
plt.title("Cache Size vs Hit Rate")
plt.legend()
plt.grid(True)

plt.savefig(
    os.path.join(
        RESULTS_DIR,
        "cache_size_vs_hit_rate.png"
    ),
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# GRAPH 2
# ASSOCIATIVITY VS HIT RATE
# ============================================================

plt.figure()

for cache_size in CACHE_SIZES:

    hit_rates = []

    associativities_used = []

    for associativity in ASSOCIATIVITIES:

        matching = [
            r for r in results
            if r["cache_size"] == cache_size
            and r["block_size"] == 16
            and r["associativity"] == associativity
        ]

        if matching:

            associativities_used.append(
                associativity
            )

            hit_rates.append(
                matching[0]["hit_rate"]
            )

    if hit_rates:

        plt.plot(
            associativities_used,
            hit_rates,
            marker="o",
            label=f"{cache_size} B cache"
        )


plt.xlabel("Associativity (ways)")
plt.ylabel("Hit Rate (%)")
plt.title("Associativity vs Hit Rate")
plt.xticks(ASSOCIATIVITIES)
plt.legend()
plt.grid(True)

plt.savefig(
    os.path.join(
        RESULTS_DIR,
        "associativity_vs_hit_rate.png"
    ),
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# GRAPH 3
# BLOCK SIZE VS HIT RATE
# ============================================================

plt.figure()

for associativity in ASSOCIATIVITIES:

    hit_rates = []

    block_sizes_used = []

    for block_size in BLOCK_SIZES:

        matching = [
            r for r in results
            if r["cache_size"] == 256
            and r["block_size"] == block_size
            and r["associativity"] == associativity
        ]

        if matching:

            block_sizes_used.append(
                block_size
            )

            hit_rates.append(
                matching[0]["hit_rate"]
            )

    if hit_rates:

        plt.plot(
            block_sizes_used,
            hit_rates,
            marker="o",
            label=f"{associativity}-way"
        )


plt.xlabel("Block Size (bytes)")
plt.ylabel("Hit Rate (%)")
plt.title("Block Size vs Hit Rate")
plt.legend()
plt.grid(True)

plt.savefig(
    os.path.join(
        RESULTS_DIR,
        "block_size_vs_hit_rate.png"
    ),
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# FIND BEST CONFIGURATION
# ============================================================

if results:

    best = max(
        results,
        key=lambda result: result["hit_rate"]
    )

    print()
    print("========================================")
    print("        BEST CONFIGURATION")
    print("========================================")

    print(
        f"Cache size    : "
        f"{best['cache_size']} bytes"
    )

    print(
        f"Block size    : "
        f"{best['block_size']} bytes"
    )

    print(
        f"Associativity : "
        f"{best['associativity']}-way"
    )

    print(
        f"Hit rate      : "
        f"{best['hit_rate']:.2f}%"
    )

    print(
        f"Miss rate     : "
        f"{best['miss_rate']:.2f}%"
    )


# ============================================================
# DONE
# ============================================================

print()
print("========================================")
print("           GRAPHS GENERATED")
print("========================================")

print("results/cache_size_vs_hit_rate.png")
print("results/associativity_vs_hit_rate.png")
print("results/block_size_vs_hit_rate.png")
print("========================================")