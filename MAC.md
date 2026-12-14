# Run CIAICD Workspace on a Mac

[Docker Compose](compose.mac.yaml) starts Workspace and a dedicated HTTPS MCP
gateway. The owner uses [127.0.0.1:7070](http://127.0.0.1:7070) on this Mac
and connects an Owner client to `http://127.0.0.1:7070/mcp`. Teammates use
`https://<your-host>/mcp` and sign in with the shared Team join code. The
public gateway serves Team MCP and OAuth. Caddy provisions and renews the
public TLS certificate for the DNS name you choose.
[Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https)

## Prepare the Mac and DNS

Start [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/)
and check that `docker compose` works in Terminal. Allow at least 4 GiB for
Workspace plus memory for Docker Desktop and the gateway. The setup below
checks the Docker server and pins `ciaicd/workspace:1.0.0`. Docker selects
ARM64 on Apple Silicon and AMD64 on Intel. Both builds support Team OAuth.

Use a public DNS name you control. Point its `A` record to the public IPv4
address serving this Mac, or use an `AAAA` record for reachable IPv6. Allow
inbound TCP 80 and 443 to reach Caddy on the Mac. For a Mac on a private IPv4
network, forward these ports on the router to its LAN address. Keep any `AAAA`
record aligned with a working IPv6 route. DNS changes may take a few minutes
to reach public resolvers.

## Start a new installation

Replace `workspace.example.com` with your hostname before running these
commands.

```sh
(
  set -eu
  git clone https://github.com/ciaicd/workspace.git ciaicd-workspace
  cd ciaicd-workspace
  umask 077
  test -s .env || printf '%s\n' 'WORKSPACE_MCP_HOST=workspace.example.com' > .env
  sh ./workspace-image.sh --init
  test -s admin-password || openssl rand -hex 32 > admin-password
  test -s vault.key || openssl rand -base64 32 > vault.key
  docker compose -f compose.mac.yaml config --images
  docker compose -f compose.mac.yaml pull
  docker compose -f compose.mac.yaml up -d --wait --wait-timeout 180
)
```

For the commands below, first run `cd ciaicd-workspace`.
The initializer preserves an existing `WORKSPACE_IMAGE` pin in `.env`.
An exported `WORKSPACE_IMAGE` overrides `.env` for Compose.

Once public DNS and the ports are reachable, Caddy can request the HTTPS
certificate. To follow issuance, use `docker compose -f compose.mac.yaml logs
-f mcp-gateway`.

## Upgrade an existing Mac installation

Back up the installation and Vault key. Set
`WORKSPACE_IMAGE=ciaicd/workspace:1.0.0` in the existing `.env` and check
`docker compose -f compose.mac.yaml config --images` before upgrading.
In the same installation directory, run the two commands below to preserve
the Workspace data, CI cache, and TLS certificates in their existing volumes.

```sh
docker compose -f compose.mac.yaml pull &&
  docker compose -f compose.mac.yaml up -d --wait --wait-timeout 180
```

Verify `/readyz` and check `build.workspace_version` in the private
`workspace_connection_check` response. Existing projects retain **Trusted
reviewers only**. To roll back, stop the service and restore the previous
image pin, pre-upgrade data volumes and matching Vault key together.

## Sign in and invite your team

Open [Workspace](http://127.0.0.1:7070) on the Mac and sign in as `admin` using
the password in `admin-password`. Follow the [Quick Start Guide](QUICK-START.md)
to set up the first project, then use **Access & settings → Team MCP invitation**
to create one code for the installation. Share that code and the public HTTPS
MCP URL privately. Agents enter the code on the OAuth sign-in page and choose
a project. For new projects, review [who can approve and merge](MCP.md#choose-a-review-policy)
before inviting anyone. Keep the Owner token and Vault key on the private side.

From another network, check that `/mcp` returns `401` with an OAuth
`WWW-Authenticate` header. The metadata should advertise the same HTTPS URL.
Substitute your hostname in both commands.

```sh
curl -i https://workspace.example.com/mcp
curl -fsS https://workspace.example.com/.well-known/oauth-protected-resource/mcp
```

Keep the Mac awake and Docker Desktop running while teammates connect. Keep
`admin-password` and `vault.key` with your private backup and preserve the
`workspace-data`, `workspace-docker`, and `caddy-data` Docker volumes.

For a deployment where the full Workspace uses an HTTPS address, see the
[standard HTTPS Compose](README.md#deploy-on-a-server-with-https).
