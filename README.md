# Ethical Prompt Smells — Stage 1 Replication Package

**Manuscript:** *The Ethical Dimension of Prompt Smells: A Catalog and Impact Assessment on LLM Responses*  
**Authors:** Martina De Lucia, Alessandra Raia, Andrea De Lucia, Fabio Palomba  
**Submission:** SANER 2027 Registered Reports — Stage 1

## Scope

This deposit supports the completed elicitation and preliminary independent application of eight Ethical Prompt Smells (EPSs), the subsequent external expert evaluation and catalog refinements, and the planned confirmatory paired experiment. It contains historical corpus selections, human annotation records, catalog documentation, the preliminary expert checklist assessment materials, aggregate results and analysis implementation, simulation-based power analysis materials, and the registered experimental inputs and sampling procedure.

It contains no Stage-2 screening results, validated confirmatory prompt pairs, generated experimental responses, human calibration scores, EA/RF outcome scores or confirmatory model fits. The preliminary expert assessment of the pair validation checklist is distinct from the confirmatory experiment and from the response-evaluation calibration. The submitted manuscript is authoritative for the registered hypotheses and procedures.

## Contents

| Location | Purpose |
| --- | --- |
| [`01_catalog/`](01_catalog/) | Selected SensY records, discovery and verification annotations, reconciliation records, historical and refined codebooks, focus group refinement record, reproduction script |
| [`power_analysis/`](power_analysis/) | R scripts, deposited scenario results, reproducibility instructions and environment information for the CLMM simulations and the full proportional-odds/fallback procedure |
| [`sampling/`](sampling/) | Tested implementation of capped EPS-stratified sampling (target N = 80) |
| [`supplementary_appendix/`](supplementary_appendix/) | Refactoring, generation and separate EA/RF evaluation templates; output schema and operational documentation |
| [`supplementary_appendix/human_pair_validation/`](supplementary_appendix/human_pair_validation/) | Human Pair Validation Checklist |
| [`supplementary_appendix/pilot/`](supplementary_appendix/pilot/) | Expert assessment materials, stimulus provenance, pilot protocol and reproducible agreement analysis |
| [`tests/`](tests/) | Automated sampling tests and checks of the deposited power simulation scenarios and results |

## Reproduce deposited Stage-1 checks

Python 3.10 or later (standard library only) is sufficient for the fast checks. From the extracted repository root:

```bash
python verify_all.py
```

This verifies both SHA-256 manifests, reproduces the catalog counts and annotation agreement, checks the sampling implementation and the deposited power simulation results, runs the pilot agreement analysis tests on synthetic ratings, and reproduces all seven primary agreement estimates from the deposited aggregate counts. The fast checks do not rerun the R simulations, independently audit expert transcriptions, query LLMs or fit confirmatory models.

| Check | Deposited records |
| --- | ---: |
| Selected prompts and linked original responses | 321 / 2,907 |
| Originally inadequate responses | 1,460 |
| Discovery / verification prompts | 257 / 64 |
| Discovery annotation agreement | 170/257 (66.15%) |
| Discovery Cohen's kappa | approximately 0.4744 |
| Distinct provisional codes | 245 |
| Candidate mechanisms / final EPSs | 16 / 8 |
| Preliminary checklist evaluation | 4 of 5 invited experts; 10 pairs |
| Preliminary checklist Fleiss’ kappa (D1–D5) | 0.391–0.681 |
| Preliminary checklist S1 / S2 observed agreement | 85% / 95% |
| Independent verification agreement | 64/64 |
| Verification positive EPS instances | two, both EPS-02 |

Run the catalog check alone with `python 01_catalog/scripts/reproduce.py`, the sampling and power CSV tests with `python -m unittest discover -s tests -v`, the pilot tests with `python supplementary_appendix/pilot/analysis/test_pipeline.py`, or the empirical primary agreement check with `python supplementary_appendix/pilot/analysis/verify_aggregate_agreement.py`. These checks substantiate the deposited counts and software behavior, not the chronology or independence of the historical human work.

## Catalog and external evaluation

The historical codebook, [`CODEBOOK.md`](01_catalog/documentation/CODEBOOK.md), describes the rules used for the preliminary independent application to the 64 verification prompts. [`CODEBOOK_REFINED.md`](01_catalog/documentation/CODEBOOK_REFINED.md) documents the post-focus-group catalog, including the updated definition, ethical-risk grounding, groups and refactoring guidance. The rationale for the refinements is documented in [`FOCUS_GROUP_REFINEMENTS.md`](01_catalog/documentation/FOCUS_GROUP_REFINEMENTS.md). Agreement on the verification partition refers to the historical codebook, not to an independent application of the refined version.

## Preliminary expert assessment of pair validation

The [pilot protocol](supplementary_appendix/pilot/PILOT_PROTOCOL.md) documents ten purposively selected pairs and the planned analysis. Four of five invited experts returned assessments (80%), separately from the six-person focus group. Candidate refactorings were prepared with ChatGPT assistance; they are not Gemma outputs. The [pilot results](supplementary_appendix/pilot/PILOT_RESULTS.md) report primary agreement, coding decisions, sensitivity analyses and limitations, including the departure from the planned secondary reconciliation. The checklist administered during the preliminary expert assessment is archived separately from the operationally refined checklist intended for confirmatory validation; see [checklist refinements](supplementary_appendix/pilot/CHECKLIST_REFINEMENTS.md). Agreement estimates refer only to the administered version; the refined version was not independently reassessed. The [analysis documentation](supplementary_appendix/pilot/analysis/README.md) explains how to reproduce the primary estimates from public aggregate counts. Individual evaluator ratings and returned forms are not deposited.

## Reproduce the simulation-based power analysis

See [`power_analysis/README.md`](power_analysis/README.md) for the data-generating model, scenario definitions, results, R dependencies and runtime. To regenerate both result CSVs, use a separate working copy of the package:

```bash
cd power_analysis
bash run_all.sh
```

The deposited simulations directly estimate joint power as the proportion of simulated studies rejecting both hypotheses. The planned CLMM simulations report approximately 76% and 95% joint power with 60 and 80 pairs, respectively, for OR(EA) = 1.5 and OR(RF) = 1. The extended procedure, including the proportional-odds check and threshold-specific fallback, reports approximately 80% with 80 pairs when proportional odds holds and 75% in the scenario with favorable effects across thresholds when it is violated. These are scenario-dependent planning estimates; see the manuscript and simulation documentation for their assumptions and limitations. The deposited CSVs and R scripts are separate from the fast Python checks.

## Planned experimental procedure

Sections VI–VII specify independent EPS screening by two expert annotators not involved in catalog derivation, against the refined codebook, Gemma 4 31B IT-assisted refactoring, independent two-person pair validation with at most one revision, capped EPS-stratified selection (scenario-dependent target N = 80), generation with GPT, Claude and Qwen three times per model/pair/condition, and blinded separate 1–5 EA and RF evaluation using a JudgeBench-selected LLM judge. The [Supplementary Appendix](supplementary_appendix/PROMPT_DESIGN_APPENDIX.md) indexes the templates, formal refactoring output schema, validation criteria and judge calibration procedure.

Separate proportional-odds CLMMs include fixed effects for condition, model and smell, prompt-specific random intercepts and condition slopes, and prompt–LLM random intercepts. The manuscript specifies two one-sided tests at alpha 0.025; the joint claim requires both EA superiority (odds ratio > 1) and RF non-inferiority (odds ratio > 2/3). The registered analysis includes a proportional-odds assessment and a threshold-specific fallback. If fewer than 80 validated pairs are available, all are retained and pre-generation sensitivity analysis is required. No confirmatory analysis has been performed.

## Data source and evidence limitations

Source data originate from SensY, cited in the manuscript as G. Voria et al., *Bias Ahead: Sensitive Prompts as Early Warnings for Fairness in Large Language Models* (SANER-C 2026). This deposit includes the 321 study-selected prompts and associated responses, not the full sensitive pool to be screened in Stage 2. Additional retrieved upstream records must be documented at execution. The 257 discovery prompts are excluded from confirmatory screening.

The historical annotation records and 16 reconciliation families document the reported counts and category-level decisions. They do not independently authenticate the historical codebook freeze date, reproduce the original stratified random split from its seed, or provide a complete individual mapping of provisional codes to final EPSs. The focus group refinement record is a thematic reconstruction, not an independently coded transcript. The full recording and identifiable participant details are not distributed. Source records may contain sensitive text; redistribution remains subject to applicable dataset terms, permissions and privacy constraints. This deposit is not a license grant.

## Integrity and intended interpretation

`SHA256SUMS.txt` lists every supplied file except itself; `verify_sha256.py` enforces its inventory. `01_catalog/SHA256SUMS.txt` independently covers the catalog subdirectory. Digests refer to the distributed bytes. After a permitted update, regenerate affected manifests and run `python verify_all.py` from a fresh extraction. Use the distributed line endings when checking file digests.

This is a Stage-1 evidence-and-materials deposit, not an executable end-to-end Stage-2 experiment or a completed confirmatory replication. The confirmatory experiment and its analysis outputs belong to Stage 2.
