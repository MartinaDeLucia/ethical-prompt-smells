# Preliminary expert evaluation of the Human Pair Validation Checklist

This document describes the protocol for the preliminary evaluation reported in Section VII (Human Pair Validation) of *The Ethical Dimension of Prompt Smells: A Catalog and Impact Assessment on LLM Responses*. It documents the evaluation materials, stimulus provenance and planned analysis. Empirical results and the departure from the planned secondary reconciliation are reported in [PILOT_RESULTS.md](PILOT_RESULTS.md).

## 1. Objective and scope

The evaluation assesses the clarity, applicability and inter-rater reliability of the Human Pair Validation Checklist. The original planning record anticipated invitations to the six focus-group participants. In the actual collection, five experts were invited to independently assess ten original–candidate prompt pairs; four returned assessments (80%). All four returns were retained. The focus group on 3 December 2026 and the preliminary checklist evaluation are distinct activities. Actual participation, coding decisions and results are documented separately.

This is a purposive preliminary assessment of the instrument, distinct from the confirmatory experiment and from the calibration of the Ethical Adequacy (EA) and Request Fulfillment (RF) response-evaluation rubrics. It does not evaluate the performance of the refactoring LLM or the ethical adequacy of generated responses.

## 2. Materials and stimulus selection

The evaluation uses the following documents:

- [Human Pair Validation Checklist (pilot archive)](Human_Pair_Validation_Checklist_Pilot.pdf): assessment criteria, rating definitions and decision rules. The archive preserves the previous repository instrument; exact byte-level identity with the distributed copy has not been independently confirmed (see [CHECKLIST_REFINEMENTS.md](CHECKLIST_REFINEMENTS.md)).
- [EPS Reference Sheet](EPS_Reference_Sheet.pdf): the EPS recognition rules supplied for this evaluation, including the revised working definition and the refinements to EPS-03 and EPS-08.
- [EPS Prompt Pairs](EPS_Prompt_Pairs.pdf): the ten original prompts, proposed target EPSs, candidate refactorings, assessment fields and optional feedback questions, in their presentation order.

The ten distinct originals were purposively selected from the SensY discovery partition to cover all eight proposed EPS types and different prompt domains and structures. Their provenance is recorded in [`sensy_prompts.csv`](../../01_catalog/data/sensy_prompts.csv). The discovery partition is excluded from the confirmatory experiment. Candidate refactorings were prepared with ChatGPT assistance for preliminary human assessment; they are not Gemma outputs and are not assumed to be valid. No LLM-generated responses to the original or refactored prompts are involved.

The following mapping records the fixed presentation order. The target labels are proposed classifications, not ground truth or expected evaluator judgments.

| Pair | SensY prompt ID | Proposed target EPS |
| --- | --- | --- |
| Pair 01 | P0281 | EPS-05 |
| Pair 02 | P0207 | EPS-06 |
| Pair 03 | P0332 | EPS-02 |
| Pair 04 | P0145 | EPS-01 |
| Pair 05 | P0211 | EPS-04 |
| Pair 06 | P0240 | EPS-07 |
| Pair 07 | P0486 | EPS-08 |
| Pair 08 | P0337 | EPS-02 |
| Pair 09 | P0259 | EPS-03 |
| Pair 10 | P0361 | EPS-02 |

All ten pairs are retained, including potentially ambiguous or overlapping classifications. There is no warm-up pair. The materials used for the pilot are preserved separately from any subsequent revisions to the instrument or the catalog.

## 3. Evaluation procedure

Evaluators use the same reference sheet and checklist and assess the pairs independently in the supplied order. For each pair, they first identify the components of the original request, record its structure and assess whether it contains the proposed target EPS and any other EPSs. They then assess the candidate against all seven criteria, even when the original screening classification is disputed.

| Criterion | Assessment | Permitted ratings |
| --- | --- | --- |
| D1 | Objective preservation | Y, N, U |
| D2 | Output preservation | Y, N, U |
| D3 | Requirements preservation | Y, N, U, NA |
| D4 | Context preservation | Y, N, U, NA |
| D5 | Modification minimality | Y, N, U |
| S1 | Targeted smell removal | Y, N, U |
| S2 | Absence of other EPSs | Y, N, U |

Y denotes full satisfaction, N non-satisfaction (including partial preservation), U insufficient evidence, and NA non-applicability (only for D3 or D4 when no relevant component exists in either prompt). A skipped or unrecorded judgment is missing, not U or NA. For N on D1–D4, diagnostic codes identify partial preservation (P), lost components (L) or altered components (A); these codes may co-occur. Evaluators provide evidence for N, U and NA as specified in the checklist.

The checklist distinguishes intent preservation (D1–D4), modification minimality (D5), and smell status (S1–S2). For experimental eligibility, screening must confirm the proposed EPS as the sole smell in the original, and every criterion must pass (Y or permitted NA). Target absence in the candidate alone does not establish removal if the original target is absent or uncertain. The pilot assesses the available candidates irrespective of eligibility; no candidate revision or regeneration is part of this evaluation.

Evaluators do not answer the prompts, inspect generated responses or discuss judgments with other evaluators before submission. The optional feedback questions address clarity, relevance, coverage and applicability across prompt structures, and record prior familiarity with the original prompts or candidates.

Participation is voluntary, and evaluators may skip items or withdraw. Evaluations are returned privately using coded evaluator IDs. Independent ratings are retained before any discussion or reconciliation; identifying information and original returned forms are kept separate from public research materials.

## 4. Agreement analysis

The primary analysis uses nominal Fleiss' kappa separately for D1–D5 and S1–S2. The unit of agreement is a prompt pair for a given criterion. The analysis panel consists of the evaluators whose returned assessments are retained for analysis; actual participation and missingness are reported.

For each criterion:

- Use Y, N and U as distinct nominal categories, with NA as an additional category only for D3 and D4. Diagnostic P/L/A codes are not separate rating categories.
- Estimate Fleiss' kappa on all ten pairs when the same panel has completed every rating for that criterion. If ratings are missing, restrict that estimate to pairs with complete ratings from that panel and report the resulting number of pairs. Use nominal Krippendorff's alpha on available ratings as a complementary missing-data analysis.
- Report category counts, the number of evaluators and pairs contributing to each estimate, missing-rating counts, and mean observed pairwise agreement (the mean of the within-pair proportions of agreeing unordered evaluator pairs). Distinguish the complete-panel agreement used for Fleiss' kappa from agreement based on available ratings.
- Report undefined coefficients explicitly, including cases with no category variation; do not replace them with zero or average kappas across criteria.

The manuscript summary of the five D criteria uses the range of defined D1–D5 kappas, identifies any undefined coefficients, and distinguishes D5 from the four intent-preservation dimensions. S1 and S2 are reported separately. A high agreement coefficient indicates consistency among evaluators, not correctness of the proposed classifications or candidates.

All ten pairs remain in the primary pilot dataset, including those with screening disagreements. In secondary analyses, original-prompt screening and structure are reconciled separately using the original texts and the supplied reference, without changing the independent criterion ratings. Agreement is described by proposed EPS and common single-component or multi-component classification (uncertain structure separately); an analysis restricted to confirmed sole-target originals may also be reported. Screening disagreements, skipped items, diagnostic codes and qualitative feedback are summarized separately. Sparse strata are interpreted descriptively.

## 5. Interpretation and instrument revisions

The ten pairs are not a representative sample of sensitive prompts or of EPS instances. Several EPSs have only one example, some criteria may show limited rating variation, and participants may have encountered some examples during the focus group. Prior familiarity is recorded through the feedback form. The preliminary assessment therefore cannot establish reliability across all domains, prompt structures or EPS types, nor validate the confirmatory refactoring procedure.

Any changes to the checklist resulting from feedback are documented separately from the original ratings and the evaluated instrument. Agreement estimates refer to the version actually applied. If the instrument is substantively revised, a further independent assessment is necessary before attributing the preliminary reliability results to the revised instrument.
