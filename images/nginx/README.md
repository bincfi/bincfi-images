# NGINX 1.30.9

Use [the Compose example](compose.yaml) with IMAGE=bci-local/nginx:0.5.0.
Keep the official entrypoint and foreground command. Port 80 serves the
default site. Tests cover static files, ranges, conditional requests,
worker replacement on HUP, startup templates with environment substitution,
TLS on fixture port 8443 and reverse proxying to a local endpoint. The TLS
fixture uses a temporary self-signed certificate. Extra dynamic modules
and custom worker users require separate testing.
