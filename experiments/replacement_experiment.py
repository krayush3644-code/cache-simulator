import subprocess
import re
import csv
import os
import matplotlib.pyplot as plt


# ============================================================
# EXPERIMENT CONFIGURATION
# ============================================================

CACHE_SIZE = 256
BLOCK_SIZE = 16
ASSOCIATIVITY = 4

TRACE_FILE = "traces/replacement_policy.txt"

POLICIES = [
    "fifo",
    "lru"
]

RESULTS_DIR = "results"


# ============================================================
# CREATE RESULTS DIRECTORY
# ============================================================

os.makedirs(
    RESULTS_DIR,
    exist_ok=True
)


# ============================================================
# RUN ONE SIMULATION
# ============================================================

def run_simulation(policy):

    command = [
        "python",
        "src/cache_sim.py",

        "--cache-size",
        str(CACHE_SIZE),

        "--block-size",
        str(BLOCK_SIZE),

        "--associativity",
        str(ASSOCIATIVITY),

        "--replacement-policy",
        policy,

        "--trace",
        TRACE_FILE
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

        print(
            "Could not read cache results."
        )

        return None

    return {
        "policy": policy.upper(),
        "hits": int(hits_match.group(1)),
        "misses": int(misses_match.group(1)),
        "hit_rate": float(
            hit_rate_match.group(1)
        ),
        "miss_rate": float(
            miss_rate_match.group(1)
        )
    }


# ============================================================
# RUN FIFO AND LRU
# ============================================================

results = []

print()
print("========================================")
print("       FIFO vs LRU EXPERIMENT")
print("========================================")

print()
print(f"Cache size    : {CACHE_SIZE} B")
print(f"Block size    : {BLOCK_SIZE} B")
print(f"Associativity : {ASSOCIATIVITY}-way")
print(f"Trace         : {TRACE_FILE}")
print()


for policy in POLICIES:

    print(
        f"Testing: {policy.upper()}"
    )

    result = run_simulation(
        policy
    )

    if result is not None:

        results.append(
            result
        )


# ============================================================
# DISPLAY RESULTS
# ============================================================

print()
print("========================================")
print("       REPLACEMENT POLICY RESULTS")
print("========================================")

print(
    f"{'Policy':>10}"
    f"{'Hits':>10}"
    f"{'Misses':>10}"
    f"{'Hit Rate':>12}"
)

print("-" * 45)


for result in results:

    print(
        f"{result['policy']:>10}"
        f"{result['hits']:>10}"
        f"{result['misses']:>10}"
        f"{result['hit_rate']:>11.2f}%"
    )


# ============================================================
# SAVE CSV
# ============================================================

csv_file = os.path.join(
    RESULTS_DIR,
    "replacement_policy_results.csv"
)


with open(
    csv_file,
    "w",
    newline=""
) as file:

    fieldnames = [
        "policy",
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

    writer.writerows(
        results
    )


print()
print(
    f"Results saved to: {csv_file}"
)


# ============================================================
# CREATE GRAPH
# ============================================================

policies = []

hit_rates = []

for result in results:

    policies.append(
        result["policy"]
    )

    hit_rates.append(
        result["hit_rate"]
    )


plt.figure()

plt.bar(
    policies,
    hit_rates
)

plt.xlabel(
    "Replacement Policy"
)

plt.ylabel(
    "Hit Rate (%)"
)

plt.title(
    "FIFO vs LRU Cache Replacement"
)

plt.grid(
    axis="y"
)


graph_file = os.path.join(
    RESULTS_DIR,
    "fifo_vs_lru.png"
)


plt.savefig(
    graph_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# COMPARISON
# ============================================================

if len(results) == 2:

    fifo = next(
        r for r in results
        if r["policy"] == "FIFO"
    )

    lru = next(
        r for r in results
        if r["policy"] == "LRU"
    )

    improvement = (
        lru["hit_rate"]
        - fifo["hit_rate"]
    )

    print()
    print("========================================")
    print("           POLICY COMPARISON")
    print("========================================")

    print(
        f"FIFO hit rate : "
        f"{fifo['hit_rate']:.2f}%"
    )

    print(
        f"LRU hit rate  : "
        f"{lru['hit_rate']:.2f}%"
    )

    print(
        f"LRU improvement : "
        f"{improvement:.2f} percentage points"
    )


print()
print("========================================")
print("           GRAPH GENERATED")
print("========================================")

print(
    "results/fifo_vs_lru.png"
)

print("========================================")