import json
from datetime import datetime


def log_event(event: str, data: dict):
    log = {
        "timestamp": datetime.utcnow().isoformat(),
        "event": event,
        "data": data
    }

    with open("logs.jsonl", "a") as f:
        f.write(json.dumps(log) + "\n")