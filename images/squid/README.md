# Squid 6.13

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/squid
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/squid`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Debian reference image. Uses the package and startup files in [base](base/Dockerfile).
The Linux amd64 build uses prewarm + deny. It protects `/usr/sbin/squid`
through `/usr/local/bin/bci-entry`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

The reference proxy allows only local clients and uses the built-in access logger. The test fetches from an isolated HTTP origin through Squid in normal and debug modes. External helpers and authentication are outside this test.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build squid
./bci verify squid
IMAGE=bci-local/squid:0.5.0 docker compose -f images/squid/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
