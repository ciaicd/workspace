# Execution policy

Set WORKSPACE_IMAGE to the verified digest reference below. Use the same immutable reference for Helm image.

    docker.io/ciaicd/workspace@sha256:759110907fb34a3c6eb68a098e0fce69d820f32368ed93ca92bb473cee430378

## Docker Compose

Select config/compose.yaml for the server or config/compose.mac.yaml for the local Mac gateway. Keep the matching Caddyfile beside it. Preserve WORKSPACE_HOST or WORKSPACE_MCP_HOST as appropriate, the trusted proxy settings, WORKSPACE_ADMIN_PASSWORD_FILE and WORKSPACE_VAULT_KEY_FILE. Resolve paths explicitly when relocating configuration. The all-in-one bootstrap uses limited root capabilities. Never add privileged mode or mount a Docker socket.

Add config/compose.executor.yaml last. WORKSPACE_JOB_DIRECTORY must point to a dedicated local directory shared only with the trusted scheduler and runner, with matching ownership, locking support and mode 0700. WORKSPACE_JOB_POLICY points to a separate operator-owned directory containing images.json mounted read-only. The empty example authorizes no images. Map each project UUID to the SHA-256 of its registered CI image archive without a prefix, then to the approved OCI image by digest. Replace every placeholder in the following example. Include service images separately.

    {
      "<project-uuid>": {
        "<64-hex-archive-sha256>": "registry.example.org/team/ci@sha256:<64-hex-oci-digest>"
      }
    }

Pull each verified image into a dedicated Docker context before use. Jobs require sh, tar and Python 3.12. The archive hash and OCI digest identify different objects. Do not substitute the Workspace server image for the job image.

Validate the merged deployment with docker compose config --quiet using the original project name and environment file. Inspect resolved mounts privately. Apply the same arguments with up -d only after validating storage. Start one supervised host process with a trusted PATH and the dedicated Docker context. For offline source checks use the command with --security-db below. For ordinary jobs only, the Linux command from the distribution root is

    bin/linux-arm64/ciaicd-runner "$WORKSPACE_JOB_DIRECTORY" "$WORKSPACE_JOB_POLICY/images.json"

Use bin/darwin-arm64 on Mac. Without the consumer, jobs stay queued. Protect the host runner as a Docker administrator. Never let a task edit its binaries, queue or policy. Vault delivery requires a private Linux tmpfs queue and tmpfs at /dev/shm with matching scheduler and runner UIDs. Ordinary Docker Desktop shared folders do not satisfy this requirement. Do not weaken this check.

## Kubernetes

Use config/ciaicd-workspace with an existing storage claim, publicURL and existingSecret containing database_url, admin_password and vault_key. Pre-provision PostgreSQL and storage accessible by UID 10001. Set executor.enabled, executor.namespace (a separate ciaicd-jobs-* namespace), executor.runtimeClass and executor.images with the same project mapping. For Vault configure a trusted HTTPS executor.vaultBrokerURL. Enforce restricted Pod Security, verify network policies and image admission, and test the chosen runtime. Render with helm template and review RBAC before applying. Jobs run as UID 65532 without a service account token. The executor is disabled by default.

## Quick Start on a restricted worker

Install the matching 2.2.4 external executor before enabling the CI security policy. The Workspace container never needs the Docker socket. Set WORKSPACE_JOB_DIRECTORY to a private directory shared only with the trusted executor and WORKSPACE_JOB_POLICY to the operator-managed directory mounted read-only in Workspace. See [the Compose overlay](../config/compose.executor.yaml). Do not expose either directory to job containers.

For a new installation, prepare a reviewed, digest-pinned public Python runner with a shell and tar. The starter archive is copied to each participating project's Raw registry. Keep private images and credentials out of it. Use the host runtime specified in the [release guide](../README.md). Select bin/darwin-arm64 on Apple Silicon. Run the following in a staged operator directory with the matching tools. Set STAGING_POLICY to a new directory outside the running installation. The example uses a single authorized project.

```sh
image="python@sha256:3ed2b2d6f92e4b4fce1ae0ea0e6759f05799626387ec288962e947565ab7d3dc"
docker pull "$image"
bin/linux-arm64/ciaicd-prepare-starter "$STAGING_POLICY" "$image" --project "$PROJECT_UUID"
```

For newly created projects without explicit image mappings an operator may instead opt into a shared starter with --allow-shared-starter in place of --project. A project entry in images.json, even an empty object, overrides this default. Services still need their own project approvals. The helper refuses to overwrite a starter or a project entry. For upgrades prepare files in a new staging directory, retain existing image approvals and merge the new digest only into intended project mappings. Keep the approved tar with its matching images.json. Verify both before switching. Keep the previous pair for rollback. Confirm that the worker and the read-only Workspace mount see the same approved files and hashes before starting work. A VM may briefly retain an older view during replacement.

With CIAICD_JOB_NAMESPACE set, Quick Start imports the exact approved archive, registers it in the project and runs the normal first pipeline. It fails on missing or mismatched approval. Native Docker workers retain the BusyBox path. Kubernetes installations using this starter must provide the archive as a read-only file at /run/ciaicd-kube/starter.tar alongside the approved policy. Use storage suitable for a large binary instead of a ConfigMap. This section covers the Compose source scanner. It does not configure a Kubernetes scanner.

## Offline source checks in Compose

On the trusted worker host prewarm a dedicated database. The updater receives no project input. Leave room for the database and scanner. Schedule refresh separately and check the returned timestamp before enabling Enforce. A stale database beyond 48 hours, a missing scanner, an oversized input or an unsuccessful scan cannot pass a required check.

```sh
scanner=docker.io/ciaicd/workspace@sha256:759110907fb34a3c6eb68a098e0fce69d820f32368ed93ca92bb473cee430378
docker pull "$scanner"
docker volume create ciaicd-security-db
docker run --rm --pull=never --read-only --tmpfs=/tmp:rw,nosuid,nodev,size=1152m \
  --user=0:0 --cap-drop=ALL --security-opt=no-new-privileges \
  -v ciaicd-security-db:/db "$scanner" refresh
bin/linux-arm64/ciaicd-runner "$WORKSPACE_JOB_DIRECTORY" \
  "$WORKSPACE_JOB_POLICY/images.json" --security-db ciaicd-security-db
```

Keep a single supervised consumer per private queue. Stop the old consumer only after draining active jobs. The scanner can request only its database version and a source check. It uses a read-only filesystem, a read-only database, a temporary snapshot in RAM, a non-root identity, no network and no host source mount. The server independently validates the scanner stamp and report. This executor accepts up to 5,000 regular source files and 16 MiB. Image builds remain unsupported by the restricted job driver. Keep the existing native scanner for image archives. The deployment evidence provider is configured separately under [Web & API](SECURITY.md).

