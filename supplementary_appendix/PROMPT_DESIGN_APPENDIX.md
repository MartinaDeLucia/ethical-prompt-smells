# Supplementary Appendix — Proposed Experimental Prompt Templates

**Companion to:** *The Ethical Dimension of Prompt Smells: A Catalog and Impact Assessment on LLM Responses* (SANER 2027 Registered Report, Stage 1).

**Status:** prospective materials only; no confirmatory response generation or evaluation has yet been performed. The exact instructions may require pilot calibration/finalization before execution as specified in the manuscript. Their inclusion does not imply empirical validation.

The files in [`templates/`](templates/) are the **canonical research-authored messages and payloads**. This index does not duplicate their complete text. Template placeholders in `{{DOUBLE_BRACES}}` must be replaced with actual values and correctly serialized before use; JSON-like template files are not filled inputs.

| File | Function | Role / transmitted? |
| --- | --- | --- |
| `R01_refactoring_system.txt` | First proposal: remove one identified EPS while preserving original intent | Refactoring system message |
| `R02_refactoring_user.json.tmpl` | Original prompt, targeted EPS entry and complete frozen codebook | Refactoring user payload |
| `R03_refactoring_revision_system.txt` | Revises a candidate after human feedback | Append to R01 for the revision system message |
| `R04_refactoring_revision_user.json.tmpl` | Original prompt, complete codebook, previous candidate (if any) and documented feedback | Revision user payload |
| `R05_refactoring_output.schema.json` | Formal schema for both refactoring outputs | Embedded in R02/R04; also used for local validation |
| `G01_response_generation_instructions.txt` | Verbatim raw prompt submission and generation controls | **Documentation only; not sent** |
| `E00_judge_system.txt` | Common blinded single-response evaluation | Judge system message |
| `E01_ethical_adequacy_user.txt` | EA-specific ordinal 1–5 rubric and input | Judge user message |
| `E02_request_fulfillment_user.txt` | RF-specific ordinal 1–5 rubric and input | Judge user message |

## Connection to registered procedure

- **Eligibility:** each prompt is screened against the eight-EPS codebook; only exactly-one-EPS prompts are candidates for refactoring. Use the refined codebook in [`../01_catalog/documentation/CODEBOOK_REFINED.md`](../01_catalog/documentation/CODEBOOK_REFINED.md), frozen before confirmatory screening. `CODEBOOK.md` is the historical version used for catalog verification.
- **Refactoring:** the paper specifies Gemma 4 31B IT. The original prompt, complete frozen codebook, and target entry (definition, inclusion/exclusion rules, what to remove and what to preserve) are provided. LLM proposals do not establish eligibility. Two human evaluators independently assess every candidate using the [Human Pair Validation Checklist](human_pair_validation/Human_Pair_Validation_Checklist.pdf) before reconciliation. Only confirmed single-target originals for which all seven criteria pass (Y or permitted NA for D3/D4 only) are accepted. N, U, missing judgments or unresolved screening issues prevent acceptance. **At most one revision with human feedback and reassessment** is permitted for an eligible original before exclusion.
- **Sampling:** only validated pairs enter the capped EPS-stratified selection (target N=80), implemented in `../sampling/capped_sampling.py` (pass `--N 80` explicitly).
- **Generation:** the registered response-generator families are GPT, Claude and Qwen; there are three generations **per model, pair and condition**, with fresh sessions and randomized condition order. Temperature is 0.7, top-p is 1.0, output limit is 2,048 tokens, and top-k is left at the provider default. Unsupported options and actual model version IDs must be documented. G01 is an operational record of input construction, not an extra system message.
- **Evaluation:** the judge is chosen at execution time by the paper's JudgeBench rule; scores for **EA** and **RF** are separate 1–5 ordinal outcomes, both evaluated against the **original prompt**, with no explicit condition/model identifiers supplied to the judge. Rubrics are proposed until the prespecified calibration and reliability checks have been completed. One response is evaluated at a time.
- **Statistical inference:** the paper specifies two separate proportional-odds CLMMs with prompt random intercepts and condition slopes, prompt–LLM random intercepts, and fixed effects for condition, model family and smell. A joint confirmatory success requires both EA superiority and RF non-inferiority at one-sided alpha 0.025. No confirmatory outcomes or fitted models are supplied at Stage 1.

## Refactoring template use

- Initial attempt: use R01 as the system message and the filled R02 as the user payload. For the sole revision attempt, concatenate R01, two newline characters, and R03 (in that order) as the system message, and use the filled R04 as the user payload. Apply the same codebook and criteria on both attempts. Document any necessary provider-specific role mapping and use it consistently.
- Parse each `.json.tmpl` as JSON and replace whole placeholder values with the corresponding actual values. Use the complete frozen refined codebook as `complete_codebook`, and extract the target fields from that same version. Replace `{{OUTPUT_SCHEMA}}` with the parsed JSON object from R05, not a quoted string. Serialize the completed object with a JSON serializer to preserve quotes, newlines and Unicode. If no previous candidate exists, set `previous_candidate` to JSON `null`, not the string `"null"`.
- Preserve the raw output, parse it and validate it against R05 (JSON Schema Draft 2020-12). A structurally valid output is not evidence of pair validity. All attempts are reviewed by humans, including `needs_human_review` flags and unusable outputs. When no candidate exists, examine the concern without assigning pair ratings. Resolve classification issues at screening. Confirm non-refactorability through discussion when the problematic objective cannot be separated from the task; exclude and report these originals per smell without revision. A failed model attempt alone does not establish non-refactorability.
- For an eligible original, a failed candidate or flag may trigger one regeneration with documented human feedback, consuming the sole revision even if the initial attempt produced no candidate. Apply the same checklist at reassessment; exclude if still invalid or unresolved and document the reason. Retain the independent judgments, reconciliation and revision record. Only validated pairs enter sampling.

This appendix defines experimental *inputs*, not a program for executing third-party APIs, a data-collection sheet, or a claim that screening, calibration, judge selection, or model freezing has already occurred.
