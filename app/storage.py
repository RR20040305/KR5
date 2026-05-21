from typing import Dict, List, Optional
from app.schemas import Task, TaskCreate

class Storage:
    def __init__(self):
        self.tasks: Dict[int, dict] = {}
        self.next_id = 1

    def create_task(self, task_create: TaskCreate, owner_id: int) -> Task:
        task_dict = task_create.model_dump()
        task_dict["id"] = self.next_id
        task_dict["owner_id"] = owner_id
        self.tasks[self.next_id] = task_dict
        self.next_id += 1
        return Task(**task_dict)

    def get_tasks_by_owner(self, owner_id: int, status: Optional[str] = None, min_priority: Optional[int] = None) -> List[Task]:
        result = [Task(**t) for t in self.tasks.values() if t["owner_id"] == owner_id]
        if status:
            result = [t for t in result if t.status == status]
        if min_priority is not None:
            result = [t for t in result if t.priority >= min_priority]
        return result

    def get_task(self, task_id: int) -> Optional[Task]:
        if task_id in self.tasks:
            return Task(**self.tasks[task_id])
        return None

    def update_task_status(self, task_id: int, status: str) -> Optional[Task]:
        if task_id in self.tasks:
            self.tasks[task_id]["status"] = status
            return Task(**self.tasks[task_id])
        return None

    def delete_task(self, task_id: int) -> bool:
        if task_id in self.tasks:
            del self.tasks[task_id]
            return True
        return False

    def get_all_tasks(self) -> List[Task]:
        return [Task(**t) for t in self.tasks.values()]

    def get_stats(self):
        all_tasks = self.get_all_tasks()
        total = len(all_tasks)
        by_status = {"todo": 0, "in_progress": 0, "done": 0}
        for t in all_tasks:
            by_status[t.status] += 1
        return {"total_tasks": total, "by_status": by_status}

storage = Storage()