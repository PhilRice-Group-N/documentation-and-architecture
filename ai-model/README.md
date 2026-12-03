# AI Model & `grainvision_core` Documentation

Technical documentation, experiment logs, dataset documentation, feature plans, and development updates for GrainVision's computer vision models and shared `grainvision_core` package.

- **Source Repository:** [`PhilRice-Group-N/ai-model`](https://github.com/PhilRice-Group-N/ai-model)
- **Primary Contributor:** AI Engineer (with support from QA Tester for verification and Backend/Edge for `grainvision_core` integration)
- **Related Blueprint Objectives:** `GO-01` (`DO-1.2`–`DO-1.4`), `GO-02` (`DO-2.1`–`DO-2.4`), `GO-04` (`DO-4.2`, `DO-4.3`), `AI-OBJ-01`–`AI-OBJ-08`, `GV-ARCH-02`, `GV-AI-01`–`GV-AI-06`

## Subdirectories

| Directory | Purpose | Template |
|---|---|---|
| [`architecture/`](architecture/README.md) | Model architecture, preprocessing, registration, quantification, and `grainvision_core` | [`architecture-document.md`](../templates/architecture-document.md) |
| [`experiments/`](experiments/README.md) | Reproducible training, ablation, export parity, and evaluation experiment logs | [`development-update.md`](../templates/development-update.md) |
| [`datasets/`](datasets/README.md) | Authorized dataset descriptions, annotation SOPs, and split manifests | [`architecture-document.md`](../templates/architecture-document.md) |
| [`plans/`](plans/README.md) | Feature, pipeline, and experiment implementation plans | [`implementation-plan.md`](../templates/implementation-plan.md) |
| [`updates/`](updates/README.md) | Commit-linked development updates for meaningful AI/core changes | [`development-update.md`](../templates/development-update.md) |

## Privacy & Scientific Integrity Note

- Never commit raw images, private research datasets, or binary model weights (`.pt`, `.onnx`, `.ncnn`) to this public repository.
- Preserve the approved scientific methodology in `project-blueprint` (including `[R, G, B, NIR]` early fusion, `overlap_mask=False`, parent-clipped union, and exact integer `2 * chalky_pixels >= grain_pixels`).
