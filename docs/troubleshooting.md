# Troubleshooting

* **Entrypoint changed**. Check the upstream digest and review initialization,
  privilege changes and final exec before updating the entry hash.
* **Denied during startup or a request**. Reproduce on the corresponding
  upstream image. Identify the required library, add the trusted absolute
  path to prewarm.txt and add a regression case. Rebuild and verify.
* **Cannot read process mappings**. Run on an isolated Linux amd64 host
  that permits the test observer's PID namespace and capabilities.
* **Volume or permission failure**. Compare the upstream user and mount
  ownership on a disposable copy. Preserve the official entrypoint.
* **Missing report**. Read the failed build or verification log. Run the
  build and verification again. Only passing comparisons produce a report.
