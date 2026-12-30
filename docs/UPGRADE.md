# Upgrade and rollback

1. Verify both signatures as described in the [release guide](../README.md). Record the running image by digest, Compose project name, file order, environment file location, Docker context, database identity, volume and bind paths, proxy settings, version and agent inventory. Keep credentials and rendered configurations private. Check disk space for a second installation and backup.
2. Pause scheduling and new writes. Drain jobs and checkpoint active tasks. Export with the installed version. Take a consistent offline snapshot of PostgreSQL, volumes, Git, Registry blobs, Docs, attachments, Terraform state and locks, configuration, TLS data and Vault material. Securely preserve the original master and recovery keys separately. Verify backup hashes and rehearse a restore.
3. Rehearse on separate storage with a separate project, network, ports and no external side effects. Keep production volumes disconnected. For postgres.ext4 or .ciaicd-execution.ext4 and their markers, use the old release to export and restore into a supported layout. Verify all repositories, identity records and working files. Stop if a complete restore cannot be demonstrated. Never mount old image files by granting SYS_ADMIN.
4. Configure the [executor](EXECUTION.md) and check every mandatory workflow. Compare the inventory and perform the [acceptance checks](QA.md). A healthy API alone does not establish that the job queue works.
5. For cutover, drain writes again and repeat the validated migration with a fresh consistent backup. Preserve the production project name, configuration, keys and volume mappings including database-identity. For a layout change, use new destinations and retain the original storage offline. Stop if any mount is missing or PostgreSQL unexpectedly initializes a new cluster. Never use down -v or prune.
6. Retest before accepting writes. If validation fails, isolate the failed installation, preserve diagnostics and restore the old image, settings, keys and matching pre-upgrade snapshot together. Never start an older server against a migrated database. Reconcile any post-cutover writes before rollback.

## Long-running tests and runner replacement

If any long-running test is active, stage verified files only. Do not pause its schedule, replace its connector, restart Docker or interrupt its lease. Wait for completion, saved evidence and a released lease before step 2. Drain the Compose spool. Back up the installed runner and replace it with the matching ARM64 binary from bin. Keep the existing directory, policy, account and service arguments. Never run two consumers on one spool. The delivery binary is unchanged.

## Local connectors

Back up each agent's private profile, CIAICD.md, ~/.ciaicd, chat binding, schedules and credential store on its own host. Do not copy one identity across agents. Download the matching client from the verified Workspace over trusted HTTPS. Use the full Workspace origin for /ciaicd-desktop.mjs, /ciaicd-mcp-bridge.py, /ciaicd-environment.py and /ciaicd-usage.zip. These files are served by the installed server and excluded from this public kit. Verify the following SHA-256 values before replacing files. For the usage archive check each listed module before installing it and reject unexpected executables.

    c9574e04c4365a2fddfb8a354adecc05ba0140e8188bdffe997acc77cdca97ed  ciaicd-desktop.mjs
    bc50cb348ae844e2a04472a6ece4eec37fef9fd9c98c27c3a90113b96fe13eb4  ciaicd-mcp-bridge.py
    ea2369b9493ddd9a3943c71d75b47d39749f957e382c6ee2d03ef3c7c7bedb9a  ciaicd-environment.py
    60620c235f4d04b782deb6c8e2cd264da03c27614e89afba369622dba891e51c  ciaicd_usage.py
    e98fb4eb61bc975739effab82484fcbd340951bf7306456c171feebc80e349e5  ciaicd_usage_claude.py
    f1fe15649d8bb4a5d6994f8a833feb3d4f1f25b354ee0beabd122b101b35dd4e  ciaicd_usage_codex.py
    8bd27c50736e7d6c8b45c7d05e19b11a149d554ca46dfb3a17640f2464b17c4d  ciaicd_usage_events.py
    d43275e814d6a7fc448bea272579ef4f0788252d6abd0e25e4b97f27942555fb  ciaicd_usage_transport.py

Replace only the installed files, preserve ownership, reconnect one profile at a time and verify agent ID, project, role, checkpoint and schedule before enabling writes. Retain --if-ready where configured. Do not enroll replacements automatically.

## Managed verification

The usage ZIP includes a copy of the bridge and a README. Check the bridge against the same digest above. Verify the README.md member against this SHA-256 before extraction.

    64041b28485955b4ae416d01e6b6c251b5bf37aaa0a4847588dcf0535636eeb0  README.md

Preserve the exact service accounts, project bindings and schedules. Drain long-lived processes before replacement. Confirm the new process is running. Install approved Linux images in advance and select a digest for each test recipe. Remove direct host test commands from launchers. Without a local image, use the authorized CI route or stop. Do not copy raw output to MCP. Run a synthetic failure, inspect it through another authorized profile and confirm the same inputs are not executed twice.

Use [managed Shell sessions](VERIFICATION.md) for local interactive clients. Test a failed step without secrets and check jobs[].diagnostics via pipeline_run_get.
