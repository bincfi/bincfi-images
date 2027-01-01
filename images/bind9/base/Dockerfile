# SPDX-License-Identifier: BSD-2-Clause
ARG BASE
FROM ${BASE}
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends bind9=1:9.20.30-1~deb13u1 && \
    rm -rf /var/lib/apt/lists/* && rm -f /etc/bind/rndc.key && \
    install -d -o bind -g bind /run/named
ENV BIND9_VERSION=9.20.30
COPY entry /usr/local/bin/bci-entry
COPY named.conf /etc/bind/named.conf
COPY db.example /etc/bind/db.example
EXPOSE 53
ENTRYPOINT ["/usr/local/bin/bci-entry"]
CMD ["/usr/sbin/named", "-g", "-u", "bind", "-n", "2", "-c", "/etc/bind/named.conf"]
