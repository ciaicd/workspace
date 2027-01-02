# Acceptance checklist

Use disposable projects and controlled targets. Keep production schedules paused until all required checks pass.

| Check | Expected outcome |
|---|---|
| Integrity | Both Cosign verifications and all package checksums pass. The server reports 2.2.5 on linux/arm64. |
| Storage | Project counts, Git heads, Registry blobs, documents, attachments, task history, identities, roles, state and locks match the baseline after restart. |
| Vault | A permitted test workload can read a test secret. Unapproved access fails. Logs contain no secret values. |
| MCP | Each agent retains its own identity, lease renewal and checkpoint recovery. A revoked token fails. |
| CI | A queued job runs against the requested commit. Test success, failure and cancellation. Verify reports, cache, artifact hashes and cleanup. An unlisted image fails. |
| Isolation | No privileged jobs, engine socket, host mounts or job service account token. Test network denial with the target cluster policy. |
| Delivery | Observe approval, target readiness and the expected digest. Retry without a duplicate deployment. Verify A to B to A rollback. |
| Recovery | Restore into a separate installation. Check a known Git head, secret versions, disabled status and access policy. |

## Delivery checks

On a disposable project verify both protected integration settings. With it disabled the vote alone must leave the target untouched. With it enabled verify that the final eligible approval integrates only the reviewed commit. Confirm that non-administrators and stale settings are rejected. Compare an expired reservation covered by a server gap with a normal timeout. Check that the board retains stops with open prerequisites and that an explicit, completed chain is linked in history. Read original feedback alongside the grouped fix list. Check the last 24 hours view and the three quota controls.

## Final acceptance and recovery

Check an interrupted admission after the vote is saved. Expect exactly one vote and one queue entry after recovery. Disable protected integration on a second disposable project while admission is pending. Re-enabling it must leave the branch unchanged. Verify that copied labels never hide a task. Remove a recorded repair and verify the stop returns. Change the branch policy on a test target and confirm that the previous evidence no longer qualifies.

## Release checks

The Linux ARM64 candidate was exercised with isolated data. An upgrade from 2.2.4 retained the PostgreSQL identity, agent access, documents, a task, Git head, draft and provider pause. Separate tests used synthetic quota signals, independent OAuth sessions and a local execution queue. They covered checkpoint handoff, provider recovery, independent review, a silent scheduled check, protected integration and the final acceptance report. A synthetic migration with 109 cards verified consistent history and blocker counts. Rehearse your own recovery plan before cutover.

No paid model call or production change is needed for these fixtures. Verify the availability of actual quota measurements in each client. Test production-specific integrations, Kubernetes, Vault, external notifications and downstream delivery in your own approved environment.

The isolated transport has a 16 MiB output budget including cache. Use exact report paths. Browser jobs, arbitrary Dockerfile builds, glob report collection and direct Registry publishing require separate infrastructure. Stop the upgrade if a mandatory check cannot run.
