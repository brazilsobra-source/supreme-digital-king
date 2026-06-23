# Supreme Digital King 2.0 - Futuristic Edition

Production-safe local assistant scaffold with a live dashboard, SSE/WebSocket
event streams, quota/key cycling, local/cloud hybrid brain, sandbox simulation,
voice command facade, mock voice profiling, and 15 defensive god units.

Network, social posting, system mutation, Docker sandboxing, and microphone
capture are controlled by `config.yaml` safety flags and are disabled unless
explicitly enabled.

## Run

```bash
cd digital-king-futuristic
bash install.sh
python beb_main.py --check
python beb_main.py
```

Open:

- <http://127.0.0.1:8765/>

Useful endpoints:

- `GET /health`
- `GET /status`
- `GET /events`
- `WS /ws` when running the FastAPI dashboard entrypoint
- `POST /api/command` with JSON: `{"prompt":"system health check"}`

## 🚀 প্রোডাকশনে চালানো (Production)

নির্দেশনার জন্য [DEPLOYMENT.md](./DEPLOYMENT.md) দেখুন।

Quick smoke test without background unit loops:

```bash
python beb_main.py --dashboard-port 7777 --no-background-units
```
