# Memcached 1.6.47 with binCFI 0.5.0

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.
Product names are trademarks of their respective owners and only identify
the original software.

This is a modified Linux amd64 distribution by the binCFI project.
The upstream image is memcached:1.6-trixie at `sha256:7556bda7586467eb8af585e31bb15d105885ca3aab93e4f60c05178e3ca733ea`.
We adapted the final server launch in /usr/local/bin/docker-entrypoint.sh
and rewrote copies of /usr/local/bin/memcached, the glibc dynamic loader and shared
libraries. See MODIFIED for the change date. The binCFI loader is at
/lib64/ld-bincfi64.so.2. See /var/lib/bincfi/meta for instrumented files.

The original components retain their licenses. See APPLICATION.txt for
Memcached and bundled dependency notices, docker.LICENSE for the Docker scripts,
runtime.LICENSE for the injected 0BSD runtime and binCFI.LICENSE for the
tools. The original package notices remain under /usr/share/doc/PACKAGE
and license texts under /usr/share/common-licenses. See libc6/copyright
for the GNU LGPL terms covering the loader and glibc. You may modify
and rebuild these libraries under their licenses. Repeat prewarming for
any changed libraries. See each license for warranty exclusions.

[Download the source and rebuild instructions](https://github.com/bincfi/bincfi-images/releases/tag/valkey-9.1.5-memcached-1.6.47-sources-bincfi0.5.0-r1).
This bundle applies only to the pinned versions.
