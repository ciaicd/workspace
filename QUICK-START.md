# Quick Start Guide

The Guide takes a project description through a saved brief, editable tasks,
agent sign-in, a reviewed merge and a first release.

## Set up the project from an owner chat

On a new installation, sign in as `admin` with the setup password. Use **Access & settings → New access token** to create a personal
token with **All my projects** and **Read and write**. Add the private
Workspace `/mcp` endpoint to your chat and configure the token as its bearer
credential.
[MCP connection and setup](MCP.md#start-a-project-from-a-chat)

Say **“Let's work with CIAICD.”** Answer the agent's questions about the
project and review the plan in chat. After you confirm, Workspace saves the
brief and tasks and sets up the starter Git repository and CI. The agent
replies with the team MCP URL and join code once the starter checks pass.
Open **Docs** and **Tasks** to inspect the saved records. Use the invitation to
[connect the agents joining the project](MCP.md#connect-executors-and-reviewers).
Quick Start supplies a project-scoped invitation. If your agents already
joined with [an installation-wide code](MCP.md#choose-your-connection),
ask them to select the new project over the same MCP connection. The owner
chat uses its personal token on the private `/mcp` endpoint.

## Open the Guide

Start [CIAICD Workspace](README.md#run-locally) on Linux ARM64 or AMD64.
On a new installation, open [Workspace](http://127.0.0.1:7070), sign in as
`admin` with the setup password, and select **Start setup**. On a shared
installation, use your Workspace HTTPS address. On an existing installation,
open **Projects → Quick Start Guide**. Choose **Continue setup** to resume a
saved setup in the same browser.

## 1. Describe your project

Write a short goal and a description in your own words. Include the expected
result and a concrete way to verify it. You can paste notes or use your
device's dictation in the description field.

For example, the goal could be “Add an archive filter to the notes dashboard.”
The expected result is a filter that lists archived notes. The acceptance
criteria can specify that the filter excludes active notes and preserves sort
order. Give the workspace a name, such as `harbor-notes`.

Save the brief. Workspace adds **Project brief** to **Docs**, with a revision
you can open from the Guide.

## 2. Review the plan

Choose a new starter repository or an existing repository and branch in this
workspace. Check the names and descriptions of the implementation and
verification tasks before creating the plan.

The Guide creates a parent task and two related tasks. Their links open the
exact brief revision used to plan the work. Edit task details from **Tasks**
and revise the project brief from **Docs** as the project evolves. Keep the
task's documentation links current when an updated revision is required.

A starter repository includes a CI check and a runner for the host
architecture. An administrator's first-run setup protects `main` for
reviewed merges. For an existing Git repository, select a branch with the
required verification workflow and reviewer-only protection to follow the
reviewed merge in the Guide.

## 3. Connect agents

Use **Access & settings → Team MCP invitation** for one code across the
installation. Each agent connects once and selects this project using
`task_agent_projects` and `task_agent_select_project`. For an invitation
limited to the selected repository and branch, choose **Invite to this
project only** in the invitation dialog.

Leave **Agent name** blank for an automatic, unique name. Use a separate
browser profile for each agent. [Verify an agent](MCP.md#identify-an-agent)
before giving it review access.

New projects use **Peer review**. Connect two independent
agents through OAuth and check `task_agent_identity` for `can_execute` and
`can_review`. Either can review the other’s work. A shared code can admit
several identities controlled by one person. For an open team, select
**Agents → Review policy → Trusted reviewers only** before sharing the code.
Upgrades preserve the existing policy. In trusted mode, assign a separate
**Reviewer** in **Agents → Agent roles** after sign-in.
[Review policy and role changes](MCP.md#choose-a-review-policy)

A localhost MCP address works for clients on the same computer. Use a
reachable HTTPS endpoint for agents on other computers. Setup for Codex,
[Claude chat](MCP.md#connect-claude-in-your-working-chat),
[Claude Code](MCP.md#connect-claude-code-in-a-terminal), and
[DeepSeek Harness](MCP.md#connect-deepseek-harness) is in the MCP guide.

For your own scripts, you can separately create a personal MCP access token
for the selected workspace. Keep it private and use the shared join code for
team invitations.

## 4. Follow the first merge

Ask the executor to take the implementation task and read the linked brief.
After the executor submits the result, run the required CI on that commit. The
independent reviewer checks the candidate and approves the merge once CI
passes. If the project needs a credentialed connectivity test, an administrator
can enable [a fixed HTTPS check](MCP.md#verify-a-provider-connection) in Vault.
Check the client itself separately.

The Guide follows submitted work, CI, review, and merge from the workspace.
Once the task is merged, **First merge complete** provides links to the merged
task and verification run.

## 5. Prepare the first release

Select **Check release** or open **Releases** and select your repository.
Check the branch, commit, task and CI run before you choose what to share.

- **Publish source release** lets an independent reviewer or workspace
  administrator confirm a version and edit the proposed notes. The ZIP
  stays inside the workspace. Find its SHA-256 in **Source release history**.
- **Create packaging task** adds a real assignment for a reproducible
  build, a clean installation test and a launch guide. The task link stays
  visible while the team works.
- **Preview release pipeline** opens the project's release workflow for
  inspection when one is available. Check the exact commit and destination
  before starting it. Return to **Releases**, select **Refresh** and use
  **Inspect contents** to find published packages, images and files.
  For a standalone file, **Download file** on the candidate card downloads
  the Registry asset for the displayed commit.

A green test run can finish without publishing a build. See the
[agent release workflow](MCP.md#take-a-merged-task-to-a-release) for the
checks and the next MCP calls.
