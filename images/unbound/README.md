# Unbound 1.26.3

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/unbound
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/unbound`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Debian reference image. Uses the package and startup files in [base](base/Dockerfile).
The Linux amd64 build uses prewarm + deny. It protects `/usr/sbin/unbound`
through `/usr/local/bin/bci-entry`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

The supplied local zone answers www.example.test with 192.0.2.10. Tests query it with normal and verbose logging. Access is limited to loopback by default. External resolution and DNSSEC are outside this test.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build unbound
./bci verify unbound
IMAGE=bci-local/unbound:0.5.0 docker compose -f images/unbound/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
