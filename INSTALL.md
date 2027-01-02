# Install Workspace 2.2.6

[Home](README.md) · [Mac gateway](MAC.md) · [Upgrade and rollback](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/UPGRADE.md)

## 1. Check the target

Run `docker context show`, `docker version --format '{{.Server.Os}}/{{.Server.Arch}}'` and `docker compose version`. The **server** must be Linux ARM64. The operating system running the CLI can differ. This release has no AMD64 build.

**For an existing installation, stop here and use the upgrade path below.** New project names, new secrets or a fresh database can make existing data appear lost.

## 2. Verify the distribution

Open [v2.2.6](https://github.com/ciaicd/workspace/releases/tag/v2.2.6). In an empty directory download these three release assets.

- [Operator kit](https://github.com/ciaicd/workspace/releases/download/v2.2.6/ciaicd-workspace-2.2.6.tar.gz)
- [Detached Sigstore bundle](https://github.com/ciaicd/workspace/releases/download/v2.2.6/ciaicd-workspace-2.2.6.sigstore.json)
- [Verification key](https://github.com/ciaicd/workspace/releases/download/v2.2.6/ciaicd-release.pub)

Use Cosign 3.1.7 or a compatible version. First compare the public key file SHA-256 with the fingerprint trusted by your operator through an independent channel. The fingerprint for this release is `495cbe65e07fd6f38779bc7095b9736e77754b7630fa82b9e232dac080df0a38`. The archive SHA-256 is `4950f7d9fbd758d74e2f1f869ce09ebe03d787027a8276a615f72f79a5d80e41`.

Run each command separately and stop on any mismatch.

```text
shasum -a 256 ciaicd-release.pub ciaicd-workspace-2.2.6.tar.gz
cosign verify-blob --key ciaicd-release.pub --bundle ciaicd-workspace-2.2.6.sigstore.json ciaicd-workspace-2.2.6.tar.gz
cosign verify --key ciaicd-release.pub docker.io/ciaicd/workspace@sha256:d35f8d7a89c5a88f7fa705a2aed99e6e5d946512e2a72d07e68931023fa7e19a
tar -xzf ciaicd-workspace-2.2.6.tar.gz
cd ciaicd-workspace-2.2.6
shasum -a 256 -c SHA256SUMS
```

## 3. Choose a new installation

Keep the verified archive intact. Work on a private copy outside Git. Keep the matching Caddyfile next to the selected Compose file. Ensure the Compose project name, data directories, subnet and ports are unused. The two profiles below share the default project name. Choose one.

| Deployment | Base file in the kit | Access |
|---|---|---|
| HTTPS server | `config/compose.yaml` | DNS and TCP 80/443 for `WORKSPACE_HOST` |
| Mac with a Team gateway | `config/compose.mac.yaml` | Local owner UI and DNS for `WORKSPACE_MCP_HOST`. See [Mac](MAC.md). |
| Kubernetes | `config/ciaicd-workspace/` | Follow [Execution policy](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/EXECUTION.md) with an existing claim, Secret and isolated job namespace. |

**Storage is required before startup.** Use the signed kit's Compose files. The root examples on the default branch keep the legacy volume layout. Follow [host directories and migration](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/STORAGE.md) to create the required subdirectories under one private, absolute WORKSPACE_STORAGE_ROOT. Missing paths must stop startup. The example uses /srv/ciaicd. Choose storage outside the checkout and release directory.

For a **new Compose installation only**, prepare two different secrets privately in `config/`. Use a random administrator password in `admin-password` and 32 cryptographically random bytes encoded in base64 in `vault.key`. Set owner-only permissions and preserve the key securely with a separate recovery copy. Never replace existing credentials with generated values. Keep secrets out of Git, logs and chat.

Create a private `config/.env`. Replace the example hostname with your DNS name, without a scheme. For the Mac profile replace `WORKSPACE_HOST` with `WORKSPACE_MCP_HOST`.

```text
WORKSPACE_IMAGE=docker.io/ciaicd/workspace@sha256:d35f8d7a89c5a88f7fa705a2aed99e6e5d946512e2a72d07e68931023fa7e19a
WORKSPACE_HOST=workspace.example.org
WORKSPACE_STORAGE_ROOT=/srv/ciaicd
```

## 4. Start and check the server

For the HTTPS server run these commands from the kit's `config/` working copy. Add the executor overlay before starting if you have prepared the worker in step 5. Use the same Compose arguments for every command.

```text
docker compose -f compose.yaml config --quiet
docker compose -f compose.yaml pull
docker compose -f compose.yaml up -d --wait --wait-timeout 180
docker compose -f compose.yaml ps
```

Check `https://<your-host>/readyz` and sign in as `admin` with the configured password. Use `workspace_connection_check` through Owner MCP to confirm `build.workspace_version` is `2.2.6`. Verify storage and access before inviting agents.

## 5. Enable CI deliberately

For Compose, follow [Execution policy](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/EXECUTION.md) to prepare a private job directory, approved images and a real operator-managed `images.json`. Set `WORKSPACE_JOB_DIRECTORY` and `WORKSPACE_JOB_POLICY`. Append `-f compose.executor.yaml` after the selected base file. Validate the combined configuration and apply it to the same project. Run exactly one matching host runner per spool. Without that runner, jobs stay queued. Never pass the Docker socket into Workspace.

Use the 2.2.6 host runner with --security-db-dir and an existing absolute path ending in /trivy. Check the separate scanner digest and database publication time. For the optional administrator update button, install the [host controller](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/UPDATES.md) and its channel overlay.

Use a disposable project for the first job. Confirm an executed job, its log and the exact commit before relying on CI. Then [start a project](QUICK-START.md).

## Upgrade an existing server

Verify the three assets and the image as above. Use `docs/UPGRADE.md` from the signed kit. Preserve the existing Compose project, mounts, data, DNS, administration and Vault keys. Drain writes and active jobs, take a consistent backup and rehearse a restore on isolated storage before cutover. Older nested-Docker layouts can require a separate migration. Keep the prior image and its matching backup for rollback. Never run volume deletion or pruning during an upgrade.

Migrate legacy volumes while all writers are stopped. Inspect the sources and types of the live mounts, compare the PostgreSQL identifier and rehearse a recreation without additional volumes. Use [project transfer](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/PROJECT-TRANSFER.md) only to move one project between installations.

After upgrading, verify migration 0276, database identity, project data, Git heads, Registry, Docs, CI, existing review settings and agent profiles. Update [local connectors](MCP.md) from the verified server. A stopped queue alone is insufficient proof of completion.
