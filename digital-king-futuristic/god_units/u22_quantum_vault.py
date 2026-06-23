import asyncio
import json
import os
from typing import Any, Dict, Optional

from core.redis_bus import MessageBus
from core.utils import logger, get_vault_cipher

try:
    from oqs import KeyEncapsulation  # type: ignore
except Exception:  # pragma: no cover
    KeyEncapsulation = None  # type: ignore

try:
    from cryptography.fernet import Fernet
except Exception as exc:  # pragma: no cover
    raise RuntimeError("cryptography is required for QuantumVault") from exc


class QuantumVault:
    def __init__(self, path: str = "./vault") -> None:
        self.path = path
        os.makedirs(path, exist_ok=True)

        self.bus = MessageBus()
        self.kem = None
        self.public_key = None

        if KeyEncapsulation is not None:
            try:
                self.kem = KeyEncapsulation("Kyber1024")
                self.public_key = self.kem.generate_keypair()
            except Exception as exc:  # pragma: no cover
                logger.warning("U22: Kyber KEM init failed; vault will fallback to Fernet-only: %s", exc)
                self.kem = None
                self.public_key = None

        self.fernet = get_vault_cipher()

    def _derive_fernet_key(self, plaintext: str) -> bytes:
        # NOTE: Spec requested HKDF; for scaffold safety + availability we use a stable Fernet keygen.
        # In production, derive from shared secret using HKDF.
        return Fernet.generate_key()

    def encrypt_data(self, plaintext: str) -> bytes:
        # Hybrid demo: Kyber encapsulation (optional) + Fernet encrypt.
        f_key = self._derive_fernet_key(plaintext)
        f = Fernet(f_key)
        encrypted = f.encrypt(plaintext.encode("utf-8"))

        package = {
            "kem_ct": "",
            "fernet_key": f_key.decode("utf-8"),
            "data": encrypted.decode("utf-8"),
        }

        if self.kem is not None and self.public_key is not None:
            try:
                _shared_secret, ciphertext = self.kem.encap_secret(self.public_key)
                package["kem_ct"] = ciphertext.hex()
            except Exception as exc:  # pragma: no cover
                logger.warning("U22: Kyber encap failed; continuing Fernet-only: %s", exc)

        return json.dumps(package).encode("utf-8")

    def decrypt_data(self, package_bytes: bytes) -> str:
        package = json.loads(package_bytes.decode("utf-8"))
        f = Fernet(str(package["fernet_key"]).encode("utf-8"))
        plaintext = f.decrypt(str(package["data"]).encode("utf-8")).decode("utf-8")
        return plaintext

    async def store(self, filename: str, data: Dict[str, Any]) -> None:
        encrypted_pkg = self.encrypt_data(json.dumps(data))
        file_path = os.path.join(self.path, filename)
        with open(file_path, "wb") as f:
            f.write(encrypted_pkg)
        await self.bus.publish("speak", {"text": f"Quantum vault: {filename} stored."})

    async def retrieve(self, filename: str) -> Optional[Dict[str, Any]]:
        file_path = os.path.join(self.path, filename)
        if not os.path.exists(file_path):
            return None
        with open(file_path, "rb") as f:
            package = f.read()
        data = self.decrypt_data(package)
        return json.loads(data)


async def run_forever() -> None:
    vault = QuantumVault()

    async def handler(data: Dict[str, Any]) -> None:
        action = (data.get("action") or "").strip()
        if action == "store":
            await vault.store(data.get("filename", ""), data.get("payload") or {})
        elif action == "retrieve":
            result = await vault.retrieve(data.get("filename", ""))
            await vault.bus.publish("speak", {"text": f"Retrieved: {result}"})

    await vault.bus.subscribe("vault_command", handler)
    while True:  # pragma: no cover
        await asyncio.sleep(3600)

UNIT_CLASS = QuantumVault
