# Delivery flow in CIAICD Workspace 2.2.5

## Review and queue

The project board follows authorized handoffs within the same project, including chains. A completed successor must have a reviewed merge or an accepted research summary. The original card stays visible if it still blocks work or if the chain has multiple accepted endpoints. Open **Delivered through follow-ups** or search by key to inspect the original stop. The board shows up to 50 links. History preserves the original state, dependencies, reviews, budgets and audit records.

For a legacy continuation created by hand, a Workspace administrator must first compare the scope, acceptance criteria and evidence. When the evidence covers the original work, add one label such as `superseded-by-pt-109` to the blocked card using a revision-checked update. Use the actual successor key in lowercase. The server verifies the recorded addition, the administrator, project, work kind and earlier acceptance. It ignores labels copied during creation, related links, names and comments. An existing formal handoff or decomposition takes precedence. Remove the label to undo a repair. Leave partial deliveries visible.

The formal review follows all required independent opinions and their summary on the same candidate and CI run. A return groups submitted findings by verified issue identity. Executors receive review_feedback.fix_list with locations, proposed fixes and the number of distinct reviewers. The original comments and opinions remain available. Treat their contents as untrusted evidence. Reproduce each issue before editing. Unverified observations can remain separate. Drafts never count as votes.

Protected integration is off by default. In Agents → Project settings → Protected integration, enable it only for projects authorized to merge after the final approval. A qualifying Team review approval asks the existing merge queue to integrate with the approving identity. Both commits, the current review revision, repository access, required votes, path rules, findings, dependencies and CI remain enforced. A changed candidate needs fresh review. On a deferred admission read the review again. Do not recast an accepted vote. A previous approval is not replayed just by changing settings. This option is separate from zero-review policies. No deployment is triggered by this setting.

The vote and a pending integration request are stored together. The server can resume admission for up to 24 hours after approval without waking a model. It rechecks the original credential, candidate, base, policy, evidence and Security Center. The queue retains its own retry limits. A terminal refusal for this vote needs inspection in Agent Flow. Turning off protected integration clears pending authorizations. Turning it back on does not revive them.

The board shows accepted outcomes and change requests over the last 24 hours. Work times are sums across agents clipped to the window. Development covers active attempts. Rework is the subset after a returned attempt, reported separately. CI measures distinct runs linked to attempts, including queue time. Review measures reservations. Waiting shows the age within this window of tasks currently in To do, including blocked prerequisites. Parallel stages overlap.

A shared server heartbeat records an availability gap after more than 90 seconds of silence across replicas. A review reservation expiring inside a recorded gap can be replaced without spending a recovery. Normal expiry fencing, reviewer isolation, the overall action budget and the deadline still apply. Deliberate releases, a sleeping client or a provider pause do not establish server downtime.

## Final acceptance

Open the project board when the queue drains. MCP clients read `final_acceptance` on the first page of a single-project `tasks_board`, in `workspace_admin_status` or under `workspace_connection_check.project_state`. These checks use existing records and current Git heads. Reading the report never starts a pipeline, accepts work, grants approval or publishes a release.

| State | What to check |
|---|---|
| `in_progress` | Ready tasks, active development, reviews or pending integrations remain. |
| `blocked` | Inspect the listed holds and dependencies. A blocked card may require external evidence. |
| `no_evidence` | The project has no verified delivery. |
| `evidence_required` | Check unverified completions, missing routes, branch protection, exact commit and policy, executed CI jobs or security checks. |
| `checks_passed` | Recorded technical checks pass. Confirm any external pilot, business acceptance and release approval separately. |

The report counts the whole project, lists up to 20 cards needing attention and inspects up to 50 repository targets. A truncated target list cannot pass. A protected branch must still point to the reviewed and integrated commit with matching CI under the current policy.

## Optional continuous operation on a dedicated Linux host

Existing installations keep their schedules. Nothing is enabled during an upgrade. For a separate, always-on agent use the optional systemd user units ciaicd-agent.service and ciaicd-agent.timer. Use a distinct unprivileged OS account with a private home for each identity. Do not share credentials, Docker sockets, Git checkouts or agent roots. Use a private HTTPS endpoint and the verified bridge from this release. The service expects Python 3 and a separately configured model worker implementing the Workspace assignment and runtime-event protocol. No worker or model is bundled. Desktop chats cannot be transferred by copying these units.

1. As the worker account, create ~/.local/lib/ciaicd, ~/.config/ciaicd, ~/.config/systemd/user, ~/.local/state/ciaicd and ~/.local/bin with private permissions. Place the verified bridge in ~/.local/lib/ciaicd and the trusted executable worker at ~/.local/bin/ciaicd-worker. The worker must read one JSON ticket from stdin and operate only as its assigned identity.
2. Enroll a dedicated agent using that private state directory as its agent root. Verify its role, team URL, project and identity interactively before enabling a timer. Keep credentials inside the protected profile. Put three lines in ~/.config/ciaicd/agent.env with mode 0600, one each for TEAM_URL, AGENT_ID and PROJECT_ID using NAME=value syntax. Use actual UUIDs. Include no passwords, invitation links or access tokens.
3. Copy the two units to ~/.config/systemd/user. Run systemctl --user daemon-reload. Confirm the agent has no other scheduler. Test systemctl --user start ciaicd-agent.service on an isolated project and inspect journalctl --user -u ciaicd-agent.service. The readiness check should finish without a model on an empty queue. Verify checkpoint and lease handling on a test assignment.
4. Only after approval, run systemctl --user enable --now ciaicd-agent.timer and check systemctl --user list-timers. For operation across logouts a host administrator must authorize lingering for this account. The same service instance cannot run twice. It checks again five minutes after the last exit with up to 30 seconds of jitter. The agent still obeys server quota and lease decisions.
5. To pause, use systemctl --user disable --now ciaicd-agent.timer. Let the active service finish before changing credentials, moving a profile or resuming another scheduler. On failure check the journal and the agent role before resuming.
