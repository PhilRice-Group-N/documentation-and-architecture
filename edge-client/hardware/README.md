# Edge Client — Hardware Documentation

Physical hardware configuration, wiring, optics, illumination, and calibration documentation for GrainVision edge stations.

- **Source Repository:** [`PhilRice-Group-N/edge-client`](https://github.com/PhilRice-Group-N/edge-client)
- **Responsible Contributors:** Shared Edge & Hardware Integration (with QA Tester recording independent qualification evidence in `qa/test-reports/`)
- **Template to Use:** [`../../templates/architecture-document.md`](../../templates/architecture-document.md)
- **Recommended Filenames:** Lowercase kebab-case topic names (e.g., `legacy-pi-hardware-audit.md`, `camera-and-illumination-setup.md`, `gpio-wiring-and-conveyor.md`, `optical-calibration-procedure.md`)

## What Belongs Here

- Raspberry Pi board configuration, OS/kernel details, cooling, and power setup
- Camera control (`picamera2`, sensor settings, exposure/white-balance lock)
- Visible RGB and 850 nm NIR illumination hardware setup
- GPIO pinout and conveyor integration wiring (`GPIO 17`, `libgpiod` v2, fault-stop interlocks)
- Checkerboard `px_per_mm` and geometric optical calibration procedures
- Read-only hardware audit records for borrowed legacy Pi and target Pi 5 units

## Notes

- Record only verified physical measurements and configurations. Clearly label unverified or pending hardware specs (e.g., `REC-1`, `REC-3`) as `Planned` or `Unverified`.
- Independent hardware qualification pass/fail reports belong in [`../../qa/test-reports/`](../../qa/test-reports/README.md).
