# Workspace 2.2.6 security operations

## What is running after an upgrade

Open Security Center → CI checks for the selected project. The CI policy,
AI Agent Security, Web & API policies, enabled schedules and database
sources have independent states. Monitor records events. Enforce applies
the corresponding checks. A scheduled rule does not prove that the most
recent run succeeded. Follow the links to inspect each result and its time.
The upgrade keeps existing settings and does not enable extra services.

On Compose with `CIAICD_JOB_NAMESPACE=local-spool`, the scheduler requests
the version of the operator-managed database and sends a source snapshot
to the executor. The executor must be running with a prepared database.
Only the trusted maintenance process updates that directory. A missing database,
incomplete report or version mismatch still fails the check. After a
failure, confirm the runner and database, then check the next run.

For OSV, a complete report with zero eligible downloads is shown as
**Not applicable**. No prior risk is marked fixed on that basis. Missing
builds, incomplete evidence and changed advisory revisions remain failures.
Look at the scan history and the actual build before drawing conclusions
about dependency coverage. A successful CI run alone does not establish
which optional checks were enabled.

## Upgrade and rollback

1. On a disposable clone, preserve PostgreSQL, repository and blob storage, deployment configuration and the Vault master key together. Confirm a restore before updating. Drain in-flight jobs on an installation being upgraded.
2. Start the new server with the existing storage and identity. Confirm that the normal migrator has applied migrations through 0276 after the existing security migrations. A new volume is not an upgrade. Check the PostgreSQL system identifier, applied migrations, a task with links, a retained finding and an exception before resuming.
3. Check Security Center → CI checks and Automations. The old CI policy remains independent. Preserve the current agent and Web & API policies. No rule bundle, provider, browser session, external channel or additional access is installed during migration.
4. To suspend a service use Web & API → Disable. To revert an inventory select a previous non-revoked digest, save the policy and obtain new evidence. To suspend agent restrictions select Off in AI Agent Security. Existing history remains. For a server downgrade restore the pre-upgrade snapshot with its matching binary, data and keys. Do not remove individual migrations or run an older binary against migrated storage.

## AI Agent Security

A human maintainer with an interactive session can change the project mode. Team credentials cannot edit it. Monitor records suspicious instructions and restricted calls but does not stop actions that would otherwise be allowed. Enforce withholds matching text from Team and Project admin MCP results and checks each resolved tool against an allowlist before dispatch. Direct calls and installation shortcuts are covered. Project policy, tool scope, resource authorization, leases and normal CI checks remain separate.

Reviewers can inspect evidence and record draft findings. Strict mode denies final votes and merges by agents, publication, deployment, secret use, registry login, browser actions and unlisted tools. A person with the appropriate authority must complete the decision. Executor-only actions, including submitting work and requesting project CI, are excluded during an active review. Choose Monitor if your project still relies on agents publishing or merging. The event panel links affected tasks and related reviews. Mark reviewed resolves a signal without changing a task or granting authority. The bell lists unresolved signals. Original comments remain available to authorized people.

The scanner uses known text patterns and can miss or overmatch instructions. MCP restrictions also apply if the scanner finds nothing. A compromised client with an independent shell, external API key, Git credential, owner token or another connector can still use those capabilities. Use a dedicated reviewer identity, a read-only checkout and a separate process with no host credentials, Docker socket or network access except the approved MCP endpoint. Do not run repository scripts on the reviewer host. Use the existing isolated CI executor for necessary tests. See [OWASP LLM01](https://genai.owasp.org/llmrisk/llm01-prompt-injection/).

## Sources and offline approval

OSV uses the last successful application for the active source. A failed import backs off for 15 minutes. A lost claim may be reclaimed after six hours. Trials never refresh applied coverage. An interval of zero disables scheduled imports. Catalog freshness is separate from build coverage. The legacy 48-hour OSV threshold remains in place.

The offline checker reads no project data. Use a dedicated read-only mirror populated by your trusted update system. Confirm the engine, exact core and add-on combination on the provider before approving the pin. The checker validates the engine contract, inventory shape, version labels and local bytes against the trusted digest. It does not certify third-party compatibility or authenticate a self-supplied pin.

* Put inventory.json, available.json and the binary artifacts named by their lowercase SHA-256 digests in the mirror. Use an approved inventory for the operator environment. Optional sources are Trivy DB, Trivy Java, Trivy checks, OpenGrep and Gitleaks. Omitted sources without prior evidence appear as not connected.
* Supply the inventory SHA-256 independently from your approved release system. Hash sorted compact JSON with ASCII escaping, no final newline. Run the following in a restricted updater. Keep the pin and directory outside the monitored repository.

```sh
bin/linux-arm64/ciaicd-security-updates /var/lib/ciaicd-mirror "$CIAICD_EXPECTED_INVENTORY_SHA256" /var/lib/ciaicd-security-updates/verified.json
```

For daily checks on Linux the systemd service and timer in config expect the verified ciaicd-security-updates binary in /opt/ciaicd/updates, a readable mirror and CIAICD_EXPECTED_INVENTORY_SHA256 in /etc/ciaicd/security-updates.env. Install the two units under /etc/systemd/system on the updater, reload systemd and enable the timer there. No unit is activated by the Workspace upgrade. On other platforms use an equivalent daily scheduler. Verification writes atomically on success. A stale output retains its old timestamp. An installation administrator imports the verified inventory in Security Updates, first using Validate only and then Approve. This is a separate human approval. A local timer does not implicitly refresh server trust. Revocation affects all dependent projects immediately. Defaults warn at 48 hours and withhold promotion after 168 hours.

On Apple Silicon use the matching executable in bin/darwin-arm64. The kit contains the offline validators. A separately managed authorized provider supplies the reports and login proofs. Workspace does not launch a live ZAP scan on upgrade.

## Passive Web & API

1. Use a dedicated synthetic test environment. Keep the source and image scanner isolated. Never provide an arbitrary target URL, Docker socket, shell access, browser credentials or access to the administration plane to a scanner. The publisher receives only authorized test traffic and execution receipts.
2. Stop any previous ZAP report watch for this repository and wait for its current job. Keep its history. A v1 import cannot grant v2 approval. Existing accepted exceptions do not transfer. A matching open remediation can be reused.
3. In Web & API choose Connect service and Monitor. Select the repository, integration branch, isolated environment, optional downstream promotion environment and pinned set. The integration branch is a short name like main. Configure the approved publisher and the SHA-256 of a unique, high-entropy secret of at least 32 characters. Keep the secret only in the trusted publisher's credential store. Rotation updates the policy revision.
4. Approve a route per operation and role. A UI route requires a scenario identifier. An API route needs the UUID of an Architecture snapshot of this repository with the matching HTTP operation. An optional browser_profile and profile_revision bind an existing project Browser Profile. Authentication, Vault credentials and sessions remain on the authorized executor. Login evidence is an assertion by the trusted publisher, never by the project code. Example UI inventory follows.

```json
[
  {"kind":"ui","scenario":"catalog","role":"guest","method":"GET","path":"/catalog","params":["x-frame-options"],"parameter_type":"header"},
  {"kind":"ui","scenario":"account","role":"buyer","method":"GET","path":"/account","params":["x-frame-options"],"parameter_type":"header"}
]
```

Rule 10020-1 uses the header name x-frame-options in the parameter field of a Traditional JSON instance. Declare that name for the affected routes as shown above. A name outside the approved list produces an unmapped observation and cannot confirm the route. Never add header values to this list.

5. On successful CD to the configured test environment Workspace records a waiting run. The Receipt dialog shows the publisher endpoint. A trusted orchestrator can fetch GET /api/security/evidence/pending/POLICY_UUID with the same X-CIAICD-Issuer-Key header used for a receipt. Use a distinct key per policy. The response is private and not cacheable. A null context means no current work. Deduplicate by context.run and respect expires. Reading does not claim or extend a run. Transfer its exact context to the isolated executor. It is not a bearer credential. A checkout or an agent-provided file alone is insufficient. A repeated check uses a fresh run and a unique request ID. The optional interval ranges from 15 to 10080 minutes. A waiting run expires in one hour.
6. Feed the offline adapter a [Traditional JSON report](https://www.zaproxy.org/docs/desktop/addons/report-generation/report-traditional-json/) per role and a separate protected execution manifest. Each report must come from the same expected run. Use plain filenames in the manifest directory. The origin only validates report scope. No HTTP requests are made.

```json
{
  "origin":"https://test.invalid",
  "reports":[{"role":"guest","file":"guest.json"},{"role":"buyer","file":"buyer.json"}],
  "complete":true,
  "proofs":[
    {"index":0,"authenticated":true,"executed":true,"rules":["10020-1","10020-2"]},
    {"index":1,"authenticated":true,"executed":true,"rules":["10020-1","10020-2"]}
  ]
}
```

```sh
bin/linux-arm64/ciaicd-evidence context.json observations.json > receipt.json
```

7. The trusted transport posts only the validated result to POST /api/security/evidence/receipt with the X-CIAICD-Issuer-Key header over authenticated TLS. Use secret injection and suppress body and header logging. Keep raw traffic and unfiltered reports outside Workspace. The adapter does not fetch reports, upload files, start browsers or run a scanner. Consult [report schema](../config/evidence-schema.json). One atomic request contains at most 64 numbered parts of 100 locations each, subject to the server body limit. There is no resumable upload. Never truncate a report to fit. On failure report schema 2, the exact context, status error and one of login_failed, provider_unavailable, invalid_report, timeout or rules_missing. Inspect the operator bell.
8. Inspect roles, UI and API coverage separately, location history and task links. Informational entries remain separate from remediations. High is the maximum native ZAP severity. Incomplete reports, missing roles, missing rules, unmapped operations and non-comparable evidence cannot close earlier locations automatically. A fixed observation does not merge code or complete a task.

## Promotion and pilot

Use one downstream environment per protected deployment lane. All enforced policies for this target must match. Web & API checks the recorded source repository, tested commit, verification run, deployment, artifact and current approved policy at admission and execution. This gate applies after the test deployment. CI and source-release checks remain intact. Accepted risk does not grant promotion. A partial response, expired or revoked trust, an outstanding risk over threshold, an unverified prior location or a different artifact blocks the decision. Run a new approved verification after resolving the cause.

Observe at least 20 comparable deployments over at least 14 days in Monitor. Record complete / total, time from deployment to receipt and its p95, queue time before provider start, duplicate tasks and notifications, adjudicated false alerts and exact location matches against a separately labelled reference. Keep ingestion accuracy separate from detection precision TP/(TP+FP) and recall TP/(TP+FN). Exclude retries from the deployment denominator and measure their frequency separately. Unknown labels are not zero. Require a reviewed rollback exercise, live provider authentication and a real isolated promotion before enabling Enforce. Synthetic checks do not replace this pilot.
