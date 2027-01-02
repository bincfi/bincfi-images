# HAProxy 3.2.31

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/haproxy
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/haproxy`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Based on the official `haproxy:3.2-trixie` image.
The Linux amd64 build uses prewarm + deny. It protects `/usr/local/sbin/haproxy`
through `/usr/local/bin/docker-entrypoint.sh`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

Mount an HAProxy configuration at `/usr/local/etc/haproxy/haproxy.cfg`. The upstream image has no default site. The tests serve two HTTP responses on port 8080 with two threads in master-worker mode. Hot reload and external backends are outside this test.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build haproxy
./bci verify haproxy
IMAGE=bci-local/haproxy:0.5.0 docker compose -f images/haproxy/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
