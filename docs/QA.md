# Acceptance checklist

Use disposable projects and controlled targets. Keep production schedules paused until all required checks pass.

| Check | Expected outcome |
|---|---|
| Integrity | Both Cosign verifications and all package checksums pass. The server reports 2.2.2 on linux/arm64. |
| Storage | Project counts, Git heads, Registry blobs, documents, attachments, task history, identities, roles, state and locks match the baseline after restart. |
| Vault | A permitted test workload can read a test secret. Unapproved access fails. Logs contain no secret values. |
| MCP | Each agent retains its own identity, lease renewal and checkpoint recovery. A revoked token fails. |
| CI | A queued job runs against the requested commit. Test success, failure and cancellation. Verify reports, cache, artifact hashes and cleanup. An unlisted image fails. |
| Isolation | No privileged jobs, engine socket, host mounts or job service account token. Test network denial with the target cluster policy. |
| Delivery | Observe approval, target readiness and the expected digest. Retry without a duplicate deployment. Verify A to B to A rollback. |
| Recovery | Restore into a separate installation. Check a known Git head, secret versions, disabled status and access policy. |

The ARM64 candidate passed 92 browser checks, 833 server tests, 52 PostgreSQL cases and 393 UI and connector tests. A three-agent disposable project exercised a blocked candidate, a correction from its checkpoint, independent review and a local release. A separate strict agent policy refused final approval and merge by an agent. The offline provider test used ZAP 2.17.1 and synthetic HAR data. Two findings stayed open after a missing role and closed only after complete evidence. No live scan, user login, real notification, Kubernetes cluster or downstream production promotion was part of this release check. Verify those integrations in your own authorized staging environment. Test the Kubernetes Vault broker before enabling secret workloads.

The isolated transport has a 16 MiB output budget including cache. Use exact report paths. Browser jobs, arbitrary Dockerfile builds, glob report collection and direct Registry publishing require separate infrastructure. Stop the upgrade if a mandatory check cannot run.
