# Valkey 9.1.5

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/valkey
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/valkey`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

For a local build, set IMAGE=bci-local/valkey:0.5.0.
Keep the official entrypoint, port 6379 and named volume at /data. Tests
cover startup under the service UID, SET, GET, increments, transactions,
Lua, SAVE, snapshot ownership and restart with persisted data. The custom
case passes `--appendonly yes --appendfsync always` and checks the setting.
Clustering, replication, custom modules and arbitrary UID overrides require
separate testing.

The final image includes [license notices](distribution/notices/README.md)
in /usr/share/doc/bincfi-images. See the [rebuild guide](distribution/README.md)
and [package sources](distribution/sources.tsv). To assemble the release
bundle from the reviewed recipe commit, run

```sh
mkdir -p build
python3 -m lib.sources valkey build/source-cache build/valkey-sources.tar
```
