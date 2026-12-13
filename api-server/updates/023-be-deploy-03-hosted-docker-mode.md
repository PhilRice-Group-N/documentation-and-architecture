# Development Update — BE-DEPLOY-03 Hosted Supabase Docker Runtime Mode

## Metadata

| Field | Value |
|---|---|
| **Date** | `2026-12-13` |
| **Source Repository** | `api-server` |
| **Contributor** | `jones21312321313213`. Planner and implementer: Claude (Opus 5.5, low) |
| **GitHub Issue / PR** | PR [#67](https://github.com/PhilRice-Group-N/api-server/pull/67) (merged); follows `#66` and `#64` |
| **Final Head SHA** | `875d032` |
| **Merge SHA** | `188e50f54118fdb130c45ce6250d84416d613f1a` (merged by `everything73211`, not the author) |
| **Review Evidence** | `everything73211` requested changes twice: (1) the worker started by default; (2) the hosted cleanup command did not work. Both were fixed (`1b6487f`, `875d032`). Approved by `everything73211` at 2026-12-13T02:32:54Z |
| **Pre-merge Verification** | PR CI `49056003256` on `875d032`: lint-and-test and docker-build passed |
| **Status** | `Merged with human peer approval`. Deployment configuration only; no application code, migration, Auth, Storage, grant or RLS change |

---

## Summary

`api-server` has two Docker deployment modes:

| | Local mode (`compose.yaml`) | Hosted mode (`compose.hosted.yaml`) |
|---|---|---|
| Purpose | Independent developer testing | One centralized integration API for the demonstration |
| Database | Local PostgreSQL 17 container | Hosted Supabase PostgreSQL (`0102_benchmarks`) |
| Migrations | `migrate` service runs on startup | **Never** on startup; hosted migrations need written owner authorization |
| DB login | Local throwaway `gv_api` | Restricted hosted `gv_api` only, `sslmode=verify-full` with the Supabase root CA |
| Auth | Dev auth or Supabase Auth (optional) | Existing Supabase Auth of the hosted project |
| Blobs | `gv-api-blobs` volume | `gv-api-hosted-blobs` volume (separate; shared by the hosted API and worker) |
| Device pepper | Local value | Separate hosted value in the owner's private store; never rotated after enrollment |
| Worker | Starts with `--profile api` | Opt-in `--profile worker`, only when hosted jobs are authorized |
| Who runs it | Every developer | **Only the release operator** (one hosted API and worker) |

## Teammate setup (local mode)

```bash
git clone https://github.com/PhilRice-Group-N/api-server.git && cd api-server
gh auth login                        # account with access to the private ai-model release
sh scripts/fetch_core_wheel.sh       # pinned grainvision_core wheel -> vendor/ (git-ignored), sha256-checked against requirements.lock
cp docker.env.example .env.docker    # optional overrides; placeholders only
docker compose --profile api up -d --build
curl -s http://127.0.0.1:8000/v1/health
```

Teammates do **not** run hosted mode. Clients (dashboard, edge client) are pointed at the operator's centralized API.

## Operator setup (hosted mode)

Prerequisites, held only in the operator's private secret store:
- a runtime env file made from `hosted.env.example` (`gv_api` URL with `verify-full`, Auth URLs, admin secret key, hosted device pepper);
- the Supabase root CA, world-readable (mode 644), because the container runs as uid 999.

```bash
# switch to hosted
docker compose --profile api stop api worker
export GV_HOSTED_ENV_FILE=/path/to/private/hosted-runtime.env
export GV_SUPABASE_CA_FILE=/path/to/supabase-ca.crt
docker compose -f compose.hosted.yaml up -d                     # API only
# docker compose -f compose.hosted.yaml --profile worker up -d  # only when hosted jobs are authorized

# switch back to local (works in a fresh shell)
GV_SUPABASE_CA_FILE=/dev/null GV_HOSTED_ENV_FILE=/dev/null \
  docker compose -f compose.hosted.yaml --profile worker down
docker compose --profile api up -d
```

## Verification (2026-12-13, owner-authorized)

**Clean build.** A fresh clone, then `fetch_core_wheel.sh` (hash matches), then `docker build`. The image contains `grainvision_core` 0.1.0, no `torch` and no wheel.

**Read-only smoke test** (API only):
- `/v1/health`: 200, `0102_benchmarks`, up to date.
- Requests with no token or a malformed token: 401.
- No migration URL in the container; no secrets in the logs.

**Real authentication** (owner sign-in; one call each; token deleted afterwards):
- `/v1/auth/me`: 200, role `admin`.
- Samples, runs, devices and pending accounts: 200 with 0 items. Users: 200 with 2.
- A user token on the edge endpoint, no token, and a tampered token: all 401.
- Hosted writes: 1 authentication audit row.

## Open items

- **Hosted device credential: resolved by api-server#68 / PR [#69](https://github.com/PhilRice-Group-N/api-server/pull/69)** (merged at `65b27af` by `everything73211`; post-merge CI `49063057156` passed):
  - `provision_device` takes `--hosted` with a required `--authorization-ref`.
  - The target must be the session pooler (`*.pooler.supabase.com:5432`) with `verify-full`.
  - The token is written only to a 0600 `--output` file in a private host directory, from a one-off container run as the operator.
  - Implemented by Codex `gpt-6-sol` (medium); reviewed by Claude (AI) and by `everything73211`, whose two findings were fixed.
  - **No hosted credential has been issued yet**; that needs separate owner authorization.
- **Raspberry Pi:** unreachable during this session; enrollment is pending.
- **Model and inference:** no approved ONNX artifacts or input pair were available. No hosted job has been submitted.
