# Compatibility contract

The target is an image-only substitution for the documented versions and
profiles. Each service page describes the cases under test. Keep the same
command, ports, user, volumes and environment for those cases. Compare the
exact upstream digest from the report. Keep a tested backup before changing
an existing deployment. Use a fresh volume or a copy when comparing engines.

The runner checks Docker user, entrypoint path, command, working directory,
declared ports and volumes, stop signal and health check. It compares effective
UIDs, exercises requests on first start and restart and expects a clean stop.
Upstream initialization runs before the server enters binCFI.

Only the named server or its canonical absolute path through the supplied
entrypoint is covered. Shell wrappers, alternate launchers, arbitrary users,
third-party modules, replacement entrypoints, externally supplied binaries,
musl, other architectures and custom security profiles are outside the
tested scope. Never mount over the loader, entrypoint or /var/lib/bincfi.
Unprepared libraries can cause a deny-mode failure. Review each new digest
and test the actual workload before adopting it.

## Cloud profiles

HAProxy needs a site configuration. Node runs an HTTP example. WordPress
covers setup before connecting a database. The three database profiles use
fresh volumes and confirm a row survives restart. Server worker counts can
change, so Apache, WordPress and PostgreSQL compare sets of effective UIDs
while checking every observed worker's mappings.

The six Debian reference builds are paired with the uninstrumented
recipes under each service's base directory. They have no upstream
image substitution guarantee. ImageMagick is a one-shot CLI. Its test
samples a process waiting for input and runs two independent conversions.
OpenSSH covers only the listening daemon and its protocol banner.
