import ipaddress
import json
import shutil
import uuid
from pathlib import Path
from urllib.parse import urlparse

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from app.task_store import TASKS_DIR, count_active_tasks, read_json, task_dir, write_json

router = APIRouter()


# Parses a typed URL, adding https when the owner omitted a scheme
def parse_url(raw: str):
    trimmed = raw.strip()
    if not trimmed:
        return None
    parsed = urlparse(trimmed)
    if parsed.scheme and parsed.hostname:
        return parsed
    return urlparse(f"https://{trimmed}")


# Returns true when an IP address is loopback, private, link-local, or unspecified
def is_private_ip(host: str) -> bool:
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return False
    if isinstance(address, ipaddress.IPv4Address) and int(address) >> 24 == 0:
        return True
    return (
        address.is_loopback
        or address.is_private
        or address.is_link_local
        or address.is_unspecified
    )


# Returns true when the URL host is localhost or a loopback, private, or link-local address
def is_local_or_private_url(raw: str) -> bool:
    parsed = parse_url(raw)
    if parsed is None or not parsed.hostname:
        return False
    host = parsed.hostname.rstrip(".").lower()
    if host == "localhost" or host.endswith(".localhost"):
        return True
    return is_private_ip(host)


# Loads request.json and status.json or returns 404 when the task folder is gone
def load_task(task_id: str):
    folder = task_dir(task_id)
    request_path = folder / "request.json"
    status_path = folder / "status.json"
    if (
        not folder.is_dir()
        or not request_path.is_file()
        or not status_path.is_file()
    ):
        raise HTTPException(status_code=404, detail="Task not found")
    stored_request = read_json(request_path)
    stored_status = read_json(status_path)
    return {
        "taskId": task_id,
        "url": stored_request["url"],
        "expectedUserFlow": stored_request["expectedUserFlow"],
        "fields": stored_request["fields"],
        "optionalWorkflow": stored_request["optionalWorkflow"],
        "reportLanguage": stored_request["reportLanguage"],
        "warningAcknowledged": stored_request["warningAcknowledged"],
        "files": stored_request["files"],
        "state": stored_status["state"],
        "tasksAhead": stored_status["tasksAhead"],
        "round": stored_status["round"],
        "viewport": stored_status["viewport"],
        "statusLine": stored_status["statusLine"],
    }


# Creates a task folder and returns the task id
@router.post("/tasks")
async def create_task(
    url: str = Form(...),
    expectedUserFlow: str = Form(...),
    fields: str = Form("[]"),
    optionalWorkflow: str = Form(""),
    reportLanguage: str = Form(...),
    warningAcknowledged: str = Form("false"),
    files: list[UploadFile] = File(default=[]),
):
    if warningAcknowledged != "true":
        raise HTTPException(status_code=400, detail="Warning acknowledgment is required")
    if not url.strip() or not expectedUserFlow.strip():
        raise HTTPException(status_code=400, detail="URL and expected user flow are required")
    if reportLanguage not in {"en", "zh-Hant"}:
        raise HTTPException(status_code=400, detail="Report language must be en or zh-Hant")
    if is_local_or_private_url(url):
        raise HTTPException(status_code=400, detail="Local or private URLs are not allowed")

    try:
        field_list = json.loads(fields)
    except json.JSONDecodeError as error:
        raise HTTPException(status_code=400, detail="fields must be JSON") from error
    if not isinstance(field_list, list):
        raise HTTPException(status_code=400, detail="fields must be a list")

    task_id = uuid.uuid4().hex
    folder = TASKS_DIR / task_id
    files_dir = folder / "files"
    cases_dir = folder / "cases"
    files_dir.mkdir(parents=True)
    cases_dir.mkdir()

    stored_files = []
    for upload in files:
        if not upload.filename:
            continue
        safe_name = Path(upload.filename).name
        if not safe_name:
            continue
        target = files_dir / safe_name
        target.write_bytes(await upload.read())
        stored_files.append(safe_name)

    write_json(
        folder / "request.json",
        {
            "url": url.strip(),
            "expectedUserFlow": expectedUserFlow.strip(),
            "fields": field_list,
            "optionalWorkflow": optionalWorkflow.strip(),
            "reportLanguage": reportLanguage,
            "warningAcknowledged": True,
            "files": stored_files,
        },
    )
    write_json(
        folder / "status.json",
        {
            "state": "queued",
            "tasksAhead": count_active_tasks(),
            "round": "",
            "viewport": "",
            "statusLine": "The task is waiting.",
        },
    )
    return {"taskId": task_id}


# Returns the stored request and status for one task
@router.get("/tasks/{task_id}")
def get_task(task_id: str):
    return load_task(task_id)


# Deletes one task folder, including uploads and any partial report
@router.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: str):
    folder = task_dir(task_id)
    if not folder.is_dir():
        raise HTTPException(status_code=404, detail="Task not found")
    shutil.rmtree(folder)
    return Response(status_code=204)
