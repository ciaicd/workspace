# CIAICD Workspace

Run self-hosted Git, CI, an artifact registry, and MCP from one image. Release
`ciaicd/workspace:0.0.7` is available for **Linux ARM64**. Executors and
reviewers join with the same code. An administrator assigns reviewer roles
after sign-in. AMD64 installations can stay pinned to
`ciaicd/workspace:0.0.4`. [Docker Hub](https://hub.docker.com/r/ciaicd/workspace/tags)

| Goal | Start here |
| --- | --- |
| Try Workspace on this computer | [Run locally](#run-locally) |
| Host a Workspace for a team | [Deploy on a server with HTTPS](#deploy-on-a-server-with-https) |
| Connect a chat and take a task | [Work through MCP](MCP.md) |

Use Docker Engine with Linux containers and cgroup v2. The Workspace container
runs its own Docker Engine for CI and requires privileged mode on a trusted host.
Start with 2 vCPUs, 4 GiB of RAM, and 20 GB of storage.

## Run locally

Run these commands for a new installation. For an existing quickstart
container, check its image tag and follow the [local upgrade](#upgrade-a-local-quickstart).

```sh
docker pull --platform linux/arm64 ciaicd/workspace:0.0.7
docker run -d --name ciaicd-workspace \
  --platform linux/arm64 \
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
  ciaicd/workspace:0.0.7

curl -fsS --retry 30 --retry-all-errors --retry-delay 2 http://127.0.0.1:7070/readyz
```

Sign in as `admin` at [127.0.0.1:7070](http://127.0.0.1:7070). Read the
generated password in a private terminal.

```sh
docker exec ciaicd-workspace cat /var/lib/ciaicd/workspace/developer-admin-password
```

Named volumes hold PostgreSQL, Git, Registry data, and the CI cache.
`docker stop ciaicd-workspace` stops the installation and preserves its data.

## Upgrade a local quickstart

Check which image your container uses.

```sh
docker inspect --format '{{.Config.Image}}' ciaicd-workspace
```

If it already uses `ciaicd/workspace:0.0.7`, start the stopped container
with `docker start ciaicd-workspace`. For an older quickstart on ARM64,
let active tasks and CI runs finish and back up your Workspace, including
its volumes and custom settings. Then pull the new image and keep the
previous container available for rollback.

```sh
docker pull --platform linux/arm64 ciaicd/workspace:0.0.7
docker stop ciaicd-workspace
docker rename ciaicd-workspace ciaicd-workspace-before-0.0.7
```

Repeat the [quickstart](#run-locally) with the same named volumes and your
existing options. Workspace applies any pending database migrations at
startup. Wait for `/readyz` and check that your projects and tasks are visible.

## Deploy on a server with HTTPS

Point a DNS name to this host and allow inbound TCP ports 80 and 443.
Get the [deployment files](https://github.com/ciaicd/workspace), then run these
commands in the directory containing [compose.yaml](compose.yaml) and
[Caddyfile](Caddyfile). Substitute your DNS name when creating `.env`.

```sh
umask 077
test -s .env || printf '%s\n' 'WORKSPACE_HOST=workspace.example.com' > .env
test -s admin-password || openssl rand -hex 32 > admin-password
test -s vault.key || openssl rand -base64 32 > vault.key
docker compose pull
docker compose up -d --wait --wait-timeout 180
```

Caddy obtains the HTTPS certificate. Check `https://<your-host>/readyz` and
sign in as `admin` with the password in `admin-password`. Keep `vault.key`
with the installation backup. If the private subnet overlaps with another
network, set `WORKSPACE_NETWORK_SUBNET`, `WORKSPACE_PROXY_IP`, and
`WORKSPACE_APP_IP` in `.env`.

For an existing ARM64 installation, back up the Workspace and Vault key, set
`WORKSPACE_IMAGE=ciaicd/workspace:0.0.7` in `.env`, and repeat the two Compose
commands with the same project and volumes. On AMD64, set
`WORKSPACE_IMAGE=ciaicd/workspace:0.0.4` before running Compose.

## Start working

Create a Workspace and a Git repository with an initial commit. Add a task
under **Tasks** and open the [MCP guide](MCP.md) to connect Codex, Claude,
DeepSeek Harness, or another compatible client. Under **Tasks → Open team**,
administrators can assign a reviewer under **Agent roles**. The reviewer
keeps their original MCP URL and OAuth credential.

The **Cards** and **Compact** views show each agent's model, capabilities,
assignment, and timing. On a phone, select an agent to open its details.
The **Activity timeline** shows elapsed work, and the open profile refreshes
its quality score after a reviewed merge.
