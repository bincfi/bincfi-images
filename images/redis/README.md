# Redis 7.4.12

Use [the Compose example](compose.yaml) with IMAGE=bci-local/redis:0.5.0.
Keep the official entrypoint, port 6379 and named volume at /data. Tests
cover startup under the service UID, SET, GET, increments, transactions,
Lua, SAVE, snapshot ownership and restart with persisted data. The custom
case passes `--appendonly yes --appendfsync always` and checks the setting.
Clustering, replication, custom modules and arbitrary UID overrides require
separate testing.

## Distribution status

Local comparison and inventory generation are enabled. Image publication
and uploading the image archive are disabled. Redis 7.4.12 uses the
[RSALv2 or SSPLv1 licensing model](https://redis.io/legal/licenses/).
Review the [exact release terms](https://github.com/redis/redis/blob/7.4.12/LICENSE.txt)
and the terms for distributing the instrumented server before enabling it.
