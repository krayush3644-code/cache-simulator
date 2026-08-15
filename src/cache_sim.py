import math
import argparse


# ============================================================
# COMMAND-LINE ARGUMENTS
# ============================================================

parser = argparse.ArgumentParser(
    description="Configurable CPU Cache Simulator"
)

parser.add_argument(
    "--cache-size",
    type=int,
    default=64,
    help="Cache size in bytes"
)

parser.add_argument(
    "--block-size",
    type=int,
    default=16,
    help="Cache block size in bytes"
)

parser.add_argument(
    "--associativity",
    type=int,
    default=2,
    help="Cache associativity"
)

parser.add_argument(
    "--trace",
    type=str,
    default="trace.txt",
    help="Memory trace file"
)

parser.add_argument(
    "--replacement-policy",
    type=str,
    choices=["lru", "fifo"],
    default="lru",
    help="Replacement policy: lru or fifo"
)


args = parser.parse_args()


# ============================================================
# CACHE CONFIGURATION
# ============================================================

ADDRESS_BITS = 32

CACHE_SIZE = args.cache_size

BLOCK_SIZE = args.block_size

ASSOCIATIVITY = args.associativity

REPLACEMENT_POLICY = args.replacement_policy


# ============================================================
# VALIDATE CONFIGURATION
# ============================================================

if CACHE_SIZE <= 0:

    raise ValueError(
        "Cache size must be positive."
    )


if BLOCK_SIZE <= 0:

    raise ValueError(
        "Block size must be positive."
    )


if ASSOCIATIVITY <= 0:

    raise ValueError(
        "Associativity must be positive."
    )


if CACHE_SIZE % BLOCK_SIZE != 0:

    raise ValueError(
        "Cache size must be a multiple of block size."
    )


NUM_LINES = CACHE_SIZE // BLOCK_SIZE


if NUM_LINES % ASSOCIATIVITY != 0:

    raise ValueError(
        "Number of cache lines must be "
        "a multiple of associativity."
    )


NUM_SETS = NUM_LINES // ASSOCIATIVITY


# ============================================================
# CHECK POWER OF TWO
# ============================================================

def is_power_of_two(value):

    return (
        value > 0
        and (value & (value - 1)) == 0
    )


if not is_power_of_two(BLOCK_SIZE):

    raise ValueError(
        "Block size must be a power of 2."
    )


if not is_power_of_two(NUM_SETS):

    raise ValueError(
        "Number of sets must be a power of 2."
    )


# ============================================================
# ADDRESS BIT CALCULATION
# ============================================================

OFFSET_BITS = int(
    math.log2(BLOCK_SIZE)
)

INDEX_BITS = int(
    math.log2(NUM_SETS)
)

TAG_BITS = (
    ADDRESS_BITS
    - INDEX_BITS
    - OFFSET_BITS
)


# ============================================================
# DISPLAY CONFIGURATION
# ============================================================

print()
print("========================================")
print("          CACHE CONFIGURATION")
print("========================================")

print(
    f"Address bits   : {ADDRESS_BITS}"
)

print(
    f"Cache size     : {CACHE_SIZE} bytes"
)

print(
    f"Block size     : {BLOCK_SIZE} bytes"
)

print(
    f"Associativity  : {ASSOCIATIVITY}-way"
)

print(
    f"Replacement    : {REPLACEMENT_POLICY.upper()}"
)

print(
    f"Cache lines    : {NUM_LINES}"
)

print(
    f"Cache sets     : {NUM_SETS}"
)

print(
    f"Tag bits       : {TAG_BITS}"
)

print(
    f"Index bits     : {INDEX_BITS}"
)

print(
    f"Offset bits    : {OFFSET_BITS}"
)

print()


# ============================================================
# SIMULATED MEMORY
# ============================================================

def get_memory_block(block_start):

    block_data = []

    for i in range(BLOCK_SIZE):

        address = block_start + i

        # Simulated memory:
        # data stored at address = address

        data = address

        block_data.append(data)

    return block_data


# ============================================================
# CREATE CACHE
# ============================================================

cache = []


for set_number in range(NUM_SETS):

    cache_set = []

    for way in range(ASSOCIATIVITY):

        cache_set.append({

            "valid": False,

            "tag": None,

            "data": [],

            # Used by LRU
            "last_used": -1,

            # Used by FIFO
            "inserted_at": -1
        })

    cache.append(cache_set)


# ============================================================
# STATISTICS
# ============================================================

hits = 0

misses = 0

access_counter = 0


# ============================================================
# ADDRESS DECOMPOSITION
# ============================================================

def extract_address_fields(address):

    # --------------------------------------------------------
    # OFFSET
    # --------------------------------------------------------

    offset_mask = (
        (1 << OFFSET_BITS) - 1
    )

    offset = address & offset_mask


    # --------------------------------------------------------
    # INDEX
    # --------------------------------------------------------

    index_mask = (
        (1 << INDEX_BITS) - 1
    )

    index = (
        address >> OFFSET_BITS
    ) & index_mask


    # --------------------------------------------------------
    # TAG
    # --------------------------------------------------------

    tag = address >> (
        OFFSET_BITS + INDEX_BITS
    )


    return tag, index, offset


# ============================================================
# FIND REPLACEMENT WAY
# ============================================================

def choose_replacement_way(cache_set):

    # --------------------------------------------------------
    # First look for an empty cache line
    # --------------------------------------------------------

    for way_number, line in enumerate(cache_set):

        if not line["valid"]:

            return way_number


    # --------------------------------------------------------
    # CACHE SET IS FULL
    # --------------------------------------------------------

    if REPLACEMENT_POLICY == "lru":

        # Least recently used line

        replacement_way = min(
            range(ASSOCIATIVITY),
            key=lambda way:
                cache_set[way]["last_used"]
        )

    else:

        # FIFO:
        # Replace the line that entered the cache first.

        replacement_way = min(
            range(ASSOCIATIVITY),
            key=lambda way:
                cache_set[way]["inserted_at"]
        )


    return replacement_way


# ============================================================
# CACHE ACCESS
# ============================================================

def access_cache(address):

    global hits

    global misses

    global access_counter


    access_counter += 1


    # --------------------------------------------------------
    # Extract address fields
    # --------------------------------------------------------

    tag, index, offset = (
        extract_address_fields(address)
    )


    cache_set = cache[index]


    print(
        f"Address: {hex(address):>10} | "
        f"Tag: {tag:<8} | "
        f"Set: {index:<3} | "
        f"Offset: {offset:<3}",
        end=" "
    )


    # ========================================================
    # SEARCH FOR HIT
    # ========================================================

    for way_number, line in enumerate(cache_set):

        if (
            line["valid"]
            and line["tag"] == tag
        ):

            hits += 1


            # Update LRU information

            line["last_used"] = (
                access_counter
            )


            data = line["data"][offset]


            print(
                f"| HIT  | "
                f"Way = {way_number} | "
                f"Data = {data}"
            )


            return data


    # ========================================================
    # MISS
    # ========================================================

    misses += 1


    replacement_way = (
        choose_replacement_way(cache_set)
    )


    line = cache_set[
        replacement_way
    ]


    # ========================================================
    # FETCH BLOCK FROM MEMORY
    # ========================================================

    block_number = (
        address // BLOCK_SIZE
    )

    block_start = (
        block_number * BLOCK_SIZE
    )


    block_data = get_memory_block(
        block_start
    )


    # ========================================================
    # INSERT BLOCK INTO CACHE
    # ========================================================

    line["valid"] = True

    line["tag"] = tag

    line["data"] = block_data


    # LRU information

    line["last_used"] = (
        access_counter
    )


    # FIFO information

    line["inserted_at"] = (
        access_counter
    )


    # ========================================================
    # RETURN REQUESTED DATA
    # ========================================================

    data = line["data"][offset]


    print(
        f"| MISS | "
        f"Way = {replacement_way} | "
        f"Data = {data}"
    )


    return data


# ============================================================
# READ TRACE FILE
# ============================================================

print("========================================")
print("          MEMORY ACCESS TRACE")
print("========================================")


with open(
    args.trace,
    "r"
) as file:

    for line in file:

        line = line.strip()


        # Ignore empty lines

        if line == "":
            continue


        # Ignore comments

        if line.startswith("#"):
            continue


        # Convert hexadecimal address

        address = int(
            line,
            16
        )


        access_cache(address)


# ============================================================
# FINAL RESULTS
# ============================================================

total_accesses = (
    hits + misses
)


hit_rate = (
    hits / total_accesses
) * 100


miss_rate = (
    misses / total_accesses
) * 100


print()

print("========================================")
print("             CACHE RESULTS")
print("========================================")

print(
    f"Total accesses : {total_accesses}"
)

print(
    f"Cache hits     : {hits}"
)

print(
    f"Cache misses   : {misses}"
)

print(
    f"Hit rate       : {hit_rate:.2f}%"
)

print(
    f"Miss rate      : {miss_rate:.2f}%"
)

print("========================================")