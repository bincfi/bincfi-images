# Redis 7.4.12

Use [the Compose example](compose.yaml) with IMAGE=bci-local/redis:0.5.0.
Keep the official entrypoint, port 6379 and named volume at /data. Tests
cover startup under the service UID, SET, GET, increments, transactions,
Lua, SAVE, snapshot ownership and restart with persisted data. The custom
case passes `--appendonly yes --appendfsync always` and checks the setting.
Clustering, replication, custom modules and arbitrary UID overrides require
separate testing.
