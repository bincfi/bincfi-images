# SPDX-License-Identifier: BSD-2-Clause
ARG BASE
FROM ${BASE}
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends squid=6.13-2+deb13u4 && rm -rf /var/lib/apt/lists/* && rm -f /etc/ssl/private/ssl-cert-snakeoil.key
ENV SQUID_VERSION=6.13
COPY entry /usr/local/bin/bci-entry
COPY squid.conf /etc/squid/squid.conf
EXPOSE 3128
ENTRYPOINT ["/usr/local/bin/bci-entry"]
CMD ["/usr/sbin/squid", "-N", "-f", "/etc/squid/squid.conf"]
