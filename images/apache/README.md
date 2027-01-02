# Apache HTTP Server 2.4.72

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/apache
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/apache`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Based on the official `httpd:2.4-trixie` image.
The Linux amd64 build uses prewarm + deny. It protects `/usr/local/apache2/bin/httpd`
through `/usr/local/bin/httpd-foreground`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

Start through `httpd-foreground`. Both the default command and an extra `-D TESTING` flag serve the stock page. Calling the httpd binary directly bypasses the foreground script. Worker counts can vary.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build apache
./bci verify apache
IMAGE=bci-local/apache:0.5.0 docker compose -f images/apache/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
