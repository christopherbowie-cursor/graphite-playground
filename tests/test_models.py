import unittest
from models import Task
from config import DEFAULT_PRIORITY, MAX_TAG_LENGTH


class TestTask(unittest.TestCase):
    def test_label_repro_tests_only(self):
        task = Task("Label repro", tags=["sev1", "labeling"])
        self.assertIn("sev1", task.tags)

    def test_create_default(self):
        task = Task("Buy groceries")
        self.assertEqual(task.title, "Buy groceries")
        self.assertEqual(task.priority, DEFAULT_PRIORITY)
        self.assertEqual(task.state, "todo")
        self.assertEqual(task.tags, [])

    def test_create_with_priority(self):
        task = Task("Deploy hotfix", priority="critical")
        self.assertEqual(task.priority, "critical")

    def test_invalid_priority(self):
        with self.assertRaises(ValueError):
            Task("Bad task", priority="urgent")

    def test_transition_to_done(self):
        task = Task("Test task")
        task.transition("in_progress")
        self.assertEqual(task.state, "in_progress")
        task.transition("done")
        self.assertEqual(task.state, "done")
        self.assertIsNotNone(task.completed_at)

    def test_cannot_transition_from_archived(self):
        task = Task("Archived task")
        task.transition("archived")
        with self.assertRaises(ValueError):
            task.transition("todo")

    def test_tags_deduplication(self):
        task = Task("Tagged", tags=["bug", "Bug", "BUG"])
        self.assertEqual(task.tags, ["bug"])

    def test_tag_truncation(self):
        long_tag = "a" * 50
        task = Task("Long tags", tags=[long_tag])
        self.assertEqual(len(task.tags[0]), MAX_TAG_LENGTH)

    def test_add_remove_tag(self):
        task = Task("Taggable")
        task.add_tag("feature")
        self.assertIn("feature", task.tags)
        task.remove_tag("feature")
        self.assertNotIn("feature", task.tags)

    def test_serialization_roundtrip(self):
        task = Task("Roundtrip", description="test desc", priority="high", tags=["api", "v2"])
        task.id = 42
        data = task.to_dict()
        restored = Task.from_dict(data)
        self.assertEqual(restored.id, 42)
        self.assertEqual(restored.title, "Roundtrip")
        self.assertEqual(restored.description, "test desc")
        self.assertEqual(restored.priority, "high")
        self.assertEqual(restored.tags, ["api", "v2"])


if __name__ == "__main__":
    unittest.main()
