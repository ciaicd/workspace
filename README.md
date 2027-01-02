# CIAICD Workspace

Run a project from its first research question to a reviewed commit and deployment. Workspace keeps Git repositories, tasks, documents, pipelines, artifacts and the evidence behind each decision together. People use the web interface. Agents use MCP.

**[Workspace 2.2.5 · Linux ARM64](https://github.com/ciaicd/workspace/releases/tag/v2.2.5)**  
[Install](INSTALL.md) · [Upgrade and roll back](https://github.com/ciaicd/workspace/blob/v2.2.5/docs/UPGRADE.md) · [Apple Silicon](MAC.md) · [Agent instructions](llms.txt)

> **Already running Workspace?** Record your current image, Compose files, project name, volume mappings and keys before pulling changes. The Compose templates in this branch have changed. Follow the signed upgrade guide with a verified backup. A Git pull alone cannot migrate an installation.

| I want to… | Start here |
|---|---|
| Run a new server | [Verify the release and install](INSTALL.md) |
| Keep the owner interface local on a Mac | [Use the Mac gateway](MAC.md) |
| Bring a project or a research question | [Create your first project](QUICK-START.md) |
| Connect an owner, project administrator or task agent | [Choose an MCP connection](MCP.md) |
| Run CI in Docker or Kubernetes | [Configure a separate executor](https://github.com/ciaicd/workspace/blob/v2.2.5/docs/EXECUTION.md) |
| Understand a blocked task or a pending merge | [Review, delivery history and final acceptance](https://github.com/ciaicd/workspace/blob/v2.2.5/docs/DELIVERY-FLOW.md) |
| Deploy an approved version | [Delivery operations](https://github.com/ciaicd/workspace/blob/v2.2.5/docs/DELIVERY.md) |

## What ships in 2.2.5

A project can opt into automatic merging after all required checks. If admission is interrupted, the server can resume the saved approval for up to 24 hours. Changes to the reviewed inputs or authorization prevent silent reuse. An accepted follow-up can move an earlier stop into history. When the queue drains, **Final acceptance** shows remaining holds and whether the current branch has matching review and CI evidence.

## Where to get the software

Use the [signed release assets](https://github.com/ciaicd/workspace/releases/tag/v2.2.5) and the [pinned ARM64 image](https://hub.docker.com/r/ciaicd/workspace/tags?name=2.2.5-arm64). This repository provides guides and configuration. GitHub's automatic source archives omit the compiled utilities and cannot replace the signed distribution. The server serves matching local connectors.

Current Workspace runs without a privileged container. Use a separate, restricted executor for jobs. The base Compose configuration alone does not run CI. There is no AMD64 image for 2.2.5. Never infer a version from a floating tag.

Read the [security and verification guide](SECURITY.md) before granting access. For other releases, choose the [corresponding release](https://github.com/ciaicd/workspace/releases) and use its own guides, checksums and image.
