import os
import json

try:
    from pydrive2.auth import GoogleAuth
    from pydrive2.drive import GoogleDrive
except Exception:  # pragma: no cover
    GoogleAuth = None  # type: ignore
    GoogleDrive = None  # type: ignore

async def upload_to_drive(file_path: str):
    if GoogleAuth is None or GoogleDrive is None:
        raise RuntimeError("pydrive2 not installed")

    gauth = GoogleAuth()
    # First run will open OAuth flow.
    gauth.LocalWebserverAuth()
    drive = GoogleDrive(gauth)

    file = drive.CreateFile({'title': os.path.basename(file_path)})
    file.SetContentFile(file_path)
    file.Upload()
    return {"file_id": file['id'], "status": "uploaded"}
