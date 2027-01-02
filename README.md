# CIAICD Workspace 2.2.4

Release author — Sergey Sevruk

This ARM64 distribution contains English operator guides, Docker Compose and Helm configuration, and compiled executables for jobs, delivery, starter preparation and offline security evidence. The Workspace server is distributed through Docker Hub. The public verification key is for verification only.

## Verify before use

Get the release files from [GitHub Releases](https://github.com/ciaicd/workspace/releases/tag/v2.2.4). Use Cosign 3.1.7 or a compatible version. Obtain the expected SHA-256 of the public key file independently from the operator. Stop on any mismatch. The fingerprint for this release is `495cbe65e07fd6f38779bc7095b9736e77754b7630fa82b9e232dac080df0a38`.

Run each command separately from the directory containing the downloaded files. Compare the first result before using the public key.

```text
shasum -a 256 ciaicd-release.pub
cosign verify-blob --key ciaicd-release.pub --bundle ciaicd-workspace-2.2.4.sigstore.json ciaicd-workspace-2.2.4.tar.gz
cosign verify --key ciaicd-release.pub docker.io/ciaicd/workspace@sha256:759110907fb34a3c6eb68a098e0fce69d820f32368ed93ca92bb473cee430378
```

Extract the verified archive in a clean location. From its root, run `shasum -a 256 -c SHA256SUMS`. GitHub automatically generates repository snapshots. Only the exact distribution archive above matches the detached signature.

## Choose a deployment

* [Upgrade and rollback](docs/UPGRADE.md) covers existing installations.
* [Delivery flow](docs/DELIVERY-FLOW.md) covers review returns, optional automatic integration, board metrics and supervised workers.
* [Provider quotas](docs/PROVIDER-QUOTAS.md) covers thresholds, per-account measurements, handoff and recovery.
* [Execution policy](docs/EXECUTION.md) covers Compose, worker permissions and Kubernetes Jobs.
* [Security operations](docs/SECURITY.md) explains agent restrictions, inventory approval and passive Web & API receipts.
* [Managed checks](docs/VERIFICATION.md) covers MCP and Shell verification.
* [Delivery](docs/DELIVERY.md) describes activation and rollback.
* [Acceptance checks](docs/QA.md) lists expected results and limits.

The server requires linux/arm64. The host executables use the CPython shared library. Apple Silicon requires Homebrew python@3.13 installed under /opt/homebrew. Debian 12 arm64 requires libpython3.11 and its standard library. Select bin/darwin-arm64 or bin/linux-arm64 on the machine that runs the process. Use a serviced OS and a trusted Docker CLI. Verify each executable with --help. The macOS binaries have ad hoc code signatures and are not notarized. Keep platform security policy enabled.

## Changes in this release

- **Delivery history.** A verified follow-up takes its explicitly linked, stopped predecessors out of the active board. Open dependencies stay visible. Approval history and the original stops stay intact.
- **Review handoff.** The next executor receives a single list of identified issues from submitted feedback on the candidate. Original votes and evidence remain available.
- **Protected integration.** Projects can opt into automatic integration at the last eligible Team approval. The default is off. The approving identity, CI, branch rules and both commits are checked again.
- **Availability.** A formal or collective reservation that expires during a recorded server outage can be replaced without spending a recovery. Configurations for an optional dedicated Linux worker are included. No schedules are installed or moved.
- **Delivery metrics.** The board shows accepted work, change requests, follow-ups, development, rework, linked CI, review time and the current queue over a 24-hour window.
- **Project quota settings.** Configure warning, pause and handoff thresholds together in Project settings. The defaults remain 15%, 10% and 5% of available capacity.
