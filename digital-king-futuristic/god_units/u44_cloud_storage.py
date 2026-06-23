import asyncio
import os
from typing import Any, Dict, Optional

from core.redis_bus import MessageBus
from core.utils import logger


class CloudStorage:
    """U44 – Cloud Storage (Google Drive).

    Production note:
    - If pydrive2/google auth isn't available or secrets are missing, unit runs in degraded mode.
    - Commands still reply via Redis bus `speak`.
    """

    def __init__(self) -> None:
        self.bus = MessageBus(use_redis=True)
        self.authenticated = False
        self.drive = None

        try:
            from pydrive2.auth import GoogleAuth
            from pydrive2.drive import GoogleDrive

            client_secret_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "client_secret.json",
            )

            # First run will attempt local browser auth.
            if not os.path.exists(client_secret_path):
                logger.warning("U44: client_secret.json not found at %s", client_secret_path)
                self.authenticated = False
                return

            gauth = GoogleAuth()
            gauth.LocalWebserverAuth()
            self.drive = GoogleDrive(gauth)
            self.authenticated = True
            logger.info("U44: Google Drive authenticated")

        except Exception as exc:
            logger.warning("U44: Cloud auth disabled/degraded: %s", exc)
            self.authenticated = False
            self.drive = None

    async def upload_file(self, local_path: str, folder_id: Optional[str] = None) -> str:
        if not self.authenticated or self.drive is None:
            return "Cloud storage not authenticated (missing deps/secrets)."

        if not os.path.exists(local_path):
            return f"Local file not found: {local_path}"

        try:
            file_drive = self.drive.CreateFile({"title": os.path.basename(local_path)})
            if folder_id:
                file_drive["parents"] = [{"id": folder_id}]
            file_drive.SetContentFile(local_path)
            file_drive.Upload()
            return f"Uploaded {local_path} to Google Drive (ID: {file_drive['id']})"
        except Exception as exc:
            logger.error("U44 upload error: %s", exc)
            return f"Upload failed: {exc}"

    async def download_file(self, file_id: str, output_path: str) -> str:
        if not self.authenticated or self.drive is None:
            return "Cloud storage not authenticated (missing deps/secrets)."

        try:
            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
            file_drive = self.drive.CreateFile({"id": file_id})
            file_drive.GetContentFile(output_path)
            return f"Downloaded to {output_path}"
        except Exception as exc:
            logger.error("U44 download error: %s", exc)
            return f"Download failed: {exc}"

    async def handle_command(self, action: str, params: Dict[str, Any]) -> str:
        if action == "upload":
            local_path = params.get("local_path")
            folder_id = params.get("folder_id")
            if not local_path:
                return "Missing params.local_path"
            return await self.upload_file(local_path, folder_id=folder_id)

        if action == "download":
            file_id = params.get("file_id")
            output_path = params.get("output_path")
            if not file_id or not output_path:
                return "Missing params.file_id or params.output_path"
            return await self.download_file(file_id, output_path)

        return "Unknown cloud action. Use 'upload' or 'download'."


async def run_forever() -> None:
    unit = CloudStorage()

    async def cmd_handler(data: Dict[str, Any]) -> None:
        try:
            action = data.get("action")
            params = data.get("params") or {}
            if not action:
                return
            result = await unit.handle_command(action, params)
            await unit.bus.publish("speak", {"text": result, "lang": data.get("lang", "en")})
        except Exception as exc:
            logger.error("U44 command handler error: %s", exc)

    await unit.bus.subscribe("cloud_storage_command", cmd_handler)
    while True:
        await asyncio.sleep(3600)

