import os


# ============================================================
# CONFIGURATION
# ============================================================

NUM_ACCESSES = 20000

OUTPUT_FILE = "traces/replacement_policy.txt"


# ============================================================
# CREATE TRACE DIRECTORY
# ============================================================

os.makedirs(
    "traces",
    exist_ok=True
)


# ============================================================
# MEMORY BLOCKS
# ============================================================

# Cache configuration used for this experiment:
#
# Cache size     = 256 B
# Block size     = 16 B
# Associativity  = 4-way
#
# Therefore:
#
# Number of sets = 256 / (16 × 4)
#                = 4 sets
#
# Addresses separated by 64 bytes map to
# the same cache set.
#
# Therefore all five addresses below map
# to the same set.

A = 0x10000
B = 0x10040
C = 0x10080
D = 0x100C0
E = 0x10100


# ============================================================
# REFERENCE PATTERN
# ============================================================

# This pattern contains 5 blocks competing
# for a 4-way cache set.
#
# A is accessed repeatedly.
#
# This is useful for comparing:
#
# FIFO:
#   Does NOT care that A is frequently used.
#
# LRU:
#   Recognizes that A is recently used.

pattern = [
    A,
    B,
    C,
    D,
    A,
    E,
    A,
    B,
    C,
    D,
    E
]


# ============================================================
# GENERATE EXACTLY 20,000 ACCESSES
# ============================================================

trace = []


while len(trace) < NUM_ACCESSES:

    for address in pattern:

        if len(trace) >= NUM_ACCESSES:

            break

        trace.append(address)


# ============================================================
# WRITE TRACE FILE
# ============================================================

with open(
    OUTPUT_FILE,
    "w"
) as file:

    for address in trace:

        file.write(
            f"0x{address:08X}\n"
        )


# ============================================================
# SUMMARY
# ============================================================

print()
print("========================================")
print("   REPLACEMENT TRACE GENERATED")
print("========================================")

print(
    f"Output file    : {OUTPUT_FILE}"
)

print(
    f"Total accesses : {len(trace)}"
)

print()

print("Reference pattern:")

for address in pattern:

    print(
        f"0x{address:08X}",
        end=" "
    )

print()

print()
print("Blocks in pattern : 5")
print("Cache ways        : 4")
print("Expected behavior : FIFO and LRU differ")

print("========================================")