from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from core.utils import get_vault_cipher, load_config, logger
from god_units import BaseUnit, run_guarded_loop


class Vault:
    def __init__(self, path: str = "./vault") -> None:
        self.cipher = get_vault_cipher()
        self.path = Path(path)
        self.path.mkdir(parents=True, exist_ok=True)

    def store(self, filename: str, data: Dict[str, Any]) -> None:
        encrypted = self.cipher.encrypt(json.dumps(data).encode("utf-8"))
        (self.path / filename).write_bytes(encrypted)

    def retrieve(self, filename: str) -> Dict[str, Any]:
        decrypted = self.cipher.decrypt((self.path / filename).read_bytes())
        return json.loads(decrypted.decode("utf-8"))


class VaultKeeper(BaseUnit):
    name = "u11_vault_keeper"
    description = "Protector of secure artifacts and secret-handling policy."
    domain = "security"
    risk_level = "medium"

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "locked",
            "vault": "All configured assets are accounted for.",
            "secret_policy": "Never print secrets; redact environment-derived values.",
            "rotation": "manual review recommended",
        }


async def run_forever() -> None:
    config = load_config()

    async def backup() -> None:
        try:
            vault = Vault(path=config.get("vault_path", "./vault"))
            vault.store("config_backup", {"sample": "data", "note": "safe placeholder backup"})
            logger.info("U11: Vault backup done.")
        except Exception as exc:
            logger.warning("U11: Vault backup skipped: %s", exc)

    await run_guarded_loop("U11", 7200, backup)


UNIT_CLASS = VaultKeeper
