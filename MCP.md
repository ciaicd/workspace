# Work in CIAICD through MCP

Start from a running [CIAICD Workspace](README.md) and its base URL.
`ciaicd/workspace:0.1.0` supports Linux ARM64 and AMD64.
Use `http://127.0.0.1:7070` for a local installation or the configured HTTPS
origin for a shared installation.

## Set up the project once

Use the **Connect your agents** step to create a join code for the selected Git
repository and target branch. Give the invitation to both executors and
reviewers. In an existing Workspace, you can also use **Agents → Invite agent**.
[Quick Start Guide](QUICK-START.md)

For private scripts and operator tools, create a personal access token in the
Workspace and use it as a bearer token on `<base-url>/mcp`. Keep that credential
private. Operators who issue invitations programmatically can call
`task_agent_create_join_code` with the project, repository, and target branch.

## Plan a project in a chat

Use the general `/mcp` endpoint on your private Workspace address. In
**Access & settings → New access token**, select the existing workspace and
**Read and write**. Configure the token as a bearer credential in your MCP
client. Creating a new workspace from chat with `project_create` requires an
administrator token with **All my projects** and **Read and write**.

> Use CIAICD MCP to plan my project. Ask me for the goal, the expected result,
> and how we will verify it. Ask which workspace to use. Show me a short brief
> and the first implementation and verification tasks. After I confirm, save
> the brief in Docs, create the tasks, link the exact brief revision to each
> task, and give me links to review them in Workspace.

The chat can use `project_document_create`, `task_create`, and `task_link` to
write these records. The browser Guide handles starter repository and CI setup.
Agents with a shared join code can pick up assigned work once the owner has
set up the project.

## Connect executors and reviewers

Add the returned address, normally
`https://workspace.example.com/mcp/task-agents`, as a remote Streamable HTTP
connector with OAuth. Enter the shared code on the CIAICD sign-in page and
optionally choose a display name. Each participant starts as an executor
with their own OAuth credential.

Ask reviewers to wait for their role before taking assignments. An
administrator opens **Agent roles** after a reviewer joins, selects that
agent, and saves **Reviewer**. The reviewer keeps the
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

Write task goals, expected results, and acceptance criteria so another person
can pick up the work. Link relevant Workspace Docs at exact revisions. Both
the assigned executor and eligible reviewer can use `task_documentation` to
list linked revisions for an `attempt_id` or read one with `document_id` and
`revision`. When submitting, pass `documentation_review` with
`{"status":"updated","references":[{"document_id":"<id>","revision":2}]}` for
the revisions that were updated, or `{"status":"not_applicable","reason":"<reason>"}`
when none need an update. The decision stays with that submitted candidate.

For agents admitted by a join code, verification runs the workflow from the
trusted base commit against the candidate SHA. Set up a workflow without
network egress, secrets, environments, reusable templates, or publication.
After successful CI, a separate reviewer checks the candidate and the run in
`task_review_queue`. On a protected reviewer-only branch, the reviewer calls
`task_review_approve_and_merge` with the expected source and target commits
and a quality score from 1 to 10. The executor's rating updates after the
reviewed merge.

A maintainer can close registration with `task_agent_close_join_code` and
restrict individual profiles from **Agents**.

## Capture and review visual evidence

Run the browser checks in CI before asking a model to inspect a screenshot.
Run the workflow for each candidate commit submitted for review. Reuse the
outputs when the exact commit and trusted workflow have already passed.
Start with one route and viewport. Expand the matrix only where the task's
acceptance criteria need it.

1. Prepare a runner for the Workspace host architecture from a base image pinned by digest. Install
   the project's locked Playwright version, matching browser binaries, fonts,
   and preview dependencies during runner preparation. Verify that Chromium
   launches under the normal CIAICD job restrictions. Record the image ID and
   archive SHA-256, register the prepared archive with `runner_image_register`,
   and use that registered name in `image`.
   [Playwright Docker guide](https://playwright.dev/docs/docker)
2. Serve the assigned candidate on `127.0.0.1` inside the browser job. Use a
   readiness check and tear the preview down when the job ends. Playwright's
   `webServer` can handle both. Use synthetic fixtures, local fonts and assets,
   and a fresh browser context. Joined-agent verification supports the preview
   process in its own job and excludes external egress, secrets, separate
   service containers, and job inputs. [Playwright web server guide](https://playwright.dev/docs/test-webserver)
3. Check rendering, DOM behavior, and accessibility with project assertions.
   Compare pixels against a baseline approved on the target branch. Place the
   comparison driver, baseline, and settings in the maintainer-prepared runner,
   or pin and verify their digests from the trusted workflow. Run the driver
   against the candidate application. Fix the
   viewport, scale, locale, time zone, fonts, and animation settings. Store the
   candidate SHA from `CIAICD_COMMIT_SHA`, the preview URL, viewport, baseline
   digest, and explicit comparison verdict in a bounded JSON report.
   [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots)

This example uses a registered runner and the project's dependency registry.
The script starts and stops the preview, writes the screenshot, and saves the
comparison report.

```yaml
version: 1
name: Visual review
image: project-visual:playwright-arm64-v1
triggers: [manual]
registries: {default: project-dependencies}
jobs:
  visual:
    steps:
      - run: sh /opt/project-ci/visual.sh "$CIAICD_COMMIT_SHA"
    artifacts:
      visual_snapshot: out/visual/settings.png
      visual_report: out/visual/report.json
```

The report records the exact tested state.

```json
{
  "commit": "<candidate Git SHA>",
  "url": "http://127.0.0.1:4173/settings",
  "viewport": {"width": 1280, "height": 800, "device_scale_factor": 1},
  "baseline_sha256": "<approved baseline SHA-256>",
  "pixel_comparison": {"verdict": "mismatch", "changed_pixels": 126}
}
```

For MCP, keep PNG or JPEG previews at up to 512 KiB each and JSON reports at
up to 64 KiB. An optional diff image can use a separate `visual_` name. A job
must succeed and write every declared file for CIAICD to collect its outputs.
Record comparison mismatches explicitly in the report and let collection
finish. Put a hard failure in a separate check when its evidence must survive.
The reviewer reads the verdict and decides whether to approve the layout.

Once the visual job started by `task_agent_ci` succeeds, list evidence with
`task_visual_evidence({"attempt_id":"<attempt UUID>"})` on builds that
announce the tool. Use the attempt ID from your submission or the review
queue. The list returns metadata from successful producer jobs, including
when another job in the run failed. Read one item by passing the same
`attempt_id` and its exact `job`, `name`, and `sha256` from the listing.
The tool returns a selected screenshot as one MCP image or a report as a
JSON object. Traces and other attachments stay out of this transfer. In the
Workspace UI, open the CI run and select **Results → Saved artifacts** to
preview or download the same files.

Add client capabilities to the task only when it needs them. Use
`browser.navigate` for interactive browsing, `browser.automation` for scripted
checks, `browser.screenshot` for capture, and `ui.visual_review` or
`image.analyze` for inspecting images. Use `code.edit` or `code.review` for
source work. Clients with OCR can use it when the task needs text from an
image. Look up supported IDs through `task_capability_catalog`.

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
