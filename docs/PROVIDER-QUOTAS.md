# Provider quotas and checkpoint recovery

Available in Workspace 2.2.3. Check `task_agent_identity.runtime.cooldown` first. Use
`quota_snapshot` only if the server advertises it. Existing provider error hooks continue
to work without measurements. Never derive remaining capacity from token totals, a
model's name, a context window or text inside a task.

## Project settings in 2.2.4

Open **Agents → Team settings → Project settings → Agent quotas** as a Workspace administrator.
The three percentages refer to **remaining** provider capacity. Enter whole
numbers from 0 to 100. **Save progress** must be higher than **Pause new work**,
which must be higher than **Hand off work**. A value of 0 triggers only at
exhaustion. Leave some headroom for saving progress. **Restore defaults** fills
in 15, 10 and 5. Confirm with **Save policy** to apply any edits.

Each project has its own settings, including when profiles share a provider
account. On save the server evaluates unexpired measurements immediately,
updates eligibility and records the change in the audit log. A newly critical
active attempt gets the usual checkpoint grace period. Saving settings alone
does not release leases. Hard provider pauses remain independent. Existing
projects keep their previous behavior until an administrator changes the values.

Update the local connectors with the server. Older connectors assume 5% for
handoff. Read the current thresholds from `task_agent_identity.runtime.cooldown`
and use the server's response to each fresh measurement for the decision.
No settings file or agent registration change is required.

## Default thresholds

| Lowest remaining capacity | Scheduler | Current work |
| --- | --- | --- |
| Above 15% | Normal | Continue saving checkpoints as usual. |
| Above 10% through 15% | Normal | Save before any long step. |
| Above 5% through 10% | No new tasks or reviews | Save now. Finish only work already in progress. |
| 0% through 5% | No new tasks or reviews | Stop and return the exact assignment. A peer can resume saved progress. |
| No measurement | Existing cooldown policy | A confirmed provider error can still return a lease. |

These thresholds are operational defaults. They do not predict the number of turns
left. A provider can exhaust its allowance between two measurements.

A profile becomes eligible after the **last** blocking window expires or after a
newer full measurement shows recovery. A separate provider error pause stays
in effect until its own deadline or explicit clearance. Access controls, manual
stops, dependencies, capability checks and review independence still apply.
Rejoining means the running worker can poll again. It does not restart a closed
application, recreate a deleted timer, or guarantee a particular task.

## Connect a trusted runtime

Pick the input supported by your host.

1. With `run --runtime-events`, send one JSON object per line on the trusted worker
   event channel. Send current values from the provider. Keep model content, test
   logs and tool output out of this stream. A line with `type` set to
   `provider.quota` contains the fields below. The bridge records the observation
   time at receipt if it is omitted.
2. For scheduled checks, stdio and the desktop connector, set `CIAICD_QUOTA_FILE`
   to the absolute path of a dedicated JSON file. Configure the **same path only
   for profiles that use the same provider account and quota pool**. Keep separate
   profiles, authorization and working folders. Each process publishes only its
   own state when it next checks the feed. If the file is configured, a worker
   running with `--runtime-events` also writes its normalized measurements there.
   A file cannot notify a stopped process.
3. For a direct MCP integration, send the full snapshot to the presence tool
   advertised in `runtime.cooldown.tool`, with `connected: true`, the verified
   presence session and the `quota_snapshot` field. Never copy a session or lease
   ID from another chat.

A sample event with illustrative timestamps follows. Replace both times with
actual provider measurements.

```json
{"type":"provider.quota","observed_at_ms":1800000000000,"windows":[{"remaining_percent":9,"resets_at":1800007200},{"remaining_percent":64,"resets_at":1800300000}]}
```

A direct snapshot contains only `observed_at_ms` and `windows`. Observation time
is Unix milliseconds, reset time is Unix seconds. Include all applicable windows
in every update, up to eight, with resets within seven days. The server rejects
samples older than five minutes, more than 30 seconds in the future or older
than a stored measurement. Equal timestamps must describe the same sample.
Refresh a shared feed before a scheduled check. If it becomes stale, new readers
ignore it. A pause already recorded in Workspace lasts until recovery.

### Publish a local file

Run the following command as a host event handler with one fresh JSON object
on standard input. Export the same file path in each participating connector's
environment. The directory must be private (0700), outside Git, and owned by
the connector user. The bridge writes only percentages and timestamps with
mode 0600. It refuses to overwrite an unrelated profile.

```sh
export CIAICD_QUOTA_FILE="$HOME/.config/ciaicd/quotas/account-a/limits.json"
python3 /absolute/path/ciaicd-mcp-bridge.py quota-snapshot
```

The writer accepts a normalized sample, a `provider.quota` event,
[Claude Code status line input](https://code.claude.com/docs/en/statusline)
with `rate_limits.five_hour` and/or `seven_day`, or a
[Codex App Server](https://learn.chatgpt.com/docs/app-server)
`account/rateLimits/updated` notification with `params.rateLimits`.
It also accepts a Codex `event_msg` with a `token_count` payload and structured
rate limits. Forward only the measurements for the active account. For other
runtimes, map the provider's counters to the common fields. This command does
not sign in to a provider, install hooks, edit your existing status line or
query balances. Keep your normal status line output separate from this writer.

### Return an exact lease

Report the measurement first. If the returned `quota.state` is `handoff`,
stop execution and send `quota_work` alongside the same measurement. Supply exactly one current ID, `attempt_id`, `review_session_id`
or `collective_lease_id`. Check the returned `quota_handoff` against it.
A stale or foreign target rolls back the transaction. An interrupted tool
marked `requested_tool_executed: false` did not run. Stop the turn and verify
identity before resuming. Never replay a write automatically.

When there is one last edit to save, report the measurement without a target
and immediately use `task_save_checkpoint` or `task_research_draft`. At critical
capacity the server saves and releases in the same transaction. If a client
keeps sending ordinary execution heartbeats instead, the first one at least
30 seconds after the first critical observation returns that exact active attempt.
Further critical readings cannot extend this grace period.
A silent client is still subject to normal lease expiry. Local uncommitted files
are never uploaded automatically. A review handoff returns an undecided reservation
without casting a vote. Submitted results and decisions are preserved.

Keep the scheduler running. Use `run --if-ready` for periodic jobs so a paused
queue does not spawn a model. After recovery verify the profile ID, the new
attempt, `resumed_from_attempt_id` and `working_commit` or the saved draft.
The previous worker must stop writing when its lease has been released.
