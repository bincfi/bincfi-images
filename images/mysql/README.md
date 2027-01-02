# MySQL 8.4.13.1

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/mysql
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/mysql`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Based on the official `mysql:8.4` image.
The Linux amd64 build uses prewarm + deny. It protects `/usr/sbin/mysqld`
through `/usr/local/bin/docker-entrypoint.sh`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

Set MYSQL_ROOT_PASSWORD for a fresh /var/lib/mysql volume. The test creates a database, writes a row, reads it after restart and checks a max_connections override of 64. Uses private build tools compiled against an older glibc. Replication and upgrades are outside this test.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build mysql
./bci verify mysql
IMAGE=bci-local/mysql:0.5.0 docker compose -f images/mysql/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
