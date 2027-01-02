# Docker Compose storage and migration

The release configuration requires pre-existing, absolute, **host directories**. It does not create data volumes. Keep the installation root outside the application checkout and outside each versioned release directory. Never point the root at Docker's own storage, a repository, a network share with unsuitable locks, or an unverified empty directory.

## Layout

Example only. Choose one canonical, private root on the same host as the Docker daemon. Container paths remain unchanged.

    /srv/ciaicd/                           WORKSPACE_STORAGE_ROOT
      workspace-data/                      -> /var/lib/ciaicd
        postgres/                           shared PostgreSQL, tasks, relations, indexes
        .ciaicd-postgres-id                 installation identity
        workspace/
          git/<repository-uuid>.git/         bare repositories
          blobs/                            local content addressed files
          stores/                           local storage backends, when configured
          builds/                           build working data, when present
        workspace-versions/                recorded versions, when configured
      database-identity/                   -> /var/lib/ciaicd-identity (keep with data)
      workspace-docker/                    -> /var/lib/docker (legacy installation data)
      postgres-compat/                    -> /var/lib/postgresql/data (empty, read only)
      caddy-data/                          -> /data in proxy (TLS)
      caddy-config/                        -> /config in proxy
      trivy/                               -> /db in scanner (read only) and refresher (writable)
      update-channel/                      -> /run/ciaicd-updates (optional)
      updater/                             private host state and cold backups, never in Workspace
      exports/                             offline project folders, never automatically opened
    /etc/ciaicd/                           Compose, environment, keys and policy on host
      policy/                              -> /run/ciaicd-kube read only
      admin-password, vault.key            -> /run/secrets/admin_password, /run/secrets/vault_key
    /run/ciaicd-jobs/                      -> /run/ciaicd-jobs, private transient queue

Keep existing approved absolute paths for keys, policy and the queue. Do not mount the parent directory in the application. Do not mount the host Docker socket. External stores and external databases need separate backup and verification. A database cluster is never a single project's folder. See [moving one project](PROJECT-TRANSFER.md).

## New installation only

Create the following layout only after checking that no current installation exists. Use a private parent on a local Linux filesystem that supports directory locks, ownership and atomic directory exchange. On a Mac verify actual ownership, locking and atomic exchange in the Docker VM before migration. Keep the old working installation if these fail. Size for saved snapshots, staged updates and backups. For a service hosted on another filesystem require it at boot before starting Docker services.

    export WORKSPACE_STORAGE_ROOT=/srv/ciaicd
    install -d -m 0700 "$WORKSPACE_STORAGE_ROOT"
    for d in workspace-data workspace-docker database-identity postgres-compat caddy-data caddy-config update-channel updater exports
    do
      install -d -m 0700 "$WORKSPACE_STORAGE_ROOT/$d"
    done
    install -d -m 0755 "$WORKSPACE_STORAGE_ROOT/trivy"

Use an operator with sufficient host access. Restrict the parent. Inside the scanner mount, UID 65532 needs read and traverse permissions. Do not recursively change PostgreSQL permissions. Store WORKSPACE_STORAGE_ROOT and WORKSPACE_IMAGE in the installation environment. Use the complete digest reference from [execution](EXECUTION.md). Set WORKSPACE_ADMIN_PASSWORD_FILE and WORKSPACE_VAULT_KEY_FILE to existing protected files. Keep the original credentials on upgrades. Only new installations generate new keys.

## Existing installation

1. Record the Docker context, Compose project name, file order, all profiles, existing image digest, environment file, secrets, proxy, policy and current directory or volume at **each** destination. Inspect running and stopped service containers. Record PostgreSQL system identifier, identity files, counts of active and archived tasks, documents, agents, Git refs, representative blobs and a test login. Never post credentials or raw configuration in a ticket.
2. Follow [upgrade and rollback](UPGRADE.md). Pause scheduling, drain writers, stop the runner and updater, then gracefully stop the old services using their original configuration. Confirm that no other process writes to the storage. Take and verify an independent cold backup and a restore rehearsal. Never copy a running database. Keep old data and old files intact. If already bound to the correct persistent paths, reuse them without copying.
3. For each old volume copy the entire contents, including hidden files, into its own new, empty host directory. Identify the correct source by the old container destination, not a guessed volume name. Verify the source exists first. Do not merge directories. Preserve numeric UID, GID, permissions, hard links, symlinks, sparse files, ACLs and extended attributes. Compare a file manifest and metadata before starting. Use a trusted offline helper appropriate to the volume driver. For a stopped standard local Linux Docker volume on the same host an operator can use the following example once per directory. Do not access Docker Desktop VM paths as Mac directories.

       docker volume inspect "$OLD_VOLUME" >/dev/null || exit 1
       from=$(docker volume inspect --format '{{.Mountpoint}}' "$OLD_VOLUME") || exit 1
       test -d "$from" && test -d "$NEW_DIRECTORY" && test "$from" != / || exit 1
       test -z "$(find "$NEW_DIRECTORY" -mindepth 1 -maxdepth 1 -print -quit)" || exit 1
       rsync -aHAXS --numeric-ids "$from/" "$NEW_DIRECTORY/" || exit 1
       rsync -aHAXScni --numeric-ids "$from/" "$NEW_DIRECTORY/"

   The final command must report no changes and exit successfully. Verify the original data identifier matches both workspace-data/.ciaicd-postgres-id and database-identity/id when the guard exists. Require a nonempty postgres/PG_VERSION on upgrades. Never initialize blank storage to work around a failed check. Retain the former Trivy cache, including its timestamps, before changing the runner argument to --security-db-dir. Reuse a single supervised worker. Do not use the old and new locations concurrently.
4. Save the original environment file and Compose definitions. Stage all new configuration outside the old release. Preserve custom network, domains, file ordering and project name. Use config/compose.yaml or config/compose.mac.yaml plus the required overlays from the signed kit. Set explicit absolute paths. Inspect the inherited /var/lib/postgresql/data mount and any alternate PGDATA setting. If it contains a database or unexplained files, stop and investigate before changing any mapping. The standard image uses /var/lib/ciaicd/postgres. Pre-create an empty postgres-compat directory to mask the unused inherited volume read-only. All six persistent and compatibility destinations must have type bind and create_host_path false. If paths differ, supply a reviewed site configuration with the exact existing bind sources. Use the same command prefix for every operation including system startup and the updater.
5. Preflight and recheck after starting. Example for the standard Linux stack with both overlays, using the original installation parameters in the current shell.

       docker compose -p "$PROJECT" --env-file "$ENV_FILE" -f compose.yaml -f compose.executor.yaml -f compose.updates.yaml config --quiet
       docker compose -p "$PROJECT" --env-file "$ENV_FILE" -f compose.yaml -f compose.executor.yaml -f compose.updates.yaml config --format json | jq -e '((.volumes // {}) | length) == 0 and ([.services[].volumes[]? | select(.type != "bind" or .bind.create_host_path == true)] | length) == 0'
       docker inspect --format '{{range .Mounts}}{{println .Destination .Type .Source .RW}}{{end}}' "$CONTAINER_ID"

   Inspect every expected destination and source, not just the absence of volume entries. Repeat inspect for the proxy and the running scanner. Check that the secret files and policy are read only. Record the list of installation volumes before and after. Compare resolved Docker sources with the operator's expected absolute paths. Never publish the complete rendered configuration.
6. Start the server in a maintenance window, keep external traffic and workers paused. The entrypoint verifies identity and runs pending migrations. Recheck health, database ID, stored data, Git, access and CI. Recreate the service once on the rehearsal host using the same parameters and check that every source stays identical and no new volume appears. Re-enable traffic only after validation. If anything differs, stop, preserve evidence and restore the old matching image, configuration and cold backup. Never run down -v, volume prune or system prune as part of this procedure.

## Continuing operations

Keep a host-only inventory of expected canonical paths, installation ID and filesystem identity. Check them before each deployment and at boot. Missing mounts must block startup. Do not recreate absent production folders. Keep encrypted off-host backups and test recovery regularly. A backup under the installation root alone does not protect against host loss.
