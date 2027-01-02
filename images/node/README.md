# Node.js 22.24.0

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/node
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/node`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Based on the official `node:22-bookworm-slim` image.
The Linux amd64 build uses prewarm + deny. It protects `/usr/local/bin/node`
through `/usr/local/bin/docker-entrypoint.sh`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

The build runs `bincfi jit --store /var/lib/bincfi enable /usr/local/bin/node v8`
before prewarming. This enables only V8 for the Node executable. Both protected
profiles check the opt-in record at startup and after restart.
binCFI does not check dynamically generated JIT code.

Launch through the upstream entrypoint using `node` or an option such as `-e`. The test runs a local HTTP and zlib workload as root and as the node user. Package manager launchers, native add-ons and arbitrary JavaScript projects need separate verification.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build node
./bci verify node
IMAGE=bci-local/node:0.5.0 docker compose -f images/node/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
