import os
import random


# ============================================================
# CONFIGURATION
# ============================================================

NUM_ACCESSES = 20000

OUTPUT_DIR = "traces"

random.seed(42)


# ============================================================
# CREATE OUTPUT DIRECTORY
# ============================================================

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ============================================================
# FUNCTION TO SAVE A TRACE
# ============================================================

def save_trace(filename, trace):

    filepath = os.path.join(
        OUTPUT_DIR,
        filename
    )

    with open(filepath, "w") as file:

        for address in trace:

            file.write(
                f"0x{address:08X}\n"
            )

    print(
        f"Created {filepath} "
        f"({len(trace)} accesses)"
    )


# ============================================================
# 1. SEQUENTIAL WORKLOAD
# ============================================================

sequential_trace = []

for i in range(NUM_ACCESSES):

    address = 0x10000 + (i * 4)

    sequential_trace.append(address)


save_trace(
    "sequential.txt",
    sequential_trace
)


# ============================================================
# 2. TEMPORAL / LOOP WORKLOAD
# ============================================================

temporal_trace = []

# Small working set.
#
# The same addresses are repeatedly accessed.
# This creates strong temporal locality.

working_set = []

for i in range(32):

    address = 0x20000 + (i * 4)

    working_set.append(address)


for i in range(NUM_ACCESSES):

    address = random.choice(
        working_set
    )

    temporal_trace.append(address)


save_trace(
    "temporal.txt",
    temporal_trace
)


# ============================================================
# 3. STRIDED WORKLOAD
# ============================================================

strided_trace = []

# Access every 8th word.
#
# Address difference:
#
# 8 words × 4 bytes = 32 bytes

for i in range(NUM_ACCESSES):

    address = 0x30000 + (i * 32)

    strided_trace.append(address)


save_trace(
    "strided.txt",
    strided_trace
)


# ============================================================
# 4. RANDOM WORKLOAD
# ============================================================

random_trace = []

for i in range(NUM_ACCESSES):

    address = random.randrange(
        0x40000,
        0x80000,
        4
    )

    random_trace.append(address)


save_trace(
    "random.txt",
    random_trace
)


# ============================================================
# 5. CONFLICT-HEAVY WORKLOAD
# ============================================================

conflict_trace = []

# These addresses are separated by 0x1000.
#
# Depending on cache configuration, they can map
# to the same cache sets while having different tags.

conflict_addresses = [
    0x50000,
    0x51000,
    0x52000,
    0x53000,
    0x54000,
    0x55000,
    0x56000,
    0x57000
]


for i in range(NUM_ACCESSES):

    address = conflict_addresses[
        i % len(conflict_addresses)
    ]

    conflict_trace.append(address)


save_trace(
    "conflict.txt",
    conflict_trace
)


# ============================================================
# SUMMARY
# ============================================================

print()
print("========================================")
print("       TRACE GENERATION COMPLETE")
print("========================================")

print()
print("Generated workloads:")

print("  1. Sequential")
print("     → strong spatial locality")

print("  2. Temporal")
print("     → strong temporal locality")

print("  3. Strided")
print("     → moderate/poor spatial locality")

print("  4. Random")
print("     → poor locality")

print("  5. Conflict-heavy")
print("     → stresses cache associativity")

print()
print(f"Each trace contains {NUM_ACCESSES} accesses.")

print("========================================")