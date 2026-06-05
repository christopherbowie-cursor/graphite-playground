from datetime import datetime
from config import DEFAULT_PRIORITY, PRIORITIES, ACTIVE_STATES, DATE_FORMAT, TAG_SEPARATOR, MAX_TAG_LENGTH


class Task:
    """Task model for label-repro stack-2 testing."""

    def __init__(self, title, description="", priority=DEFAULT_PRIORITY, tags=None):
        self.id = None
        self.title = title
        self.description = description
        self.priority = self._validate_priority(priority)
        self.state = "todo"
        self.tags = self._parse_tags(tags or [])
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.completed_at = None

    def _validate_priority(self, priority):
        if priority not in PRIORITIES:
            raise ValueError(f"Invalid priority: {priority}. Must be one of {PRIORITIES}")
        return priority

    def _parse_tags(self, tags):
        parsed = []
        for tag in tags:
            tag = tag.strip().lower()
            if len(tag) > MAX_TAG_LENGTH:
                tag = tag[:MAX_TAG_LENGTH]
            if tag and tag not in parsed:
                parsed.append(tag)
        return parsed

    def transition(self, new_state):
        if new_state not in ACTIVE_STATES + ["done", "archived"]:
            raise ValueError(f"Invalid state: {new_state}")
        if self.state == "archived":
            raise ValueError("Cannot transition from archived state")
        if new_state == "done":
            self.completed_at = datetime.now()
        self.state = new_state
        self.updated_at = datetime.now()

    def add_tag(self, tag):
        tag = tag.strip().lower()[:MAX_TAG_LENGTH]
        if tag and tag not in self.tags:
            self.tags.append(tag)
            self.updated_at = datetime.now()

    def remove_tag(self, tag):
        tag = tag.strip().lower()
        if tag in self.tags:
            self.tags.remove(tag)
            self.updated_at = datetime.now()

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "state": self.state,
            "tags": TAG_SEPARATOR.join(self.tags),
            "created_at": self.created_at.strftime(DATE_FORMAT),
            "updated_at": self.updated_at.strftime(DATE_FORMAT),
            "completed_at": self.completed_at.strftime(DATE_FORMAT) if self.completed_at else None,
        }

    @classmethod
    def from_dict(cls, data):
        task = cls(data["title"], data.get("description", ""), data.get("priority", DEFAULT_PRIORITY))
        task.id = data["id"]
        task.state = data.get("state", "todo")
        tag_str = data.get("tags", "")
        task.tags = [t.strip() for t in tag_str.split(TAG_SEPARATOR) if t.strip()] if tag_str else []
        task.created_at = datetime.strptime(data["created_at"], DATE_FORMAT)
        task.updated_at = datetime.strptime(data["updated_at"], DATE_FORMAT)
        if data.get("completed_at"):
            task.completed_at = datetime.strptime(data["completed_at"], DATE_FORMAT)
        return task

    def __repr__(self):
        return f"Task(id={self.id}, title='{self.title}', state='{self.state}', priority='{self.priority}')"
