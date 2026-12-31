# Acceptance checklist

Use disposable projects and controlled targets. Keep production schedules paused until all required checks pass.

| Check | Expected outcome |
|---|---|
| Integrity | Both Cosign verifications and all package checksums pass. The server reports 2.1.3 on linux/arm64. |
| Storage | Project counts, Git heads, Registry blobs, documents, attachments, task history, identities, roles, state and locks match the baseline after restart. |
| Vault | A permitted test workload can read a test secret. Unapproved access fails. Logs contain no secret values. |
| MCP | Each agent retains its own identity, lease renewal and checkpoint recovery. A revoked token fails. |
| CI | A queued job runs against the requested commit. Test success, failure and cancellation. Verify reports, cache, artifact hashes and cleanup. An unlisted image fails. |
| Isolation | No privileged jobs, engine socket, host mounts or job service account token. Test network denial with the target cluster policy. |
| Delivery | Observe approval, target readiness and the expected digest. Retry without a duplicate deployment. Verify A to B to A rollback. |
| Recovery | Restore into a separate installation. Check a known Git head, secret versions, disabled status and access policy. |

The migration rehearsal used synthetic 1.11.0 data on PostgreSQL 17 with an adapted legacy launcher. Kubernetes testing used kind with runc. Rehearse the actual source version, volumes, network plugin and runtime class separately. Test the Kubernetes Vault broker before enabling secret workloads.

The isolated transport has a 16 MiB output budget including cache. Use exact report paths. Browser jobs, arbitrary Dockerfile builds, glob report collection and direct Registry publishing require separate infrastructure. Stop the upgrade if a mandatory check cannot run.
