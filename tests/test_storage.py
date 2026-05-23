import os
import unittest
import tempfile
from models import Task
from storage import TaskStore


class TestTaskStore(unittest.TestCase):
    def setUp(self):
        self.tmpfile = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self.tmpfile.close()
        os.unlink(self.tmpfile.name)
        self.store = TaskStore(path=self.tmpfile.name)

    def tearDown(self):
        if os.path.exists(self.tmpfile.name):
            os.unlink(self.tmpfile.name)

    def test_add_and_get(self):
        task = Task("Test task")
        task = self.store.add(task)
        self.assertEqual(task.id, 1)
        retrieved = self.store.get(1)
        self.assertEqual(retrieved.title, "Test task")

    def test_sequential_ids(self):
        t1 = self.store.add(Task("First"))
        t2 = self.store.add(Task("Second"))
        t3 = self.store.add(Task("Third"))
        self.assertEqual(t1.id, 1)
        self.assertEqual(t2.id, 2)
        self.assertEqual(t3.id, 3)

    def test_delete(self):
        task = self.store.add(Task("To delete"))
        self.store.delete(task.id)
        self.assertIsNone(self.store.get(task.id))

    def test_delete_nonexistent(self):
        with self.assertRaises(KeyError):
            self.store.delete(999)

    def test_update(self):
        task = self.store.add(Task("Update me"))
        task.transition("in_progress")
        self.store.update(task)
        retrieved = self.store.get(task.id)
        self.assertEqual(retrieved.state, "in_progress")

    def test_filter_by_state(self):
        self.store.add(Task("Todo 1"))
        t2 = self.store.add(Task("In prog"))
        t2.transition("in_progress")
        self.store.update(t2)
        results = self.store.list_all({"state": "todo"})
        self.assertEqual(len(results), 1)

    def test_filter_by_priority(self):
        self.store.add(Task("Low", priority="low"))
        self.store.add(Task("High", priority="high"))
        results = self.store.list_all({"priority": "high"})
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "High")

    def test_filter_by_tag(self):
        t1 = self.store.add(Task("Tagged", tags=["bug"]))
        self.store.add(Task("No tag"))
        results = self.store.list_all({"tag": "bug"})
        self.assertEqual(len(results), 1)

    def test_search(self):
        self.store.add(Task("Fix login bug"))
        self.store.add(Task("Add feature"))
        results = self.store.list_all({"search": "login"})
        self.assertEqual(len(results), 1)

    def test_count(self):
        self.store.add(Task("A"))
        self.store.add(Task("B"))
        self.assertEqual(self.store.count(), 2)

    def test_persistence(self):
        self.store.add(Task("Persist me"))
        new_store = TaskStore(path=self.tmpfile.name)
        self.assertEqual(new_store.count(), 1)
        self.assertEqual(new_store.get(1).title, "Persist me")

    def test_stats(self):
        self.store.add(Task("A", priority="high"))
        self.store.add(Task("B", priority="low"))
        t3 = self.store.add(Task("C"))
        t3.transition("done")
        self.store.update(t3)
        stats = self.store.stats()
        self.assertEqual(stats["total"], 3)
        self.assertIn("done", stats["by_state"])


if __name__ == "__main__":
    unittest.main()
