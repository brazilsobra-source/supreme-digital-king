# TODO: PyWebView native app mode (Supreme Digital King)

- [ ] Install `pywebview` into the project venv
- [ ] Update `supreme-dashboard.service` to run `launch_app.py` (native window) instead of `dashboard/server.py`
- [ ] Reload systemd and enable service
- [ ] Stop any running instances that might conflict on port 8765
- [ ] Smoke test:
  - [ ] `curl -s http://127.0.0.1:8765/health`
  - [ ] Launch `python launch_app.py` manually
  - [ ] Confirm single native window opens and `/ws` works

