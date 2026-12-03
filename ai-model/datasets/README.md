# AI Model — Datasets

Documentation of authorized datasets, annotation procedures, and leakage-free split manifests.

- **Source Repository:** [`PhilRice-Group-N/ai-model`](https://github.com/PhilRice-Group-N/ai-model)
- **Responsible Contributors:** AI Engineer (with QA Tester verifying split and rights integrity)
- **Template to Use:** [`../../templates/architecture-document.md`](../../templates/architecture-document.md)
- **Recommended Filenames:** Lowercase kebab-case topic names (e.g., `pilot-dataset-overview.md`, `nsic-research-dataset-spec.md`, `annotation-sop.md`, `split-manifest-policy.md`)

## What Belongs Here

- Dataset descriptions, cultivar coverage, and capture modes
- Usage rights and authorization tracking (without copying restricted source material)
- Pair inspection and nested annotation SOPs (`milled_grain`, `chalky_region`, exclusion masks)
- Sample-grouped `70/20/10` splitting methodology and zero-leakage verification rules
- Dataset version identifiers and manifest checksum references

## Privacy Notice

> **Never commit private research datasets, raw RGB/NIR images, or restricted annotation files into this public repository.** Store metadata, SOPs, and checksum references here; keep actual datasets in authorized private storage.
