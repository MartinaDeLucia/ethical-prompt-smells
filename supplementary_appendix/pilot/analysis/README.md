# Preliminary expert evaluation: agreement analysis

This directory contains the analysis implementation for the [pilot protocol](../PILOT_PROTOCOL.md). It calculates agreement separately for each of the seven checklist criteria, retaining the independent ratings and treating permitted `NA` as a category distinct from missingness. The original analysis implementation is retained. The public empirical data consist of aggregate counts and result tables, not linked evaluator-level judgments.

## Reproduce the deposited primary estimates

From this directory, run `python verify_aggregate_agreement.py`. The script independently reconstructs all seven Fleiss’ kappa and nominal Krippendorff’s alpha coefficients, observed agreement and category totals from `aggregate_results/pair_disagreement.csv`, and checks them against `aggregate_results/agreement.csv`. Other aggregate tables document secondary summaries, diagnostic codes and sensitivity results; the full individual-level transcription and sensitivity analysis remain access-controlled. See [PILOT_RESULTS.md](../PILOT_RESULTS.md) for interpretation and limitations.

## Requirements and execution

Python 3.9 or later; standard library only. Run these commands from this directory:

```sh
python analyze.py --self-test
python test_pipeline.py
```

The tests use synthetic ratings exclusively, in temporary directories. They do not generate or retain empirical results.

For author-side reproduction from access-controlled coded data, supply a directory containing `coded_ratings.csv` and `reconciled_labels.csv`:

```sh
python analyze.py path/to/coded_data --out reproduced_results
```

The output directory must not already exist. A new directory should be used for each transcription correction or analysis run. On Windows, `py` can be used in place of `python`; on macOS and Linux, `python3` may be required.

The same implementation also accepts the internal XLSX transcription workbook:

```sh
python analyze.py ratings_completed.xlsx --out local_results
```

The workbook is an author-side collection aid, not the evaluator instrument. It must contain `Participants`, `Ratings` and `Reconciliation` sheets. The returned panel is determined by the `RETURNED` status; pending, withdrawn and nonparticipating evaluators are not included. Do not copy withdrawn judgments into the analysis dataset. Preserve one row for every retained evaluator and every pair, including entirely missing rows. Store the independent transcription separately from reconciliation. The original workbook, returned forms, identity keys and unreviewed free text are not public analysis inputs.

## Coded input schema

`coded_ratings.csv` contains one row for each retained evaluator and each of the ten fixed pairs, including rows with no ratings. The headers are:

```csv
Evaluator,Pair,SensY ID,Target,Structure,Screening,D1,D2,D3,D4,D5,S1,S2,D1 codes,D2 codes,D3 codes,D4 codes
```

- `Evaluator`: a coded identifier, such as `E01`; no names or contact information.
- `Pair`: `01`–`10`; `SensY ID` and `Target` must match the fixed mapping in the pilot protocol.
- `Structure`: `S`, `M`, `U`, blank, or `SKIP`.
- `Screening`: `T`, `A`, `M`, `U`, blank, or `SKIP`.
- Criteria: `Y`, `N`, `U`, blank, or `SKIP`; `NA` is permitted only for D3 and D4. Blank denotes an unrecorded rating; `SKIP` denotes an explicitly skipped item. Neither is included as a rating category. `U` and permitted `NA` are included as distinct nominal categories.
- Diagnostic codes: `P`, `L`, `A` (comma-separated when multiple codes apply); these are summarized separately and do not enter agreement estimates.

`reconciled_labels.csv` contains `Pair,Reconciled structure,Reconciled screening`. It records the common original-prompt labels after discussion, not revised criterion judgments. Leave labels blank when not reconciled. The file may contain only its header if no reconciliation is available. The primary analysis always retains the ten pairs, including disputed classifications. Secondary group summaries use reconciled labels only when supplied.

The script validates the fixed pair mapping, evaluator and pair keys, permitted ratings and completeness of the row grid. An analysis with no returned evaluators is rejected. Missing evidence and other transcription concerns can be flagged when processing the internal workbook; resolve transcription errors against the original forms, not by altering independent judgments.

## Outputs

| File | Description |
| --- | --- |
| `agreement.csv` | Per-criterion category and missing counts, complete-panel sample size, nominal Fleiss' kappa, complete-panel and available-rating observed agreement, complementary nominal Krippendorff's alpha and coefficient status. |
| `pair_disagreement.csv` | Per-pair and per-criterion rating counts and observed agreement. |
| `descriptive_groups.csv` | Descriptive counts and agreement by proposed EPS, reconciled structure and confirmed sole target. No stratum-specific inferential reliability claim is made. |
| `screening_structure.csv` | Separate screening and structure summaries. |
| `diagnostic_codes.csv` | Counts of P/L/A codes for N on D1–D4; codes can co-occur. |
| `coded_ratings.csv` | Retained panel's categorical judgments only, with no free text. |
| `reconciled_labels.csv` | Reconciled original-prompt labels only. |
| `summary.json` | Input SHA-256 hashes, actual panel and pair counts, rating counts, defined D1–D5 kappa range, undefined D criteria and validation warnings. |

For each criterion, Fleiss' kappa uses only pairs complete for the same retained panel. The mean observed agreement is the mean within-pair proportion of agreeing unordered evaluator pairs. Available-rating agreement uses all pairs with at least two recorded ratings. Nominal alpha uses coincidence weighting and excludes singleton units. Undefined coefficients remain blank and are accompanied by a status; unanimous use of a single category can yield 100% observed agreement with undefined chance-corrected agreement. Do not average kappas across criteria. The five-D range is not a range over seven criteria; D5 assesses minimality rather than intent preservation, and S1/S2 are reported separately.

## Data handling and interpretation

Coded outputs allow the quantitative tables to be reproduced without free-text evidence or identities. Coded evaluator identifiers are pseudonyms, not a guarantee of anonymity. Review release permissions and disclosure risks before sharing any individual judgments or qualitative feedback. The `summary.json` warnings from the internal workbook should also be reviewed before release. If only aggregate data may be shared, document that limitation to independent reproduction. Qualitative feedback is reviewed separately; the script does not infer themes from comments.

Optional `--export-private` on the XLSX input creates `private_ratings.csv` and `private_feedback.csv` for access-controlled author review only. These files are not produced by default and must not be uploaded automatically.

The pilot is purposive and small; agreement measures consistency, not correctness or evidence of Gemma performance. Results apply to the instrument actually administered. Substantive changes require a further independent assessment before reliability is attributed to the revised instrument.
