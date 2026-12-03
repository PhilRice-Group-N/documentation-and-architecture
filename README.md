# GrainVision — Documentation & Architecture

Centralized technical documentation and development coordination repository for **GrainVision**, maintained under the [PhilRice-Group-N](https://github.com/PhilRice-Group-N) GitHub organization.

> **Project Status:** Development is in its early stages. This repository currently provides the initial directory scaffold, contribution workflow, and reusable Markdown templates. GrainVision applications, AI models, database schemas, and hardware integrations have **not** been completed or verified yet.

---

## Purpose

This repository records **how GrainVision is planned, designed, built, integrated, revised, and verified** across all implementation repositories. It is intended for both human developers and AI coding agents.

### `project-blueprint` vs. `documentation-and-architecture`

These two repositories have distinct, non-overlapping roles. Do not duplicate content across them or create conflicting sources of truth.

| Aspect | `project-blueprint` | `documentation-and-architecture` (this repo) |
|---|---|---|
| **Primary question** | *What* do we intend to build and validate? | *How* is each feature planned, implemented, integrated, and verified? |
| **Contents** | General & Specific Development Objectives (`GO-01`–`GO-04`, `DO-1.1`–`DO-4.4`), role objectives, planned architecture, MVP scope, scientific specs, `GV-*` backlog, acceptance gates (Gates 0–4), baseline ADRs (`ADR-1`–`ADR-6`) | Component architecture docs, feature implementation plans, commit-linked development updates, database design references, AI experiment/dataset records, hardware docs, QA test plans/reports/bug reports, cross-repo contracts & handoffs |
| **Mutability** | Baseline governance; scientific or requirement changes require formal decision approval | Grows continuously alongside active code commits across implementation repos |

---

## Official Repositories

| Repository | Scope | Primary Owner | Status |
|---|---|---|---|
| [project-blueprint](https://github.com/PhilRice-Group-N/project-blueprint) | Project objectives, requirements, backlog, acceptance gates | All / Project Owner | Active baseline (Private) |
| [documentation-and-architecture](https://github.com/PhilRice-Group-N/documentation-and-architecture) | Technical architecture, plans, dev updates, QA & integration records | All developers & QA | Initial scaffold (Public) |
| [web-dashboard](https://github.com/PhilRice-Group-N/web-dashboard) | Researcher & operator frontend (React, TypeScript, Vite) | Frontend Developer | Repository initialized (Private) |
| `api-server` | Backend API, SQLAlchemy/Alembic persistence, durable inference jobs | Backend Developer | Repository creation pending |
| [ai-model](https://github.com/PhilRice-Group-N/ai-model) | Computer vision, datasets, training, evaluation, `grainvision_core` | AI Engineer | Repository initialized (Private) |
| [edge-client](https://github.com/PhilRice-Group-N/edge-client) | Raspberry Pi capture, HAL, offline SQLite WAL, sync, kiosk serving | Shared Edge & Hardware | Repository initialized (Private) |

> **Visibility Note:** This repository (`documentation-and-architecture`) is **public**. Never commit credentials, `.env` files, private research datasets, unpublished research manuscripts, model weights, database dumps, or personal machine paths.

---

## Directory Structure

| Directory | Contents | Primary Contributors |
|---|---|---|
| [`web-dashboard/`](web-dashboard/README.md) | Frontend architecture, feature plans, and development updates | Frontend Developer |
| [`api-server/`](api-server/README.md) | Backend architecture, database design references, plans, and updates | Backend Developer |
| [`ai-model/`](ai-model/README.md) | Model architecture, experiment logs, dataset docs, plans, and updates | AI Engineer |
| [`edge-client/`](edge-client/README.md) | Edge software architecture, hardware docs, plans, and updates | Shared Edge & Hardware |
| [`qa/`](qa/README.md) | Cross-repository test plans, test execution reports, and bug reports | QA Tester |
| [`shared/`](shared/README.md) | System-wide architecture, API/data contracts, ADRs, and integration handoffs | All developers |
| [`templates/`](templates/README.md) | Reusable Markdown templates for consistent documentation | All developers |

---

## How to Use This Repository

### 1. Contributing
Read [CONTRIBUTING.md](CONTRIBUTING.md) for the step-by-step developer workflow, branching conventions, and review expectations.

### 2. Documenting Implementation Plans
- Track issues and tasks primarily in **GitHub Issues** inside the relevant implementation repository.
- For substantive features, refactors, or cross-repo changes, add a lightweight plan in `<component>/plans/` using [templates/implementation-plan.md](templates/implementation-plan.md).
- Link every plan to its source repository, GitHub issue, `project-blueprint` objective (`GO-*` / `DO-*`), and `GV-*` task ID where applicable.

### 3. Recording Development Updates & Commit Traceability
- Record meaningful implementation milestones in `<component>/updates/` using [templates/development-update.md](templates/development-update.md).
- Reference the **exact source-code commit SHA** (or list of related SHAs) from the implementation repository.
- Use sequential, descriptive filenames such as `001-sample-management.md` or `002-inference-job-recovery.md`.
- Clearly label status as `Planned`, `In progress`, `Implemented`, `Self-validated`, or `Independently verified`.
- Do **not** create separate update files for trivial formatting or typo commits; group related commits into one meaningful update.

### 4. Referencing Commits & GitHub Issues
- Git history in each implementation repository remains the authoritative record of exact code changes.
- Reference commits with both repository name and SHA (e.g., `api-server@<commit-sha>`) and issues/PRs with repository context (e.g., `PhilRice-Group-N/web-dashboard#12`).

### 5. Recording QA Verification Evidence
- QA maintains test plans, execution reports, and bug investigations in [`qa/`](qa/README.md) using [templates/test-report.md](templates/test-report.md) and [templates/bug-report.md](templates/bug-report.md).
- Reuse canonical QA test IDs (`QA-SCI-*`, `QA-API-*`, `QA-UI-*`, `QA-INT-*`, `QA-EDGE-*`, `QA-HW-*`, `QA-RES-*`) and acceptance gates from `project-blueprint`.
- Keep the four evidence classes strictly separate: **Software Fixtures**, **Genuine AI Integration**, **Offline Research & Blinded Human Evaluation**, and **Physical Hardware Qualification**. Never mark unexecuted tests as passed.

### 6. Maintaining Shared Architecture Decisions & Contracts
- Record cross-repository architecture decisions in [`shared/decisions/`](shared/decisions/README.md) using [templates/architecture-decision.md](templates/architecture-decision.md), preserving existing baseline identifiers (`ADR-1`–`ADR-6`, `DEC-*`, `REC-*`).
- Document cross-repo interfaces in [`shared/contracts/`](shared/contracts/README.md) by referencing canonical executable schemas (e.g., OpenAPI `/v1` in `api-server`, `gv-kernel-v1.0` in `ai-model`) rather than duplicating schemas.
- Operational database schemas and Alembic migrations belong in `api-server`; [`api-server/database/`](api-server/database/README.md) holds explanatory ERDs, table references, and migration summaries only.

---

## Where AI Agents Should Start

AI coding agents (Claude, AGY, Codex, and others) must read [AGENTS.md](AGENTS.md) before making any changes. Start by:

1. Reading `project-blueprint` to verify approved objectives, requirements, and acceptance gates.
2. Reading [AGENTS.md](AGENTS.md) and [CONTRIBUTING.md](CONTRIBUTING.md) in this repository.
3. Checking the target component directory (`<component>/architecture/`, `plans/`, `updates/`) and [`shared/`](shared/README.md) for existing context.
4. Inspecting the actual source code and Git history of the relevant implementation repository before writing or updating documentation.
