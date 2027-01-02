# MariaDB 11.4.14

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/mariadb
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/mariadb`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Based on the official `mariadb:11.4` image.
The Linux amd64 build uses prewarm + deny. It protects `/usr/sbin/mariadbd`
through `/usr/local/bin/docker-entrypoint.sh`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

Set MARIADB_ROOT_PASSWORD for a fresh /var/lib/mysql volume. The test creates a database, writes a row, reads it after restart and checks a max_connections override of 64. Galera clusters and upgrades are outside this test.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build mariadb
./bci verify mariadb
IMAGE=bci-local/mariadb:0.5.0 docker compose -f images/mariadb/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
