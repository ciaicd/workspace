#!/usr/bin/env python3
"""Join CIAICD Team MCP with OAuth and expose it locally over MCP stdio."""

import argparse
import base64
import contextlib
import fcntl
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import webbrowser


SCOPE = "ciaicd:task-agent offline_access"
MAX_RESPONSE = 8 * 1024 * 1024


class BridgeError(Exception):
    pass


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


HTTP = build_opener(NoRedirects())


def origin(value):
    url = urlsplit(value)
    port = url.port
    local = url.hostname in {"localhost", "127.0.0.1", "::1"}
    if (url.scheme != "https" and not (url.scheme == "http" and local)
            or not url.hostname or url.username is not None or url.password is not None or url.fragment):
        raise BridgeError("Use a public HTTPS Team MCP URL or loopback HTTP for local testing.")
    return url.scheme, url.hostname, port or (443 if url.scheme == "https" else 80)


def same_origin(resource, value):
    if not isinstance(value, str) or origin(resource) != origin(value):
        raise BridgeError("Workspace OAuth metadata did not use the Team MCP origin.")
    return value


def http_json(url, *, data=None, form=False, headers=None, status=200):
    headers = {"Accept": "application/json", **(headers or {})}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded" if form else "application/json"
        data = (urlencode(data) if form else json.dumps(data)).encode()
    with HTTP.open(Request(url, data=data, headers=headers), timeout=95) as response:
        if response.status == 202:
            return None
        if response.status != status:
            raise BridgeError(f"Workspace returned unexpected HTTP status {response.status}.")
        body = response.read(MAX_RESPONSE + 1)
    if len(body) > MAX_RESPONSE:
        raise BridgeError("Workspace exceeded the MCP response size limit.")
    value = json.loads(body)
    if not isinstance(value, dict):
        raise BridgeError("Workspace returned an invalid JSON object.")
    return value


def oauth_endpoints(resource):
    try:
        with HTTP.open(Request(resource), timeout=15):
            pass
    except HTTPError as error:
        if error.code == 401:
            match = re.search(r'\bresource_metadata="([^"]+)"', error.headers.get("WWW-Authenticate", ""))
            if match:
                metadata = http_json(same_origin(resource, match[1]))
                servers = metadata.get("authorization_servers", [])
                if metadata.get("resource") != resource or len(servers) != 1:
                    raise BridgeError("Workspace advertised a different MCP resource or an ambiguous issuer.")
                issuer = urlsplit(same_origin(resource, servers[0]))
                discovery = issuer._replace(path="/.well-known/oauth-authorization-server" + issuer.path)
                endpoints = http_json(discovery.geturl())
                if endpoints.get("issuer") != issuer.geturl():
                    raise BridgeError("Workspace OAuth discovery returned an unexpected issuer.")
                return {key: same_origin(resource, endpoints.get(key))
                        for key in ("issuer", "registration_endpoint", "authorization_endpoint", "token_endpoint")}
    raise BridgeError("Use the Team MCP URL from the project invitation. The owner MCP uses a different sign-in.")


def credentials_file(resource):
    key = hashlib.sha256(resource.encode()).hexdigest()[:20]
    return Path.home() / ".config" / "ciaicd" / f"team-{key}.json"


@contextlib.contextmanager
def private_file(path, flags):
    fd = os.open(path, flags | os.O_NOFOLLOW, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise BridgeError("The local credentials and lock files must be owned by you and use mode 0600.")
        with os.fdopen(fd, "r") as stream:
            fd = None
            yield stream
    finally:
        if fd is not None:
            os.close(fd)


@contextlib.contextmanager
def locked(path):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with private_file(path.with_suffix(path.suffix + ".lock"), os.O_RDONLY | os.O_CREAT) as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def save(path, grant):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            json.dump(grant, stream)
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def accept_grant(response, existing):
    if (not response.get("access_token") or response.get("token_type", "").lower() != "bearer"
            or set(response.get("scope", "").split()) != set(SCOPE.split())
            or type(response.get("expires_in")) is not int or response["expires_in"] <= 0):
        raise BridgeError("Workspace did not return a scoped, expiring Team MCP credential.")
    refresh = response.get("refresh_token") or existing.get("refresh_token")
    if not refresh:
        raise BridgeError("Workspace did not issue a refresh credential. Check the Team MCP version and OAuth metadata.")
    return {**existing, "access_token": response["access_token"], "refresh_token": refresh,
            "expires_at": time.time() + response["expires_in"]}


def sign_in(resource, path, *, open_browser):
    endpoints = oauth_endpoints(resource)
    expected_state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    outcome = {}

    class Callback(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            received = urlsplit(self.path)
            query = parse_qs(received.query)
            if received.path != "/ciaicd-callback" or query.get("state") != [expected_state]:
                self.send_error(400, "This response does not belong to this sign-in.")
                return
            if query.get("iss") != [endpoints["issuer"]] or len(query.get("code", [])) != 1 or "error" in query:
                outcome["failed"] = True
            else:
                outcome["code"] = query["code"][0]
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b"Workspace sign-in returned. Check the terminal to continue.\n")

    with HTTPServer(("127.0.0.1", 0), Callback) as callback:
        redirect = f"http://127.0.0.1:{callback.server_port}/ciaicd-callback"
        registered = http_json(endpoints["registration_endpoint"], status=201, data={
            "client_name": "CIAICD DeepSeek Harness", "redirect_uris": [redirect],
            "token_endpoint_auth_method": "none", "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"], "scope": SCOPE,
        })
        client = registered["client_id"]
        authorization = endpoints["authorization_endpoint"] + "?" + urlencode({
            "client_id": client, "redirect_uri": redirect, "response_type": "code", "state": expected_state,
            "resource": resource, "scope": SCOPE, "code_challenge": challenge, "code_challenge_method": "S256",
        })
        print(f"Open this Workspace sign-in URL in your browser:\n{authorization}", file=sys.stderr, flush=True)
        if open_browser:
            webbrowser.open(authorization)
        deadline = time.monotonic() + 180
        callback.timeout = 1
        while not outcome and time.monotonic() < deadline:
            callback.handle_request()
    if not outcome.get("code"):
        raise BridgeError("Workspace sign-in did not finish. Run login again and enter the current join code.")
    endpoint = endpoints["token_endpoint"]
    grant = http_json(endpoint, form=True, data={
        "client_id": client, "redirect_uri": redirect, "grant_type": "authorization_code",
        "code": outcome["code"], "code_verifier": verifier, "resource": resource,
    })
    received = accept_grant(grant, {"resource": resource, "client_id": client, "token_endpoint": endpoint})
    with locked(path):
        save(path, received)
    print("Workspace Team MCP sign-in completed.", file=sys.stderr)


def access_token(resource, path, *, rejected=None, force_refresh=False):
    with locked(path):
        try:
            with private_file(path, os.O_RDONLY) as stream:
                current = json.load(stream)
        except FileNotFoundError as error:
            raise BridgeError("Sign in using the CIAICD bridge login command before connecting Harness.") from error
        if current.get("resource") != resource:
            raise BridgeError("This login belongs to a different Team MCP URL.")
        endpoint = same_origin(resource, current.get("token_endpoint"))
        if (not force_refresh and current["expires_at"] > time.time() + 30
                and current["access_token"] != rejected):
            return current["access_token"]
        try:
            response = http_json(endpoint, form=True, data={"client_id": current["client_id"],
                "grant_type": "refresh_token", "refresh_token": current["refresh_token"], "resource": resource})
        except HTTPError as error:
            if error.code in {400, 401, 403}:
                raise BridgeError("Workspace sign-in expired or was revoked. Run the bridge login command again.") from error
            raise
        current = accept_grant(response, current)
        save(path, current)
        return current["access_token"]


def mcp_request(resource, path, message, version=None):
    token = access_token(resource, path)
    headers = {"Authorization": "Bearer " + token, "Accept": "application/json, text/event-stream"}
    if version:
        headers["MCP-Protocol-Version"] = version
    try:
        return http_json(resource, data=message, headers=headers)
    except HTTPError as error:
        if error.code != 401:
            raise
    headers["Authorization"] = "Bearer " + access_token(resource, path, rejected=token)
    try:
        return http_json(resource, data=message, headers=headers)
    except HTTPError as error:
        if error.code == 401:
            raise BridgeError("Workspace rejected the renewed Team credential. Run the bridge login command again.") from error
        raise


def check(resource, path, *, force_refresh):
    if force_refresh:
        access_token(resource, path, force_refresh=True)
    hello = mcp_request(resource, path, {
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-11-25", "capabilities": {},
                   "clientInfo": {"name": "CIAICD bridge check", "version": "1"}},
    })
    version = (hello or {}).get("result", {}).get("protocolVersion")
    if not version:
        raise BridgeError("Workspace did not initialize a Team MCP session.")
    mcp_request(resource, path, {"jsonrpc": "2.0", "method": "notifications/initialized"}, version)
    reply = mcp_request(resource, path, {
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "task_agent_identity", "arguments": {}},
    }, version)
    result = (reply or {}).get("result", {})
    identity = result.get("structuredContent", {})
    installation = identity.get("scope") == "installation" and bool(identity.get("team_agent_id"))
    if result.get("isError") or not (installation or identity.get("agent_id") and identity.get("project")):
        raise BridgeError("Workspace did not return a Team agent identity. Run the bridge login command again.")
    summary = {key: identity[key] for key in ("agent_id", "name", "role", "presence_session_id") if key in identity}
    project = identity.get("project")
    summary["project"] = {key: project[key] for key in ("id", "name") if key in project} if isinstance(project, dict) else None
    if installation:
        summary.update(scope="installation", team_agent_id=identity["team_agent_id"])
        if project is None:
            summary["next_call"] = {"name": "task_agent_projects", "arguments": {}}
    print(json.dumps(summary, ensure_ascii=False))


def harness_patch(resource, path):
    print(json.dumps([{"insert": [{
        "id": "ciaicd-team-oauth",
        "name": "@deepseek-ai/dsh-mcp-client",
        "config": {
            "serverName": "ciaicd-team-oauth",
            "transport": "stdio",
            "command": str(Path(sys.executable).absolute()),
            "args": [str(Path(__file__).resolve()), "serve", resource,
                     "--credentials", str(path.absolute())],
        },
    }]}], indent=2))


def serve(resource, path):
    version = None
    for line in sys.stdin.buffer:
        message = None
        try:
            message = json.loads(line)
            if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
                raise BridgeError("Expected a JSON-RPC 2.0 object from Harness.")
            reply = mcp_request(resource, path, message, version)
            if reply is not None and message.get("method") == "initialize":
                version = reply.get("result", {}).get("protocolVersion")
        except (BridgeError, HTTPError, URLError, OSError, ValueError, KeyError) as error:
            if not isinstance(message, dict) or "id" not in message:
                continue
            detail = str(error) if isinstance(error, BridgeError) else "CIAICD Team MCP request failed. Check the URL and sign-in."
            reply = {"jsonrpc": "2.0", "id": message["id"], "error": {"code": -32603, "message": detail}}
        if reply is not None:
            print(json.dumps(reply, separators=(",", ":")), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("login", "check", "harness-patch", "serve"))
    parser.add_argument("url", help="Team MCP URL copied from the Workspace project invitation")
    parser.add_argument("--credentials", type=Path, help="Use a separate local credential file for another project on the same origin")
    parser.add_argument("--no-browser", action="store_true", help="Print the sign-in URL without opening a browser")
    parser.add_argument("--refresh", action="store_true", help="With check, renew the credential before checking identity")
    args = parser.parse_args()
    if args.refresh and args.command != "check":
        parser.error("--refresh requires the check command")
    try:
        origin(args.url)
        path = args.credentials.expanduser() if args.credentials else credentials_file(args.url)
        if args.command == "login":
            sign_in(args.url, path, open_browser=not args.no_browser)
        elif args.command == "check":
            check(args.url, path, force_refresh=args.refresh)
        elif args.command == "harness-patch":
            harness_patch(args.url, path)
        else:
            serve(args.url, path)
    except (BridgeError, HTTPError, URLError, OSError, ValueError, KeyError) as error:
        detail = str(error) if isinstance(error, BridgeError) else "Workspace sign-in failed. Check the Team MCP URL and network connection."
        print(detail, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
