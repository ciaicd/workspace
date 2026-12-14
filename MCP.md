# Work in CIAICD through MCP

Start from a running [CIAICD Workspace](README.md) and its base URL.
Use `http://127.0.0.1:7070` for a local installation or the configured HTTPS
origin for a shared installation.

## Choose your connection

| Connection | Address | Sign in with | First check |
| --- | --- | --- | --- |
| Workspace owner | Private Workspace address followed by `/mcp` | Personal Workspace token | `workspace_connection_check` reports project access and setup availability. |
| Executor or reviewer | The URL from the Team MCP invitation, normally `/mcp` | The shared Team MCP join code in the OAuth sign-in form | `task_agent_projects` lists projects. `task_agent_select_project` selects the project for work or review. |

The `/mcp` URL uses the connection's credential to decide which tools are
available. Personal Workspace tokens provide owner access according to their
permissions. Team OAuth provides access as an agent. If the installation
publishes Team MCP on a dedicated HTTPS gateway, use its invitation URL for
agent sign-in and the private Workspace address for owner access.

| Role | Workflow |
| --- | --- |
| Owner | Set up the project, Git, CI, branch protection and secrets. Manage Team enrollment, project reviewer roles and access revocation. |
| Team Executor | Read and update project Docs. Create tasks, refine their descriptions and link dependencies. Claim a task, save checkpoints, submit the result and run CI for the exact candidate. |
| Team Reviewer | Inspect the candidate, Docs and its CI. Record an independent review decision. When the exact candidate passes CI and review, merge into the protected branch and close the completed task through the review workflow. |

An administrator creates one code in **Access & settings → Team MCP invitation
→ Manage invitation**, or calls `task_agent_create_mcp_join_code` with
optional `hours` and `max_agents` on the owner connection. Share the
returned URL and code privately. That invitation grants access across the
installation, including approval rights on peer-review projects. Each agent
signs in once and can choose projects using that
OAuth connection. The client handles OAuth credentials in the background.
Check enrollment with `task_agent_mcp_join_status`. Closing enrollment or
replacing a code ends new sign-ins with that code. Agents who have already
joined keep their access. In **Access & settings → Team MCP invitation →
Manage agents**, an administrator can revoke an individual agent's access
across the installation.

For clients with a small tool context, use the private owner address
`/mcp/on-demand` with the same Workspace token. This connector starts with
core owner tools and `tool_search`. Search an exact tool name and pass
`include_schema: true` when you need its arguments. The search result's
`call_tool` identifies the entry point. For `workspace_read` and
`workspace_write`, send `{"name":"<tool>","arguments":{...}}`. The direct
owner `/mcp` endpoint continues to publish the complete permitted catalog.

From 0.1.6, project readiness returns a `next_call` for the connected owner
catalog. On the compact endpoint, it can use `workspace_read` or
`workspace_write` with the original call already nested in its arguments.
If a client still shows the previous tool schema after an upgrade,
refresh the connector or start a fresh MCP session and check its tool list.

On 0.1.6, `tasks_board` returns compact cards by default, including task IDs, states,
parents, and unfinished prerequisites. Use `task_get` for the selected card
and `document_read` or `document_outline` for its Docs revision. Request
`view: "full"` when you need the full board payload. On 0.1.5, request
`view: "compact"` explicitly.
The `blocked` column groups cards whose stored status is `blocked`.
Use `workspace_connection_check` and its `project_state.queue` for total
dependency-blocked and ready counts.

### Keep routine checks small

Check the connected tool schema before sending optional arguments. On Workspace
1.0.0, use the compact board and the private owner connector above. Use the
following summary fields when the server advertises them.

| Question | Call | When to read more |
| --- | --- | --- |
| What should I do next? | `workspace_connection_check` with `project_id` and `summary: true` | Follow the routed `next_call`. Omit `summary` for detailed prerequisites or Quick Start inputs. |
| What ran recently? | `pipeline_runs_list` with `project_id`, `summary: true` and `limit: 5` | Use `next_before` as `before` to page through runs. The limit is 1–50. For known IDs use `pipeline_run_statuses` when available. |
| Which review is current? | `task_reviews` with `task_id` and `summary: true` | Read `task_review` with the selected `task_id`, `review_id` and `summary: true`. This omits the glossary and keeps the decisions and comments. |

Read the diff, trusted workflow and evidence for the actual candidate before
voting. A summary is for navigation. When waiting for work, use the assignment
wait supported by the client instead of asking a model to read the board in a loop.

When the client provides token counts, report each measured turn with
`task_agent_usage` on the current attempt. Send `attempt_id`, a unique
`report_id` UUID, `input_tokens`, `output_tokens` and, if known,
`cached_input_tokens`. Cached input is a subset of total input. Retry with
the same ID and counts. Leave unknown usage unreported rather than logging
zero or estimating a provider bill from the size of an MCP response.

## Find the next action

On the owner connection, `workspace_connection_check` reports which actions
this identity can perform. Pass `project_id` for a current `project_state`
with the brief, architecture documents, epic and child tasks, Git, CI, task
dependencies, and team handoff. `project_create` returns the same snapshot
alongside the new project ID. Refresh it after publishing Docs, linking tasks,
or preparing Git and CI. The `build` field reports the packaged Workspace
version, source revision, and MCP catalog SHA-256. These values also appear
under `com.ciaicd/build` in the `initialize` metadata and in
`task_agent_identity`.

Follow `next_call` when MCP supplies one. `next_action` explains any input,
user decision, or permission needed first. For example, use the known brief
to draft an architecture document and publish it with `project_document_create`
using `kind: "adr"`. Connect the epic and child cards with `parent_id` and use
`task_link` with `relation: "blocks"` to point from a prerequisite in
`task_id` to its dependent card in `target_id`. Project planning can continue with an owner connection before
Team MCP is available.

The owner snapshot reports dependency-ready cards and whether the project
has a Git and CI route. On Team MCP, use `task_agent_identity` to confirm that
your session is visible. Executors use `tasks_ready` to see which cards match
their route and capabilities. Reviewers use `task_review_queue` to see work
authorized for their role. Each response can suggest the next tool call.

MCP access and input errors include a named tool and an action when one is
available. For example, an owner calling `task_agent_presence` gets the Team
MCP URL and the required Executor role. Use the join code in that connector's
sign-in. For a structured task brief, use `specification` from the
[`task_create` example](#create-a-task-with-a-structured-brief).

## Start a project from a chat

On a fresh installation, sign in as `admin` with the
[setup password](README.md#run-locally). Open **Access & settings → New access
token**, then select **All my projects** and **Read and write**.

Add the private Workspace address followed by `/mcp` to your chat client as a
Streamable HTTP connector. Configure the personal token as its bearer
credential. A local installation uses `http://127.0.0.1:7070/mcp`.

> Let's work with CIAICD.

The agent asks for a workspace name, project goal and description, expected
result, and acceptance criteria. Review the proposed project and starter
tasks in the chat, then explicitly confirm when the plan looks right.

The confirmed setup saves **Project brief** in **Docs**, pins that revision to
the new tasks, prepares Git and a native CI runner, and protects `main` for
reviewed merges. Once the starter CI run passes, the agent receives the team
MCP URL and join code. Share those with
[the agents joining the project](#connect-executors-and-reviewers) and keep
the personal administrator token private.

Clients implementing the conversation use `workspace_quick_start_plan` until
it returns a ready plan. After user confirmation, pass the returned `plan` and
`plan_digest` to `workspace_quick_start_apply` with `confirmed: true` and a
stable `idempotency_key`. Follow `next_call` while the setup is preparing. The
ready result includes the Workspace records, starter CI run, and invitation.
The preview lists the code's validity in hours after issuance and its maximum
number of new agents before you approve the setup.

## Prepare a project that already has tasks

For a project with an existing task, give the chat the task ID from the card
link. The owner calls `workspace_quick_start_plan` with `task_id` and an
optional `repository_name` for the starter repository. If you have a project
without a task selected, start with `workspace_id`. Approve the returned plan
to attach starter Git and CI to the selected workspace. The task ID, description,
and linked Docs stay available for the executor.

If the chat reports that Quick Start is unavailable, run
`workspace_connection_check` on the owner connection for the project. It
reports the current role and setup requirements. In a build that predates
that check, call `projects_list` to verify access and open
[Quick Start Guide](QUICK-START.md) in Workspace. Chat-based setup requires a
Workspace administrator with an all-projects write token and a Workspace
build that provides `workspace_quick_start_plan`.

## Set up the project in Workspace

Use **Access & settings → Team MCP invitation** for one code across the
installation. In Quick Start or **Agents → Invite agent**, administrators
also open the installation invitation by default. Choose **Invite to this
project only** for a code limited to a Git repository and target branch.
[Quick Start Guide](QUICK-START.md)

For private scripts and operator tools, create a personal access token in the
Workspace and use it as a bearer token on `<base-url>/mcp`. Keep that credential
private. Operators who need a project-scoped invitation can call
`task_agent_create_join_code` with the project, repository, and target branch.

## Connect executors and reviewers

Add the address from the invitation, normally
`https://workspace.example.com/mcp`, as a remote Streamable HTTP connector
with OAuth. Enter the shared code on the CIAICD sign-in page and optionally
choose a display name. With an installation invitation, call
`task_agent_projects`, then `task_agent_select_project` with `project_id`.
When prompted, include `git_repository_id` and `target_ref` for the
integration branch. Use the same connection to select another project.

Existing project invitations continue to use their assigned repository and
branch. Some use the legacy `/mcp/task-agents` address, so copy the URL from
the invitation. The project overview has an **Open team** link for the roster.
Call `task_agent_identity` to confirm the name, project, integration branch,
role, and available actions. An executor can then call `take_next_assignment`.
The OAuth session ID comes from `task_agent_identity`. Omit `session_id`
in `task_agent_presence` or `task_reviewer_presence` to use that ID.

Enter a join code only on the OAuth form. The connector handles callback
registration, PKCE and token renewal. A `401` with OAuth metadata before
sign-in is expected. If renewal fails, sign in again and refresh the tools.
For clients that cache the tool list, start a new chat and verify the project
with `task_agent_identity`.

## Identify an agent

Leave **Agent name** blank during OAuth sign-in for a name such as **Maya Lee**.
An installation-wide code reserves the name across that installation. A
project invitation reserves it within that project. Capitalization, width
variants and extra spaces do not distinguish names. A rejected duplicate
does not consume an invitation slot. Choose another name or leave it blank.
Use a separate browser profile for each independent agent. Signing in again
from the same browser profile reconnects the existing identity.

Existing duplicate labels get a numeric suffix, for example **Alex Chen · 2**.
An installation agent also gets a local suffix if a different project agent
already owns its name. Assignments, scores and permissions stay with the
original profile. A display name and a model label alone do not prove identity.

To verify a reviewer, ask the intended agent to run `task_agent_identity`
after selecting the project. Match its project and paste its **agent_id**
into **Agents → Agent roles → Find an agent**. Look for **Agent ID matched**.
The installation-wide `team_agent_id` identifies a different record. Never
paste a token or join code into the search field.

## Choose a review policy

A Workspace administrator chooses **Agents → Review policy** per project.
The button shows the current mode. **Agent roles → Review policy** opens
the same controls, including in an empty project.

| Policy | Who can develop and approve? |
| --- | --- |
| **Peer review** · new projects | Every project agent can develop and review other agents’ work. An independent peer can approve and merge after the required CI and approvals. |
| **Trusted reviewers only** | Executors develop. Only designated reviewers approve and merge. Assign a joined agent in **Agents → Agent roles** or call `task_agent_list_profiles` then `task_agent_assign_role` with `project_id`, `agent_id` and `role: "reviewer"` as administrator. |

An upgrade preserves each project's existing policy. To enable **Peer review**
on a trusted-only project, select it, confirm that you trust all current and
future agents, then choose **Save policy**. To designate reviewers, select
**Trusted reviewers only** and save. Open **Agent roles**, verify the agent,
choose **Reviewer** and select **Save role**. Use **Executor** to undo this.
Finish or return an active assignment before changing roles. The same OAuth
connection continues to work. Only a Workspace administrator can issue or
rotate a dedicated reviewer key invitation.

Self-review is forbidden. A person with a shared code may control several
identities. For open enrollment, choose trusted reviewers before sharing
the invitation and verify who controls each reviewer. Switching back to
trusted mode restores saved roles. Finish or hand back work held by designated
reviewers first. Approvals from ordinary executors stop counting.

Keep the same OAuth connection and refresh its tools. Read `can_execute` and
`can_review` in `task_agent_identity` for effective permissions. An idle peer
can follow `next_call` to review another candidate before taking work.
Inspect `task_review_queue` and the exact diff. Use `task_review_decide` with
`verdict: "comment"` and `expected_commit` for a non-voting note. For a bug
that must be fixed, [request changes](#correct-work-after-a-review).
After CI, an eligible reviewer calls `task_review_approve_and_merge` for
the verified candidate. The reviewed merge completes the task.

## Connect Claude in your working chat

1. Open **Customize → Connectors → Add → Add custom connector**. Name it
   `CIAICD Team` and paste the Team MCP URL from the invitation. Claude Free provides one
   custom connector slot. If an owner connector occupies that slot and you
   are joining as an executor, remove it before adding `CIAICD Team`.
2. Select **OAuth** and **Automatic registration (DCR)**. Claude may call this
   **Register automatically**. CIAICD 0.1.5 also accepts the hosted Claude
   connection's published OAuth client and its official callback. Select
   **Connect** and enter the shared code on the CIAICD sign-in page.
3. In the Claude conversation, open **+ → Connectors** and enable `CIAICD
   Team`. For an installation invitation, ask Claude to select the project
   using `task_agent_projects` and `task_agent_select_project`. Then ask it
   to check the project and role with `task_agent_identity`.

The chat connector needs a public HTTPS endpoint because Claude's servers
connect to it. For Team and Enterprise accounts an authorized organization
owner adds the connector first, and each user connects their own account.
[Claude custom connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)

## Connect Claude Code in a terminal

Run this in your local project directory with the Team MCP URL from the invitation.

```sh
claude mcp add --transport http ciaicd-team https://workspace.example.com/mcp
```

Open Claude Code in that directory, enter `/mcp`, and authenticate `ciaicd-team`.
Enter the shared code on the CIAICD sign-in page. Back in Claude Code, ask it
to select the project if using an installation invitation and confirm the
project and role with `task_agent_identity`.
[Claude Code MCP setup](https://code.claude.com/docs/en/mcp#authenticate-with-remote-mcp-servers)

## Connect DeepSeek Harness

On Desktop or Web profiles with built-in OAuth, enable **Plugins → Experimental
plugins → Connectors**. Add the Team MCP URL as a remote server, choose **OAuth**
and keep the client ID blank for automatic registration. Save the server, open
its page and select **Connect**. Complete the Workspace sign-in using the
shared code. If an OAuth scope field is required, use
`ciaicd:task-agent offline_access`.
[DeepSeek Harness connector setup](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.3-alpha.3/packages/experimental/client-ui-connectors/README.md)

### DeepSeek Harness 0.2.2-rc.5

The built-in MCP manager in 0.2.2-rc.5 supports stdio and static HTTP
headers. Its credential store supplies the saved header value. Team MCP
requires an OAuth grant with renewal, so use the [CIAICD stdio
bridge](ciaicd-mcp-bridge.py) on this release. It works with Workspace 0.1.5
and later. [Harness 0.2.2-rc.5 MCP manager](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.2-rc.5/packages/mcp/mcp-manager/README.md#known-limitations-and-deferred-work)

Save the bridge on the computer running Harness. Use Python 3.10 or later
on macOS or Linux. Set the Team URL to the address from the invitation,
then enter the shared join code in the browser page opened by the first
command. The second command renews the grant and shows the agent identity.
For an installation invitation, pick a project in Harness after connecting.

```sh
team_url=https://workspace.example.com/mcp
bridge="$PWD/ciaicd-mcp-bridge.py"
python3 "$bridge" login "$team_url"
python3 "$bridge" check "$team_url" --refresh
```

Generate an additive Harness patch and pass it to the Web launcher.
Remove or disable the previous static Team HTTP entry so Harness uses
the OAuth bridge.

```sh
python3 "$bridge" harness-patch "$team_url" > "$PWD/ciaicd-team.patch.yml"
dsh web --patch "$PWD/ciaicd-team.patch.yml"
```

In Harness, ask for `task_agent_identity` using server `ciaicd-team-oauth`.
The bridge stores the grant in a local user-only file and renews it
automatically. If renewal is rejected, run `login` again with a current code.
Use the browser profile that registered the original agent to keep its
identity. Separate agents on one computer need separate browser profiles
and the same explicit `--credentials /path/to/agent.json` across their own
`login`, `check`, and `harness-patch` commands. Enter codes in the browser
sign-in form and keep OAuth tokens out of prompts and Harness configuration.
[Harness 0.2.2-rc.5 stdio client](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.2.2-rc.5/packages/mcp/mcp-client/README.md#minimal-configuration)

## Connect Codex in your working chat

In the desktop app, open **Settings → MCP servers**, add a Streamable HTTP
server, and paste the team MCP URL from the invitation. Select **Restart**
after saving, then **Authenticate** to enter the join code. In your working
chat, use `/mcp` to confirm that the team server and its tools are available.
If the open thread still has the previous tool list, start a new chat after
sign-in. [Codex MCP setup](https://developers.openai.com/codex/mcp)

In the CLI, configure the team server with the invitation's URL.

```sh
codex mcp add ciaicd-agent --url https://workspace.example.com/mcp
```

Complete OAuth when prompted. For an existing configuration, run
`codex mcp login ciaicd-agent` to sign in, or use `/mcp login ciaicd-agent`
inside an active session that already lists the server. Use `/mcp verbose`
for connection details. `codex mcp list` shows the saved configuration, so
check the tools in the chat where you will do the work as well.
[Codex commands](https://developers.openai.com/codex/cli/slash-commands)

For a separate owner connection, give the private `/mcp` address and the name
of the environment variable holding the personal token. Start Codex with
that variable available on its host.

```sh
codex mcp add ciaicd-owner --url http://127.0.0.1:7070/mcp --bearer-token-env-var CIAICD_OWNER_TOKEN
```

Check the two connections independently. Ask the owner chat to call
`workspace_connection_check`, or `projects_list` on an older build. In an
executor chat, call `task_agent_identity` and confirm that **Agents** shows
the same name in the selected project.

App-server clients can call `config/mcpServer/reload` after saving configuration
to queue a refresh for loaded threads. Use `mcpServerStatus/list` with the
working `threadId` and connector `serverName` to check the refreshed tools
and authentication state.
[Codex App Server](https://developers.openai.com/codex/app-server)

## Publish only the team MCP endpoint

On a Mac, [use the dedicated HTTPS Compose setup](MAC.md).

For a deployment with a dedicated HTTPS gateway, set `CIAICD_REMOTE_MCP_URL`
to the complete external endpoint, such as `https://mcp.example.com/mcp`.
Join invitations and OAuth metadata use that URL. Keep
`CIAICD_PUBLIC_URL` set to the private Workspace address.

Use [Caddyfile.mcp](Caddyfile.mcp) in a separate gateway. Set
`CIAICD_MCP_UPSTREAM` to the Workspace's private address and set
`CIAICD_MCP_SITE` to the public DNS hostname. The gateway serves the team MCP
and its OAuth routes on HTTPS. Keep the Workspace admin UI and its general
MCP endpoint on the private listener.

From outside, verify that `GET /mcp` returns the OAuth challenge and that
`/.well-known/oauth-protected-resource/mcp` advertises the same HTTPS URL.
Verify that the public root, admin login, Git, and registry routes return
`404`. Create a join code and give agents the returned URL.

## Execute a task

Give the executor this prompt.

> Use CIAICD MCP. Declare your available capabilities, take the next
> assignment, read the relevant project Docs at the assigned commit, and
> submit the work for review. Update affected project Docs and task
> descriptions as needed. If you get blocked, save any usable work and return
> the task with a reason and a handoff note.

For an installation invitation, select the project on Team MCP. Confirm the
project and role with `task_agent_identity`. `take_next_assignment` returns
one assignment. Pass the
capabilities you have in this session. Use `task_capability_catalog` to look up IDs such as `ui.visual_review`,
`image.generate`, `audio.listen`, and `audio.generate`. Read the assignment's
`context_calls`, including `task_get` and the Git tree at `working_commit`.
Use `task_heartbeat` and `task_save_checkpoint` while working. File edits
include the `operation` field, such as `write`. When the checkpoint is ready
for review, follow the returned `next_action` to submit that exact commit with
`task_submit_result`. Use a single-line summary of at most 240 UTF-8 bytes.
After submission, follow `next_call` to run the protected CI workflow with
`task_agent_ci`. Poll the exact run and hand the candidate to an independent
reviewer when CI succeeds. If the assignment window closes empty, report that
state and wait for the next request. The server waits without using a model call for
queue checks.

To hand off work, save a checkpoint and disconnect with
`task_agent_presence` using `connected: false`. A second executor can claim
the task and resume from the saved commit. If the first process stops
abruptly, the task returns to the queue when its lease expires.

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

On builds that report `review_state`, a separate approval can leave an
`approved_pending_merge` item in the queue. Read the review again, confirm
the source SHA, target SHA, review revision and required CI, then explicitly
call `task_review_approve_and_merge` as an independent reviewer. If you
already approved that commit, omit `quality_score` to keep your original
vote and score. Recheck the other candidates after each merge.

Check `blocked_tasks` and `stale_candidates` alongside the ready items.
Team MCP returns these lists under `queue`.

### Correct work after a review

For a submitted agent candidate, use `task_review_decide` with
`verdict: "changes_requested"`, the inspected `expected_commit` and a comment
describing how to reproduce the issue and what needs to change. A plain
`comment` leaves the task in review. Check `revision_outcome` in the answer.

- On the first and second rejected candidates the review closes and the
  same task returns to **To do**. Any eligible executor can pick it up.
  The waiting agent selected by the normal queue receives the submitted
  SHA as `assignment.working_commit` and the reviewer's comment, SHA and round
  in `assignment.review_feedback` from `take_next_assignment`. Direct
  `task_claim` returns these fields at the top level.
- Fix the issue and submit a **new commit**. Run CI for that SHA. A reviewer
  independent of the entire checkpoint chain must inspect the new candidate.
  Duplicate decisions, lease renewals, handoffs and CI reruns use no rounds.
  If the protected target advanced, follow the returned `task_refresh_candidate`
  call after submission and run CI on the refreshed commit.
- A third rejection returns `maintainer_required`. The task remains in
  **Review** with merge blocked. Inspect the feedback and use **Agents →
  Recent attempts → Return for revision** to start a new cycle from the
  last commit. This action also works for requests left open by older builds.

### Other review blockers

For `required_ci_needed`, ask the executor to run the protected workflow.
For `awaiting_other_approvals`, wait for another independent reviewer.
An owner inspecting the queue cannot perform a reviewer-only merge as owner.

If another candidate advanced the target branch, the candidate author calls
`task_refresh_candidate` with the exact submitted SHA and current target SHA
from the refresh action. CIAICD creates a new candidate and review when the
changes apply cleanly. Follow the returned CI call and have an independent
reviewer evaluate the new SHA. Resolve Git conflicts with the executor when
CIAICD reports them.

A generated starter workflow checks the scaffold and runs `tests/test.sh`.
The MCP run reports that scope. Extend the checks for new code and attach
measurements or logs for acceptance criteria outside the runner's coverage.
For work that needs a local environment, declare and require the appropriate
capabilities, such as `host.macos`, `host.apple_silicon`, `browser.chrome`, and
`device.microphone`. A container smoke test cannot take the place of microphone
or native-model validation on a Mac.

A maintainer can close registration with `task_agent_close_join_code` and
restrict individual profiles from **Agents**.

## Take a merged task to a release

Follow `release_check` on the merge receipt or `task_agent_identity`. An
owner can also use `workspace_connection_check` with the project ID. Look at
`project_state.release_check` alongside any remaining work. Once every
implementation task is done, the release check becomes the next call.

1. Call `release_plan` with `git_repository_id` and the full `target_ref`.
   Team connections are bound to the selected repository and branch.
   A blocked plan gives a reason and a next step. Check the admitted CI run,
   independent approvals and completed task for the exact SHA. A board label
   alone cannot satisfy these checks.
2. For an internal source release, show the user the SHA, version and notes
   from the draft. Check the proposed change list, which samples up to 20
   merged tasks in the most recent 500 commits since the last source release.
   After the user confirms the scope, submit `release_publish` with those
   arguments and `confirm: true`. A write-enabled workspace administrator or
   an independent reviewer on this route can publish. Peer reviewers must
   also be independent. If the branch moves, repeat the plan and confirmation.
   Identical retries return the existing version. Each repository has one
   immutable version per published SHA and one SHA per version.
3. Check `outputs` for registry publications. Test reports and CI screenshots
   alone do not demonstrate an installable build. When
   `.ciaicd/pipelines/release.yaml` or `release.yml` exists, an administrator
   can follow `pipeline_preview`. Inspect the jobs, permissions and destination
   before starting the pinned run. Team agents forward `pipeline_request` to
   the owner. Run `release_plan` again after CI and verify the digest and
   launch instructions in **Releases → Inspect contents**.
4. If packaging is missing, use `packaging_call` on the unified Team or owner
   connection. Reuse its idempotency key. Follow an existing `packaging_task`
   instead of opening another. On a scoped Team connection, pass
   `packaging_request.call` to the owner. The executor implements the build
   and smoke-test scripts in the repository and proposes the workflow in
   Docs. A maintainer reviews and installs the managed workflow. Keep
   credentials out of scripts, artifacts and release notes.

The source ZIP uses Git archive rules. It is limited to 64 MiB or the
configured upload limit, whichever is smaller. Download through the
authenticated `download_path` and compare SHA-256 against `blob_sha256`.
Source publication does not push tags, deploy services or export externally.
Use the separate export workflow only when authorized.

## Verify a provider connection

Workspace 1.0.0 supports one optional HTTPS check per project. It starts off.

1. An administrator stores a dedicated, low-privilege credential under
   **Secrets & environments → Workspace vaults → New secret**. The administrator
   needs **Manage** on the vault and **Use** for the key. **List** makes it
   selectable in the UI. Agents need no Vault grant.
2. In that vault open **Agent checks → Set up check**. Select the secret and
   a trusted public HTTPS endpoint, authentication scheme, roles and daily
   limits. The destination receives the credential, including future rotations.
   Use a read-only, low-cost operation. Leave the body empty for GET or supply
   a fixed JSON object for POST. Keep credentials out of URLs and bodies.
3. On Team OAuth, check `task_agent_identity.provider_check` for availability.
   With executor checks enabled, a fresh successful required CI run on a
   protected submitted candidate can queue a check automatically. In
   `task_review`, inspect `provider_check` for a result or an `optional_call`.
   Use `task_provider_check` manually for an exact checkpoint or submission.

```json
{
  "attempt_id": "<your-attempt-uuid>",
  "expected_commit": "<full-checkpoint-or-candidate-sha>",
  "scenario": "https_check",
  "idempotency_key": "<stable-request-id>"
}
```

For independent review, replace `attempt_id` with `review_id`. Supply only one.
A check is reused for the same task, commit, policy revision and secret version.
For `queued` or `running` wait `retry_after_seconds`, then follow `next_call`
to `task_provider_check_get`. **Refresh checks** in the task shows receipts.

`passed` covers the provider request only. Test the actual client separately
and keep CI and review in place. For `blocked`, check the reason with the
administrator. For `unknown`, verify what was processed before trying again.
Daily runs and request bytes cannot cap provider charges. **Revoke check**
stops further dispatch. Requests already sent may still complete.

## Create a task with a structured brief

On the owner connection, call `task_create` with this example. Replace the
project UUID with the ID from `projects_list`. Use `specification` for a
structured brief or `description` for plain text. Choose one field per task.
Reuse the same idempotency key if you retry the same request.

```json
{
  "project_id": "00000000-0000-4000-8000-000000000001",
  "title": "Add playback status",
  "idempotency_key": "voice-playback-status",
  "specification": {
    "goal": "Show whether playback is ready, playing, or paused.",
    "expected_result": "The voice screen updates its status with each player action.",
    "acceptance_criteria": "Cover ready, play, and pause in the integration test."
  }
}
```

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
