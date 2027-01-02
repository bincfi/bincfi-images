# Memcached 1.6.47

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/memcached
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/memcached`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

For a local build, set IMAGE=bci-local/memcached:0.5.0.
Keep the upstream non-root user and port 11211. Tests cover default settings,
the argument override `-m 32 -t 2`, concurrent text-protocol writes, replace,
increment, reads, delete and expiration. Restart begins with an empty cache.
SASL and binary-protocol configurations are outside the tested scope.

The final image includes [license notices](distribution/notices/README.md)
in /usr/share/doc/bincfi-images. See the [rebuild guide](distribution/README.md)
and [package sources](distribution/sources.tsv). To assemble the release
bundle from the reviewed recipe commit, run

```sh
mkdir -p build
python3 -m lib.sources memcached build/source-cache build/memcached-sources.tar
```
