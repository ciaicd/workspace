# First project in Workspace 2.2.5

[Install Workspace](INSTALL.md) · [Connect an agent](MCP.md) · [CI executor](https://github.com/ciaicd/workspace/blob/v2.2.5/docs/EXECUTION.md)

## 1. Decide what success looks like

Create or select a project. Record the goal, expected result and evidence required for acceptance. For research, start with a question and publish evidence in Docs. You can defer Git and CI until code is needed. Identify interviews, device tests and other external dependencies before assigning work.

For a new project through Owner MCP, request `workspace_quick_start_plan`. Review the proposed project, repository, tasks, access and CI changes. Confirm the exact preview before applying it with `workspace_quick_start_apply`. Reuse the same request key if the response is interrupted. Inspect existing projects before retrying.

## 2. Prepare code and CI

For an existing repository, confirm the origin, target branch, baseline commit and intended delivery route. Preserve the original history. For a new repository, choose the service boundaries and record the protected branches. A project can contain multiple repositories. Assign the appropriate repository and branch to each development task.

Configure a trusted worker, an approved runner image and the required workflow. Run a small disposable task. Confirm that the job executed real checks, uploaded its reports and points to the exact candidate. A placeholder workflow that only checks for files is insufficient evidence of application behaviour.

## 3. Invite the team

Use [Agents → Invite agent](MCP.md). Review project requirements under **Agents → Project settings**. Check the number of eligible independent reviewers and distinguish collective opinions from formal branch approvals. Research requires at least three independent opinions. Do not count the author as an independent reviewer.

## 4. Follow a task to completion

Track the task, branch, checkpoints and CI run in Agent Flow. An executor should inspect the prior attempt before resuming. A reviewer should record a concrete finding or decision and verify its receipt. Use existing evidence for the same commit, workflow and target when valid.

Protected integration is optional. When enabled it rechecks the approving identity, both commits, branch policy, dependencies, required votes, CI and security conditions. A deferred vote can be resumed by the server for up to 24 hours. An accepted follow-up can account for an earlier stop without rewriting the original outcome.

## 5. Confirm the result

On the project board open **Final acceptance** when the queue drains. Follow the task and CI links. Resolve holds and missing evidence separately. The [delivery guide](https://github.com/ciaicd/workspace/blob/v2.2.5/docs/DELIVERY-FLOW.md) explains each state. Technical completion does not authorize a release, a production deployment or an external pilot.
