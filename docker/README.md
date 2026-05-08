Docker support is intentionally small:

- `Dockerfile` builds the Python API and worker image.
- `docker-compose.yml` starts API, worker, PostgreSQL, Redis, and Dozzle log viewer.
- Runtime settings are provided through environment variables with local-development defaults.

