# AVL Tree Performance Benchmark

University coursework from MECS1023 Advanced Data Structures and Algorithms, UTM, 2026. Added to the portfolio in December 2026. This is the AVL component of a broader group project on autonomous vehicle sensor log indexing.

## Implementation

- Python AVL tree with insertion, search, deletion and balancing rotations.
- Duplicate-key checks and comparison/rotation counters.
- Repeated benchmarks on up to 100, 1,000, 2,000 and 5,000 records.
- Mean and standard deviation of operation latency, tree height and peak memory.

## Running

Python 3.10+; standard library only. Supply an authorized CSV named `dataset.csv` with a unique integer `record_id` column (at least 100 rows, preferably 5,000). Run from this directory:

```sh
python main_avl.py
```

The script writes `avl_practical_complexity_results_stable_corrected.csv`. The dataset is not redistributed here; confirm its source and licensing before use. Timing depends on hardware and instrumentation. Insertion timing includes memory tracing and duplicate checks, so direct comparisons with other implementations require care.

This archived source has not been rerun as part of this upload. No new experimental results are claimed.
