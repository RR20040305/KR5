from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from app.schemas import TaskCreate, Task, TaskStatusUpdate
from app.dependencies import get_current_user, get_storage
from app.storage import Storage

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=Task, status_code=201)
def create_task(
    task_data: TaskCreate,
    current_user = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    return storage.create_task(task_data, current_user.id)

@router.get("/", response_model=list[Task])
def get_tasks(
    status: Optional[str] = Query(None),
    min_priority: Optional[int] = Query(None, ge=1, le=5),
    current_user = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    return storage.get_tasks_by_owner(current_user.id, status, min_priority)

@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    current_user = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    task = storage.get_task(task_id)
    if not task or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}/status", response_model=Task)
def update_task_status(
    task_id: int,
    update: TaskStatusUpdate,
    current_user = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    task = storage.get_task(task_id)
    if not task or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = storage.update_task_status(task_id, update.status)
    return updated

@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    current_user = Depends(get_current_user),
    storage: Storage = Depends(get_storage)
):
    task = storage.get_task(task_id)
    if not task or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete_task(task_id)