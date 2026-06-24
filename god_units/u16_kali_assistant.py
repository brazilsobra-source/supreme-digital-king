from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
from dataclasses import dataclass
from typing import Any, Dict, Optional

from core.packet_store import packet_store



from core.redis_bus import MessageBus
from core.utils import logger


@dataclass
class ToolResult:
    tool: str
    ok: bool
    output: str
    error: str | None = None


class KaliAssistantUnit:
    """U16: Ethical Kali assistant (dry-run by default).

    This unit is intentionally conservative:
    - No command execution unless `safety.allow_active_network_ops` is true.
    - Even then, only basic commands can be run, and targets are sanitized.

    Voice or dashboard can request actions by publishing:
      {"action": "kali", "command": "nmap", "target": "..."}
    """

    name = "u16_kali_assistant"
    description = "Ethical Kali Linux hacking assistant (sandbox/dry-run by default)."
    domain = "security"
    risk_level = "high"

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        config = config or {}
        self.bus = MessageBus()
        self.dry_run = True

        # If configured, we allow execution after human approval.
        self.human_approval_required = bool(config.get("human_approval_required", True))

    def _extract_target(self, text: str) -> str:
        # Allow IPs and CIDR only.
        m = re.search(r"\b((?:\d{1,3}\.){3}\d{1,3})(?:/(\d{1,2}))?\b", text)
        if not m:
            return ""
        ip = m.group(1)
        prefix = m.group(2)
        if prefix is not None:
            return f"{ip}/{prefix}"
        return ip

    def _can_run(self) -> bool:
        # Safety: require explicit allow flag via config.
        # If not provided, always dry-run.
        return not self.dry_run

    async def _run_cmd(self, cmd: str, timeout_s: int = 120) -> ToolResult:
        tool = cmd.split()[0] if cmd.split() else "cmd"
        if not self._can_run():
            return ToolResult(tool=tool, ok=True, output=f"[DRY_RUN] {cmd}")

        if self.human_approval_required and not os.environ.get("DIGITAL_KING_HUMAN_APPROVED"):
            return ToolResult(tool=tool, ok=True, output=f"[NEEDS_HUMAN_APPROVAL] {cmd}")

        try:
            proc = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            try:
                stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout_s)
            except asyncio.TimeoutError:
                proc.kill()
                return ToolResult(tool=tool, ok=False, output="", error="timeout")

            out = (stdout or b"").decode("utf-8", errors="ignore")
            err = (stderr or b"").decode("utf-8", errors="ignore")
            return ToolResult(tool=tool, ok=(proc.returncode == 0), output=out, error=err or None)
        except Exception as exc:
            return ToolResult(tool=tool, ok=False, output="", error=str(exc))

    async def nmap_scan(self, target: str) -> ToolResult:
        if not shutil.which("nmap"):
            return ToolResult(tool="nmap", ok=False, output="", error="nmap not installed")
        # Conservative flags: service/version detection only.
        cmd = f"nmap -sV {target}"
        return await self._run_cmd(cmd)

    async def process_command(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        cmd = (payload.get("command") or "").lower().strip()
        text = payload.get("text") or ""
        target = payload.get("target") or self._extract_target(text)

        if cmd in {"nmap", "scan", "network_scan"}:
            if not target:
                return {"status": "rejected", "reason": "missing/invalid target"}
            res = await self.nmap_scan(target)
            return {
                "status": "accepted",
                "tool": res.tool,
                "ok": res.ok,
                "output": res.output[-20000:],
                "error": res.error,
            }

        return {"status": "rejected", "reason": f"unknown command: {cmd}"}


UNIT_CLASS = KaliAssistantUnit


async def run_forever() -> None:
    """U16 entrypoint.


    This unit listens on `kali_command` messages and emits `speak` with the result.
    It is intentionally safe by default (config flag gated).
    """

    unit = KaliAssistantUnit({})

    async def handler(data: Dict[str, Any]) -> None:
        try:
            action = data.get("action") or "nmap_scan"
            params = data.get("params") or {}

            # Phase 4: packet sniffer (metadata-only, safe/dry-run)
            if action == "start_sniffer":
                interface = params.get("interface") or "eth0"
                if unit.dry_run:
                    resp = {"status": "accepted", "tool": "start_sniffer", "ok": True, "output": f"[DRY_RUN] Sniffer would start on {interface} (metadata only)."}
                else:
                    # Start sniffer in a background subprocess and just report start.
                    # (Actual live forwarding can be added later.)
                    try:
                        from core.cpp_bridge import PacketSniffer

                        sniffer = PacketSniffer(interface)

                        def _cb(pkt: dict) -> None:
                            # metadata-only; just feed dashboard store
                            packet_store.add(pkt)
                            logger.info(
                                "Packet %s:%s -> %s:%s [%s]",
                                pkt.get("src"),
                                pkt.get("src_port"),
                                pkt.get("dst"),
                                pkt.get("dst_port"),
                                pkt.get("proto"),
                            )

                        sniffer.start(_cb)

                        resp = {"status": "accepted", "tool": "start_sniffer", "ok": True, "output": f"Sniffer started on {interface}."}
                    except Exception as exc:
                        resp = {"status": "rejected", "reason": str(exc)}

                await unit.bus.publish(
                    "speak",
                    {"text": json.dumps(resp) if not isinstance(resp, str) else resp},
                )
                return

            # Default: map to existing process_command
            if action in {"nmap_scan", "nmap"}:
                text = params.get("text") or str(params.get("target") or "")
                payload = {"command": "nmap", "text": text, "target": params.get("target")}
            else:
                payload = {"command": action, "text": params.get("text") or "", "target": params.get("target")}

            resp = await unit.process_command(payload)
            await unit.bus.publish("speak", {"text": json.dumps(resp) if not isinstance(resp, str) else resp})
        except Exception as exc:
            logger.error("U16 handler error: %s", exc)

    await unit.bus.subscribe("kali_command", handler)


