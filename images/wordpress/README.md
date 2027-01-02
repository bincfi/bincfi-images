# WordPress 7.2

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/wordpress
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/wordpress`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Based on the official `wordpress:php8.4-apache` image.
The Linux amd64 build uses prewarm + deny. It protects `/usr/sbin/apache2`
through `/usr/local/bin/apache2-foreground`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

Keep the upstream entrypoint and `apache2-foreground`. The test exercises the PHP setup page with a disposable document root, with and without APACHE_SERVER_NAME. Configure your database before exposing a site. Database installation, plugins and upgrades are outside this test.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build wordpress
./bci verify wordpress
IMAGE=bci-local/wordpress:0.5.0 docker compose -f images/wordpress/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
