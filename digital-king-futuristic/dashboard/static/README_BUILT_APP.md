This directory contains the built React/Vite output used by FastAPI `dashboard/server.py`.

- `dashboard/server.py` serves `GET /` from `dashboard/static/index.html`
- Assets are expected under `/assets/*` (mounted from this folder)

If you rebuild the frontend, ensure you copy Vite `dist/` contents here:
- dashboard/static/index.html
- dashboard/static/assets/*

