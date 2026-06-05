import json
import os
from config import STORAGE_FILE, MAX_TASKS
from models import Task


class TaskStore:
    """JSON-backed task storage (label-repro multi-file PR)."""

    def __init__(self, path=None):
        self.path = path or STORAGE_FILE
        self._tasks = {}
        self._next_id = 1
        self._load()

    def _load(self):
        if not os.path.exists(self.path):
            return
        with open(self.path, "r") as f:
            data = json.load(f)
        self._next_id = data.get("next_id", 1)
        for task_data in data.get("tasks", []):
            task = Task.from_dict(task_data)
            self._tasks[task.id] = task

    def _save(self):
        data = {
            "next_id": self._next_id,
            "tasks": [t.to_dict() for t in self._tasks.values()],
        }
        with open(self.path, "w") as f:
            json.dump(data, f, indent=2)

    def add(self, task):
        if len(self._tasks) >= MAX_TASKS:
            raise RuntimeError(f"Task limit reached ({MAX_TASKS})")
        task.id = self._next_id
        self._next_id += 1
        self._tasks[task.id] = task
        self._save()
        return task

    def get(self, task_id):
        return self._tasks.get(task_id)

    def update(self, task):
        if task.id not in self._tasks:
            raise KeyError(f"Task {task.id} not found")
        self._tasks[task.id] = task
        self._save()

    def delete(self, task_id):
        if task_id not in self._tasks:
            raise KeyError(f"Task {task_id} not found")
        del self._tasks[task_id]
        self._save()

    def list_all(self, filters=None):
        tasks = list(self._tasks.values())
        if filters:
            if "state" in filters:
                tasks = [t for t in tasks if t.state == filters["state"]]
            if "priority" in filters:
                tasks = [t for t in tasks if t.priority == filters["priority"]]
            if "tag" in filters:
                tasks = [t for t in tasks if filters["tag"] in t.tags]
            if "search" in filters:
                query = filters["search"].lower()
                tasks = [t for t in tasks if query in t.title.lower() or query in t.description.lower()]
        return sorted(tasks, key=lambda t: (PRIORITY_ORDER.get(t.priority, 99), t.created_at))

    def count(self, state=None):
        if state:
            return sum(1 for t in self._tasks.values() if t.state == state)
        return len(self._tasks)

    def stats(self):
        total = len(self._tasks)
        by_state = {}
        by_priority = {}
        for task in self._tasks.values():
            by_state[task.state] = by_state.get(task.state, 0) + 1
            by_priority[task.priority] = by_priority.get(task.priority, 0) + 1
        return {"total": total, "by_state": by_state, "by_priority": by_priority}


PRIORITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}
