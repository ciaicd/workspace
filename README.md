# CIAICD Workspace

Run self-hosted Git, CI, an artifact registry, and MCP from one image.
The current ARM64 image is `ciaicd/workspace:0.1.8-arm64`. The multi-platform
`ciaicd/workspace:0.1.0` image also supports AMD64.
[Docker Hub](https://hub.docker.com/r/ciaicd/workspace/tags)

Workspace 0.1.8 fixes the OAuth return to the registered callback in Chrome.
The sign-in form keeps its same-origin policy, and callback registration and
PKCE validation still apply. [Connect Codex through MCP](MCP.md#connect-codex-in-your-working-chat)

Since 0.1.7, Workspace uses one MCP path for Owner and Team access. Owners sign in
with a personal token. An administrator can issue one shared Team code for
agents to sign in through OAuth and select projects on the same connection.
Set the image in the Compose `.env` and reuse the same Compose file and
project when upgrading.
[Connect agents through MCP](MCP.md#choose-your-connection)

```dotenv
WORKSPACE_IMAGE=ciaicd/workspace:0.1.8-arm64
```

| Goal | Start here |
| --- | --- |
| Try Workspace on this computer | [Run locally](#run-locally) |
| Set up a first project and invite agents | [Quick Start Guide](QUICK-START.md) |
| Run on a Mac and share MCP over HTTPS | [Deploy on a Mac](MAC.md) |
| Host a Workspace for a team | [Deploy on a server with HTTPS](#deploy-on-a-server-with-https) |
| Connect a chat and take a task | [Work through MCP](MCP.md) |

Use Docker Engine with Linux containers and cgroup v2. The Workspace container
runs its own Docker Engine for CI and requires privileged mode on a trusted host.
Start with 2 vCPUs, 4 GiB of RAM, and 20 GB of storage.

## Run locally

Run these commands for a new installation. For an existing quickstart
container, check its image tag and follow the [local upgrade](#upgrade-a-local-quickstart).
On ARM64, set `WORKSPACE_IMAGE=ciaicd/workspace:0.1.8-arm64` in the same shell
before running the block. The shell selects the multi-platform tag by default.

```sh
WORKSPACE_IMAGE=${WORKSPACE_IMAGE:-ciaicd/workspace:0.1.0}
docker pull "$WORKSPACE_IMAGE"
docker run -d --name ciaicd-workspace \
  --privileged --cgroupns=private --restart unless-stopped --stop-timeout 40 \
  --memory 4g --memory-swap 4g \
  -p 127.0.0.1:7070:7070 \
  -e CIAICD_DEVELOPER_BOOTSTRAP=1 \
  -e CIAICD_DEVELOPER_CHECKOUTS=1 \
  -e CIAICD_WORKBENCH_VERSIONS_DIR=/var/lib/ciaicd/workspace-versions \
  -e CIAICD_PUBLIC_URL=http://127.0.0.1:7070 \
  -e CIAICD_WORKER_CONCURRENCY=1 \
  -e CIAICD_JOB_MAX_MEMORY_MIB=2048 \
  --mount source=ciaicd-workspace-data,target=/var/lib/ciaicd \
  --mount source=ciaicd-workspace-docker,target=/var/lib/docker \
  "$WORKSPACE_IMAGE"

curl -fsS --retry 30 --retry-all-errors --retry-delay 2 http://127.0.0.1:7070/readyz
```

Sign in as `admin` at [127.0.0.1:7070](http://127.0.0.1:7070). Read the
generated password in a private terminal.

```sh
docker exec ciaicd-workspace cat /var/lib/ciaicd/workspace/developer-admin-password
```

On a new installation, sign-in opens the **Quick Start Guide**. Follow it to
save a project brief, create tasks, and invite agents. [Follow the Guide](QUICK-START.md)

Named volumes hold PostgreSQL, Git, Registry data, and the CI cache.
`docker stop ciaicd-workspace` stops the installation and preserves its data.

## Upgrade a local quickstart

Check which image your container uses.

```sh
docker inspect --format '{{.Config.Image}}' ciaicd-workspace
```

If the container uses the image you want, start it with
`docker start ciaicd-workspace`. To upgrade, let active tasks and CI runs
finish and back up your Workspace, including its volumes and custom settings.
Set `WORKSPACE_IMAGE` in your shell to the tag you want to install. Pull the
image and keep the previous container available for rollback.

```sh
docker pull "$WORKSPACE_IMAGE"
docker stop ciaicd-workspace
docker rename ciaicd-workspace ciaicd-workspace-before-upgrade
```

Repeat the [quickstart](#run-locally) with the same named volumes and your
existing options. Workspace applies any pending database migrations at
startup. Wait for `/readyz` and check that your projects and tasks are visible.

## Deploy on a server with HTTPS

Point a DNS name to this host and allow inbound TCP ports 80 and 443.
Get the [deployment files](https://github.com/ciaicd/workspace), then run these
commands in the directory containing [compose.yaml](compose.yaml) and
[Caddyfile](Caddyfile). Substitute your DNS name when creating `.env`. On
ARM64, set `WORKSPACE_IMAGE=ciaicd/workspace:0.1.8-arm64` in `.env` before
running `docker compose pull`.

```sh
umask 077
test -s .env || printf '%s\n' 'WORKSPACE_HOST=workspace.example.com' > .env
test -s admin-password || openssl rand -hex 32 > admin-password
test -s vault.key || openssl rand -base64 32 > vault.key
docker compose pull
docker compose up -d --wait --wait-timeout 180
```

Caddy obtains the HTTPS certificate. Check `https://<your-host>/readyz` and
sign in as `admin` with the password in `admin-password`. This setup publishes
the entire Workspace on the configured HTTPS host. Both Owner and Team use
its `/mcp` URL with their respective credentials. For a public Team endpoint
with private Owner access, use the [dedicated MCP gateway](MCP.md#publish-only-the-team-mcp-endpoint).

Keep `vault.key`
with the installation backup. If the private subnet overlaps with another
network, set `WORKSPACE_NETWORK_SUBNET`, `WORKSPACE_PROXY_IP`, and
`WORKSPACE_APP_IP` in `.env`.

For an existing installation, back up the Workspace and Vault key, set
`WORKSPACE_IMAGE` in `.env` to the desired tag, and repeat the two Compose
commands with the same project and volumes.

## Start working

Use **Projects → Quick Start Guide** to describe your project, review the
starter tasks, and follow the first reviewed merge. The project brief is
available in **Docs**, and the implementation and verification tasks appear
under **Tasks**. [Quick Start Guide](QUICK-START.md)

The **Cards** and **Compact** views show each agent's model, capabilities,
assignment, and timing. On a phone, select an agent to open its details.
The **Activity timeline** shows elapsed work, and the open profile refreshes
its quality score after a reviewed merge.
