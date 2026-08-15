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

ASSOCIATIVITIES = [
    1,
    2,
    4,
    8
]

TRACE_FILE = "traces/conflict.txt"

RESULTS_DIR = "results"


# ============================================================
# CREATE RESULTS DIRECTORY
# ============================================================

os.makedirs(
    RESULTS_DIR,
    exist_ok=True
)


# ============================================================
# RUN ONE CACHE SIMULATION
# ============================================================

def run_simulation(associativity):

    command = [
        "python",
        "src/cache_sim.py",

        "--cache-size",
        str(CACHE_SIZE),

        "--block-size",
        str(BLOCK_SIZE),

        "--associativity",
        str(associativity),

        "--trace",
        TRACE_FILE
    ]


    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )


    # Check for errors

    if result.returncode != 0:

        print("Simulation failed:")
        print(result.stderr)

        return None


    output = result.stdout


    # ========================================================
    # EXTRACT RESULTS
    # ========================================================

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


    hits = int(
        hits_match.group(1)
    )

    misses = int(
        misses_match.group(1)
    )

    hit_rate = float(
        hit_rate_match.group(1)
    )

    miss_rate = float(
        miss_rate_match.group(1)
    )


    return {
        "associativity": associativity,
        "hits": hits,
        "misses": misses,
        "hit_rate": hit_rate,
        "miss_rate": miss_rate
    }


# ============================================================
# RUN ALL ASSOCIATIVITY EXPERIMENTS
# ============================================================

results = []


print()
print("========================================")
print("      ASSOCIATIVITY EXPERIMENT")
print("========================================")

print()
print(f"Cache size    : {CACHE_SIZE} B")
print(f"Block size    : {BLOCK_SIZE} B")
print(f"Workload      : Conflict")
print(f"Trace         : {TRACE_FILE}")
print()


for associativity in ASSOCIATIVITIES:

    print(
        f"Testing: {associativity}-way"
    )


    result = run_simulation(
        associativity
    )


    if result is not None:

        results.append(
            result
        )


# ============================================================
# PRINT RESULTS
# ============================================================

print()
print("========================================")
print("       ASSOCIATIVITY RESULTS")
print("========================================")

print(
    f"{'Assoc.':>10}"
    f"{'Hits':>10}"
    f"{'Misses':>10}"
    f"{'Hit Rate':>12}"
)

print("-" * 45)


for result in results:

    print(
        f"{result['associativity']:>10}-way"
        f"{result['hits']:>10}"
        f"{result['misses']:>10}"
        f"{result['hit_rate']:>11.2f}%"
    )


# ============================================================
# SAVE RESULTS TO CSV
# ============================================================

csv_file = os.path.join(
    RESULTS_DIR,
    "associativity_conflict_results.csv"
)


with open(
    csv_file,
    "w",
    newline=""
) as file:

    fieldnames = [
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

associativities = []

hit_rates = []


for result in results:

    associativities.append(
        result["associativity"]
    )

    hit_rates.append(
        result["hit_rate"]
    )


plt.figure()

plt.plot(
    associativities,
    hit_rates,
    marker="o"
)

plt.xlabel(
    "Associativity (ways)"
)

plt.ylabel(
    "Hit Rate (%)"
)

plt.title(
    "Effect of Associativity on Conflict Workload"
)

plt.xticks(
    associativities
)

plt.grid(
    True
)


graph_file = os.path.join(
    RESULTS_DIR,
    "associativity_conflict.png"
)


plt.savefig(
    graph_file,
    dpi=300,
    bbox_inches="tight"
)


plt.close()


# ============================================================
# FINAL SUMMARY
# ============================================================

print()
print("========================================")
print("          GRAPH GENERATED")
print("========================================")

print(
    "results/associativity_conflict.png"
)

print("========================================")