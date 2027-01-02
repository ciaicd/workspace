# Execution policy

Set WORKSPACE_IMAGE to the verified digest reference below. Use the same immutable reference for Helm image.

    docker.io/ciaicd/workspace@sha256:38a3acec45e3b85e7c1900021f02f5f78476b23487b6df658fe3a59751af3f39

## Docker Compose

Read [storage setup](STORAGE.md) before the first start or upgrade. Set WORKSPACE_STORAGE_ROOT to an existing absolute path.

With bind storage use config/compose.bind.yaml for the server or config/compose.mac.bind.yaml for the local gateway. With named volumes select config/compose.volumes.yaml or config/compose.mac.volumes.yaml respectively. Keep the matching Caddyfile beside it. Preserve WORKSPACE_HOST or WORKSPACE_MCP_HOST as appropriate, the trusted proxy settings, WORKSPACE_ADMIN_PASSWORD_FILE and WORKSPACE_VAULT_KEY_FILE. Resolve paths explicitly when relocating configuration. The all-in-one bootstrap uses limited root capabilities. Never add privileged mode or mount a Docker socket.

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

Install the matching 2.2.8 external executor before enabling the CI security policy. The Workspace container never needs the Docker socket. Set WORKSPACE_JOB_DIRECTORY to a private directory shared only with the trusted executor and WORKSPACE_JOB_POLICY to the operator-managed directory mounted read-only in Workspace. See [the Compose overlay](../config/compose.executor.yaml). Do not expose either directory to job containers.

For a new installation, prepare a reviewed, digest-pinned public Python runner with a shell and tar. The starter archive is copied to each participating project's Raw registry. Keep private images and credentials out of it. Use the host runtime specified in the [release guide](../README.md). Select bin/darwin-arm64 on Apple Silicon. Run the following in a staged operator directory with the matching tools. Set STAGING_POLICY to a new directory outside the running installation. The example uses a single authorized project.

```sh
image="python@sha256:3ed2b2d6f92e4b4fce1ae0ea0e6759f05799626387ec288962e947565ab7d3dc"
docker pull "$image"
bin/linux-arm64/ciaicd-prepare-starter "$STAGING_POLICY" "$image" --project "$PROJECT_UUID"
```

For newly created projects without explicit image mappings an operator may instead opt into a shared starter with --allow-shared-starter in place of --project. A project entry in images.json, even an empty object, overrides this default. Services still need their own project approvals. The helper refuses to overwrite a starter or a project entry. For upgrades prepare files in a new staging directory, retain existing image approvals and merge the new digest only into intended project mappings. Keep the approved tar with its matching images.json. Verify both before switching. Keep the previous pair for rollback. Confirm that the worker and the read-only Workspace mount see the same approved files and hashes before starting work. A VM may briefly retain an older view during replacement.

With CIAICD_JOB_NAMESPACE set, Quick Start imports the exact approved archive, registers it in the project and runs the normal first pipeline. It fails on missing or mismatched approval. Native Docker workers retain the BusyBox path. Kubernetes installations using this starter must provide the archive as a read-only file at /run/ciaicd-kube/starter.tar alongside the approved policy. Use storage suitable for a large binary instead of a ConfigMap. This section covers the Compose source scanner. It does not configure a Kubernetes scanner.

## Offline source checks in Compose

Use the matching runner on the trusted worker host. Updating only the server leaves the previous runner unchanged. Preserve the existing queue, policy, Docker context, service user and dedicated database. Reuse the original database mount. Use a single supervised worker per database and queue. Drain jobs before replacing the worker. Disable older refresh timers for that directory after cutover.

The scanner is a different image from the Workspace server. Compare its full reference with the scanner field in Security Center. Never substitute WORKSPACE_IMAGE. Leave room for both the current database and a staged copy, plus download space. On Linux use a dedicated host directory on a filesystem supporting Linux atomic directory exchange. Pre-create the private parent and its trivy subdirectory on the Docker host. Preserve their contents on upgrade. The scanner UID must be able to traverse the mounted directory.

```sh
scanner=docker.io/ciaicd/workspace@sha256:60afd706400a35a0268c2a4c809f0b35be8aea1d3b9b9665e22734bec6a0dc54
docker pull "$scanner"
```

On Docker Desktop keep the existing dedicated local named volume. Use the Darwin ARM64 runner. The operator sets WORKSPACE_TRIVY_VOLUME to the existing name. The refreshed database stays inside Docker Desktop across Workspace upgrades. Stop if the configured volume is missing or used by another service. A typo must never provision a new database. Check the version from a second terminal after maintenance.

```sh
docker volume inspect "$WORKSPACE_TRIVY_VOLUME" >/dev/null || exit 1
bin/darwin-arm64/ciaicd-runner "$WORKSPACE_JOB_DIRECTORY" \
  "$WORKSPACE_JOB_POLICY/images.json" --security-db "$WORKSPACE_TRIVY_VOLUME"
```

For Linux bind storage use the host directory instead.

```sh
test -d "$WORKSPACE_STORAGE_ROOT/trivy" || exit 1
bin/linux-arm64/ciaicd-runner "$WORKSPACE_JOB_DIRECTORY" \
  "$WORKSPACE_JOB_POLICY/images.json" --security-db-dir "$WORKSPACE_STORAGE_ROOT/trivy"
```

The trusted worker checks UpdatedAt on startup and hourly. At 24 hours it stages a newer database. It tries the official GHCR, Google mirror, Docker Hub and public ECR repositories in order, even after a successful download with stale data. Only the dedicated downloader uses networking. It receives no project input or credentials. A separate offline process validates schema, freshness and a sample dependency scan before exchanging directories. A pending update never replaces the advertised database between version and source. After an outage, retries back off from 15 to 30 to 60 minutes. Warm scans can continue on a valid database. A missing or expired database cannot pass a required check. The fixed 48-hour limit refers to UpdatedAt, independent of download time.

For an air-gapped installation, add --offline-security-db and maintain the database separately. Without --security-db-dir or the named volume --security-db option the worker does no maintenance. Look for Trivy database check, prepare and activate entries in the worker service log. Confirm the scanner can read the directory before enabling Enforce or retrying a failed candidate. Use the following read-only check for the chosen mode.

```sh
case "$STORAGE_MODE" in
  volumes) docker volume inspect "$WORKSPACE_TRIVY_VOLUME" >/dev/null || exit 1
           db_mount="type=volume,source=$WORKSPACE_TRIVY_VOLUME" ;;
  bind) test -d "$WORKSPACE_STORAGE_ROOT/trivy" || exit 1
        db_mount="type=bind,source=$WORKSPACE_STORAGE_ROOT/trivy" ;;
  *) exit 1 ;;
esac
docker run --rm --pull=never --network=none --read-only --user=65532:65532 \
  --cap-drop=ALL --security-opt=no-new-privileges \
  --mount "$db_mount,target=/db,readonly" "$scanner" version
```

If all sources are stale, wait for an official update or use an independently verified fresh copy. Do not edit metadata, lower the security policy or repeatedly restart CI. A previously failed build still needs a single retry on the same eligible commit after recovery.

The scanner can request only its database version and a source check. It uses a read-only filesystem, a read-only database, a temporary snapshot in RAM, a non-root identity, no network and no host source mount. The server independently validates the scanner stamp and report. This executor accepts up to 5,000 regular source files and 16 MiB. Image builds remain unsupported by the restricted job driver. Keep the existing native scanner for image archives. The deployment evidence provider is configured separately under [Web & API](SECURITY.md).
