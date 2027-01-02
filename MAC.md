# Workspace on Apple Silicon

[Home](README.md) · [Verify the release](INSTALL.md) · [MCP access](MCP.md)

Use the Mac profile to keep the owner interface at `http://127.0.0.1:7070` and provide an HTTPS gateway for Team clients. The gateway needs a real DNS name and incoming TCP ports 80 and 443. Do not expose port 7070 to the Internet. This profile starts a gateway even if your own client runs on the same Mac.

## Before installation

1. Confirm the selected Docker Engine reports Linux ARM64. Allocate memory for the Workspace service, its gateway and any separate worker. The Workspace container defaults to a 4 GiB limit.
2. Follow [Install](INSTALL.md) to verify the signed kit and image. If the Mac already hosts Workspace, follow [Upgrade and rollback](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/UPGRADE.md) with the original project and storage. Preserve the existing Vault key.
3. For a fresh installation, work in a private copy of the kit's `config/` directory. Keep `Caddyfile.mcp` beside `compose.mac.yaml`. Prepare the two secrets as described in the installation guide.
4. Set WORKSPACE_STORAGE_ROOT to a private absolute path accessible to Docker. Follow [the storage checklist](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/STORAGE.md) before startup, including permissions, locks and atomic directory exchange. Preserve a working layout if these checks fail. Use the signed version's Compose files.
5. Set `WORKSPACE_IMAGE` to the verified digest reference and `WORKSPACE_MCP_HOST` to the Team DNS hostname in `.env`. Check that DNS reaches this Mac and that the ports are available.

## Start a fresh Mac installation

```text
docker compose -f compose.mac.yaml config --quiet
docker compose -f compose.mac.yaml pull
docker compose -f compose.mac.yaml up -d --wait --wait-timeout 180
docker compose -f compose.mac.yaml ps
curl -fsS http://127.0.0.1:7070/readyz
```

Sign in locally as `admin`. Confirm that `https://<team-host>/.well-known/oauth-protected-resource/mcp` returns the intended public Team address before sending invitations. Use the private owner address for administration. Keep each agent's identity and local profile separate.

## Run jobs

The owner UI can be healthy while CI is waiting for a worker. Follow [Execution policy](https://github.com/ciaicd/workspace/blob/v2.2.6/docs/EXECUTION.md) to prepare the job directory, image policy, host runner and executor overlay. When configured, use `docker compose -f compose.mac.yaml -f compose.executor.yaml` consistently. Use the signed kit's `bin/darwin-arm64` tools on the host. They require Homebrew Python 3.13 under `/opt/homebrew`. Keep macOS security controls enabled.

If a task stops after the Mac sleeps, inspect its lease, last checkpoint and current CI receipt before restarting work. Avoid restarting Docker while a job is active.
