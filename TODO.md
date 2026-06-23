# TODO - Only set up and fix (Digital King Dashboard)

- [x] Replace `digital-king-futuristic/dashboard/server.py` with updated WS payload (bio/tasks/throughput/encryption/cognition/quantum_unified) and ensure routes/static mounting work.

- [ ] Replace `digital-king-futuristic/dashboard/static/index.html` with updated UI.
- [ ] Fix WS URL in index.html to use the current dashboard port (no hardcoded 8765).
- [x] Smoke test prep: patched dashboard to be resilient to backend import issues.
- [x] Smoke test: dashboard `/` serves and `/api/command` works (WS should stream in browser).
