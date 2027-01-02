# Redis 7.2.17

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.
Redis is a registered trademark of Redis Ltd. Any rights therein are
reserved to Redis Ltd.

```sh
docker pull ghcr.io/bincfi/redis
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/redis`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

The release profile uses the official Redis 7.2 Bookworm image pinned by
digest. For a local build, set
`IMAGE=bci-local/redis:7.2.17-bincfi0.5.0`. Keep the upstream entrypoint,
port 6379 and /data mount. The example uses a separate redis72-data volume.
Do not point Redis 7.2 at a volume written by 7.4. This profile targets
existing 7.2 deployments and fresh installations.

Both profiles check the service UID, SET, GET, increments, transactions,
Lua, SAVE, snapshot ownership and restart with persisted data. The custom
case passes `--appendonly yes --appendfsync always` and checks the setting.
Clustering, replication, custom modules and arbitrary UID overrides require
separate testing.

The final image includes [notices](distribution/notices/README.md) for Redis,
its bundled libraries and the instrumentation under /usr/share/doc/bincfi-images.
See the [source inventory](distribution/sources.tsv) and
[rebuild guide](distribution/README.md). To assemble the source bundle from
the reviewed recipe commit, run

```sh
mkdir -p build
python3 -m lib.sources redis build/source-cache build/redis-sources.tar
```

## Test Redis 7.4.12 separately

```sh
./bci build redis --upstream-tag 7.4.12-bookworm
./bci verify redis
```

This selects the original 7.4.12 digest and uses
`bci-local/redis:7.4.12-bincfi0.5.0`. It replaces the last local Redis report.
Use a separate test volume. All overrides are ineligible for archive upload
and GHCR publication. See the [Redis license matrix](https://redis.io/legal/licenses/)
for the differences between 7.2 and 7.4.
