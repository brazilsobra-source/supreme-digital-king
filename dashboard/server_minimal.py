from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import random
import json

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            payload = {
                "bio": {
                    "heart": random.randint(68, 85),
                    "stress": random.randint(1, 10),
                    "sync": round(random.uniform(97.5, 99.9), 1),
                },
                "health": {},
                "forge": {
                    "weapon": {"eta": "00:20", "progress": random.randint(60, 98), "type": "রেলগান"},
                    "suit": {"eta": "00:15", "progress": random.randint(40, 90), "integrity": random.randint(80, 100)},
                    "drone": {"eta": "01:00", "progress": random.randint(20, 85), "count": random.randint(10, 100)},
                    "graphics": {"renderTime": "৮ মিনিট", "progress": random.randint(70, 99), "fps": random.randint(90, 160)},
                    "matter": {"status": "সক্রিয়", "titanium": random.randint(70, 100), "graphene": random.randint(50, 95)},
                },
                "nova": {
                    "globalTemp": random.randint(4050, 4350),
                    "coolingRate": round(random.uniform(-0.08, 0.03), 3),
                    "heatCapture": {
                        "intake": random.randint(4500, 6500),
                        "efficiency": round(random.uniform(98.0, 99.99), 2),
                        "thrust": random.randint(900, 1400),
                    },
                    "bike": {
                        "fuelLevel": random.randint(0, 100),
                        "range": "∞",
                        "status": "টেস্ট ✅",
                    },
                    "atmosphere": {
                        "stormActive": random.choice([True, False]),
                        "alienSignal": random.choice(["স্বাভাবিক", "সংকেত সনাক্ত"]),
                    },
                },
                "temporal": {
                    "currentYear": random.choice([2026, 2030, 2050, 2100]),
                    "timeline": [
                        {"year": 2026, "event": "Temporal Echo initialized", "color": "#FFD700"},
                        {"year": 2030, "event": "Signals aligned (best-effort)", "color": "#06F7F7"},
                    ],
                    "futureTech": ["Quantum"],
                    "whatIf": {"query": "?", "result": "ok"},
                    "timeDilation": 1.0,
                    "multiverse": [{"id": 1, "name": "Epoch-Alpha", "status": "stable"}],
                    "consciousness": {"uploaded": False, "avatarName": "Omni"},
                },
                "omni": {
                    "matter": {
                        "titanium": random.randint(90, 100),
                        "graphene": random.randint(80, 99),
                        "darkFlux": round(random.uniform(0.01, 0.05), 2),
                    },
                    "dna": {"human": ["Homo sapiens"], "alien": ["Proxima-B"], "ancient": "unknown"},
                    "sourceCode": {"gravity": 6.674, "lightSpeed": 299792, "editable": True},
                    "godQuery": {"input": "Meaning?", "output": "You define it."},
                    "storage": {"used": "12.4 TB", "total": "∞"},
                    "portal": {"coordinates": "5.5°N, 42.0°E", "status": "ready"},
                },
                "system": {"integrity": random.randint(80, 100)},
            }

            await websocket.send_text(json.dumps(payload))
            await asyncio.sleep(1)
    except Exception:
        # Disconnect or errors
        try:
            await websocket.close()
        except Exception:
            pass


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8765)

