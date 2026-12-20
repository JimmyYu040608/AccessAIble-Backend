import json
from pathlib import Path

from fastapi import HTTPException

TASKS_DIR = Path(__file__).resolve().parent.parent / "data" / "tasks"


# Returns the folder for one task id after rejecting path tricks
def task_dir(task_id: str, missing_detail: str = "Task not found") -> Path:
    if not task_id or task_id in {".", ".."} or "/" in task_id or "\\" in task_id:
        raise HTTPException(status_code=404, detail=missing_detail)
    path = (TASKS_DIR / task_id).resolve()
    if path.parent != TASKS_DIR.resolve():
        raise HTTPException(status_code=404, detail=missing_detail)
    return path


# Reads JSON from a task file
def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


# Writes JSON to a task file
def write_json(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


# Counts queued and running folders that already exist
def count_active_tasks() -> int:
    if not TASKS_DIR.exists():
        return 0
    count = 0
    for folder in TASKS_DIR.iterdir():
        status_path = folder / "status.json"
        if not status_path.is_file():
            continue
        status = read_json(status_path)
        if status.get("state") in {"queued", "running"}:
            count += 1
    return count
