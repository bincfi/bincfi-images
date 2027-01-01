# Rebuild Memcached 1.6.47 with binCFI 0.5.0

Download memcached-sources.tar and SHA256SUMS from the linked source release.
Check its SHA-256 before extracting, then run `sha256sum -c SHA256SUMS`
inside memcached-sources. The package list gives installed name, version, source
package and source version. The source inventory lists source package,
version, SHA-256, bytes and URL from the signed Debian trixie and security
source indexes. All Debian source components are under packages/.
Original software and tooling are in memcached.tar.gz, docker-memcached.tar.gz,
binCFI.tar.gz and bincfi-images.tar.gz. See notices/ for licenses and changes.

Use 1/debian/Dockerfile from the upstream Docker archive at commit
f9769c6cc111e289fc5d504c308749a883f58866 for the service build and installation
steps. The original Memcached source is in memcached.tar.gz. To rebuild a Debian
package on trixie amd64, install dpkg-dev, build-essential and its build
dependencies, then unpack its .dsc file with dpkg-source. For example,

```sh
dpkg-source -x packages/glibc/*.dsc glibc-src
(cd glibc-src && dpkg-buildpackage -b -uc -us)
```

Install changed packages in your derivative base before instrumenting.
To modify the rewrite tool, extract binCFI.tar.gz, run `uv build --wheel`
in its source tree and adapt lib/toolkit.py to install your new wheel.
For the pinned build use the published wheel and extract bincfi-images.tar.gz.
Run these commands from the extracted bincfi-images tree on Linux amd64
with Python 3.11+, Git, OpenSSL and Docker Compose v2.

```sh
git init
git add .
git -c user.name=Builder -c user.email=builder@example.org commit -m rebuild
./bci build memcached
./bci verify memcached
```

For a modified upstream keep publish disabled, update the base digest and
version in catalog.toml, review entrypoint changes and update the hash as
needed. Run the two bci commands again. The build stage regenerates the
instrumented loader and prewarmed store using lib/prepare.py. Rebuilding
can change measurements, labels and timestamps.
