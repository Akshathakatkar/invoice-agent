import logging
import uuid
from pathlib import Path

LOG_FILE = Path("logs/agent.log")
LOG_FILE.parent.mkdir(exist_ok=True)

logger = logging.getLogger("invoice_agent")
logger.setLevel(logging.INFO)
if not logger.handlers:
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setFormatter(formatter)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


def new_trace_id() -> str:
    return uuid.uuid4().hex[:8]


def log_step(trace_id: str, step: str, detail: str) -> None:
    logger.info("[%s] %s: %s", trace_id, step, detail)