# SPDX-License-Identifier: BSD-2-Clause
ARG BASE
FROM ${BASE}
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends unbound=1.26.3-0+deb13u1 && rm -rf /var/lib/apt/lists/*
ENV UNBOUND_VERSION=1.26.3
COPY entry /usr/local/bin/bci-entry
COPY unbound.conf /etc/unbound/unbound.conf
EXPOSE 53
ENTRYPOINT ["/usr/local/bin/bci-entry"]
CMD ["/usr/sbin/unbound", "-d", "-p", "-c", "/etc/unbound/unbound.conf"]
