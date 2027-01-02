# Signed updates for a single Docker Compose host

Workspace shows the running version. An optional host controller checks GitHub Releases and enables Administration → Updates. Only a Workspace administrator using the browser can request an installation. The controller does not listen on a network port. No Docker socket or release signing key belongs in Workspace. Treat the host controller and access to its request directory as privileged. Only trusted operators should enable this integration.

1. Complete [storage verification](STORAGE.md) first. Use a single local ARM64 Docker context. For Docker Desktop select [volumes](../config/updates.mac.example.json). For Linux select [bind](../config/updates.example.json). Replace example paths with canonical absolute paths for this installation. Preserve the environment file, project name, file order and overlays. Include the [channel overlay](../config/compose.updates.yaml), set WORKSPACE_STORAGE_ROOT, and pre-create separate private update-channel and updater directories, mode 0700. Do not mount the updater state, credentials or Docker socket in Workspace. The channel must be writable by the trusted Workspace process and readable by the operator. Restrict its parent. Docker administration is privileged. Do not make request files world-readable or expose the service to projects.
2. Keep the environment file and updater configuration operator-owned, private and free of symlinks. Set WORKSPACE_IMAGE once on its own line, using a verified digest reference without quotes. Protect Compose files, executables, public key and PATH from application writes. Do not export conflicting Compose variables. Use a supported host runtime as specified in the [release guide](../README.md). Install the matching ciaicd-updater on the host. Point the config to Cosign and the independently trusted public key. Verify the key fingerprint before use.
3. Test with ciaicd-updater --config /etc/ciaicd/updates.json --once. This checks without installing. Then supervise the same command without --once. Adapt the [systemd example](../config/ciaicd-updater.service) on Linux or use the existing trusted service supervisor. Verify the installed version, Compose project, binds and logs. A missing controller disables the button. A cold check queries the public release metadata, cached for six hours. No new release is installed merely because it was discovered.
4. For a compatible future version, pause scheduling and external writes first. Retain a verified independent recovery copy. The operator must supervise cutover. The controller verifies the signed release archive and the exact ARM64 image, checks the running version and build queue, and changes only the image reference. Active or queued builds block installation. It takes cold copies of all three Workspace storage directories in updater/<job> and checks the copies before restart. The proxy, runner, policy, security tools and connectors remain separate. Use the complete manual procedure when a release changes those components, the Compose layout, storage requirements or host runtime.
5. The controller checks container health, storage paths, version and image identity. A failed startup triggers restoration of the previous data and image. If the controller is interrupted, keep the service isolated and examine pending.json and the job directory. Do not remove the journal to retry blindly. Follow [rollback](UPGRADE.md), including checking for intervening writes. The UI can temporarily lose contact during downloads, backups or restart. Wait for the host log and verify data before reopening access. Plan space and retention for backups.

## First transition from 2.2.5

The old version has no Updates panel. Stage the new host binary and configuration first. Keep the old service running for preflight. Use the same Docker Desktop user and context. Verify the binary and the release public key independently. Point CONFIG at the private updates.json, UPDATER at the verified Darwin ARM64 binary and TARGET at the approved signed release.

    "$UPDATER" --config "$CONFIG" --preflight

Drain external writes and jobs. Retain the original Compose files, keys and an independent tested backup. Run the following once for a server older than 2.2.6. A rollback returns a failure exit status.

    "$UPDATER" --config "$CONFIG" --bootstrap-version "$TARGET"

After the transition, run preflight again and supervise `"$UPDATER" --config "$CONFIG"` as the same user. Keep Docker Desktop running. Use Administration → Updates for subsequent compatible signed versions. The host never accepts image names, commands, archive paths or storage settings from the browser.

In volumes mode the host records snapshot.json, the original env and Compose files, and three verified tar archives under a private per-update directory. GNU tar runs inside the pinned Linux image with networking disabled. ACLs, ownership, hard links and extended attributes stay in the archive. The controller checks all archive hashes before restoration. The failed trees are retained in .ciaicd-failed-<job> directories inside the affected volumes. Keep these until the rollback is validated. The previous database ID must match after restoration. An interrupted or incomplete recovery blocks further automatic installation. Never delete pending.json as a recovery method.

## Docker Desktop and interrupted recovery

These steps require a signed host updater with both `--inspect-recovery` and
`--confirm-recovered` in its help. **The updater shipped in 2.2.7 lacks these
commands.** Keep it stopped after a failed recovery. Do not retry the install,
edit a journal, replay an old snapshot or remove a failed tree. The snapshots,
old configuration, channel contents and recovery directories are confidential.

On macOS the Docker Desktop VM can prefix a host bind source with
`/host_mnt`. Keep the actual macOS paths in Compose and the host configuration.
The updater recognizes this prefix on the Mac and still checks the exact
channel path, read/write mode and individual read-only secret mounts.

For named volumes, check free space on the host and in Docker Desktop before
draining work. The displayed sizes are lower bounds. Allow for the new image,
a fresh cold archive, the full extracted recovery set beside the failed
trees, filesystem overhead and growth. When the virtual disk and backup
directory share the same physical disk, budget for both at once. Keep an
independently restorable copy on separate protected storage.

The updater verifies the three archives before restoring. It extracts into
private staging directories and compares every staged tree before moving any
active tree. A failure during staging leaves the original trees in place.
Activation spans multiple volumes. On interruption, keep the installation
isolated and the journal intact for operator review.

For an existing Docker cache block marker named `backingFsBlockDev`, the
updater checks type, device numbers, ownership and permissions and preserves
the existing inode by hard link inside the same volume. It never opens the
device. A missing or changed marker stops recovery. A cache archive with such
a marker cannot by itself recreate the cache on an empty destination. Never
enable privileged mode or grant device creation to the updater.

### Acknowledge a completed manual rollback

Only use this procedure if the previous release has **already** been manually
restored, is healthy and may have received new writes. If the recovery is
unfinished, stop and investigate. Keep the supervised updater stopped. Use
the original project name, env file, Compose files and state directory.

1. Verify the running digest and database ID, mounts, project data, Git refs,
   access, agent bindings and schedules. Protect the current state with a fresh,
   independently verified backup. Retain the old snapshot and all failed trees.
2. With the new signed host tool, inspect without changing the pending journal.

       "$UPDATER" --config "$CONFIG" --inspect-recovery

3. Expect the previous healthy version and the job ID. The tool checks the
   journal against the snapshot, archive hashes, previous configuration,
   running image, cluster ID and exact mount mapping. It cannot certify
   application-level data correctness. Any mismatch requires investigation.
4. Only after explicit operator approval for this exact job, repeat validation
   and archive the pending journal.

       "$UPDATER" --config "$CONFIG" --confirm-recovered "$JOB"

   This moves the unmodified journal to `<state>/<job>/reconciled/pending.json`
   and adds an audit receipt. It does not stop or start a service, restore data,
   accept an update, or delete a snapshot. Running the command a second time
   fails closed. Never reuse this confirmation for another job.
5. Run a fresh preflight before considering a separate upgrade. Keep writes
   paused for the next switch and use a new cold backup. Resume the host
   supervisor only after verifying the result.

## Security feeds

The separate runner owns Trivy. It reads the local database first. A valid recent copy does not require network traffic. A new download does not extend the age of a stale publication. See [execution](EXECUTION.md). OSV uses the server's own feed schedule and stores data in PostgreSQL.

Optional operator mirrors can be configured with a security_mirror object in updates.json. Set origin to a trusted HTTPS directory, inventory_sha256 to the approved canonical inventory digest, and checker to the absolute path of ciaicd-security-updates. Provide inventory.json, available.json and digest-named artifacts. Verified downloads are cached under updater/security. Identical artifacts reuse the local copy. Verification of a known inventory is local for up to a day. Update the approved inventory pin deliberately. A cached inventory does not enable its provider, install additional scanners or replace operator approval. Keep the last working inventory until the replacement verifies.
