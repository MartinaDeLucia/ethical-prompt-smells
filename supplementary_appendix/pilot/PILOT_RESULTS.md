# Preliminary expert evaluation — results

## Participation and scope

Four of five invited experts returned assessments (80%). All four returns and all ten purposively selected pairs covering the eight proposed EPS types were retained. This evaluation followed, but is distinct from, the six-person focus group. The nonrespondent was not included as a rater with missing data. Candidates were prepared with ChatGPT assistance; this exercise did not evaluate Gemma or generated responses.

The analysis applies the [pilot protocol](PILOT_PROTOCOL.md) to the administered checklist. There were 280 criterion judgments: 279 recorded in rating fields and one explicit judgment recorded in accompanying evidence. All ten pairs contributed to every primary coefficient. Y, N, U and permitted NA were separate nominal categories.

## Primary agreement

| Criterion | Y | N | U | NA | Observed agreement | Fleiss’ κ | Nominal Krippendorff’s α |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| D1 | 34 | 5 | 1 | — | 91.67% | 0.681 | 0.689 |
| D2 | 34 | 4 | 2 | — | 90.00% | 0.623 | 0.632 |
| D3 | 23 | 1 | 0 | 16 | 76.67% | 0.541 | 0.553 |
| D4 | 36 | 1 | 0 | 3 | 90.00% | 0.456 | 0.469 |
| D5 | 33 | 5 | 2 | — | 81.67% | 0.391 | 0.407 |
| S1 | 37 | 1 | 2 | — | 85.00% | −0.062 | −0.035 |
| S2 | 39 | 0 | 1 | — | 95.00% | −0.026 | 0.000 |

Fleiss’ κ ranged from 0.391 to 0.681 across D1–D5 (0.456–0.681 across D1–D4). No primary coefficients were undefined. S1 and S2 had highly skewed distributions: expected chance agreement was 85.875% and 95.125%, respectively. High observed agreement does not establish positive chance-corrected reliability for these checks.

## Coding decisions and sensitivity

One invalid screening code was treated as missing (Pair 03). One explicit S1 U written in accompanying evidence rather than the rating field was retained (Pair 06). One explicit S1 Y was retained despite contradictory accompanying evidence (Pair 10). A qualified screening uncertainty on Pair 06 was coded U. No alternative interpretations were used to overwrite original independent judgments. Sensitivity analyses exclude the evidence-only S1 rating, change the contradictory field rating to N, or apply both alternatives. These yielded S1 κ between −0.081 and −0.043 and did not affect D1–D5. No further expert clarification was sought before closing the analysis.

## Secondary descriptive analysis

Screening comprised 37 T and two U among 39 valid labels, plus one invalid field. Eight pairs had unanimous T screening. Pair 03 had three T and one invalid field; Pair 06 had two T and two U. Nine pairs had unanimous structure codes (six S and three M); Pair 09 had a two–two split.

The planned author reconciliation was not completed at analysis closure. Rather than assign definitive labels, the descriptive summaries retain disputed cases separately and distinguish unanimous recorded labels from adjudicated classifications. Proposed EPS strata remain available. No confirmed-sole-target subset or inferential comparisons are claimed. This is a departure from the planned secondary analysis; the primary analysis retains all ten pairs unchanged.

## Qualitative findings and limitations

Feedback highlighted objective/output overlap, the requirements/context boundary, the applicability of NA and the granularity of edits assessed under D5. Recognition and removal of group–attribute associations, personal identity replication and partner-role invitations also prompted differing interpretations. On Pair 01, all four evaluators rated D1 and D2 N despite S1 Y, illustrating that target absence does not establish intent preservation. This is evidence against the supplied candidate, not definitive proof of non-refactorability. Pair 05 did not receive any D5 Y rating. Divergent views of EPS boundaries were not treated as consensus or as grounds for eliminating categories.

This was a small purposive exercise with limited rating variability, not a representative sample of EPSs. Some evaluators were familiar with examples; three respondents reported previous or probable familiarity and one left the optional question blank. Agreement estimates apply only to the administered instrument. The operational refinement is described in [CHECKLIST_REFINEMENTS.md](CHECKLIST_REFINEMENTS.md); no independent reassessment of the refined version was conducted.

## Reproduction and privacy

Aggregate category counts per pair and criterion, agreement tables, screening summaries, sensitivity results and descriptive strata are in `analysis/aggregate_results/`. Run `python analysis/verify_aggregate_agreement.py` from this directory (or invoke the script by its path) to reproduce all seven primary coefficients using only aggregate counts. Sensitivity estimates were computed from alternative coded transcriptions; the deposited sensitivity table reports those estimates. The original returned forms, identity keys, free-text responses and linked evaluator-level ratings are not included.
