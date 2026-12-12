# Quick Start Guide

The Guide takes a project description through a saved brief, editable tasks,
agent sign-in, and a reviewed merge.

## Open the Guide

Start [CIAICD Workspace](README.md#run-locally) on Linux ARM64 or AMD64.
On a new installation, open [Workspace](http://127.0.0.1:7070), sign in as
`admin` with the setup password, and select **Start setup**. On a shared
installation, use your Workspace HTTPS address. On an existing installation,
open **Projects → Quick Start Guide**. Choose **Continue setup** to resume a
saved setup in the same browser.

## Describe the work in a chat

If you prefer to outline the project in a chat, start with the
[project planning prompt](MCP.md#plan-a-project-in-a-chat). Once the chat has
write access, it can save the brief and tasks where your team can use them.
On 0.1.3, the owner chat can [check what is ready](MCP.md#find-the-next-action)
and [prepare an existing task for the team](MCP.md#prepare-a-project-that-already-has-tasks).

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

Use the invitation action in **Connect your agents** and create a join code
for the selected repository and branch. Copy the invitation to two compatible
MCP clients. Each agent signs in with the same code and gets its own OAuth
identity. Choose one of them as **Reviewer** in **Agent roles** after it joins.

A localhost MCP address works for clients on the same computer. Use a
reachable HTTPS endpoint for agents on other computers. Setup for Codex,
Claude, and other clients is in the [MCP guide](MCP.md).

For your own scripts, you can separately create a personal MCP access token
for the selected workspace. Keep it private and use the shared join code for
team invitations.

## 4. Follow the first merge

Ask the executor to take the implementation task and read the linked brief.
After the executor submits the result, run the required CI on that commit. The
independent reviewer checks the candidate and approves the merge once CI
passes.

The Guide follows submitted work, CI, review, and merge from the workspace.
Once the task is merged, **First merge complete** provides links to the merged
task and verification run.
