# AI Model — Experiments

Reproducible records of completed AI training runs, ablations, export parity checks, and benchmark evaluations.

- **Source Repository:** [`PhilRice-Group-N/ai-model`](https://github.com/PhilRice-Group-N/ai-model)
- **Responsible Contributors:** AI Engineer (verified by QA Tester at Gate 3A / 3B)
- **Template to Use:** [`../../templates/development-update.md`](../../templates/development-update.md) (or structured experiment sections referencing commit SHAs and manifests)
- **Recommended Filenames:** `EXP-NNN-short-name.md` or `NNN-short-experiment-name.md` (e.g., `EXP-001-yolo26n-models-a-d.md`, `EXP-002-rf-detr-4ch-spike.md`)

## What Belongs Here

- Controlled spectral configuration benchmarks (`YOLO26n-seg` Models A–D, `YOLO11n-seg` baselines)
- Paradigm 1 vs. Paradigm 2 quantification comparisons
- Seed-controlled multi-run summaries (e.g., seeds `[42, 1337, 2026]`)
- `mask_ratio`, channel-dropout, or export parity (`PyTorch` vs. `ONNX` / `NCNN`) checks
- Gate 3B supplementary architecture feasibility spikes (`GV-AI-06a`)
- Statistical validation summaries (reported honestly, keeping research hypotheses `H1`–`H3` separate from software pass criteria)

## Notes

- Every experiment record must cite the exact `ai-model` commit SHA, dataset split manifest version/hash, hyperparameters, and random seeds.
- Never fabricate metrics, curves, or benchmark results. Do not commit binary weights or large prediction dumps.
