# Electron Wrapper (Supreme Digital King)

This wraps the existing dashboard into a desktop app.

## Run (dev)

```bash
cd digital-king-futuristic/electron-wrapper
npm install
npm start
```

## Build (.deb)

```bash
npm run build
```

## Notes

- The wrapper starts `dashboard/server.py` using `digital-king-futuristic/venv/bin/python3` if present.
- On window close, the Python process is stopped.
