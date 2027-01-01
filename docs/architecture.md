# How the build works

1. Resolve the glibc upstream image by digest and check its platform and
   application version. Resolve the selected stable binCFI wheel on PyPI and
   check its SHA-256 against PyPI and the reviewed pin for the default version.
   Extract the Docker assets and install those same wheel bytes in a tools stage.
2. For Debian reference profiles first build the unprotected comparison
   image from the pinned base and package recipe. Profiles with a reviewed
   manifest use the modules listed in prewarm.txt plus linked dependencies.
   For live discovery, run the upstream service with the custom fixture and restart it. Record
   executable shared objects observed before and after each workload. Include
   these in preparation alongside the server, its linked dependencies and
   explicit modules in prewarm.txt. A snapshot can miss short-lived modules.
3. Check the original entrypoint checksum. Keep its initialization, argument
   handling and user switching. Adapt the final server exec to invoke the
   binCFI loader with the original argv[0]. Keep other commands intact.
4. Start the final stage from the same upstream digest. Copy the adapted
   entrypoint, loader and prewarmed store. The runtime uses deny mode.
   It needs no service-specific daemon, toolkit or additional capabilities.
5. Compare fresh Compose projects using no external network, then remove
   those projects and their disposable volumes. The observer joins only the
   test container's network and PID namespaces. It uses SYS_PTRACE and
   DAC_OVERRIDE for cross-UID mapping inspection and KILL to signal NGINX.
   Keep these capabilities confined to isolated testing.

The observer checks every service process, including reloaded workers, for
the binCFI loader and exact stored server and libc paths. It rejects unexpected
file-backed executable mappings and checks upstream processes separately.
A separate launch of an unprepared executable through the loader must fail.
These checks sample workloads and do not prove full coverage.

The JSON report under build/SERVICE includes local image sizes in bytes,
effective UIDs, executable paths, elapsed time from Docker start to observed
TCP readiness (including observer startup), summed process RSS before and
after the workload, and a short sample of 30 single-connection requests.
Shared pages can count multiple times. Compare like hosts and use a dedicated
benchmark for performance claims.
