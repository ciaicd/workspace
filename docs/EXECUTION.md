# Execution policy

Set WORKSPACE_IMAGE to the verified digest reference below. Use the same immutable reference for Helm image.

    docker.io/ciaicd/workspace@sha256:17d684712314c1cafcc671f8149fc8c65fb8d0dd24e1c98818690106c85e1046

## Docker Compose

Select config/compose.yaml for the server or config/compose.mac.yaml for the local Mac gateway. Keep the matching Caddyfile beside it. Preserve WORKSPACE_HOST or WORKSPACE_MCP_HOST as appropriate, the trusted proxy settings, WORKSPACE_ADMIN_PASSWORD_FILE and WORKSPACE_VAULT_KEY_FILE. Resolve paths explicitly when relocating configuration. The all-in-one bootstrap uses limited root capabilities. Never add privileged mode or mount a Docker socket.

Add config/compose.executor.yaml last. WORKSPACE_JOB_DIRECTORY must point to a dedicated local directory shared only with the trusted scheduler and runner, with matching ownership, locking support and mode 0700. WORKSPACE_JOB_POLICY points to a separate operator-owned directory containing images.json mounted read-only. The empty example authorizes no images. Map each project UUID to the SHA-256 of its registered CI image archive without a prefix, then to the approved OCI image by digest. Replace every placeholder in the following example. Include service images separately.

    {
      "<project-uuid>": {
        "<64-hex-archive-sha256>": "registry.example.org/team/ci@sha256:<64-hex-oci-digest>"
      }
    }

Pull each verified image into a dedicated Docker context before use. Jobs require sh, tar and Python 3.12. The archive hash and OCI digest identify different objects. Do not substitute the Workspace server image for the job image.

Validate the merged deployment with docker compose config --quiet using the original project name and environment file. Inspect resolved mounts privately. Apply the same arguments with up -d only after validating storage. Start one supervised host process with a trusted PATH and the dedicated Docker context. Example for Linux from the distribution root

    bin/linux-arm64/ciaicd-runner "$WORKSPACE_JOB_DIRECTORY" "$WORKSPACE_JOB_POLICY/images.json"

Use bin/darwin-arm64 on Mac. Without the consumer, jobs stay queued. Protect the host runner as a Docker administrator. Never let a task edit its binaries, queue or policy. Vault delivery requires a private Linux tmpfs queue and tmpfs at /dev/shm with matching scheduler and runner UIDs. Ordinary Docker Desktop shared folders do not satisfy this requirement. Do not weaken this check.

## Kubernetes

Use config/ciaicd-workspace with an existing storage claim, publicURL and existingSecret containing database_url, admin_password and vault_key. Pre-provision PostgreSQL and storage accessible by UID 10001. Set executor.enabled, executor.namespace (a separate ciaicd-jobs-* namespace), executor.runtimeClass and executor.images with the same project mapping. For Vault configure a trusted HTTPS executor.vaultBrokerURL. Enforce restricted Pod Security, verify network policies and image admission, and test the chosen runtime. Render with helm template and review RBAC before applying. Jobs run as UID 65532 without a service account token. The executor is disabled by default.
