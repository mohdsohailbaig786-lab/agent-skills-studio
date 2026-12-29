"""Build deterministic, offline execution plans without running tasks.

Call plan("Draft offer; Review offer; Send offer") to split explicit steps
on semicolons or lines (in order), or pass a goal and structured tasks:
plan("Release", [{"id": "qa", "title": "Test", "priority": 10},
                 {"id": "ship", "title": "Publish", "depends_on": ["qa"]}])
Returns a JSON-compatible goal, ordered task records and planning questions.
An undivided goal needs clarification; invalid graphs raise ValueError.
No network or third-party packages. Run vazir_planner.py --test for checks.
"""

import argparse
import heapq
import re
import unittest


def plan(goal, tasks=None):
    """Order prerequisite-ready tasks by descending priority, then input order."""
    if not isinstance(goal, str) or not goal.strip():
        raise ValueError("goal must be nonempty text")
    goal = goal.strip()
    if tasks is None:
        steps = [re.sub(r"^\s*(?:[-*]\s+|\d+[.)]\s+)", "", line).strip()
                 for line in re.split(r"[;\n]+", goal)]
        steps = [step for step in steps if step]
        tasks = [{"id": f"step-{i + 1}", "title": step,
                  "depends_on": [f"step-{i}"] if i else []}
                 for i, step in enumerate(steps)] if len(steps) > 1 else []
    if not isinstance(tasks, (list, tuple)):
        raise ValueError("tasks must be a list or tuple")
    if not tasks:
        return {"goal": goal, "tasks": [], "questions": [
            "What outcome counts as done, and what concrete steps lead to it?"]}
    records, positions = {}, {}
    for i, task in enumerate(tasks):
        if not isinstance(task, dict):
            raise ValueError(f"task {i + 1} must be a dictionary")
        key, title = task.get("id"), task.get("title")
        priority, deps = task.get("priority", 0), task.get("depends_on", [])
        if not isinstance(key, str) or not key.strip() or not isinstance(title, str) or not title.strip():
            raise ValueError(f"task {i + 1} needs an id and title")
        key = key.strip()
        if key in records:
            raise ValueError(f"duplicate task id: {key}")
        if type(priority) is not int:
            raise ValueError(f"{key}: priority must be an integer")
        if not isinstance(deps, (list, tuple)) or any(
            not isinstance(dep, str) or not dep.strip() for dep in deps
        ):
            raise ValueError(f"{key}: dependencies must be nonempty text IDs")
        records[key] = {"id": key, "title": title.strip(), "priority": priority,
                        "depends_on": list(dict.fromkeys(dep.strip() for dep in deps))}
        positions[key] = i
    followers = {key: [] for key in records}
    remaining = {}
    for key, task in records.items():
        remaining[key] = len(task["depends_on"])
        for dep in task["depends_on"]:
            if dep not in records:
                raise ValueError(f"{key}: unknown dependency {dep}")
            followers[dep].append(key)
    ready = []

    def enqueue(key):
        heapq.heappush(ready, (-records[key]["priority"], positions[key], key))

    for key in records:
        if remaining[key] == 0:
            enqueue(key)
    ordered = []
    while ready:
        _, _, key = heapq.heappop(ready)
        ordered.append(records[key])
        for follower in followers[key]:
            remaining[follower] -= 1
            if remaining[follower] == 0:
                enqueue(follower)
    if len(ordered) != len(records):
        blocked = ", ".join(key for key in records if remaining[key])
        raise ValueError(f"dependency cycle blocks: {blocked}")
    return {"goal": goal, "tasks": ordered, "questions": []}


def selftest():
    """Run the offline planner tests and fail if any assertion fails."""
    class PlannerTests(unittest.TestCase):
        def test_priority_and_prerequisites(self):
            tasks = [{"id": key, "title": key, **extra} for key, extra in [
                ("ship", {"priority": 99, "depends_on": ["qa"]}),
                ("docs", {"priority": 1}), ("qa", {"priority": 2}),
                ("notes", {"priority": 1})]]
            self.assertEqual([t["id"] for t in plan("Release", tasks)["tasks"]],
                             ["qa", "ship", "docs", "notes"])

        def test_messy_steps(self):
            result = plan(" 1. Draft ; ;\n - Review ")
            self.assertEqual([t["title"] for t in result["tasks"]], ["Draft", "Review"])
            self.assertEqual(result["tasks"][1]["depends_on"], ["step-1"])

        def test_duplicate_dependency(self):
            tasks = [{"id": " a ", "title": " First "},
                     {"id": "b", "title": "Second", "depends_on": ["a", " a "]}]
            self.assertEqual(plan("Goal", tasks)["tasks"][1]["depends_on"], ["a"])
            self.assertEqual(tasks[0]["id"], " a ")

        def test_incomplete(self):
            result = plan("Improve onboarding")
            self.assertEqual(result["tasks"], [])
            self.assertTrue(result["questions"])

        def test_unknown_dependency(self):
            with self.assertRaisesRegex(ValueError, "unknown dependency"):
                plan("Goal", [{"id": "a", "title": "A", "depends_on": ["b"]}])

        def test_cycle(self):
            with self.assertRaisesRegex(ValueError, "dependency cycle"):
                plan("Goal", [{"id": "a", "title": "A", "depends_on": ["b"]},
                              {"id": "b", "title": "B", "depends_on": ["a"]}])

        def test_bad_input(self):
            with self.assertRaisesRegex(ValueError, "goal"):
                plan(" ")
            with self.assertRaisesRegex(ValueError, "priority"):
                plan("Goal", [{"id": "a", "title": "A", "priority": True}])
            with self.assertRaisesRegex(ValueError, "duplicate"):
                plan("Goal", [{"id": "a", "title": "A"}, {"id": "a", "title": "B"}])

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PlannerTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", required=True)
    parser.parse_args()
    selftest()
