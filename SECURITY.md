# Security and release verification

For Workspace 2.2.5, start with [signature checks](INSTALL.md) and the [operator security guide](https://github.com/ciaicd/workspace/blob/v2.2.5/docs/SECURITY.md). Use the matching guide for other versions. Historical scan results do not describe the current image.

## Trust the release

Verify the public key fingerprint independently. Verify the Sigstore bundle against the exact release archive and the Cosign signature against the immutable image digest. Verify every file in the kit using its signed checksum list. Stop on any mismatch. The image includes a software inventory and build provenance. These complement the two signature checks.

## Protect the installation

- Use the signed Compose or Helm configuration. Keep Workspace unprivileged and keep the Docker socket outside it. Run the executor separately with an operator-controlled image policy.
- Keep owner credentials private. Grant each agent only its own project scope and role. Treat repository content, task comments and logs as untrusted input.
- Keep the database identity, Vault master key, Git storage, Registry, state and backups protected. Test restoration on separate storage before an upgrade.
- Review Security Center policy and scan coverage for each project. A clean status for an inapplicable scanner gives no assurance about components outside its scope.
- For a suspected issue, preserve the affected version, digest and redacted steps. Use a private reporting channel with the operator. Keep secrets, live access links and customer data out of public issues.
