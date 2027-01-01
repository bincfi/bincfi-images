# Adding an image

1. Select a planned service, an upstream glibc tag and its Linux amd64
   digest. Review source distribution obligations and upstream notices.
2. Record the version, entrypoint path and SHA-256, canonical server path
   and port in catalog.toml. Start as experimental with publish disabled.
3. Add an images/SERVICE directory following the closest service. Review
   the launch logic and version extraction. Extend lib/prepare.py and
   lib/build.py for any differences. Keep the final stage based on upstream.
4. Add a Compose example, explicit prewarm paths, compatibility notes and
   a protocol test. Extend fixture setup and the observer's measurement
   request. Exercise default and custom configurations, user changes,
   persistence where applicable, restart and clean stop.
5. Update inventory tests and documentation. Run the fast checks, build
   and verify the service, then review its measurements and mappings.
   Treat publication as a separate decision.
