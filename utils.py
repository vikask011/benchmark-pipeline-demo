import json
import os
from datetime import datetime

RESULT_FILE = "results.json"
HISTORY_FILE = "data/history.json"


def load_results():
    if os.path.exists(RESULT_FILE):
        try:
            with open(RESULT_FILE) as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_results(data):
    with open(RESULT_FILE, "w") as f:
        json.dump(data, f, indent=4)


def append_history(entry):
    os.makedirs("data", exist_ok=True)
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE) as f:
                data = json.load(f)
        except Exception:
            data = []
    else:
        data = []

    entry["timestamp"] = datetime.now().isoformat()
    data.append(entry)

    with open(HISTORY_FILE, "w") as f:
        json.dump(data, f, indent=4)


def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE) as f:
                return json.load(f)
        except Exception:
            return []
    return []