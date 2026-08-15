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
ASSOCIATIVITY = 1


# Workload trace files

WORKLOADS = {
    "Sequential": "traces/sequential.txt",
    "Temporal": "traces/temporal.txt",
    "Strided": "traces/strided.txt",
    "Random": "traces/random.txt",
    "Conflict": "traces/conflict.txt"
}


# ============================================================
# RESULTS DIRECTORY
# ============================================================

RESULTS_DIR = "results"

os.makedirs(
    RESULTS_DIR,
    exist_ok=True
)


# ============================================================
# RUN ONE SIMULATION
# ============================================================

def run_simulation(trace_file):

    command = [
        "python",
        "src/cache_sim.py",

        "--cache-size",
        str(CACHE_SIZE),

        "--block-size",
        str(BLOCK_SIZE),

        "--associativity",
        str(ASSOCIATIVITY),

        "--trace",
        trace_file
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
        "hits": hits,
        "misses": misses,
        "hit_rate": hit_rate,
        "miss_rate": miss_rate
    }


# ============================================================
# RUN ALL WORKLOADS
# ============================================================

results = []


print()
print("========================================")
print("       WORKLOAD CACHE EXPERIMENT")
print("========================================")

print()
print(f"Cache size    : {CACHE_SIZE} B")
print(f"Block size    : {BLOCK_SIZE} B")
print(f"Associativity : {ASSOCIATIVITY}-way")
print()


for workload, trace_file in WORKLOADS.items():

    print(
        f"Testing: {workload}"
    )


    result = run_simulation(
        trace_file
    )


    if result is not None:

        result["workload"] = workload

        results.append(
            result
        )


# ============================================================
# PRINT RESULTS
# ============================================================

print()
print("========================================")
print("          WORKLOAD COMPARISON")
print("========================================")

print(
    f"{'Workload':<15}"
    f"{'Hits':>10}"
    f"{'Misses':>10}"
    f"{'Hit Rate':>12}"
)

print("-" * 50)


for result in results:

    print(
        f"{result['workload']:<15}"
        f"{result['hits']:>10}"
        f"{result['misses']:>10}"
        f"{result['hit_rate']:>11.2f}%"
    )


# ============================================================
# SAVE CSV
# ============================================================

csv_file = os.path.join(
    RESULTS_DIR,
    "workload_results.csv"
)


with open(
    csv_file,
    "w",
    newline=""
) as file:

    fieldnames = [
        "workload",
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


    for result in results:

        writer.writerow(
            result
        )


print()
print(
    f"Results saved to: {csv_file}"
)


# ============================================================
# CREATE WORKLOAD GRAPH
# ============================================================

workload_names = []

hit_rates = []


for result in results:

    workload_names.append(
        result["workload"]
    )

    hit_rates.append(
        result["hit_rate"]
    )


plt.figure()

plt.bar(
    workload_names,
    hit_rates
)

plt.xlabel(
    "Memory Access Workload"
)

plt.ylabel(
    "Hit Rate (%)"
)

plt.title(
    "Cache Hit Rate for Different Workloads"
)

plt.xticks(
    rotation=20
)

plt.grid(
    axis="y"
)


graph_file = os.path.join(
    RESULTS_DIR,
    "workload_vs_hit_rate.png"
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
print("             GRAPH GENERATED")
print("========================================")

print(
    "results/workload_vs_hit_rate.png"
)

print("========================================")