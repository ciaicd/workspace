# CIAICD Workspace 2.2.5

Release author — Sergey Sevruk

This ARM64 distribution contains English operator guides, Docker Compose and Helm configuration, and compiled executables for jobs, delivery, starter preparation and offline security evidence. The Workspace server is distributed through Docker Hub. The public verification key is for verification only.

## Verify before use

Get the release files from [GitHub Releases](https://github.com/ciaicd/workspace/releases/tag/v2.2.5). Use Cosign 3.1.7 or a compatible version. Obtain the expected SHA-256 of the public key file independently from the operator. Stop on any mismatch. The fingerprint for this release is `495cbe65e07fd6f38779bc7095b9736e77754b7630fa82b9e232dac080df0a38`.

Run each command separately from the directory containing the downloaded files. Compare the first result before using the public key.

```text
shasum -a 256 ciaicd-release.pub
cosign verify-blob --key ciaicd-release.pub --bundle ciaicd-workspace-2.2.5.sigstore.json ciaicd-workspace-2.2.5.tar.gz
cosign verify --key ciaicd-release.pub docker.io/ciaicd/workspace@sha256:05af730b01a4064fa3a1ead7a03043d62a94ed86e68e3b36204962861c51cbbf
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

- **Automatic merge recovery.** An eligible Team approval is saved with a pending integration request when protected integration is on. The server can resume admission for up to 24 hours. Every attempt rechecks the reviewer, policy, votes, security checks, CI and both Git commits. Switching the option off clears pending authorizations.
- **Delivery history.** Project boards and administrator counters use the same rules for accepted successors. An audited administrator action can link an older manual continuation to a verified result. Unresolved dependencies and ambiguous handoffs stay visible.
- **Final acceptance.** When work drains, the board and MCP report remaining holds, missing proof and the exact reviewed CI result for protected targets. Reading the report never starts a pipeline or deploys a service.
- **Upgrade.** Migration 0276 keeps existing project settings. Existing approvals are not replayed. Update local connectors from the verified Workspace using the checksums in the upgrade guide.
