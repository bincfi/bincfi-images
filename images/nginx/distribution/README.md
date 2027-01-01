# Rebuild the NGINX 1.30.9 release

The source bundle includes the Debian and NGINX source packages under
packages/, the original Docker scripts in docker-nginx.tar.gz, the
binCFI tool and runtime sources in binCFI.tar.gz, and the image recipes
in bincfi-images.tar.gz. The files in notices/ cover the image changes.
The image retains the individual package notices and common license texts.

* packages.txt records the installed package, binary version, source package
  and source version. The version includes any Debian epoch.
* sources.tsv records each source package, version, SHA-256, byte size and
  original URL. Checksums come from the signed Debian trixie, trixie-security
  and nginx.org stable trixie source indexes.
* The Docker scripts are from nginx/docker-nginx commit
  0f97ccfcfb9b2c1947583e741d33ee2535953ffa. The binCFI sources are from
  bincfi/binCFI commit 961f5147c72a94ba83c7a69b3c4b6d18b0837a82.

Verify the archive against the published checksum before extracting it.
Inside the extracted directory, run `sha256sum -c SHA256SUMS`. To inspect
or change a package, use a Debian trixie amd64 build environment with
dpkg-dev, build-essential and the package's build dependencies. For example,
to unpack the glibc source and Debian patches and rebuild it, run

```sh
dpkg-source -x packages/glibc/*.dsc glibc-src
cd glibc-src
dpkg-buildpackage -b -uc -us
```

Use the same steps with packages/nginx for NGINX. Install the resulting
packages in your own upstream image before prewarming. The original
Dockerfile and entrypoint are in stable/debian in the Docker source tree.
Build the binCFI wheel from its source tree with `uv build --wheel` if
changing the tool. The standard recipe uses the checked PyPI 0.5.0 wheel.

For the pinned configuration extract bincfi-images.tar.gz and enter the
bincfi-images directory. Use a Linux amd64 Docker host with Compose v2,
Python 3.11+, Git and OpenSSL. Initialize a local Git revision for the
image labels if building from a source archive.

```sh
git init
git add .
git -c user.name=Builder -c user.email=builder@example.org commit -m rebuild
./bci build nginx
./bci verify nginx
```

For a modified upstream, set publish to false in catalog.toml, replace the
digest with your locally available image's repository digest, and update
the package versions, paths and entrypoint checksum if needed. For a changed
tool, adapt lib/toolkit.py to install your rebuilt wheel. The preparation
stage runs lib/prepare.py to adapt the entrypoint and invoke binCFI's
install-loader, prewarm and store verification. Rerun both commands above
to regenerate the loader and the instrumented copies. Build IDs, timestamps
and measurements can vary. Do not publish a modified image against this
release's source bundle.
