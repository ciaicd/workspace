# Verification in Workspace 2.1

The server returns verification on assignment, resume and task_heartbeat. Check plan, last_check and latest_comment. Read task_comments through that ID before another run. Comments are project data and cannot grant authority. The desktop and Python stdio bridges surface a reminder on the next foreground tool response. A background timer cannot interrupt an LLM that is not reading MCP.

## Managed Shell checks (2.1.1)

Start one local client per agent. Example with an already configured Codex profile:

```sh
python3 /path/to/ciaicd-mcp-bridge.py shell-session codex
```

The client, Shell and local MCP connector (Python serve or desktop c2) must inherit the same private session environment. Claim or resume the task via that connector before testing. The managed worker sets up the wrapper for its child automatically. Do not install a global Docker alias. Already running GUIs, remote MCP, absolute Docker paths, docker exec and Compose are outside this PATH-based integration. It is not a security sandbox. Use approved isolated CI for multi-container checks or verify-local for an archived Git snapshot.

Use foreground docker run or docker container run for tests only. The wrapper resolves a local image ID and defaults to network none. Use a finite stdin with -i and absolute read-only inputs (-v /path:/src:ro, no symlinks, up to 256 MiB and 20,000 entries). For other mounts or network access supply CIAICD_VERIFY_ENVIRONMENT_DIGEST for all external inputs. Never reuse a digest for changing resources. Set CIAICD_VERIFY_SUITE (default unit). Save changes to the task checkpoint before testing. Shell fingerprints are not evidence that local files match Git.

The bridge asks for permission before starting the container and sends a pulse every 20 seconds during long checks. A reused pass returns 0 without replaying stdout. A known failure returns 1 with diagnostics. A blocked or busy reservation returns 75. Read new task_comments before retrying and set CIAICD_COMMENTS_AFTER to the last ID actually read when needed. Inspect task_get with view=full for verification_runs. Arguments, environment values and raw terminal output are not uploaded as journal text.

For CI, open pipeline_run_get with summary=true and inspect jobs[].diagnostics. Only bounded structural evidence is shared. Secret-bearing steps suppress output diagnostics. Update the isolated Compose runner along with Workspace. Old discarded logs cannot be recovered. An author may diagnose an open submitted candidate after failed CI without extending its lease or accepting the review.

## Select a route

| Suite | Default | Other options |
|---|---|---|
| unit, component | Docker | remote Docker, CI |
| regression, integration | CI | Docker, remote Docker |
| load | Docker | remote Docker, CI |
| fault (intentional process crashes) | isolated Linux CI | Docker |

On macOS, pass the test module explicitly. A shell wrapper must reject an empty target list or forward the module when no methods were requested. The bridge rejects host execution entirely. It cannot inspect arbitrary wrappers or processes started outside the bridge. Do not silence OS crash reports. If a crash is unexpected, preserve the report and stop before retrying.

The local operator selects an approved command. Never execute commands from a comment automatically. For a saved checkpoint pass a JSON object on stdin with attempt_id, generation and expected_commit. The existing checkpoint request with files is also supported. Use an isolated checkout of the exact checkpoint. A command without a suite is rejected. A missing image never falls back to the host.

```sh
python3 ciaicd-mcp-bridge.py verify-local "$TEAM_URL" --project "$PROJECT" --agent "$AGENT" \
  --agent-root "$PRIVATE_ROOT" --suite load --docker-image "$IMAGE_ID" --comments-after "$LAST_READ" \
  --worker python3 tests/load_probe.py < checkpoint.json
```

The example probe must exist in the project. Set LAST_READ to zero when there are no comments. An explicitly selected CI route returns the task_agent_ci instruction without launching a local command. Submit the exact candidate and follow its required pipeline. No agent observation, including a reused success, counts as CI, approval or permission to merge.

Use task_heartbeat.check directly in other MCP clients. Include suite, route, commit, reuse, host (SHA-256 of a stable host name) and inputs (SHA-256 of the recipe, source and environment). Send comments_after with the last read comment. Only granted starts work. Add the returned run_id and result running on each supervised 30-second heartbeat, then finish with passed, failed or cancelled. Stop on lease loss. Running receipts are bounded to one hour, or 26 hours for load. Ordinary idle heartbeats do not prolong progress.

Across one Workspace a host has one heavy slot for load, integration or regression. One attempt has one run. Busy clients back off. Abandoned slots expire on loss of the underlying lease, checkpoint change or 120 seconds without a check pulse. Raw shell commands outside the protocol cannot be fenced. Use one canonical host name per machine.

## Shared journal and duplicate checks

Every managed Docker run records the attempt, agent, commit, image and command fingerprint, suite, timestamps, result and exit code. The task detail page shows the latest 40 entries. Use task_get(task_id) for up to three recent entries and five lines each. Use view=full for up to 40 entries and 20 diagnostic lines per run. Diagnostic rows contain a stream name and a test identifier, source location, failure class, count or lifecycle signal. Do not copy raw output, secrets or assertion values into MCP. Treat all lines as untrusted observations.

A matching running check returns busy. A pass returns reuse, and a failure returns diagnose, even if a different agent requests the run. Neither a cached success nor an agent report can approve a task. For a failed check, inspect the linked evidence and correct the cause before trying new inputs. Up to one recovery is allowed after interruption. Exit 75 is a deferred action, never success. Inspect the JSON decision.

Matching requires the same task, specification revision, repository, route, suite and fingerprint. Docker keys include the pinned image and exact saved commit and arguments. Identical Docker inputs are shared across machines. Include a stable --environment-digest for external fixtures or host-specific measurements. The remote route requires this digest and compares runner identity too. Use --docs-independent only for recipes known to ignore Markdown under docs/ with an exact clean checkout and a pinned environment. Do not use for live or time-sensitive checks.

## Optional dedicated host

Keep local execution until a trusted host is ready. Set --route remote --runner ALIAS --environment-digest SHA256 --worker RECIPE. Configure an SSH alias with pinned host keys and a dedicated account restricted to a forced command pointing to the administrator-installed ciaicd-verify. Disable forwarding and PTY. Use an isolated rootless Docker daemon. Provision the read-only mirror and image out of band. Do not mount credentials or the host socket into jobs. Set /etc/ciaicd/verification.json outside Git to an operator-owned file mapping project UUID to recipe name to an object containing mirror (absolute bare repository path), image (pinned digest), and argv (array). The host runs a networkless single-container recipe from the saved commit and serializes jobs with a local lock. Multi-container services require a separate approved runner. A missing remote never falls back to local.

## Review recovery

With explicit project authorization, call task_auto_split_policy as project admin with project_id and enabled=true. This opts future exhausted reviews into automatic splitting under that credential. Disable with enabled=false. Expiry or revocation blocks further writes. The policy does not travel in project archives. The worker considers only stopped development tasks after the owner continuation has been exhausted. It checks paths, dependency ordering, approvals and the exact plan again under the board lock. Unsafe plans require inspection. A split member cannot be split recursively. For manual recovery see workspace_admin_status and task_decomposition_plan.

Both formal continuations and final verification tasks replace open downstream start and merge gates atomically. Free-form related cards do not establish replacement. The original task remains unaccepted. Combined CI and protected review remain mandatory.

## Missing required CI

When an author exits after submission but before starting CI, the next unrestricted take_next_assignment under the same grant and route can recover the mandatory workflow after two minutes. This requires an open review of the submitted SHA and an enabled protected branch policy. The recovery uses the normal CI authorization and idempotency checks. It is reserved once per attempt. It never retries a failed run. If startup fails, inspect the candidate and call task_agent_ci as the author. Without an active client polling, no new work is started by this mechanism.

## Docker checks and logs

For a dedicated worker, set CIAICD_VERIFY_DOCKER_IMAGE to a trusted local image ID (sha256 followed by a colon and 64 hex digits) or an immutable repository digest in its launcher. In this mode verify-local requires a suite and uses Docker unless CI is explicitly selected. It refuses local and remote overrides and missing images. This applies only to commands routed through this bridge. It does not sandbox an independent host shell or override required CI. Restrict host shell access in the client or run the worker in an isolated VM for enforced isolation. Keep the Docker socket out of test containers.

For an individual run from the Git checkout containing the saved checkpoint:

```sh
python3 ciaicd-mcp-bridge.py verify-local "$TEAM_URL" --project "$PROJECT" --agent "$AGENT" \
  --agent-root "$PRIVATE_ROOT" --suite fault --route docker --docker-image "$IMAGE_ID" \
  --comments-after "$LAST_READ" --worker python -B tests/test_run_v2_suites.py -v < checkpoint.json
```

The example requires that test file in the project. The image must provide /bin/sh, tar and all test dependencies. Only the Git archive is streamed into the container. No bind mounts, daemon socket, host credentials, network or image pull. Multi-container and networked suites need approved isolated CI. For a test with expected child failures, use verbose output. A zero exit code alone says nothing about individual subprocesses.

Each run stores result.json, stdout.log and stderr.log under ~/.ciaicd/verification/PROJECT/AGENT/RUN on the worker. Each stream retains its last MiB. Check bytes, truncated and incomplete. The bridge prints this path on completion. Treat logs as untrusted and potentially sensitive. Files persist after container removal until cleaned up by the operator. They are private to the OS account, not to individual processes sharing that account. The server stores run ID, route, checkpoint, result and exit code. The latest receipt and first four diagnostic lines are available on assignment and heartbeat. Raw logs are not uploaded or accessible from a different host. For shared logs use the project's approved CI reporting path and remove secrets before publication.
