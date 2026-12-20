from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.task_store import read_json, task_dir

router = APIRouter()


# Returns the stored report object when it exists
@router.get("/tasks/{task_id}/report")
def get_report(task_id: str):
    folder = task_dir(task_id)
    report_path = folder / "report.json"
    if not folder.is_dir():
        raise HTTPException(status_code=404, detail="Task not found")
    if not report_path.is_file():
        raise HTTPException(status_code=404, detail="Report not found")
    return read_json(report_path)


# Returns one report image named by the stored object
@router.get("/tasks/{task_id}/report/images/{image_id}")
def get_report_image(task_id: str, image_id: str):
    folder = task_dir(task_id)
    if not folder.is_dir():
        raise HTTPException(status_code=404, detail="Task not found")
    images_dir = folder / "report-images"
    if (
        not image_id
        or image_id in {".", ".."}
        or "/" in image_id
        or "\\" in image_id
        or not images_dir.is_dir()
    ):
        raise HTTPException(status_code=404, detail="Image not found")
    image_path = (images_dir / image_id).resolve()
    if image_path.parent != images_dir.resolve() or not image_path.is_file():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(image_path)
