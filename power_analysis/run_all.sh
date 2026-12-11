#!/usr/bin/env bash
# Reproduces the two simulation studies reported in the paper (Section VII)
# and in the response letter (R3.C4, R3.C5).
# Runtime: about 2 h (sim_clmm.R) and about 2 h (sim_fallback.R) on 4 cores.
set -euo pipefail
CORES=${CORES:-4}
Rscript sim_clmm.R     100 "$CORES" results_clmm.csv        # 7 scenarios x 100 replications
Rscript sim_fallback.R  80 "$CORES" results_fallback.csv 80 # 5 scenarios x 80 replications, 80 pairs
