# CIAICD Workspace 2.2.8

Release author — Sergey Sevruk

This ARM64 distribution contains English operator guides, Docker Compose and Helm configuration, and compiled executables for jobs, delivery, starter preparation and offline security evidence. The Workspace server is distributed through Docker Hub. The public verification key is for verification only.

## Verify before use

Get the release files from [GitHub Releases](https://github.com/ciaicd/workspace/releases/tag/v2.2.8). Use Cosign 3.1.7 or a compatible version. Obtain the expected SHA-256 of the public key file independently from the operator. Stop on any mismatch. The fingerprint for this release is `495cbe65e07fd6f38779bc7095b9736e77754b7630fa82b9e232dac080df0a38`.

Run each command separately from the directory containing the downloaded files. Compare the first result before using the public key.

```text
shasum -a 256 ciaicd-release.pub
cosign verify-blob --key ciaicd-release.pub --bundle ciaicd-workspace-2.2.8.sigstore.json ciaicd-workspace-2.2.8.tar.gz
cosign verify --key ciaicd-release.pub docker.io/ciaicd/workspace@sha256:38a3acec45e3b85e7c1900021f02f5f78476b23487b6df658fe3a59751af3f39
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

**Before updating, install the signed 2.2.8 host updater.** Keep an interrupted installation on its current healthy release. Review the [manual recovery procedure](docs/UPDATES.md#acknowledge-a-completed-manual-rollback) before trying another upgrade. Keep the pending record and the original snapshots. Never restore an old snapshot over newer writes.

[Keep Docker Desktop volumes](docs/STORAGE.md#docker-desktop-with-existing-volumes) or retain [Linux bind paths](docs/STORAGE.md#linux-bind-layout). Choose one base configuration matching the running installation. The existing compose.yaml and compose.mac.yaml filenames retain their 2.2.6 bind behavior. For external volumes select compose.volumes.yaml or compose.mac.volumes.yaml explicitly.

[Signed updates](docs/UPDATES.md) includes the one-time transition from 2.2.5. Reuse the database identifier, secret files, settings, agent credentials and schedules. The host updater backs up the three Workspace data mounts, verifies health after recreation and restores the previous image and data on startup failure. The runner, proxy and local connectors remain under separate host supervision.

[Security checks](docs/EXECUTION.md#offline-source-checks-in-compose) support a separate existing Trivy volume. An expired upstream database still blocks mandatory verification.
