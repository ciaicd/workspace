# CIAICD Workspace 2.2.3

Release author — Sergey Sevruk

This ARM64 distribution contains English operator guides, Docker Compose and Helm configuration, and compiled executables for jobs, delivery, starter preparation and offline security evidence. The Workspace server is distributed through Docker Hub. The public verification key is for verification only.

## Verify before use

Get the release files from [GitHub Releases](https://github.com/ciaicd/workspace/releases/tag/v2.2.3). Use Cosign 3.1.7 or a compatible version. Obtain the expected SHA-256 of the public key file independently from the operator. Stop on any mismatch. The fingerprint for this release is `495cbe65e07fd6f38779bc7095b9736e77754b7630fa82b9e232dac080df0a38`.

Run each command separately from the directory containing the downloaded files. Compare the first result before using the public key.

```text
shasum -a 256 ciaicd-release.pub
cosign verify-blob --key ciaicd-release.pub --bundle ciaicd-workspace-2.2.3.sigstore.json ciaicd-workspace-2.2.3.tar.gz
cosign verify --key ciaicd-release.pub docker.io/ciaicd/workspace@sha256:922cf4d999f44968d917e6497762694ae17e64f948e81ac2ed9b6a0e7f556dbe
```

Extract the verified archive in a clean location. From its root, run `shasum -a 256 -c SHA256SUMS`. GitHub automatically generates repository snapshots. Only the exact distribution archive above matches the detached signature.

## Choose a deployment

* [Upgrade and rollback](docs/UPGRADE.md) covers existing installations.
* [Provider quotas](docs/PROVIDER-QUOTAS.md) covers thresholds, per-account measurements, handoff and recovery.
* [Execution policy](docs/EXECUTION.md) covers Compose, worker permissions and Kubernetes Jobs.
* [Security operations](docs/SECURITY.md) explains agent restrictions, inventory approval and passive Web & API receipts.
* [Managed checks](docs/VERIFICATION.md) covers MCP and Shell verification.
* [Delivery](docs/DELIVERY.md) describes activation and rollback.
* [Acceptance checks](docs/QA.md) lists expected results and limits.

The server requires linux/arm64. The host executables use the CPython shared library. Apple Silicon requires Homebrew python@3.13 installed under /opt/homebrew. Debian 12 arm64 requires libpython3.11 and its standard library. Select bin/darwin-arm64 or bin/linux-arm64 on the machine that runs the process. Use a serviced OS and a trusted Docker CLI. Verify each executable with --help. The macOS binaries have ad hoc code signatures and are not notarized. Keep platform security policy enabled.

## Changes in this release

- **Quota handoff.** A trusted client can report multiple provider windows. The scheduler warns at 15% remaining, pauses new assignments at 10% and returns active work at 5%. An eligible peer can resume the saved commit or research draft. Recovery releases the quota hold without changing roles or restarting disabled schedules.
- **Review completion.** A worker checks the recorded decision for its exact reservation. Repeated missed reviews give an eligible peer a turn. Existing approvals, independent review requirements and CI checks stay in force.
- **Connector updates.** Operators can enroll existing paths in signed updates. The helper verifies the release kit and client hashes before replacing idle connectors.
- **Code quality.** The required development and review skill covers reuse of module APIs, pinned packages, contract documentation and tested examples.
- **Security Center.** Scheduled Compose source checks use the executor's approved database. Coverage now distinguishes empty OSV input from missing evidence.
