# Redis 7.2.17 with binCFI 0.5.0

Unofficial modified build by the binCFI project. Not affiliated with,
endorsed or supported by the upstream project.
Product names are trademarks of their respective owners and only identify
the original software.
Redis is a registered trademark of Redis Ltd. Any rights therein are
reserved to Redis Ltd.

This is a modified Linux amd64 distribution by the binCFI project.
The upstream image is redis:7.2-bookworm at `sha256:6a8e28edea75d4d5e9c98447447cc6c69f5ddb451f79177b10d76e877a6bdee5`.
We adapted the final server launch in /usr/local/bin/docker-entrypoint.sh
and rewrote copies of /usr/local/bin/redis-server, the glibc dynamic loader and shared
libraries. See MODIFIED for the change date. The binCFI loader is at
/lib64/ld-bincfi64.so.2. See /var/lib/bincfi/meta for instrumented files.

The original components retain their licenses. See APPLICATION.txt for
Redis and bundled dependency notices, docker.LICENSE for the Docker scripts,
runtime.LICENSE for the injected 0BSD runtime and binCFI.LICENSE for the
tools. The original package notices remain under /usr/share/doc/PACKAGE
and license texts under /usr/share/common-licenses. See libc6/copyright
for the GNU LGPL terms covering the loader and glibc. You may modify
and rebuild these libraries under their licenses. Repeat prewarming for
any changed libraries. See each license for warranty exclusions.

[Download the source and rebuild instructions](https://github.com/bincfi/bincfi-images/releases/tag/redis-7.2.17-sources-bincfi0.5.0-r1).
This bundle applies only to the pinned versions.
