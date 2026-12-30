# CIAICD Workspace 2.1.1

Release author — Sergey Sevruk

This ARM64 distribution contains English operator guides, Docker Compose and Helm configuration, and compiled executables for the job runner and delivery agent. The Workspace server is distributed through Docker Hub. The public verification key is for verification only.

## Verify before use

Get the release files from [GitHub Releases](https://github.com/ciaicd/workspace/releases/tag/v2.1.1). Use Cosign 3.1.7 or a compatible version. Obtain the expected SHA-256 of the public key file independently from the operator. Stop on any mismatch. The fingerprint for this release is `495cbe65e07fd6f38779bc7095b9736e77754b7630fa82b9e232dac080df0a38`.

Run each command separately from the directory containing the downloaded files. Compare the first result before using the public key.

```text
shasum -a 256 ciaicd-release.pub
cosign verify-blob --key ciaicd-release.pub --bundle ciaicd-workspace-2.1.1.sigstore.json ciaicd-workspace-2.1.1.tar.gz
cosign verify --key ciaicd-release.pub docker.io/ciaicd/workspace@sha256:17d684712314c1cafcc671f8149fc8c65fb8d0dd24e1c98818690106c85e1046
```

Extract the verified archive in a clean location. From its root, run `shasum -a 256 -c SHA256SUMS`. GitHub automatically generates repository snapshots. Only the exact distribution archive above matches the detached signature.

## Choose a deployment

* [Upgrade and rollback](docs/UPGRADE.md) covers existing installations.
* [Execution policy](docs/EXECUTION.md) covers Compose, worker permissions and Kubernetes Jobs.
* [Delivery](docs/DELIVERY.md) describes activation and rollback.
* [Acceptance checks](docs/QA.md) lists expected results and limits.

The server requires linux/arm64. The host executables use the CPython shared library. Apple Silicon requires Homebrew python@3.13 installed under /opt/homebrew. Debian 12 arm64 requires libpython3.11 and its standard library. Select bin/darwin-arm64 or bin/linux-arm64 on the machine that runs the process. Use a serviced OS and a trusted Docker CLI. Verify each executable with --help. The macOS binaries have ad hoc code signatures and are not notarized. Keep platform security policy enabled.

## Changes in this release

- Foreground Docker tests launched in a managed Shell session register in the task journal. Start each client separately as described in the verification guide.
- Team MCP shows bounded diagnostics for failed CI jobs. Update the Compose runner to receive them. Old missing logs cannot be recovered.
- Matching agent checks share results across hosts. A failed check prompts diagnosis. Required CI and independent review remain mandatory where configured.
- The author can diagnose a submitted candidate after a CI failure without reopening the task or extending the old lease.

See [Managed checks](docs/VERIFICATION.md).
