# AI Model — Architecture

Technical design documentation for GrainVision's computer vision pipelines and the shared `grainvision_core` Python package.

- **Source Repository:** [`PhilRice-Group-N/ai-model`](https://github.com/PhilRice-Group-N/ai-model)
- **Responsible Contributors:** AI Engineer
- **Template to Use:** [`../../templates/architecture-document.md`](../../templates/architecture-document.md)
- **Recommended Filenames:** Lowercase kebab-case topic names (e.g., `grainvision-core-overview.md`, `rgb-nir-registration-and-calibration.md`, `four-channel-preprocessing.md`, `chalkiness-quantification.md`, `model-export-and-runtime.md`)

## What Belongs Here

- Model architectures (`YOLO26n-seg` Models A–D, `YOLO11n-seg` baselines, supplementary `RF-DETR-Seg-Nano` feasibility)
- Image preprocessing and 4-channel `[R, G, B, NIR]` tensor construction
- ECC registration, geometric target residual measurement, and `px_per_mm` calibration
- Training workflows and experiment reproducibility controls
- PyTorch-free `[runtime]` inference workflow (`onnxruntime` / `ncnn`)
- Chalkiness quantification (Paradigm 1 nested-mask union and Paradigm 2 localized NIR thresholding)
- Model evaluation and export parity procedures
- Shared `grainvision_core` package structure, extras (`[runtime]` vs. `[train]`), and release versioning (per `ADR-3`)
