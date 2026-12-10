# CIAICD Workspace

[![Trivy — ARM64 and AMD64](https://img.shields.io/badge/Trivy-ARM64%20and%20AMD64-blue)](SECURITY.md)
[![SonarQube — 0.0.1 analyzed](https://img.shields.io/badge/SonarQube-0.0.1%20analyzed-blue)](SECURITY.md#source-code-analysis)

CIAICD Workspace brings Git, CI, an artifact registry, and MCP together in one
self-hosted service. Connect agents to a project and follow their work in the
browser. [Images on Docker Hub](https://hub.docker.com/r/ciaicd/workspace)

## Choose an installation

| Scenario | Deployment | Address |
| --- | --- | --- |
| Individual use on your computer | One Docker container | `http://127.0.0.1:7070` |
| Shared server for a team | Docker Compose with Caddy | `https://workspace.example.com` |

Release `0.0.1` supports `linux/arm64` and `linux/amd64` under the same tag.
Docker selects the variant for its Linux engine automatically. Both installation
methods use `ciaicd/workspace:0.0.1`.

You need Docker Engine with Linux containers and cgroup v2. On macOS, use
Docker Desktop or a compatible local Linux Docker context. The integrated
worker runs its own Docker Engine inside a privileged container and requires
a trusted host.

To see which variant Docker selects, run:

```sh
docker pull ciaicd/workspace:0.0.1
docker image inspect --format '{{.Os}}/{{.Architecture}}' ciaicd/workspace:0.0.1
```

## Run locally

```sh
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
  ciaicd/workspace:0.0.1
```

Once the container is healthy, read the generated password and sign in as
`admin`. [Open CIAICD Workspace](http://127.0.0.1:7070)

```sh
docker exec ciaicd-workspace cat /var/lib/ciaicd/workspace/developer-admin-password
```

Named volumes retain PostgreSQL, Git, Registry data, and the build cache when
you replace the container. Stop it with `docker stop ciaicd-workspace` and start
it again with `docker start ciaicd-workspace`.

## Deploy on a server with HTTPS

Point a DNS name to the server and allow inbound TCP ports 80 and 443. Clone
this installation repository to get [compose.yaml](compose.yaml) and
[Caddyfile](Caddyfile). Set the hostname in `.env` and create separate files for
the administrator password and the Vault key.

```sh
git clone https://github.com/ciaicd/workspace.git ciaicd-workspace
cd ciaicd-workspace
umask 077
printf '%s\n' 'WORKSPACE_HOST=workspace.example.com' > .env
test -s admin-password || openssl rand -hex 32 > admin-password
test -s vault.key || openssl rand -base64 32 > vault.key
docker compose up -d --wait
```

Caddy obtains and renews the certificate. Check
`https://workspace.example.com/readyz`, then sign in as `admin` with the password
from `admin-password`. Git, the Registry, and MCP use the same HTTPS address.
Caddy publishes the host ports. Keep `vault.key` to retain access to encrypted
secrets after an upgrade or recovery.

If the Compose subnet `172.31.246.0/28` overlaps with an existing network, set
`WORKSPACE_NETWORK_SUBNET` to an available subnet and choose two addresses in
it using `WORKSPACE_PROXY_IP` and `WORKSPACE_APP_IP`.

To upgrade, set the new image tag in `WORKSPACE_IMAGE` in `.env`, run
`docker compose pull`, then run `docker compose up -d --wait`.
`docker compose down` stops the deployment and retains its volumes. Keep the
Vault key in your protected configuration backup.

## Get started

1. Select **Create workspace** to create a project.
2. Open **MCP** and create a token for the project. Use the connection details
   shown in the UI for Codex or your preferred MCP client.
3. Track work in **Tasks**, branches in **Source code**, and checks in **CI runs**.
4. Open **Releases** to get the image, Compose bundle, and deployment guide.

## Resources

On ARM64, a fresh deployment with PostgreSQL and integrated Docker used about
130 MiB of RAM. A long-running local instance used about 400 MiB. Caddy added
about 14 MiB in the HTTPS test. Initial data uses about 75 MiB. The compressed
images download about 412 MB on ARM64 and 440 MB on AMD64. The tested ARM64
installation uses 1.61 GB of Docker disk space for the image.
Build caches, Git, artifacts, and project data grow over time. On macOS, the
Linux Docker VM uses additional memory.

For a small installation running one build at a time, start with 2 vCPUs,
4 GiB of RAM, and 20 GB of SSD storage. Raise `WORKSPACE_WORKER_CONCURRENCY`
together with `WORKSPACE_MEMORY_LIMIT` to run multiple builds. Peak memory
depends on the projects you build. `WORKSPACE_JOB_MAX_MEMORY_MIB` limits
memory per job and defaults to 2,048 MiB.
