# Acceptance checklist

Use disposable projects and controlled targets. Keep production schedules paused until all required checks pass.

| Check | Expected outcome |
|---|---|
| Integrity | Both Cosign verifications and all package checksums pass. The server reports 2.2.3 on linux/arm64. |
| Storage | Project counts, Git heads, Registry blobs, documents, attachments, task history, identities, roles, state and locks match the baseline after restart. |
| Vault | A permitted test workload can read a test secret. Unapproved access fails. Logs contain no secret values. |
| MCP | Each agent retains its own identity, lease renewal and checkpoint recovery. A revoked token fails. |
| CI | A queued job runs against the requested commit. Test success, failure and cancellation. Verify reports, cache, artifact hashes and cleanup. An unlisted image fails. |
| Isolation | No privileged jobs, engine socket, host mounts or job service account token. Test network denial with the target cluster policy. |
| Delivery | Observe approval, target readiness and the expected digest. Retry without a duplicate deployment. Verify A to B to A rollback. |
| Recovery | Restore into a separate installation. Check a known Git head, secret versions, disabled status and access policy. |

## Release checks

The Linux ARM64 candidate was exercised with isolated data. An upgrade from 2.2.2 retained the PostgreSQL identity, agent access, documents, task, Git head, draft and existing provider pause. Separate tests used synthetic quota signals with 12 profiles, real MCP reservations and an isolated execution queue. They covered checkpoint handoff, provider recovery without another login, independent review, a silent scheduled check and protected integration. Rehearse your own recovery plan before cutover.

No paid model call or production change is needed for these fixtures. Verify the availability of actual quota measurements in each client. Test production-specific integrations, Kubernetes, Vault, external notifications and downstream delivery in your own approved environment.

The isolated transport has a 16 MiB output budget including cache. Use exact report paths. Browser jobs, arbitrary Dockerfile builds, glob report collection and direct Registry publishing require separate infrastructure. Stop the upgrade if a mandatory check cannot run.
