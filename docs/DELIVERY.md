# Deploy an approved release

Choose a successful CI version, destination and component in Workspace. Check the source revision, artifact digest and environment, then request Deploy. Obtain the independent approval required by policy. A successful delivery job records a decision. Confirm activation separately on the destination.

## Target process

Run one supervised ciaicd-delivery per project, environment and component with a private state directory. Use an operator-controlled HTTPS origin and a project reader token in a separate file with mode 0600. The destination must be trusted. Keep credentials, policy and deployment templates outside project checkouts.

Example for a static site

    bin/linux-arm64/ciaicd-delivery --url "$WORKSPACE_URL" --project "$PROJECT_ID" --environment "$ENV_ID" --component site --directory "$SITE_DIR" --token-file "$READER_FILE"

Use --once to reconcile once. The default loop checks every 30 seconds. Serve index.html read-only on a separate origin without management cookies or server-side script execution. Verify the Activated event and the HTTP response after the job exits.

## Container targets

Declare a single-line artifact containing the complete image reference pinned by SHA-256. Maintain an operator-approved file of allowed references, one per line. Keep the previous digest available for rollback. Use a private state directory for each target. Add the matching options to the command above.

* Compose uses a dedicated Docker context and a trusted single-service template with RELEASE_IMAGE and a health check.

      --target compose --context "$DOCKER_TARGET" --release "$NAME" --allow "$PINS" --template "$COMPOSE_FILE"

* Helm uses a scoped Kubernetes context and an existing namespace. Use a compatible Helm CLI with upgrade --atomic and a trusted chart accepting image.

      --target helm --context "$KUBE_CONTEXT" --namespace "$NAMESPACE" --release "$NAME" --allow "$PINS" --template "$CHART"

To roll back, select the previous successful CI version and obtain approval again. Check readiness and the live digest. After timeouts, inspect the destination directly. Reconciliation skips identical artifacts and does not repair out-of-band changes.
