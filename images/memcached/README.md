# Memcached 1.6.47

Use [the Compose example](compose.yaml) with IMAGE=bci-local/memcached:0.5.0.
Keep the upstream non-root user and port 11211. Tests cover default settings,
the argument override `-m 32 -t 2`, concurrent text-protocol writes, replace,
increment, reads, delete and expiration. Restart begins with an empty cache.
SASL and binary-protocol configurations are outside the tested scope.
