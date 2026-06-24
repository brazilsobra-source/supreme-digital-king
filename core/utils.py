from __future__ import annotations

from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
import re
from typing import Any, Dict, Mapping

import yaml


_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
DEFAULT_CONFIG_PATH = Path(os.environ.get("DIGITAL_KING_CONFIG", "config.yaml"))


def setup_logging(level: str = "INFO") -> logging.Logger:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    )
    return logging.getLogger("BEB")


logger = setup_logging(os.environ.get("DIGITAL_KING_LOG_LEVEL", "INFO"))


def load_config(path: str | Path = DEFAULT_CONFIG_PATH) -> Dict[str, Any]:
    config_path = Path(path)
    if not config_path.exists():
        return {}
    with config_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    return data if isinstance(data, dict) else {}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sanitize_text(value: Any, limit: int = 4000) -> str:
    text = str(value if value is not None else "")
    text = _CONTROL_CHARS.sub("", text).strip()
    if len(text) > limit:
        return text[: limit - 1] + "..."
    return text


def json_default(value: Any) -> str:
    if isinstance(value, datetime):
        return value.isoformat()
    return sanitize_text(value)


def safe_json_dumps(obj: Any, *, pretty: bool = False) -> str:
    return json.dumps(
        obj,
        default=json_default,
        ensure_ascii=False,
        indent=2 if pretty else None,
        separators=None if pretty else (",", ":"),
        sort_keys=True,
    )


def as_dict(value: Any) -> Dict[str, Any]:
    return dict(value) if isinstance(value, Mapping) else {}


def coerce_bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "on", "enabled"}:
            return True
        if lowered in {"0", "false", "no", "off", "disabled"}:
            return False
    return default


def coerce_int(value: Any, default: int, *, minimum: int | None = None) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        number = default
    if minimum is not None:
        number = max(minimum, number)
    return number


def coerce_float(value: Any, default: float, *, minimum: float | None = None) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        number = default
    if minimum is not None:
        number = max(minimum, number)
    return number


def compact_mapping(mapping: Mapping[str, Any], allowed_keys: list[str]) -> Dict[str, Any]:
    return {key: mapping[key] for key in allowed_keys if key in mapping}


def looks_like_placeholder(value: Any) -> bool:
    text = sanitize_text(value, limit=200)
    if not text:
        return True
    lowered = text.lower()
    return (
        lowered.startswith("your_")
        or lowered in {"your-key", "your-openai-key", "your_kimi_api_key"}
        or "..." in lowered
        or "placeholder" in lowered
    )


def get_nested(config: Mapping[str, Any], dotted_key: str, default: Any = None) -> Any:
    cursor: Any = config
    for part in dotted_key.split("."):
        if not isinstance(cursor, Mapping) or part not in cursor:
            return default
        cursor = cursor[part]
    return cursor


def is_external_network_allowed(config: Mapping[str, Any] | None = None) -> bool:
    config = config or load_config()
    safety = as_dict(config.get("safety"))
    return coerce_bool(safety.get("allow_active_network_ops"), False)


def ensure_directory(path: str | Path) -> Path:
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def get_vault_cipher(key_file: str | Path = "vault_key.key") -> Any:
    try:
        from cryptography.fernet import Fernet
    except ModuleNotFoundError as exc:
        raise RuntimeError("cryptography is required for vault encryption") from exc

    key_path = Path(key_file)
    if key_path.exists():
        key = key_path.read_bytes()
    else:
        key = Fernet.generate_key()
        key_path.write_bytes(key)
        try:
            key_path.chmod(0o600)
        except OSError:
            pass
    return Fernet(key)
