#!/bin/sh
# Select a published image for the Docker server, including remote contexts.
set -eu

case "${1-}" in
  "") ;;
  --init)
    if [ -f .env ] && grep -Eq '^[[:space:]]*(export[[:space:]]+)?WORKSPACE_IMAGE[[:space:]]*=' .env; then
      echo 'Keeping the existing WORKSPACE_IMAGE in .env. Check the effective image with docker compose config --images.' >&2
      exit 0
    fi ;;
  *) echo "Usage: sh workspace-image.sh [--init]" >&2; exit 2 ;;
esac

image=${WORKSPACE_IMAGE:-}
if [ -z "$image" ]; then
  platform=$(docker version --format '{{.Server.Os}}/{{.Server.Arch}}')
  case "$platform" in
    linux/arm64|linux/aarch64|linux/amd64|linux/x86_64) image=ciaicd/workspace:1.0.0 ;;
    *) echo "Unsupported Docker server platform: $platform. Set WORKSPACE_IMAGE explicitly." >&2; exit 1 ;;
  esac
fi

if [ "${1-}" = --init ]; then
  case "$image" in
    *[!a-zA-Z0-9_./:@-]*) echo 'Invalid image reference. Check WORKSPACE_IMAGE.' >&2; exit 1 ;;
  esac
  umask 077
  # A leading newline also separates the pin from an unterminated final line.
  printf '\nWORKSPACE_IMAGE=%s\n' "$image" >> .env
  echo "Pinned $image in .env." >&2
else
  printf '%s\n' "$image"
fi
