# Docker Containerization - TODO

- [x] Step 1: Verify existing `Dockerfile` matches repository layout (frontend build paths, python app entrypoint).
- [x] Step 2: Verify existing `docker-compose.yml` runs headless FastAPI + Redis and mounts config read-only.
- [x] Step 3: Improve `.dockerignore` if needed to avoid huge/unnecessary copies.
- [x] Step 4: Run `docker compose up --build`.
- [x] Step 5: Smoke test dashboard: `curl http://localhost:8765/health` and `curl http://localhost:8765/` (should return HTML).


