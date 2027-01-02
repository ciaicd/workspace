# Move one project between installations

A running installation uses shared PostgreSQL, repository UUIDs and shared blobs. Its raw Git directory alone does not include tasks. Move one verified **export folder** at a time. Copying a directory into the live data tree never registers or executes a project. An explicit import registers the project in the target database. Let Git reference events, builds and maintenance finish before stopping each service for its offline operations. If an event remains queued, resume the original service to drain it and take a new export.

Use the same verified release and compatible schema on each host. Check the source project UUID and inventory. Exit if the application rejects the project, local storage, schema or current operations. Do not bypass these checks. Pause workers and disable outbound actions in the rehearsal environment. Preserve a full backup independently. A portable export is not a full installation backup.

For example, with TRANSFER=/srv/ciaicd/exports/example-project and FOLDER=2027-01-02T120000Z, copy **the entire 2027-01-02T120000Z directory**, including manifest.json, rows/ and all Git and blob files present. Neither Git nor rows alone is sufficient. The directory exists only after a successful export. The file names and paths in the manifest must remain intact.

Use the original Docker context, environment, project name and ordered Compose files on each host. The example uses Compose's configured defaults. Stop the Workspace service before each offline command. Choose a private, pre-created, absolute TRANSFER directory outside Workspace data. Choose a new folder name for every snapshot.

    docker compose stop workspace
    docker compose run --rm --no-deps -T -v "$TRANSFER:/transfer" workspace workspace export-version "$PROJECT_UUID" "/transfer/$FOLDER"
    docker compose run --rm --no-deps -T -v "$TRANSFER:/transfer" workspace workspace verify "/transfer/$FOLDER"

Record the manifest digest through a trusted channel. Include all hidden files in the copy. Encrypt transport, restrict access, and copy to a new empty staging path on the second host. Verify integrity against the independently recorded digest. Do not include host configuration, unrelated projects or recovery keys. Resume the source only when the change window allows it. Avoid two active writers during a move.

On the isolated destination initialize the installation and the receiving user first, then stop Workspace. Verify the received folder, review identity and conflicts, and import under the intended existing account. Do not overwrite an existing project.

    docker compose stop workspace
    docker compose run --rm --no-deps -T -v "$TRANSFER:/transfer" workspace workspace verify "/transfer/$FOLDER"
    docker compose run --rm --no-deps -T -v "$TRANSFER:/transfer" workspace workspace import "/transfer/$FOLDER" "$OWNER"
    docker compose up -d --no-deps workspace

Compare the project UUID, tasks and dependencies, documents, repository refs, file hashes and relevant settings. Confirm access control and CI configuration before allowing work. Do not assume live leases, credentials, agents or provider access follow a portable version. Never use import to resolve a UUID collision. For an existing destination, analyze restore-plan and require a separate explicit decision before a destructive restore.

## Vault

The portable version omits stored Vault secrets and source authorizations. Treat code, logs, documents and other application data in both formats as confidential. For recovery that includes Vault use the separate export-backup operation with a dedicated recovery key in a protected read-only mount. Keep the key outside the copied directory. A sealed backup requires the recovery workflow, not ordinary import. Validate prerequisites in an isolated restore rehearsal. Do not transfer a server master key as part of a portable project.

For a sealed transfer, configure each installation's own Vault master key first. Create an independent 32-byte random recovery key encoded as base64 in a protected file. Use a separate secure channel to deliver it to the authorized operator. The following example substitutes for the ordinary export and import operations above. Verify the archive and confirm the manifest digest before continuing. Use a new folder. Never pass the key contents as command arguments.

    docker compose run --rm --no-deps -T -v "$TRANSFER:/transfer" -v "$RECOVERY_FILE:/run/recovery:ro" workspace workspace export-backup "$PROJECT_UUID" "/transfer/$FOLDER" /run/recovery

On the second host, verify the copied directory and inspect the plan. Ensure the project and user match the approved destination and the Vault inventory is complete. Obtain authorization for that exact plan. Supply its confirmation value only for the matching restore.

    docker compose run --rm --no-deps -T -v "$TRANSFER:/transfer" -v "$RECOVERY_FILE:/run/recovery:ro" -e CIAICD_WORKSPACE_RECOVERY_KEY_FILE=/run/recovery workspace workspace restore-plan "/transfer/$FOLDER" "$OWNER"
    docker compose run --rm --no-deps -T -v "$TRANSFER:/transfer" -v "$RECOVERY_FILE:/run/recovery:ro" -e CIAICD_WORKSPACE_RECOVERY_KEY_FILE=/run/recovery workspace workspace restore "/transfer/$FOLDER" "$OWNER" "$CONFIRMATION"

After starting the destination, confirm the new Vault binding and grant only the required new access. Source access tokens and scheduled approvals are not portable. The release rehearsal used two isolated installations with different PostgreSQL identities. It checked task dependencies, a document, Git HEAD, a Raw artifact, duplicate and corruption rejection, and an independent restore using a different Vault master. Verify your actual project types and storage before retiring the source.
