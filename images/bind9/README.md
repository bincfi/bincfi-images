# BIND 9 9.20.30

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/bind9
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/bind9`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Debian reference image. Uses the package and startup files in [base](base/Dockerfile).
The Linux amd64 build uses prewarm + deny. It protects `/usr/sbin/named`
through `/usr/local/bin/bci-entry`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

An authoritative example.test zone answers www.example.test with 192.0.2.10. Tests query the zone with one and two worker threads. Supply your own named.conf and zone data for a real domain. Recursion and the remote control channel are off.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build bind9
./bci verify bind9
IMAGE=bci-local/bind9:0.5.0 docker compose -f images/bind9/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
