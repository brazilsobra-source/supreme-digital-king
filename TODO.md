# TODO: Fix Railway /health 404

- [ ] Update `railway.json` startCommand to run FastAPI via `uvicorn dashboard.server:app` using Railway-provided `$PORT`.
- [ ] Ensure Redis daemon start still happens before uvicorn.
- [ ] (Optional) Update Dockerfile CMD to match uvicorn + $PORT strategy if needed.
- [ ] Commit + push to create a new deployment.
- [ ] Verify by hitting `<PUBLIC_URL>/health` expecting HTTP 200.

