# SPDX-License-Identifier: BSD-2-Clause
ARG BASE
FROM ${BASE}
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends openssh-server=1:10.0p1-7+deb13u4 && rm -rf /var/lib/apt/lists/* && rm -f /etc/ssh/ssh_host_*
ENV SSH_VERSION=10.0p1
COPY entry /usr/local/bin/bci-entry
EXPOSE 22
ENTRYPOINT ["/usr/local/bin/bci-entry"]
CMD ["/usr/sbin/sshd", "-D", "-e", "-o", "PasswordAuthentication=no", "-o", "KbdInteractiveAuthentication=no", "-o", "PermitRootLogin=no"]
