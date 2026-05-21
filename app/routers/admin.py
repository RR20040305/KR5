from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import require_admin, get_storage
from app.storage import Storage

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/stats")
def get_stats(
    admin = Depends(require_admin),
    storage: Storage = Depends(get_storage)
):
    return storage.get_stats()

@router.delete("/tasks/{task_id}", status_code=204)
def admin_delete_task(
    task_id: int,
    admin = Depends(require_admin),
    storage: Storage = Depends(get_storage)
):
    if not storage.delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")