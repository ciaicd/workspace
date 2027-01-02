# CIAICD Workspace

Run a project from its first research question to a reviewed commit and deployment. Workspace keeps Git repositories, tasks, documents, pipelines, artifacts and the evidence behind each decision together. People use the web interface. Agents use MCP.

**[Workspace 2.2.6 · Linux ARM64](https://github.com/ciaicd/workspace/releases/tag/v2.2.6)**  
[Install](INSTALL.md) · [Upgrade and roll back](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/UPGRADE.md) · [Apple Silicon](MAC.md) · [Agent instructions](llms.txt)

> **Upgrading an existing server?** Read the [storage guide](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/STORAGE.md) before switching to the signed Compose templates. Preserve the existing directories, project name, database identity and keys. Migrate old volumes offline and keep the original installation for rollback. Use the versioned kit for new installations. The root Compose examples on this branch retain the previous volume layout for existing deployments.

| I want to… | Start here |
|---|---|
| Run a new server | [Verify the release and install](INSTALL.md) |
| Keep the owner interface local on a Mac | [Use the Mac gateway](MAC.md) |
| Bring a project or a research question | [Create your first project](QUICK-START.md) |
| Connect an owner, project administrator or task agent | [Choose an MCP connection](MCP.md) |
| Run CI in Docker or Kubernetes | [Configure a separate executor](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/EXECUTION.md) |
| Understand a blocked task or a pending merge | [Review, delivery history and final acceptance](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/DELIVERY-FLOW.md) |
| Deploy an approved version | [Delivery operations](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/DELIVERY.md) |

## What ships in 2.2.6

- [Persistent host directories](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/STORAGE.md) keep data, database identity, TLS and security cache paths stable across container replacements.
- [Project transfer](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/PROJECT-TRANSFER.md) moves one verified folder with tasks, documents, Git and local artifacts to another compatible installation.
- [Signed updates](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/UPDATES.md) displays the installed version and adds an optional host service for administrator-confirmed upgrades.
- The [CI runner](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/EXECUTION.md) maintains its own Trivy cache and validates a new database before switching. The scanner uses its own pinned image.

## Where to get the software

Use the [signed release assets](https://github.com/ciaicd/workspace/releases/tag/v2.2.6) and the [pinned ARM64 image](https://hub.docker.com/r/ciaicd/workspace/tags?name=2.2.6-arm64). This repository provides guides and configuration. GitHub's automatic source archives omit the compiled utilities and cannot replace the signed distribution. The server serves matching local connectors.

Current Workspace runs without a privileged container. Use a separate, restricted executor for jobs. The base Compose configuration alone does not run CI. There is no AMD64 image for 2.2.6. Never infer a version from a floating tag.

Read the [security and verification guide](SECURITY.md) before granting access. For other releases, choose the [corresponding release](https://github.com/ciaicd/workspace/releases) and use its own guides, checksums and image.
