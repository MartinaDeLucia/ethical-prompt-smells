# Ethical Prompt Smell catalog — empirical evidence (Section III)

The `data/` directory contains the study-selected SensY prompt/response records, two-annotator discovery labels, independent verification labels and reconciliation records.

## Catalog documentation

- [`documentation/CODEBOOK.md`](documentation/CODEBOOK.md): historical English codebook, including definitions, inclusion/exclusion rules, examples and boundary cases, preserved as the reference for the preliminary independent verification.
- [`documentation/CODEBOOK_REFINED.md`](documentation/CODEBOOK_REFINED.md): post-focus-group codebook aligned with the revised manuscript, including the ethical-risk definition, grouping, refined recognition rules and refactoring guidance. This is the version intended for confirmatory screening, subject to the freeze described in the manuscript.
- [`documentation/FOCUS_GROUP_REFINEMENTS.md`](documentation/FOCUS_GROUP_REFINEMENTS.md): rationale for the catalog refinements following the external expert evaluation of 3 December 2026.

The 64 verification prompts were annotated under the historical codebook. Their agreement does not establish independent verification of the refined catalog. Historical annotation and reconciliation records are retained without retroactive relabeling.

## Reproduce the historical counts

From the repository root:

```bash
python 01_catalog/scripts/reproduce.py
```

This command checks local SHA-256 integrity, 321 prompts, 2,907 source responses, discovery/verification partitions (257/64), 245 distinct provisional codes, and annotation agreement (including Cohen's kappa). The full upstream sensitive SensY pool for future screening is not included; consult the cited SensY publication for its source and access conditions. The checks do not independently demonstrate the timing of human decisions or the codebook freeze. The 257 discovery prompts are excluded from the confirmatory experiment.
