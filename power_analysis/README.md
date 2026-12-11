# Simulation-based power analysis for the planned CLMMs

This folder contains the scripts and results of the power analysis described in Section VII (Statistical Analysis) of the registered report. The analysis has two parts.

1. `sim_clmm.R` fits the planned cumulative link mixed models (CLMMs) directly to simulated data, and estimates power for each hypothesis and joint power.
2. `sim_fallback.R` simulates the complete pre-registered procedure. This includes the proportional-odds (PO) check and the threshold-wise fallback used when PO is violated.

## Requirements

R 4.3 with the packages `ordinal`, `lme4`, `MASS` and `parallel`. The exact versions used are listed in `sessionInfo.txt`. The parallel runs use `mclapply`, which needs Linux or macOS.

## How to run

```
./run_all.sh            # or: CORES=8 ./run_all.sh
Rscript sim_clmm.R     <reps> <cores> <out.csv>
Rscript sim_fallback.R <reps> <cores> <out.csv> [pairs]
```

Each replication uses a fixed seed, which depends on the scenario and on the replication index, so the results do not depend on the number of cores. Runtime is about 2 hours for `sim_clmm.R` (100 replications) and about 2 hours for `sim_fallback.R` (80 replications), both on 4 cores.

## Data-generating model (shared by both scripts)

The simulated design follows the protocol: P prompt pairs × 3 LLMs × 2 conditions (smelly, refactored) × 3 generations. Each outcome (EA and RF) is a 5-point ordinal score generated from a latent logistic model with:

- thresholds at -1.5, -0.5, 0.5 and 1.5;
- a random prompt intercept with SD 1.0;
- a random prompt × LLM intercept with SD 0.7;
- fixed LLM effects of 0, 0.3 and -0.3;
- smell-type effects with SD 0.3, over 8 smells assigned in a balanced way;
- a prompt-specific refactoring effect with SD τ = 0.5.

EA and RF are scored on the same responses. Their latent errors are correlated (ρ = -0.3), and so are the prompt-specific refactoring effects (ρ = -0.3). These correlations reflect a possible trade-off between the two outcomes.

## Part 1: `sim_clmm.R`, the planned CLMMs

Each outcome is fitted with

```
clmm(Y ~ cond + llm + smell + (1 + cond | prompt) + (1 | prompt:llm))
```

- H0,1 is rejected if the lower bound of the 95% Wald interval for log θ_EA is above 0.
- H0,2 is rejected if the lower bound for log θ_RF is above log(2/3).
- Joint power is the share of replications in which both hypotheses are rejected on the same data set. It is computed directly, so no independence assumption is needed.
- Replications in which a model does not converge are excluded. The `reps` column gives the number of valid replications.

Results (`results_clmm.csv`, 100 replications per scenario, Monte Carlo error about ±5 points):

| Pairs | θ_EA | θ_RF | Power EA | Power RF | Joint power |
|---|---|---|---|---|---|
| 40 | 1.5 | 1 | 74% | 71% | 54% |
| 60 | 1.5 | 1 | 85% | 91% | 76% |
| 80 | 1.5 | 1 | 97% | 98% | 95% |
| 40 | 2 | 1 | 100% | 75% | 75% |
| 60 | 2 | 1 | 100% | 81% | 81% |
| 60 | 2 | 0.9 | 100% | 58% | 58% |
| 60 | 1 (null) | 2/3 (null) | 6.1% | 4.1% | type-I error check |

The last row sets both effects at the boundary of their null hypotheses. It shows that the one-sided Wald test is somewhat liberal with 60 pairs: the nominal rate is 2.5%. For this reason, the protocol sets N = 80 and re-checks the type-I error using the variance components estimated on the pilot sample. If the inflation is confirmed, a simulation-calibrated critical value will be used.

## Part 2: `sim_fallback.R`, the full procedure with the PO fallback

The data are generated with threshold-specific condition effects b_k on the cumulative logit P(Y ≥ k), for k = 2, …, 5. PO therefore holds only when all b_k are equal. The procedure below is applied to each outcome in every simulated study (80 pairs):

1. **PO check.** A likelihood-ratio test compares `clm(Y ~ cond + llm + prompt)` with the same model plus threshold-specific condition effects (`nominal = ~cond`). PO is considered violated if p < .05.
2. **Primary test.** This is the CLMM described in Part 1.
3. **Fallback.** For each k, a mixed logistic model `glmer(I(Y >= k) ~ cond + llm + smell + (1 + cond | prompt) + (1 | prompt:llm))` is fitted. Thresholds with fewer than 10% of responses on either side are merged. The null hypothesis is rejected only if the lower 95% bound exceeds the margin (0 for EA, log(2/3) for RF) at every remaining threshold. This is an intersection–union test.
4. **Pipeline.** The fallback is used if PO is violated, and the CLMM otherwise.

Results (`results_fallback.csv`, 80 replications per scenario, Monte Carlo error about ±5 points). The odds ratios are listed for k = 2, 3, 4, 5.

| Scenario | EA ORs | RF ORs | PO violated (EA / RF) | CLMM alone (EA / RF) | Fallback alone (EA / RF) | Pipeline (EA / RF) | Joint pipeline |
|---|---|---|---|---|---|---|---|
| S1: PO holds | 1.5 all | 1 all | 10% / 4% | 93% / 96% | 49% / 45% | 85% / 94% | 80% |
| S2: EA effect at low end only | 2.5, 2, 1.5, 1.1 | 1 all | 95% / 1% | 100% / 94% | 14% / 41% | 18% / 93% | 15% |
| S2b: non-PO, all effects positive | 2.5, 2, 1.7, 1.5 | 1 all | 49% / 4% | 100% / 95% | 74% / 54% | 81% / 94% | 75% |
| S3: small RF loss at k = 2 | as S2 | 0.8, 1, 1.1, 1.2 | 99% / 61% | 100% / 96% | 6% / 26% | 8% / 46% | 3% |
| S4: null at one threshold | 1, 1.5, 2, 2 | 2/3, 1, 1.2, 1.2 | 100% / 100% | 98% / 90% | 1% / 5% | 1% / 5% | 0% |

How to read the table:

- **S4.** At one threshold the effect sits exactly at its null value. The CLMM still reports a common effect in 90–98% of studies. The fallback rejects in only 1–5%, which is close to the nominal 2.5%. This is why the protocol does not use the CLMM as confirmatory evidence when PO is violated.
- **S2 and S3.** When the effect at one threshold is close to its null value, the all-threshold hypothesis is hard to support, and power drops. This is the cost of the stronger hypothesis, not an error.
- **S1 and S2b.** With 80 pairs, the full pipeline reaches 80% joint power when PO holds, and 75% when PO is violated but the effects are favorable at every threshold. In S1 the PO test raises a false alarm in 10% of EA analyses, because its clm treats repeated responses as independent. This sends some studies to the more stringent fallback and costs power, but it does not inflate the type-I error.

## Files

| File | Content |
|---|---|
| `sim_clmm.R` | Part 1 simulation |
| `sim_fallback.R` | Part 2 simulation |
| `results_clmm.csv` | Part 1 results, one row per scenario |
| `results_fallback.csv` | Part 2 results, one row per scenario |
| `run_all.sh` | Reproduces both result files |
| `sessionInfo.txt` | R and package versions |
