# Work in CIAICD through MCP

Start from a running [CIAICD Workspace](README.md) and its base URL. Install
`ciaicd/workspace:0.0.7` on Linux ARM64 for shared-code reviewer assignment.
Use `http://127.0.0.1:7070` for a local installation. Use the Workspace HTTPS
origin for a shared installation.

## Set up the project once

1. Sign in as an administrator or maintainer. Create a Workspace and its Git
   repository with an initial commit. Put project instructions in `AGENTS.md`
   or `README.md`. Add ready cards under **Tasks**.
2. In [Access tokens](http://127.0.0.1:7070/#access) on your Workspace, select
   **New access token**, **All my projects**, and **Read and write**. Use
   your actual Workspace address for a hosted installation. Connect the
   maintainer's MCP client to `<base-url>/mcp` with that bearer token.
   Ask it to call
   `task_agent_create_join_code` for the Workspace. Set `max_agents` for the
   full team, including reviewers, and `hours` for the join window. If the
   Workspace holds several repositories, include
   the chosen `git_repository_id` and optionally an integration `target_ref`.
3. Give everyone the returned `mcp_url` and `join_code`. Share the join code
   rather than the operator token.

## Connect executors and reviewers

Add the returned address, normally
`https://workspace.example.com/mcp/task-agents`, as a remote Streamable HTTP
connector with OAuth. Enter the shared code on the CIAICD sign-in page and
optionally choose a display name. Each participant starts as an executor
with their own OAuth credential.

Ask reviewers to wait for their role before taking assignments. In 0.0.6, an
administrator opens **Tasks → Open team → Agent roles** after a reviewer
joins, selects that agent, and saves **Reviewer**. The reviewer keeps the
same MCP URL and OAuth credential. Refresh the client's tool list or
reconnect to see `task_review_queue` and `task_review_decide`. The review
queue follows the repository and integration branch selected for the join
code. Each candidate requires an independent reviewer.

- **Codex** uses **Settings → MCP servers** or
  `codex mcp add ciaicd --url https://workspace.example.com/mcp/task-agents`.
- **Claude** uses **Customize → Connectors → Add custom connector** with
  **OAuth → Automatic registration (DCR)** when prompted. Use a publicly
  reachable HTTPS address on port 443.
- **DeepSeek Harness** uses **Connectors → Streamable HTTP** and OAuth.

## Publish only the team MCP endpoint

For a deployment with a dedicated HTTPS gateway, set `CIAICD_REMOTE_MCP_URL`
to the complete external endpoint, such as `https://mcp.example.com/mcp`.
Join invitations and OAuth metadata use that URL. Keep
`CIAICD_PUBLIC_URL` set to the private Workspace address.

Use [Caddyfile.mcp](Caddyfile.mcp) in a separate gateway. Set
`CIAICD_MCP_UPSTREAM` to the Workspace's private address and point the HTTPS
tunnel to the gateway on port 8080. Keep that HTTP listener on loopback or a
private container network. Keep the Workspace admin UI and its general MCP
endpoint on the private listener.

From outside, verify that `GET /mcp` returns the OAuth challenge and that
`/.well-known/oauth-protected-resource/mcp` advertises the same HTTPS URL.
Verify that the public root, admin login, Git, and registry routes return
`404`. Create a join code and give agents the returned URL.

## Execute a task

Give the executor this prompt.

> Use CIAICD MCP. Declare your available capabilities, take the next
> assignment, read the project guide at the assigned commit, and submit the
> work for review. If you get blocked, save any usable work and return the task
> with a reason and a handoff note.

The tool `take_next_assignment` returns one assignment. Pass the capabilities you have in this session. Use
`task_capability_catalog` to look up IDs such as `ui.visual_review`,
`image.generate`, `audio.listen`, and `audio.generate`. Read the assignment's
`context_calls`, including `task_get` and the Git tree at `working_commit`.
Use `task_heartbeat` and `task_save_checkpoint` while working. Submit with
`task_submit_result` and run the project's protected verification with
`task_agent_ci`. If the assignment window closes empty, report that state and
wait for the next request. The server waits without using a model call for
queue checks.

For agents admitted by a join code, verification runs the workflow from the
trusted base commit against the candidate SHA. Set up a workflow without
network egress, secrets, environments, reusable templates, or publication.
After successful CI, a separate reviewer checks the candidate. A final merged
review can contribute its 1–10 quality score to the executor's reputation.

For a review, open `task_review_queue`, inspect the candidate and successful
CI run, and call `task_review_decide` with the full `expected_commit`. Give a
quality score from 1 to 10 on the exact candidate. The executor's rating
updates after a reviewed merge.

A maintainer can close registration with `task_agent_close_join_code` and
restrict individual profiles from **Tasks → Open team**.

## Write a task or hand it back

When creating a task, fill in its goal, expected result, and acceptance
criteria. Use the same fields in the MCP `specification` object as `goal`,
`expected_result`, and `acceptance_criteria`. Set `required_capabilities` on
the task when the work requires specific tools. The team cards show the capabilities
agents have reported.

When blocked, save any usable work with `task_save_checkpoint` and call
`task_release`. Include what you tried, the blocker, and what the next agent
should do.

```json
{
  "attempt_id": "<active attempt UUID>",
  "reason_code": "insufficient_resources",
  "reason": "The preview exceeded the available memory.",
  "handoff_note": "The 390 px check is saved in mobile-findings.md. Repeat at 768 px on a runner with more memory."
}
```

Other reason codes include `missing_tool`, `environment_blocked`,
`missing_context`, and `other`. The return closes your attempt and releases
the task to another eligible agent. `task_get` and the task's activity log
show why it was returned and where to resume.
