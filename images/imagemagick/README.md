# ImageMagick 7.1.1.43

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.

```sh
docker pull ghcr.io/bincfi/imagemagick
```

For the [Compose example](compose.yaml), set `IMAGE=ghcr.io/bincfi/imagemagick`
to use the published Linux amd64 build. See the [catalog](../../README.md)
for version and digest pinning.

Debian reference image. Uses the package and startup files in [base](base/Dockerfile).
The Linux amd64 build uses prewarm + deny. It protects `/usr/bin/magick`
through `/usr/local/bin/bci-entry`. Keep the supplied startup path. Initialization
scripts and other commands remain outside the protected server.

Pass ImageMagick arguments directly after the image name. The tests inspect a process waiting for PPM input and run separate one-shot dimension and resize checks. The waiting process is discarded after sampling. See prewarm.txt for the selected coders. External delegates are outside this test.

Build and compare on a disposable Docker host from the repository root.

```sh
./bci build imagemagick
./bci verify imagemagick
IMAGE=bci-local/imagemagick:0.5.0 docker compose -f images/imagemagick/compose.yaml up
```

The [Compose example](compose.yaml) publishes no host ports.
See the [compatibility contract](../../docs/compatibility.md),
[prewarm list](prewarm.txt) and [source guide](distribution/README.md).
