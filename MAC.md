# Run CIAICD Workspace on a Mac

[Docker Compose](compose.mac.yaml) starts Workspace and an MCP gateway. The
owner uses [127.0.0.1:7070](http://127.0.0.1:7070) on this Mac. Teammates use
`https://<this-mac>.<tailnet>.ts.net/mcp` with a Workspace join code. Tailscale
Funnel provisions and renews the public HTTPS certificate. The gateway exposes
the team MCP and its OAuth endpoints. [Tailscale Funnel](https://tailscale.com/docs/features/tailscale-funnel)

## Start a new installation

Start [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/)
and connect [Tailscale for macOS](https://tailscale.com/docs/install/mac). Have
`docker compose` and `tailscale` available in Terminal. If the Tailscale CLI is
missing, enable CLI integration in Tailscale Settings. [Tailscale CLI](https://tailscale.com/docs/reference/tailscale-cli?tab=macos)

Allow at least 4 GiB for Workspace plus memory for the gateway and Docker
Desktop. Docker selects the ARM64 image on Apple Silicon and the AMD64 image
on Intel.

```sh
git clone https://github.com/ciaicd/workspace.git ciaicd-workspace
cd ciaicd-workspace
(
  set -eu
  umask 077
  if [ ! -s .env ]; then
    workspace_mcp_host=$(tailscale status --json | plutil -extract Self.DNSName raw -o - -)
    workspace_mcp_host=${workspace_mcp_host%.}
    case "$workspace_mcp_host" in
      *.ts.net) printf 'WORKSPACE_MCP_HOST=%s\n' "$workspace_mcp_host" > .env ;;
      *) printf '%s\n' 'Connect Tailscale and enable MagicDNS, then retry.' >&2; exit 1 ;;
    esac
  fi
  test -s admin-password || openssl rand -hex 32 > admin-password
  test -s vault.key || openssl rand -base64 32 > vault.key
  docker compose -f compose.mac.yaml pull
  docker compose -f compose.mac.yaml up -d --wait --wait-timeout 180
)
```

Run the following command after Compose reports the services ready. If
Tailscale asks you to enable Funnel or tailnet HTTPS, follow its approval link.
The output shows the HTTPS hostname. [Funnel command](https://tailscale.com/docs/reference/tailscale-cli/funnel)

```sh
tailscale funnel --bg http://127.0.0.1:8080
tailscale funnel status
```

## Sign in and invite your team

Open [Workspace](http://127.0.0.1:7070) on the Mac and sign in as `admin` using
the password in `admin-password`. Follow the [Quick Start Guide](QUICK-START.md)
to set up the first project and share a team join code and the HTTPS MCP URL.

Check the gateway from any network using the hostname that Funnel printed.
The first request should return `401` with an OAuth `WWW-Authenticate`
header. The metadata should advertise the same HTTPS MCP URL.

```sh
curl -i https://this-mac.example-tailnet.ts.net/mcp
curl -fsS https://this-mac.example-tailnet.ts.net/.well-known/oauth-protected-resource/mcp
```

The Mac must be awake with Docker Desktop, Workspace, and Tailscale running
for teammates to connect. Funnel runs in the background. To stop sharing, run
`tailscale funnel --https=443 off`. Keep the `admin-password` and `vault.key`
files with your private backup and preserve the `workspace-data` and
`workspace-docker` Docker volumes.

For a DNS name you control with inbound TCP 80 and 443, use the
[standard HTTPS Compose](README.md#deploy-on-a-server-with-https) to serve
Workspace with a Caddy-managed certificate.
