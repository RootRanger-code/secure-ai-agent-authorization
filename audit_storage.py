import logging

from contextlib import contextmanager
from pathlib import Path


DEFAULT_AUDIT_PATH = (
    Path(__file__).resolve().parent
    / "audit_logs"
    / "security_audit.jsonl"
)

AUDIT_COMPONENTS = (
    "agent_tool",
    "tool_gateway"
)


class AuditStorageError(OSError):
    pass


class AuditEventFilter(logging.Filter):

    def filter(self, record):
        return (
            getattr(record, "security_audit_event", False) is True
            and record.name in AUDIT_COMPONENTS
            and record.levelno == logging.WARNING
        )


class AuditFileHandler(logging.FileHandler):

    def handleError(self, record):
        raise AuditStorageError(
            "Security audit write failed"
        ) from None


@contextmanager
def audit_logging(log_path=DEFAULT_AUDIT_PATH):
    path = Path(log_path)

    try:
        path.parent.mkdir(parents=True, exist_ok=True)

        handler = AuditFileHandler(
            path,
            mode="a",
            encoding="utf-8"
        )

    except OSError:
        raise AuditStorageError(
            "Unable to initialize security audit storage"
        ) from None

    handler.setLevel(logging.WARNING)
    handler.setFormatter(logging.Formatter("%(message)s"))
    handler.addFilter(AuditEventFilter())

    loggers = [
        logging.getLogger(name)
        for name in AUDIT_COMPONENTS
    ]

    try:
        for logger in loggers:
            logger.addHandler(handler)

        yield path

    finally:
        for logger in loggers:
            logger.removeHandler(handler)

        handler.close()