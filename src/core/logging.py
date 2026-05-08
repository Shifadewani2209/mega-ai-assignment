import hashlib
import logging
import sys
from datetime import UTC, datetime
from typing import Any

from pythonjsonlogger import jsonlogger

from src.core.config import get_settings


class OrchestrationJsonFormatter(jsonlogger.JsonFormatter):
    def add_fields(self, log_record: dict[str, Any], record: logging.LogRecord, message_dict: dict[str, Any]) -> None:
        super().add_fields(log_record, record, message_dict)
        log_record["timestamp"] = datetime.now(UTC).isoformat()
        log_record.setdefault("event_type", getattr(record, "event_type", "log"))
        log_record.setdefault("job_id", getattr(record, "job_id", None))
        log_record.setdefault("agent_id", getattr(record, "agent_id", None))
        log_record.setdefault("latency", getattr(record, "latency", None))
        log_record.setdefault("token_count", getattr(record, "token_count", None))
        log_record.setdefault("input_hash", getattr(record, "input_hash", None))
        log_record.setdefault("output_hash", getattr(record, "output_hash", None))
        log_record.setdefault("policy_violations", getattr(record, "policy_violations", []))


def configure_logging() -> None:
    settings = get_settings()
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(OrchestrationJsonFormatter("%(timestamp)s %(levelname)s %(name)s %(message)s"))
    logging.basicConfig(level=settings.log_level.upper(), handlers=[handler], force=True)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


def stable_hash(value: Any) -> str:
    return hashlib.sha256(str(value).encode("utf-8")).hexdigest()[:16]
