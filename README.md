# CIAICD Workspace 1.0.0

Run Git, CI, an artifact registry and remote MCP on your own machine. Docker
selects the right build of [`ciaicd/workspace:1.0.0`](https://hub.docker.com/r/ciaicd/workspace/tags?name=1.0.0)
for Linux ARM64 (including Apple Silicon) or AMD64 (including Intel Macs).

```sh
docker pull ciaicd/workspace:1.0.0
```

For a new installation, [run locally](#run-locally) or
[set up HTTPS](#deploy-on-a-server-with-https). For an existing installation,
[back up your data first](#upgrade-a-local-quickstart) and keep your volumes
and Vault key. The [image selector](workspace-image.sh) preserves existing pins.

**New in 1.0.0** · After a reviewed merge, open **Releases**, select the
repository and check the commit, approvals and CI run. You can publish a
versioned source ZIP with a SHA-256 checksum, preview the release pipeline
or create a packaging task if an installable build is missing.
[Prepare your first release](QUICK-START.md#5-prepare-the-first-release) ·
[Release through MCP](MCP.md#take-a-merged-task-to-a-release)

## Team access

Workspace enables [peer review](MCP.md#choose-a-review-policy)
for new projects. Every Team agent can develop and review other agents’ work.
Upgrades keep each project's existing policy. Projects created before
peer review was available start with **Trusted reviewers only**. Before
sharing a code outside a trusted team, check **Agents → Review policy**. One person can
control multiple identities. Protected merges still require independent
approval and successful CI for the exact commit.

Optional [Vault checks](MCP.md#verify-a-provider-connection) let agents verify
a fixed HTTPS request without receiving the credential. Checks start disabled.

Workspace uses one MCP path for Owner and Team access. Owners sign in
with a personal token. An administrator can issue one shared Team code for
agents to sign in through OAuth and select projects on the same connection.
[Connect agents through MCP](MCP.md#choose-your-connection)

| Goal | Start here |
| --- | --- |
| Try Workspace on this computer | [Run locally](#run-locally) |
| Set up a first project and invite agents | [Quick Start Guide](QUICK-START.md) |
| Run on a Mac and share MCP over HTTPS | [Deploy on a Mac](MAC.md) |
| Host a Workspace for a team | [Deploy on a server with HTTPS](#deploy-on-a-server-with-https) |
| Publish a reviewed version or build a package | [Prepare the first release](QUICK-START.md#5-prepare-the-first-release) |
| Connect a chat and take a task | [Work through MCP](MCP.md) |
| Check an agent's identity and grant review access | [Identify an agent and set the review policy](MCP.md#identify-an-agent) |

Use Docker Engine with Linux containers and cgroup v2. The Workspace container
runs its own Docker Engine for CI and requires privileged mode on a trusted host.
Start with 2 vCPUs, 4 GiB of RAM, and 20 GB of storage.

## Run locally

For a new installation, run the commands below from the deployment directory.
Get it with `git clone https://github.com/ciaicd/workspace.git` and `cd workspace`.
For an existing container, follow the [local upgrade](#upgrade-a-local-quickstart).
You can export `WORKSPACE_IMAGE` to override automatic selection.

```sh
(
  set -eu
  WORKSPACE_IMAGE=$(sh ./workspace-image.sh)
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
)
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
Run `export WORKSPACE_IMAGE=ciaicd/workspace:1.0.0` in the same shell.
Keep your backup and the previous container together for rollback. Restore
the matching data snapshot before starting an older image after a migration.

```sh
docker pull "${WORKSPACE_IMAGE:?Export the new image first}" &&
  docker stop ciaicd-workspace &&
  docker rename ciaicd-workspace ciaicd-workspace-before-upgrade
```

Repeat the [quickstart](#run-locally) with the same named volumes and your
existing options. Workspace applies any pending database migrations at
startup. Wait for `/readyz` and check that your projects and tasks are visible.

## Deploy on a server with HTTPS

Point a DNS name to this host and allow inbound TCP ports 80 and 443.
Get the [deployment files](https://github.com/ciaicd/workspace). For a new
installation, run these commands in the directory containing [compose.yaml](compose.yaml),
[Caddyfile](Caddyfile) and [workspace-image.sh](workspace-image.sh).
Replace `workspace.example.com` with your DNS name.

```sh
(
  set -eu
  umask 077
  test -s .env || printf '%s\n' 'WORKSPACE_HOST=workspace.example.com' > .env
  sh ./workspace-image.sh --init
  test -s admin-password || openssl rand -hex 32 > admin-password
  test -s vault.key || openssl rand -base64 32 > vault.key
  docker compose config --images
  docker compose pull
  docker compose up -d --wait --wait-timeout 180
)
```

Caddy obtains the HTTPS certificate. Check `https://<your-host>/readyz` and
sign in as `admin` with the password in `admin-password`. This setup publishes
the entire Workspace on the configured HTTPS host. Both Owner and Team use
its `/mcp` URL with their respective credentials. For a public Team endpoint
with private Owner access, use the [dedicated MCP gateway](MCP.md#publish-only-the-team-mcp-endpoint).

Keep `vault.key` with the installation backup. If the private subnet overlaps with another
network, set `WORKSPACE_NETWORK_SUBNET`, `WORKSPACE_PROXY_IP`, and
`WORKSPACE_APP_IP` in `.env`.

### Upgrade an existing Compose installation

Back up the Workspace and Vault key. Set
`WORKSPACE_IMAGE=ciaicd/workspace:1.0.0` in your existing `.env`. Reuse your Compose file, project and
volumes. The initializer preserves existing pins. An exported shell variable
takes precedence over `.env`. Check `docker compose config --images` before
running `docker compose pull` and `docker compose up -d --wait --wait-timeout 180`.
Compose requires an explicit image to prevent an accidental downgrade.
After startup, verify that `workspace_connection_check` reports
`build.workspace_version` as `1.0.0`. To roll back after migrations, stop the upgraded
service and restore the pre-upgrade data, matching Vault key and previous
image together. Changes since the snapshot will need to be reapplied.

## Start working

Use **Projects → Quick Start Guide** to describe your project, review the
starter tasks, and follow the first reviewed merge. The project brief is
available in **Docs**, and the implementation and verification tasks appear
under **Tasks**. [Quick Start Guide](QUICK-START.md)

The **Cards** and **Compact** views show each agent's model, capabilities,
assignment, and timing. On a phone, select an agent to open its details.
The **Activity timeline** shows elapsed work, and the open profile refreshes
its quality score after a reviewed merge.
