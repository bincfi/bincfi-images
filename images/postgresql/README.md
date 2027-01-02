# PostgreSQL 17.12

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.
Postgres, PostgreSQL and the Slonik Logo are trademarks or registered
trademarks of the PostgreSQL Community Association of Canada.

```sh
docker pull ghcr.io/bincfi/postgresql
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/postgresql`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Based on the official `postgres:17-bookworm` image.
The Linux amd64 build uses prewarm + deny. It protects `/usr/lib/postgresql/17/bin/postgres`
through `/usr/local/bin/docker-entrypoint.sh`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

Set POSTGRES_PASSWORD for a fresh data directory. PostgreSQL 17 uses /var/lib/postgresql/data. The test inserts a row and reads it after restart, also checking a max_connections override of 64. LLVM JIT, extensions and upgrades are outside this test.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build postgresql
./bci verify postgresql
IMAGE=bci-local/postgresql:0.5.0 docker compose -f images/postgresql/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
