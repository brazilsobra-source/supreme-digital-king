# Tauri wrapper (Desktop)

This directory contains a minimal Tauri wrapper that loads the existing **Vite build output** from `dashboard/static` inside a Tauri WebView.

## How to run (dev)

1) Build frontend:

   ```bash
   cd dashboard/frontend
   npm install
   npm run build
   ```

   Then copy Vite output into `dashboard/static` (Tauri expects it):

   ```bash
   rm -rf ../../static || true
   mkdir -p ../../static
   cp -r dist/* ../../static/
   ```

2) Start Tauri:

   ```bash
   cd ../../tauri
   cargo run
   ```

## How to build (release)

```bash
cd ../../tauri
cargo build --release
```
