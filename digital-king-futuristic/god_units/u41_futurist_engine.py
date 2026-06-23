from __future__ import annotations

from typing import Any, Dict

from core.hybrid_brain import HybridBrain
from core.redis_bus import MessageBus


class FuturistEngine:
    name = "u41_futurist_engine"
    domain = "general"
    enabled = True

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.bus = MessageBus()
        self.brain = HybridBrain()

    async def predict_trend(self, topic: str) -> str:
        prompt = f"Based on current information, predict the future trend of {topic} in 1 year. Keep safe."
        return await self.brain.think(prompt)

    async def quantum_simulation(self, qubits: int) -> str:
        # Simulation-safe placeholder
        return f"Quantum simulation for qubits={qubits} (simulation)."

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        action = str(context.get("action") or "").lower()
        params = context.get("params") or {}

        if action == "predict":
            topic = str(params.get("topic") or "technology")
            reply = await self.predict_trend(topic)
            await self.bus.publish("speak", {"text": reply})
            return {"unit": self.name, "status": "ok", "reply": reply}

        if action == "quantum":
            qubits = int(params.get("qubits") or 2)
            reply = await self.quantum_simulation(qubits)
            await self.bus.publish("speak", {"text": reply})
            return {"unit": self.name, "status": "ok", "reply": reply}

        # Power-algorithm actions (safe imports + fallback; do not crash unit)
        # NOTE: `context` is the message payload; `params` may contain the actual arguments.
        if action == "optimize":
            try:
                import neal  # type: ignore

                assets = params.get(
                    "assets",
                    [{"risk": 1, "return": 2}, {"risk": 3, "return": 1}],
                ) or [{"risk": 1, "return": 2}, {"risk": 3, "return": 1}]
                sampler = neal.SimulatedAnnealingSampler()
                qubo: dict[tuple[int, int], float] = {}
                for i in range(len(assets)):
                    for j in range(len(assets)):
                        qubo[(i, j)] = float(assets[i].get("risk", 1)) * float(assets[j].get("return", 1))
                response = sampler.sample_qubo(qubo, num_reads=int(params.get("num_reads", 100)))
                best = min(response.data(), key=lambda x: x[1])
                result = {"optimized": best}
            except ImportError:
                result = {"status": "neal not installed"}
            except Exception as e:  # pragma: no cover
                result = {"error": str(e)}

            await self.bus.publish("u41_result", {"text": result})
            return {"unit": self.name, "status": "ok", "reply": result}

        if action == "forecast":
            try:
                import pandas as pd  # type: ignore
                from prophet import Prophet  # type: ignore

                data = params.get("data") or [1, 2, 3, 4, 5, 6, 7]
                periods = int(params.get("periods", 7))

                df = pd.DataFrame({"ds": pd.date_range(end="today", periods=len(data)), "y": data})
                model = Prophet()
                model.fit(df)
                future = model.make_future_dataframe(periods=periods)
                forecast = model.predict(future)
                result = forecast[["ds", "yhat"]].tail(periods).to_dict(orient="records")
            except ImportError:
                result = {"status": "prophet not installed"}
            except Exception as e:  # pragma: no cover
                result = {"error": str(e)}

            await self.bus.publish("u41_forecast", {"text": result})
            return {"unit": self.name, "status": "ok", "reply": result}


        return {"unit": self.name, "status": "ignored"}


    async def _cmd_handler(self, data: Dict[str, Any]) -> None:
        action = str(data.get("action") or "").lower()
        params = data.get("params") or {}
        await self.execute({"action": action, "params": params})

    @staticmethod
    def UNIT_CLASS(config: Dict[str, Any] | None = None) -> "FuturistEngine":
        return FuturistEngine(config)


UNIT_CLASS = FuturistEngine


async def run_forever() -> None:
    unit = FuturistEngine()
    await unit.bus.subscribe("futurist_command", unit._cmd_handler)


async def execute(context: Dict[str, Any]) -> Dict[str, Any]:
    unit = FuturistEngine()
    return await unit.execute(context)

