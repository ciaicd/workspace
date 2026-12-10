# CIAICD Workspace verification

## Version 0.0.1

| Platform | Verification | Digest |
| --- | --- | --- |
| Linux ARM64 | Native startup and Trivy 0.77.0 | `sha256:96924dc3979fc2a656ddddbdcd90bdb545ac52a5f4148a4a62e794b1cd738f7a` |
| Linux AMD64 | Native startup and Trivy 0.77.0 | `sha256:68745a251dcf441f94d30254b4f28e8d24c6002a787bc770c7eb45f27650fcac` |

Both images passed startup and embedded Docker checks on their respective
architectures. Trivy found no secrets and no High findings with an available
fix. Each report lists 97 High findings without an available fix at scan time.

Each scan report retains two Critical records. Their applicability was checked
against the installed components.

- The libxml2 package includes the fix for `CVE-2026-6653`. The build verifies
  the package version and the patch checksum.
- `CVE-2023-45853` affects MiniZip, which is absent from the image.
  [Debian security tracker](https://security-tracker.debian.org/tracker/CVE-2023-45853)

[Image tags and digests](https://hub.docker.com/r/ciaicd/workspace/tags)

### Source code analysis

SonarQube Community Build 26.12 analyzed the `v0.0.1` source snapshot, including
the Rust server, web UI, Python tooling, and deployment configuration. The
community Rust analyzer collected source metrics. This initial baseline had zero
quality gate conditions to evaluate. The badge records the completed analysis
for this release.
