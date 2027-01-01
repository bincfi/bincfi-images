# Security

This is a research prototype. Read the [binCFI limitations](https://github.com/bincfi/binCFI/blob/main/SECURITY.md).
Report security issues privately to the project maintainer via the contact in
that policy. Do not include private data or credentials in public issues or builds.

The protection boundary is the launched server and its verified workers.
Entrypoint initialization, arbitrary command overrides, helpers and health
checks can execute outside binCFI. The original files remain available.
Use disposable data and isolated test networks.
