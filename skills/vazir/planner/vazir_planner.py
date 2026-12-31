"""v22: tags, pending/done aur JSON round-trip ab dastiyab hain.
Naya advisory API: schedule_analysis(plan_steps(...)): baseline CPM timings/slack; done tasks included.

mark_step(plan, id, status), step_progress(plan), export_json(plan) aur
load_json(text) labeled plans ke liye hain; purani queue joon ki toon hai.

v21: plan_steps(goal, tasks=None) se labeled qadam ka naqsha banao.

Har qadam mein priority high/medium/low, depends_on IDs aur estimated_minutes
milte hain. Waqt na diya ho to estimate() ka andaza hai; purane plan() aur
PlannerQueue ka behavior nahin badalta. Naye API ki tafseel plan_steps mein hai.

Build deterministic, offline execution plans without running tasks.

Call plan("Draft offer; Review offer; Send offer") to split explicit steps
on semicolons or lines (in order), or pass a goal and structured tasks:
plan("Release", [{"id": "qa", "title": "Test", "priority": 10},
                 {"id": "ship", "title": "Publish", "depends_on": ["qa"]}])
Returns a JSON-compatible goal, ordered task records and planning questions.
An undivided goal needs clarification; invalid graphs raise ValueError.
For a live in-memory handoff, use queue = PlannerQueue("Draft; Review"),
then task = queue.assign() and task = queue.complete(task["id"]) after success.
Both methods return a task record or None; queue.questions holds clarifications.
Invalid completion raises ValueError without advancing. Do not call complete
for failed work. Default mein caller tasks chalata hai. v19 mein queue.run(worker) se
ThreadPoolExecutor chalta hai; PlannerQueue(goal, tasks, max_workers=2)
parallel opt-in hai. status() har task ki halat deta hai. write_calendar(path)
locked file write deta hai; callbacks shared writes ke liye queue.lock lein.
Structured tasks may include due_date (YYYY-MM-DD). Call
queue.deadline_status(today="2026-12-29") for overdue unfinished tasks and
next_up (active task or next prerequisite-ready task). With no date supplied,
use the local calendar date. Due today is not overdue. Dates do not change
priority or handoffs; invalid dates raise ValueError.
Call estimate({"title": "Release", "description": "Draft; Test; Ship"})
for rough integer minutes (15 here), or estimate("Draft") (5 minutes).
Title/description text only; empty or invalid text raises ValueError. This
advisory heuristic never changes plans or queues; see estimate() for policy.
Call split({"id": "build", "title": "Draft; Test", "member": "Parwaaz"})
for detached sequential subtasks with unchanged owner metadata; or use
split(task, parts=3) for labeled equal shares when no explicit steps exist.
It never mutates existing queues. See split() for validation and graph wiring.
Call queue.workload() for per-member unfinished counts, free/overloaded names
and advisory new-task allocation (no reassignment). See its docstring for policy.
Call queue.progress() for finished, remaining and total task counts and percent.
Active/blocked tasks count as remaining; empty plans report 0.0 percent.
This read-only snapshot never assigns work or changes deadlines or handoffs.
Call queue.overdue(today="2026-12-29") for detached overdue records with
calendar days_late, optional member (from a structured task's member field;
null for missing/blank/nontext values), and a re-plan suggestion. Suggestions
name unfinished prerequisites first or propose reviewing a deadline of today
for unblocked work; they are not estimates or automatic changes. Invalid today
raises ValueError. No network or third-party packages. Run vazir_planner.py --test for checks.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from threading import RLock
from functools import wraps
from pathlib import Path
import heapq
import json
import re
import unittest
from datetime import date, timedelta
from copy import deepcopy


def _date(value, label):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value.strip()):
        raise ValueError(f"{label} must be a valid YYYY-MM-DD date")
    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValueError(f"{label} must be a valid YYYY-MM-DD date") from exc


def estimate(task):
    """Return rough positive integer minutes from a task dict or title string.

    Dicts may contain title and/or description; absent fields mean empty text.
    Present fields must be strings. Empty/bullet-only input raises ValueError.
    Prefer multiple description steps, then multiple title steps (semicolon or
    newline separated, with optional bullets/numbers). Otherwise combine both
    fields as one step. Each step costs 5 minutes per started 120 normalized
    characters, minimum 5 minutes. This is advisory, not a deadline promise:
    no execution, queue mutation, assignment or metadata validation occurs.
    """
    if isinstance(task, str):
        title, description = task, ""
    elif isinstance(task, dict):
        title, description = task.get("title", ""), task.get("description", "")
    else:
        raise ValueError("task must be a dictionary or title string")
    if not isinstance(title, str) or not isinstance(description, str):
        raise ValueError("title and description must be text")

    def steps(text):
        rows = [re.sub(r"^\s*(?:[-*]\s+|\d+[.)]\s+)", "", row).strip()
                for row in re.split(r"[;\n]+", text)]
        return [" ".join(row.split()) for row in rows if row]

    title_steps, description_steps = steps(title), steps(description)
    if len(description_steps) > 1:
        chosen = description_steps
    elif len(title_steps) > 1:
        chosen = title_steps
    else:
        combined = " ".join(title_steps + description_steps)
        if not combined:
            raise ValueError("task needs title or description text")
        chosen = [combined]
    return sum(5 * max(1, (len(step) + 119) // 120) for step in chosen)


def split(task, parts=3):
    """Return detached, sequential subtasks; never alter a plan or queue.

    task is a structured task dict with id/title; member/owner and all other
    metadata are copied unchanged. Explicit description steps (semicolon or
    newline) take precedence over title steps. Otherwise return parts labeled
    equal shares, not time/effort estimates. parts must be an integer 2..1000.
    The first step keeps external prerequisites; later steps require the prior
    step. IDs are <parent>-step-N: callers must check collisions and redirect
    parent dependents to the final step before replacing a task in a graph.
    Missing/invalid id, title, description, dependencies, priority or due_date
    raises ValueError. No execution, reassignment, deadline changes or network.
    """
    if not isinstance(task, dict):
        raise ValueError("task must be a dictionary")
    if type(parts) is not int or not 2 <= parts <= 1000:
        raise ValueError("parts must be an integer from 2 to 1000")
    description = task.get("description", "")
    if not isinstance(description, str):
        raise ValueError("description must be text")
    # Reuse existing validation without requiring external prerequisites here.
    validated = plan("Split task", [dict(task, depends_on=[])])["tasks"][0]
    key = validated["id"]
    deps = task.get("depends_on", [])
    if not isinstance(deps, (list, tuple)) or any(
        not isinstance(dep, str) or not dep.strip() for dep in deps
    ):
        raise ValueError("dependencies must be nonempty text IDs")
    deps = list(dict.fromkeys(dep.strip() for dep in deps))
    if key in deps:
        raise ValueError("task cannot depend on itself")
    titles = []
    for text in (description, validated["title"]):
        candidates = [re.sub(r"^\s*(?:[-*]\s+|\d+[.)]\s+)", "", line).strip()
                      for line in re.split(r"[;\n]+", text)]
        candidates = [line for line in candidates if line]
        if len(candidates) > 1:
            titles = candidates
            break
    if not titles:
        titles = [f"{validated['title']} (part {i + 1}/{parts})"
                  for i in range(parts)]
    ids = [f"{key}-step-{i + 1}" for i in range(len(titles))]
    if set(ids).intersection(deps):
        raise ValueError("generated step ID collides with a prerequisite")
    result = []
    for i, title in enumerate(titles):
        step = deepcopy(task)
        step.update(id=ids[i], title=title,
                    depends_on=deps[:] if i == 0 else [ids[i - 1]])
        result.append(step)
    return result


def priority(tasks, today=None):
    """Return detached advisory ranks (1 first), never change plan priorities.

    Earlier deadlines win (undated last); equal deadlines favor larger rough
    estimates, then input order. Overdue work comes first. Dependency readiness
    is deliberately unchanged: use queue.assign() for executable work.
    tasks is a list/tuple of structured tasks; malformed graphs/text/dates fail
    with ValueError. Optional description is used by estimate().
    """
    if today is not None:
        _date(today, "today")
    if not isinstance(tasks, (list, tuple)):
        raise ValueError("tasks must be a list or tuple")
    validated = plan("Priority ranking", tasks)["tasks"]
    by_id = {task["id"]: task for task in validated}
    rows = []
    for task in tasks:
        row = deepcopy(task)
        row.update(by_id[task["id"].strip()])
        row["estimated_minutes"] = estimate(task)
        rows.append(row)
    rows.sort(key=lambda row: (row.get("due_date", "9999-12-31"),
                               -row["estimated_minutes"]))
    for rank, row in enumerate(rows, 1):
        row["rank"] = rank
    return rows


def recurring(task, start=None, days=7):
    """Expand an independent task into 1..366 daily task records.

    Example: PlannerQueue("Daily", recurring({"id": "read", "title": "Read"},
    "2026-12-30", 3)). Returns detached copies with id <id>@YYYY-MM-DD and
    due_date per occurrence; metadata is retained. Days are independent, not
    chained: a missed day does not block tomorrow. Nonempty prerequisites are
    rejected (expand a whole dependency graph separately). start defaults to
    local today and overrides a valid existing due_date. No scheduler, network
    or automatic execution. Invalid input/overflow raises ValueError atomically.
    """
    if not isinstance(task, dict):
        raise ValueError("recurring task must be a dictionary")
    if type(days) is not int or not 1 <= days <= 366:
        raise ValueError("days must be an integer from 1 to 366")
    row = plan("Recurring", [task])["tasks"][0]
    if row["depends_on"]:
        raise ValueError("recurring task must be independent")
    first = date.today() if start is None else _date(start, "start")
    result = []
    try:
        for i in range(days):
            day = (first + timedelta(days=i)).isoformat()
            item = deepcopy(task)
            item.update(row)
            item.update(id=f"{row['id']}@{day}", due_date=day)
            result.append(item)
    except OverflowError as exc:
        raise ValueError("recurrence extends beyond supported dates") from exc
    return result


def plan_steps(goal, tasks=None):
    """v21: har qadam ki priority, depends_on aur estimated_minutes wapas do.

    priority sirf high/medium/low hai; na di ho to medium. Pehle sirf tayyar
    qadam priority se chune jate hain, barabari par asal tarteeb rehti hai.
    depends_on mein pehle mukammal hone wale qadam ke IDs dein; ghalat IDs
    aur chakkar plan() ki tarah ValueError dete hain. estimated_minutes ek
    musbat integer hai; na dein to estimate() title/description se andaza dega.
    Yeh waqt sirf mashwara hai, deadline ya chalne ki guarantee nahin.
    Misal: plan_steps("Draft; Review") do silsilawar qadam deta hai.
    Structured tasks mein id/title lazmi hain. Input nahin badalta; koi kaam
    nahin chalta. Purane plan(), PlannerQueue aur numeric priorities joon ke
    toon hain; naye labeled qadam ke liye yeh alag darwaza istemal karein.
    """
    ranks = {"high": 2, "medium": 1, "low": 0}
    prepared = None
    metadata = {}
    if tasks is not None:
        if not isinstance(tasks, (list, tuple)):
            raise ValueError("tasks must be a list or tuple")
        prepared = []
        for task in tasks:
            if not isinstance(task, dict):
                raise ValueError("task must be a dictionary")
            row = deepcopy(task)
            label = row.get("priority", "medium")
            if not isinstance(label, str) or label not in ranks:
                raise ValueError("priority must be high, medium or low")
            minutes = row.get("estimated_minutes")
            if "estimated_minutes" in row:
                if type(minutes) is not int or minutes <= 0:
                    raise ValueError("estimated_minutes must be a positive integer")
            else:
                minutes = estimate(row)
            row["priority"] = ranks[label]
            prepared.append(row)
            key = row.get("id")
            if isinstance(key, str):
                metadata[key.strip()] = (label, minutes, *_step_state(row))
    result = plan(goal, prepared)
    for row in result["tasks"]:
        label, minutes, tags, status = metadata.get(row["id"], ("medium", None, [], "pending"))
        row["tags"] = tags
        row["status"] = status
        row["priority"] = label
        row["estimated_minutes"] = estimate(row["title"]) if minutes is None else minutes
    return result


def _step_state(task):
    """Tags saaf aur yakta karo; halat sirf pending ya done rakho."""
    tags = task.get("tags", [])
    if not isinstance(tags, (list, tuple)) or any(
        not isinstance(tag, str) or not tag.strip() for tag in tags
    ):
        raise ValueError("tags must be a list of nonempty text")
    status = task.get("status", "pending")
    if not isinstance(status, str) or status not in ("pending", "done"):
        raise ValueError("status must be pending or done")
    return list(dict.fromkeys(tag.strip() for tag in tags)), status


def _step_plan(value):
    """Labeled plan ki jaanch karo aur alag naqal do; input na badlo."""
    if not isinstance(value, dict) or not {"goal", "tasks", "questions"} <= value.keys():
        raise ValueError("plan needs goal, tasks and questions")
    if not isinstance(value["tasks"], list):
        raise ValueError("tasks must be a list")
    questions = value["questions"]
    if not isinstance(questions, list) or any(not isinstance(q, str) for q in questions):
        raise ValueError("questions must be a list of text")
    result = plan_steps(value["goal"], value["tasks"])
    result["questions"] = list(questions)
    return result


def mark_step(value, step_id, status="done"):
    """Qadam pending ya done karo aur naya plan do; queue na chalao.

    Yeh sirf tracking hai: dependency ki tarteeb aur execution nahin badalti.
    Wapas pending karna bhi jaiz hai. Ghalat ID ya halat par ValueError hai.
    """
    result = _step_plan(value)
    if not isinstance(step_id, str) or not step_id.strip():
        raise ValueError("step_id must be nonempty text")
    _, status = _step_state({"status": status})
    for task in result["tasks"]:
        if task["id"] == step_id.strip():
            task["status"] = status
            return result
    raise ValueError("unknown step_id")


def step_progress(value):
    """Done aur pending gino; khali plan ka percent sifar rakho."""
    rows = _step_plan(value)["tasks"]
    done = sum(row["status"] == "done" for row in rows)
    return {"done": done, "pending": len(rows) - done, "total": len(rows),
            "percent": round(100.0 * done / len(rows), 2) if rows else 0.0}


def export_json(value):
    """Jaanch shuda labeled plan ko JSON matn mein do; file na likho."""
    return json.dumps(_step_plan(value), ensure_ascii=False, indent=2, allow_nan=False)


def load_json(text):
    """JSON matn se labeled plan lao; kharab graph ya halat qabool na karo."""
    if not isinstance(text, str):
        raise ValueError("JSON must be text")
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("invalid JSON constant")
    try:
        value = json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)
    except (ValueError, RecursionError) as exc:
        raise ValueError("invalid plan JSON") from exc
    return _step_plan(value)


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
        if "due_date" in task:
            records[key]["due_date"] = _date(task["due_date"], f"{key}: due_date").isoformat()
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



_FILE_LOCK = RLock()


def _locked(method):
    """Queue ki mushtarka halat ko dobara lag sakne wale lock se bachao."""
    @wraps(method)
    def guarded(self, *args, **kwargs):
        with self.lock:
            return method(self, *args, **kwargs)
    return guarded


class PlannerQueue:
    """v19: pehle aik task; max_workers se mehdood parallel kaam chalao."""

    def __init__(self, goal, tasks=None, max_workers=1):
        if type(max_workers) is not int or max_workers < 1:
            raise ValueError("max_workers must be a positive integer")
        self.max_workers = max_workers
        self.lock = RLock()
        self._running = False
        self._failed = {}
        result = plan(goal, tasks)
        self.questions = result["questions"]
        self._graph = {t["id"]: deepcopy(t) for t in result["tasks"]}
        self._members = {task["id"].strip(): task["member"].strip()
                         for task in (tasks or ())
                         if isinstance(task.get("member"), str) and task["member"].strip()}
        positions = ({task["id"].strip(): i for i, task in enumerate(tasks)}
                     if tasks is not None else
                     {task["id"]: i for i, task in enumerate(result["tasks"])})
        self._pending = sorted(result["tasks"],
                               key=lambda task: (-task["priority"], positions[task["id"]]))
        self._done = set()
        self._archive = []
        self._notes = {}
        self._active = {}

    @_locked
    def _claim(self):
        """Khaali jagah ho to sirf mukammal dependencies wala task uthao."""
        if len(self._active) < self.max_workers:
            for index, task in enumerate(self._pending):
                if self._done.issuperset(task["depends_on"]):
                    self._active[task["id"]] = self._pending.pop(index)
                    return deepcopy(task)
        return None

    @_locked
    def assign(self):
        """Manual task do; default mein pehle wala handoff barqarar rakho."""
        if self._running:
            raise RuntimeError("run owns task assignment")
        task = self._claim()
        if task is None and self._active:
            task = next(iter(self._active.values()))
        return deepcopy(task)

    @_locked
    def status(self, task_id=None):
        """Har task ki detached halat do; na-kaam prerequisite aage nahin kholta."""
        states = {}
        for key, task in self._graph.items():
            states[key] = ("completed" if key in self._done else
                           "failed" if key in self._failed else
                           "running" if key in self._active else
                           "pending" if self._done.issuperset(task["depends_on"]) else
                           "blocked")
        return states if task_id is None else states[self._note_key(task_id)]

    @_locked
    def write_calendar(self, path):
        """Calendar ko queue aur mushtarka file lock ke andar likho."""
        with _FILE_LOCK:
            return Path(path).write_bytes(self.calendar_export().encode("utf-8"))

    def run(self, worker):
        """worker(task) chalao; default serial, max_workers=2 se parallel.

        Callback ko detached task milta hai; usay queue.complete nahin karna.
        Sirf kamyab tasks dependencies kholte hain. Nakaami errors mein aati
        hai, baqi azad kaam jari rehta hai. Results task ID se milte hain.
        Callback ke mushtarka state/file writes ke liye with queue.lock lagao;
        callbacks ka poora kaam lock mein na rakho warna parallelism rukegi.
        Pool har run ke baad band hota hai; manual active work pe run mana hai.
        """
        if not callable(worker):
            raise ValueError("worker must be callable")
        with self.lock:
            if self._running or self._active:
                raise RuntimeError("queue already has active work")
            self._running = True
        results, errors, futures = {}, {}, {}
        try:
            with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
                while True:
                    with self.lock:
                        while len(futures) < self.max_workers:
                            task = self._claim()
                            if task is None:
                                break
                            futures[pool.submit(worker, task)] = task["id"]
                    if not futures:
                        break
                    finished, _ = wait(futures, return_when=FIRST_COMPLETED)
                    for future in finished:
                        key = futures.pop(future)
                        try:
                            result = future.result()
                        except Exception as exc:
                            with self.lock:
                                errors[key] = str(exc)
                                self._failed[key] = self._active.pop(key)
                        else:
                            with self.lock:
                                results[key] = result
                                self._finish(key)
        finally:
            with self.lock:
                # Agar coordinator ruk jaye to adhoore tasks dobara pending hon.
                self._pending[0:0] = list(self._active.values())
                self._active.clear()
                self._running = False
        return {"results": results, "errors": errors, "status": self.status()}

    @_locked
    def reschedule(self, task_id, new_date, today=None):
        """Move one overdue unfinished task to today or later, atomically.

        Whitespace is trimmed; missing/done/not-overdue IDs and invalid dates
        raise ValueError without changing handoffs, priorities or dependencies.
        Return a detached updated task. No automatic execution occurs.
        """
        day = date.today() if today is None else _date(today, "today")
        target = _date(new_date, "new_date")
        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("task_id must be nonempty text")
        rows = list(self._active.values()) + self._pending + list(self._failed.values())
        task = next((t for t in rows if t["id"] == task_id.strip()), None)
        if task is None or "due_date" not in task or task["due_date"] >= day.isoformat():
            raise ValueError("task must be unfinished and overdue")
        if target < day:
            raise ValueError("new_date must be today or later")
        task["due_date"] = target.isoformat()
        return deepcopy(task)

    @_locked
    def dependencies(self, task_id, after_id):
        """Add A-before-B: dependencies("B", "A"). Return B detached.

        Existing edges are idempotent. Missing IDs, cycles, completed or active
        targets raise ValueError atomically; handoff order stays compatible.
        """
        if any(not isinstance(x, str) or not x.strip() for x in (task_id, after_id)):
            raise ValueError("dependency IDs must be nonempty text")
        task_id, after_id = task_id.strip(), after_id.strip()
        rows = deepcopy(self._graph)
        if task_id not in rows or after_id not in rows:
            raise ValueError("unknown dependency ID")
        if task_id in self._done or (task_id in self._active or task_id in self._failed):
            raise ValueError("target must be pending")
        deps = rows[task_id]["depends_on"]
        if after_id not in deps:
            deps.append(after_id)
        plan("Validate dependencies", list(rows.values()))
        task = next(t for t in self._pending if t["id"] == task_id)
        task["depends_on"] = deps[:]
        self._graph = rows
        return deepcopy(task)

    @_locked
    def agenda(self, today=None):
        """Return today's detached unfinished list, without assigning anything.

        Include overdue, due-today and undated tasks; exclude future deadlines.
        Order by due date (undated last), then existing queue order. Each row
        includes blocked_by unfinished prerequisites; blocked work is not ready.
        Invalid today raises ValueError. Completed tasks are never included.
        """
        day = (date.today() if today is None else _date(today, "today")).isoformat()
        rows = list(self._active.values()) + self._pending + list(self._failed.values())
        result = []
        for task in rows:
            if task.get("due_date", day) <= day:
                row = deepcopy(task)
                row["blocked_by"] = [d for d in task["depends_on"] if d not in self._done]
                result.append(row)
        return sorted(result, key=lambda t: ("due_date" not in t, t.get("due_date", "")))

    daily_agenda = agenda

    @_locked
    def weekly_view(self, start=None):
        """Return seven calendar days starting at start (default local today).

        Detached dictionary: days maps ISO dates to unfinished due tasks;
        overdue and undated are separate lists, not duplicated daily. Future
        work outside the interval is omitted. Never assigns or mutates tasks.
        Invalid or overflowing dates raise ValueError.
        """
        first = date.today() if start is None else _date(start, "start")
        try:
            days = {(first + timedelta(days=i)).isoformat(): [] for i in range(7)}
        except OverflowError as exc:
            raise ValueError("week extends beyond supported dates") from exc
        result = {"days": days, "overdue": [], "undated": []}
        rows = list(self._active.values()) + self._pending + list(self._failed.values())
        for task in rows:
            due = task.get("due_date")
            if due is None:
                result["undated"].append(deepcopy(task))
            elif due < first.isoformat():
                result["overdue"].append(deepcopy(task))
            elif due in days:
                days[due].append(deepcopy(task))
        return result

    @_locked
    def time_blocks(self, today=None):
        """Group today's ready agenda into morning/afternoon/evening blocks.

        Advisory count-based thirds, not clock appointments or time promises.
        Preserve agenda order; blocked tasks are reported separately and never
        scheduled ahead of prerequisites. Detached output, no queue mutation.
        """
        rows = self.agenda(today)
        ready = [t for t in rows if not t["blocked_by"]]
        result = {"morning": [], "afternoon": [], "evening": [],
                  "blocked": [t for t in rows if t["blocked_by"]]}
        width = max(1, (len(ready) + 2) // 3)
        labels = ("morning", "afternoon", "evening")
        for i, task in enumerate(ready):
            result[labels[min(2, i // width)]].append(task)
        return result

    @_locked
    def done_archive(self):
        """Return completed task snapshots in completion order, detached.

        Completion removes work from the live queue as before, but preserves
        task records here. Invalid completion never archives or advances work.
        This in-memory history does not persist to disk or prune _done IDs.
        """
        return deepcopy(self._archive)

    @_locked
    def add_note(self, task_id, text):
        """Append a trimmed nonempty note to an unfinished task; return notes.

        Notes are separate from task priority, title and dependency metadata.
        Unknown/completed IDs or nontext/empty notes raise ValueError with no
        mutation. Read notes(task_id) for a detached list, including done work.
        """
        key = self._note_key(task_id)
        if key in self._done:
            raise ValueError("completed task notes are read-only")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("note must be nonempty text")
        self._notes.setdefault(key, []).append(text.strip())
        return self.notes(key)

    @_locked
    def _note_key(self, task_id):
        if not isinstance(task_id, str) or task_id.strip() not in self._graph:
            raise ValueError("unknown task ID")
        return task_id.strip()

    @_locked
    def notes(self, task_id):
        """Return detached note text for any known task, even after completion."""
        return self._notes.get(self._note_key(task_id), [])[:]

    @_locked
    def calendar_export(self):
        """Return RFC 5545 .ics text for unfinished tasks with due dates.

        Example: Path("agenda.ics").write_bytes(q.calendar_export().encode("utf-8"))
        Each deadline becomes an all-day VEVENT (not a promised time block).
        Undated/completed tasks are omitted; notes become DESCRIPTION. Stable
        ID-based UIDs and a fixed epoch DTSTAMP make exports deterministic.
        Escapes text, folds UTF-8 lines to 75 octets and uses CRLF. No disk or
        network side effects. Unsupported end-date overflow raises ValueError.
        """
        def escape(text):
            return (text.replace("\\", "\\\\").replace("\r\n", "\n")
                    .replace("\r", "\n").replace("\n", "\\n")
                    .replace(";", "\\;").replace(",", "\\,"))

        def fold(text):
            lines, line, size = [], "", 0
            for char in text:
                width = len(char.encode("utf-8"))
                if size + width > 75:
                    lines.append(line)
                    line, size = " ", 1
                line += char
                size += width
            return "\r\n".join(lines + [line])

        lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Vazir//Planner//EN",
                 "CALSCALE:GREGORIAN"]
        rows = list(self._active.values()) + self._pending + list(self._failed.values())
        for task in rows:
            if "due_date" not in task:
                continue
            due = date.fromisoformat(task["due_date"])
            try:
                end = due + timedelta(days=1)
            except OverflowError as exc:
                raise ValueError("calendar end date exceeds supported dates") from exc
            lines.extend(["BEGIN:VEVENT", "UID:" + task["id"].encode("utf-8").hex() + "@vazir.local",
                          "DTSTAMP:19700101T000000Z",
                          "DTSTART;VALUE=DATE:" + due.isoformat().replace("-", ""),
                          "DTEND;VALUE=DATE:" + end.isoformat().replace("-", ""),
                          "SUMMARY:" + escape(task["title"])])
            notes = self.notes(task["id"])
            if notes:
                lines.append("DESCRIPTION:" + escape("\n".join(notes)))
            lines.append("END:VEVENT")
        lines.append("END:VCALENDAR")
        return "\r\n".join(fold(line) for line in lines) + "\r\n"

    export_calendar = calendar_export

    @_locked
    def workload(self, members=None, overload_threshold=2):
        """Return advisory unfinished-task counts without changing assignments.

        Active and dependency-blocked tasks count; completed tasks do not.
        Default roster: the six Studio members. An explicit list/tuple extends
        the roster discovered from task member labels (trimmed, case-sensitive).
        Missing/invalid task member labels count as unassigned, never as free.
        Free means zero unfinished tasks; overloaded means strictly more than
        overload_threshold (default 2, a count policy, not a capacity estimate).
        Suggestions prefer zero-load members, otherwise all least-loaded ones.
        They concern NEW work only and never bypass prerequisites or reassign.
        Invalid roster/threshold raises ValueError. Returned containers detach.
        """
        if members is None:
            members = ("Shaheen", "Toofan", "Bijli", "Sitara", "Kohinoor", "Parwaaz")
        if not isinstance(members, (list, tuple)) or any(
            not isinstance(member, str) or not member.strip() for member in members
        ):
            raise ValueError("members must be a list or tuple of nonempty names")
        if type(overload_threshold) is not int or overload_threshold < 0:
            raise ValueError("overload_threshold must be a nonnegative integer")
        counts = dict.fromkeys([member.strip() for member in members], 0)
        for member in self._members.values():
            counts.setdefault(member, 0)
        unassigned = 0
        unfinished = list(self._active.values()) + self._pending + list(self._failed.values())
        for task in unfinished:
            member = self._members.get(task["id"])
            if member is None:
                unassigned += 1
            else:
                counts[member] += 1
        least = min(counts.values()) if counts else None
        preferred = [member for member, count in counts.items() if count == least]
        return {
            "pending_counts": counts,
            "unassigned": unassigned,
            "free": [member for member, count in counts.items() if count == 0],
            "overloaded": [member for member, count in counts.items()
                           if count > overload_threshold],
            "overload_threshold": overload_threshold,
            "suggestion": {"action": "assign_new_tasks", "members": preferred}
                          if preferred else None,
        }

    @_locked
    def progress(self):
        """Return a detached, task-count snapshot without assigning work.

        Active and blocked tasks remain unfinished. An empty/undivided plan
        reports zero percent, not completed work. Percent is rounded to 2 dp.
        """
        finished = len(self._done)
        remaining = len(self._pending) + len(self._active) + len(self._failed)
        total = finished + remaining
        return {"finished": finished, "remaining": remaining, "total": total,
                "percent": round(100 * finished / total, 2) if total else 0.0}

    @_locked
    def deadline_status(self, today=None):
        """Inspect overdue work and next up without changing the queue."""
        day = (date.today() if today is None else _date(today, "today")).isoformat()
        unfinished = list(self._active.values()) + self._pending + list(self._failed.values())
        overdue = sorted(
            (task for task in unfinished if "due_date" in task and task["due_date"] < day),
            key=lambda task: task["due_date"],
        )
        next_task = next(iter(self._active.values()), None) or next(
            (task for task in self._pending if self._done.issuperset(task["depends_on"])), None
        )

        def copy(task):
            return dict(task, depends_on=task["depends_on"][:])

        return {
            "overdue": [copy(task) for task in overdue],
            "warnings": [f"{task['id']} overdue (due {task['due_date']})" for task in overdue],
            "next_up": copy(next_task) if next_task is not None else None,
        }

    @_locked
    def overdue(self, today=None):
        """Report late unfinished tasks and advisory, dependency-safe next steps."""
        day = date.today() if today is None else _date(today, "today")
        rows = self.deadline_status(day.isoformat())["overdue"]
        for task in rows:
            blocked = [dep for dep in task["depends_on"] if dep not in self._done]
            suggestion = ({"action": "finish_prerequisites", "task_ids": blocked} if blocked else
                          {"action": "review_deadline", "suggested_due_date": day.isoformat()})
            task.update(days_late=(day - date.fromisoformat(task["due_date"])).days,
                        member=self._members.get(task["id"]), suggestion=suggestion)
        return rows

    @_locked
    def _finish(self, task_id):
        """Active task ko archive karo; naya kaam khud assign na karo."""
        if task_id not in self._active:
            raise ValueError("completion must name the active task")
        archived = deepcopy(self._active[task_id])
        if self._notes.get(task_id):
            archived["notes"] = self.notes(task_id)
        self._archive.append(archived)
        self._done.add(task_id)
        del self._active[task_id]

    @_locked
    def complete(self, task_id):
        """Manual kamyabi darj karo aur pehle jaisa agla task do."""
        if self._running:
            raise RuntimeError("run owns task completion")
        self._finish(task_id)
        return self.assign()


def spawn_subagents(task, count, *, worker, enabled=False, max_workers=4):
    """Caller ka worker chalao; enabled=True hi task ko azad hisson mein baante.

    Wazeh steps hon to unki tadaad count ke barabar ho; warna numbered
    hisse milte hain. Sirf aapas mein azad kaam ke liye istemal karo.
    Bahari prerequisites wala task pehle caller ko resolve karna hoga.
    Jawab mein har ID ki halat, nakaamiyan aur hisson ki tarteeb mein
    kamyab results ki ek list milti hai. Default mein asal task ek baar chale.
    """
    if type(enabled) is not bool:
        raise ValueError("enabled must be a boolean")
    if not isinstance(task, dict) or task.get("depends_on", []):
        raise ValueError("task must be a dictionary without external dependencies")
    if not enabled:
        run = PlannerQueue("Sub-agents off", [task]).run(worker)
    else:
        parts = split(task, parts=count)
        if len(parts) != count:
            raise ValueError("explicit step count must match sub-agent count")
        if type(max_workers) is not int or not 1 <= max_workers <= 32:
            raise ValueError("max_workers must be an integer from 1 to 32")
        for part in parts:
            part["depends_on"] = []
        run = PlannerQueue("Sub-agents", parts,
                           max_workers=min(count, max_workers)).run(worker)
    run["merged"] = [run["results"][key] for key in run["status"]
                     if key in run["results"]]
    if enabled:
        run["merged"] = [run["results"][part["id"]] for part in parts
                         if part["id"] in run["results"]]
    return run


def schedule_analysis(value):
    """Return CPM timings in minutes for a validated plan_steps() result.

    Unlimited workers, zero handoff time, full baseline (done tasks included).
    This is an advisory lower bound, not a resource schedule or deadline.
    All zero-slack tasks are critical, including parallel tied paths.
    Input is never mutated; existing graph/estimate validation is reused.
    """
    rows = _step_plan(value)["tasks"]
    early, children = {}, {row["id"]: [] for row in rows}
    for row in rows:
        key = row["id"]
        start = max((early[dep][1] for dep in row["depends_on"]), default=0)
        early[key] = (start, start + row["estimated_minutes"])
        for dep in row["depends_on"]:
            children[dep].append(key)
    duration = max((end for start, end in early.values()), default=0)
    late = {}
    for row in reversed(rows):
        key = row["id"]
        finish = min((late[child][0] for child in children[key]), default=duration)
        late[key] = (finish - row["estimated_minutes"], finish)
    timings = []
    for row in rows:
        key = row["id"]
        timings.append({"id": key, "earliest_start": early[key][0],
                        "earliest_finish": early[key][1],
                        "latest_start": late[key][0], "latest_finish": late[key][1],
                        "slack_minutes": late[key][0] - early[key][0]})
    return {"duration_minutes": duration,
            "work_minutes": sum(row["estimated_minutes"] for row in rows),
            "critical_tasks": [row["id"] for row in timings if row["slack_minutes"] == 0],
            "tasks": timings}


def _schedule_analysis_selftest():
    p = plan_steps("Release", [
        {"id": "a", "title": "A", "estimated_minutes": 3},
        {"id": "b", "title": "B", "estimated_minutes": 5, "depends_on": ["a"]},
        {"id": "c", "title": "C", "estimated_minutes": 2, "depends_on": ["a"]},
        {"id": "d", "title": "D", "estimated_minutes": 1, "depends_on": ["b", "c"]}])
    before = deepcopy(p)
    report = schedule_analysis(p)
    assert p == before and report["duration_minutes"] == 9
    assert report["work_minutes"] == 11 and report["critical_tasks"] == ["a", "b", "d"]
    by_id = {row["id"]: row for row in report["tasks"]}
    assert by_id["c"]["slack_minutes"] == 3
    assert by_id["d"]["earliest_start"] == 8
    assert schedule_analysis(mark_step(p, "a"))["duration_minutes"] == 9
    tied = plan_steps("Parallel", [{"id": k, "title": k, "estimated_minutes": 2} for k in ("x", "y")])
    assert schedule_analysis(tied)["critical_tasks"] == ["x", "y"]
    empty = schedule_analysis(plan_steps("Clarify"))
    assert empty == {"duration_minutes": 0, "work_minutes": 0, "critical_tasks": [], "tasks": []}
    report["tasks"][0]["id"] = "changed"
    assert p == before
    for bad in (None, {}, {**p, "tasks": [{"id": "a", "title": "A", "depends_on": ["a"]}]},
                {**p, "tasks": [{"id": "a", "title": "A", "estimated_minutes": True}]}):
        try:
            schedule_analysis(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid schedule accepted")
    print("PLANNER schedule_analysis selftest PASS")


def dependency_impact(value, task_ids):
    """Report downstream change/retest scope for selected plan_steps IDs.

    Shortest dependency-edge distances, in plan order; roots have distance 0.
    Includes done tasks deliberately: a changed prerequisite may need retesting.
    Other ancestors and independent tasks are not impacted. This is advisory,
    not execution, automatic reopening, or a duration/delay prediction.
    Empty selection is valid; unknown/duplicate IDs raise ValueError.
    """
    rows = _step_plan(value)['tasks']
    if not isinstance(task_ids, (list, tuple)) or any(
            not isinstance(key, str) or not key.strip() for key in task_ids):
        raise ValueError('task_ids must be a list or tuple of nonempty IDs')
    roots = [key.strip() for key in task_ids]
    known = {row['id'] for row in rows}
    if len(set(roots)) != len(roots) or not set(roots) <= known:
        raise ValueError('duplicate or unknown task ID')
    distances = dict.fromkeys(roots, 0)
    for row in rows:
        key = row['id']
        if key in distances:
            continue
        upstream = [distances[dep] for dep in row['depends_on'] if dep in distances]
        if upstream:
            distances[key] = 1 + min(upstream)
    return {'roots': [row['id'] for row in rows if row['id'] in roots],
            'affected': [{'id': row['id'], 'distance': distances[row['id']]}
                         for row in rows if row['id'] in distances and row['id'] not in roots],
            'affected_work_minutes': sum(row['estimated_minutes'] for row in rows
                                        if row['id'] in distances and row['id'] not in roots)}


def _dependency_impact_selftest():
    p = plan_steps('Retest', [
        {'id': 'a', 'title': 'A', 'estimated_minutes': 2},
        {'id': 'b', 'title': 'B', 'estimated_minutes': 3, 'depends_on': ['a']},
        {'id': 'c', 'title': 'C', 'estimated_minutes': 4, 'depends_on': ['b', 'a']},
        {'id': 'x', 'title': 'Independent', 'estimated_minutes': 9}])
    before = deepcopy(p)
    report = dependency_impact(p, [' a '])
    assert report == {'roots': ['a'], 'affected': [
        {'id': 'b', 'distance': 1}, {'id': 'c', 'distance': 1}], 'affected_work_minutes': 7}
    assert dependency_impact(p, ['b'])['affected'] == [{'id': 'c', 'distance': 1}]
    assert dependency_impact(p, ['a', 'c'])['affected'] == [{'id': 'b', 'distance': 1}]
    assert dependency_impact(mark_step(p, 'b'), ['a']) == report
    assert dependency_impact(p, []) == {'roots': [], 'affected': [], 'affected_work_minutes': 0}
    report['affected'][0]['id'] = 'changed'
    assert p == before
    for bad in (None, 'a', [True], ['missing'], ['a', ' a '], ['']):
        try:
            dependency_impact(p, bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid impact selection accepted')
    try:
        dependency_impact({}, [])
    except ValueError:
        pass
    else:
        raise AssertionError('invalid plan accepted')
    print('PLANNER dependency_impact selftest PASS')


def readiness_audit(value):
    """Audit tracked completion against direct prerequisites, without execution.

    Ready/blocked contain pending IDs; inconsistent contains done IDs with
    unfinished direct prerequisites. Does not reopen tasks or enforce workflow.
    Input uses the validated plan_steps format; returned lists are detached.
    """
    rows = _step_plan(value)['tasks']
    done = {r['id'] for r in rows if r['status'] == 'done'}
    result = {'ready': [], 'blocked': [], 'inconsistent': []}
    for row in rows:
        missing = [dep for dep in row['depends_on'] if dep not in done]
        if row['status'] == 'done':
            if missing:
                result['inconsistent'].append({'id': row['id'], 'unfinished': missing})
        elif missing:
            result['blocked'].append({'id': row['id'], 'unfinished': missing})
        else:
            result['ready'].append(row['id'])
    return result


def _readiness_audit_selftest():
    p = plan_steps('Audit', [{'id': 'a', 'title': 'A'},
        {'id': 'b', 'title': 'B', 'depends_on': ['a']},
        {'id': 'c', 'title': 'C', 'depends_on': ['b']}])
    before = deepcopy(p)
    assert readiness_audit(p) == {'ready': ['a'], 'blocked': [
        {'id': 'b', 'unfinished': ['a']}, {'id': 'c', 'unfinished': ['b']}], 'inconsistent': []}
    q = mark_step(p, 'b')
    assert readiness_audit(q) == {'ready': ['a', 'c'], 'blocked': [],
        'inconsistent': [{'id': 'b', 'unfinished': ['a']}]}
    assert readiness_audit(mark_step(q, 'a'))['inconsistent'] == []
    assert readiness_audit(plan_steps('Empty', [])) == {'ready': [], 'blocked': [], 'inconsistent': []}
    report = readiness_audit(p)
    report['blocked'][0]['unfinished'].clear()
    assert p == before
    for bad in (None, {}, {'goal': 'G', 'tasks': [], 'questions': 'bad'}):
        try:
            readiness_audit(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid plan accepted')



def prerequisite_closure(value, task_ids):
    """Return all transitive prerequisites once, in validated plan order.

    Selected roots are excluded even when one is another root's prerequisite.
    Done prerequisites remain visible; pending_work_minutes counts only pending
    ancestors. No status change, execution, retest scope or duration prediction.
    """
    rows = _step_plan(value)['tasks']
    if not isinstance(task_ids, (list, tuple)) or any(
            not isinstance(k, str) or not k.strip() or k != k.strip() for k in task_ids):
        raise ValueError('task_ids must contain trimmed nonempty IDs')
    roots = set(task_ids)
    known = {r['id']: r for r in rows}
    if len(roots) != len(task_ids) or not roots <= known.keys():
        raise ValueError('unknown or duplicate task ID')
    needed, todo = set(), list(task_ids)
    while todo:
        for dep in known[todo.pop()]['depends_on']:
            if dep not in needed:
                needed.add(dep)
                todo.append(dep)
    ancestors = [r for r in rows if r['id'] in needed - roots]
    return {'roots': [r['id'] for r in rows if r['id'] in roots],
            'prerequisites': [r['id'] for r in ancestors],
            'pending': [r['id'] for r in ancestors if r['status'] == 'pending'],
            'pending_work_minutes': sum(r['estimated_minutes'] for r in ancestors
                                        if r['status'] == 'pending')}


def _prerequisite_closure_selftest():
    p = plan_steps('Prepare', [
        {'id': 'a', 'title': 'A', 'estimated_minutes': 2},
        {'id': 'b', 'title': 'B', 'depends_on': ['a'], 'estimated_minutes': 3},
        {'id': 'c', 'title': 'C', 'depends_on': ['a'], 'estimated_minutes': 4},
        {'id': 'd', 'title': 'D', 'depends_on': ['b', 'c']},
        {'id': 'x', 'title': 'Independent'}])
    p = mark_step(p, 'a')
    before = deepcopy(p)
    r = prerequisite_closure(p, ['d'])
    assert r == {'roots': ['d'], 'prerequisites': ['a', 'b', 'c'],
                 'pending': ['b', 'c'], 'pending_work_minutes': 7}
    assert prerequisite_closure(p, ['d', 'b'])['prerequisites'] == ['a', 'c']
    assert prerequisite_closure(p, ['a'])['prerequisites'] == []
    assert prerequisite_closure(p, [])['pending_work_minutes'] == 0
    assert prerequisite_closure(plan_steps('Clarify'), [])['roots'] == []
    r['pending'].append('changed')
    assert p == before
    for bad in (None, 'd', ['unknown'], ['a', 'a'], [True], [' a']):
        try:
            prerequisite_closure(p, bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid selection accepted')
    try:
        prerequisite_closure({}, [])
    except ValueError:
        pass
    else:
        raise AssertionError('invalid plan accepted')
    print('PLANNER prerequisite_closure selftest PASS')


def tag_effort(value):
    """Summarize labeled-plan work by tag, with a separate untagged bucket.

    Tags overlap: a task contributes once to each of its normalized tags.
    Therefore bucket totals are NOT additive. Counts/minutes split pending
    and done work; these are effort estimates, not elapsed time or a schedule.
    Validation uses _step_plan; no input mutation, execution or queue changes.
    """
    rows = _step_plan(value)['tasks']
    def bucket():
        return {'pending_count': 0, 'done_count': 0,
                'pending_minutes': 0, 'done_minutes': 0}
    tags, untagged, total = {}, bucket(), bucket()
    for row in rows:
        state = row['status']
        targets = [tags.setdefault(tag, bucket()) for tag in sorted(set(row['tags']))]
        for target in [total] + (targets if targets else [untagged]):
            target[state + '_count'] += 1
            target[state + '_minutes'] += row['estimated_minutes']
    return {'total': total, 'untagged': untagged,
            'tags': {tag: tags[tag] for tag in sorted(tags)}}


def _tag_effort_selftest():
    value = plan_steps('Release', [
        {'id': 'a', 'title': 'Draft', 'tags': [' qa ', 'qa', 'docs'],
         'estimated_minutes': 7},
        {'id': 'b', 'title': 'Ship', 'tags': ['qa'], 'status': 'done',
         'estimated_minutes': 3},
        {'id': 'c', 'title': 'Note', 'estimated_minutes': 2}])
    before = deepcopy(value)
    report = tag_effort(value)
    assert report['total'] == {'pending_count': 2, 'done_count': 1,
                               'pending_minutes': 9, 'done_minutes': 3}
    assert report['tags']['qa'] == {'pending_count': 1, 'done_count': 1,
                                   'pending_minutes': 7, 'done_minutes': 3}
    assert list(report['tags']) == ['docs', 'qa']
    assert report['untagged']['pending_minutes'] == 2
    report['tags']['qa']['pending_minutes'] = -1
    assert value == before
    assert tag_effort(plan_steps('Empty', []))['tags'] == {}
    assert tag_effort(plan_steps('Unsplit goal'))['total']['pending_count'] == 0
    for bad in (None, {}, {'goal': 'x', 'questions': [], 'tasks': [
            {'id': 'a', 'title': 'A', 'tags': [1]}]}):
        try:
            tag_effort(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid tag effort input accepted')
    print('PLANNER tag_effort selftest PASS')


def redundant_dependencies(value):
    """Audit direct prerequisites already implied by another prerequisite.

    Returns task/dependency/via rows in validated plan order. Does not remove
    edges: explicit business handoffs may still be worth keeping. All statuses
    are included; this describes graph structure, not current readiness.
    """
    rows = _step_plan(value)['tasks']
    ancestors = {}
    result = []
    for row in rows:
        deps = row['depends_on']
        inherited = set(deps)
        for dep in deps:
            inherited.update(ancestors[dep])
        ancestors[row['id']] = inherited
        for dep in deps:
            via = [other for other in deps if dep in ancestors[other]]
            if via:
                result.append({'task': row['id'], 'dependency': dep, 'via': via})
    return result


def _redundant_dependencies_selftest():
    from copy import deepcopy
    tasks = [{'id': 'a', 'title': 'A'},
             {'id': 'b', 'title': 'B', 'depends_on': ['a']},
             {'id': 'c', 'title': 'C', 'depends_on': ['a', 'b']},
             {'id': 'd', 'title': 'D', 'depends_on': ['a', 'b', 'c']}]
    p = plan_steps('Audit', tasks)
    before = deepcopy(p)
    assert redundant_dependencies(p) == [
        {'task': 'c', 'dependency': 'a', 'via': ['b']},
        {'task': 'd', 'dependency': 'a', 'via': ['b', 'c']},
        {'task': 'd', 'dependency': 'b', 'via': ['c']}]
    assert redundant_dependencies(plan_steps('Empty', [])) == []
    assert redundant_dependencies(plan_steps('Chain', tasks[:2])) == []
    report = redundant_dependencies(p)
    report[0]['via'].clear()
    assert p == before and redundant_dependencies(p)[0]['via'] == ['b']
    for bad in (None, {}, {'goal': 'X', 'tasks': tasks + [tasks[0]], 'questions': []}):
        try:
            redundant_dependencies(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid dependency audit input accepted')
    print('PLANNER redundant_dependencies selftest PASS')


def selftest():
    _redundant_dependencies_selftest()
    _tag_effort_selftest()
    _prerequisite_closure_selftest()
    """Run the offline planner tests and fail if any assertion fails."""
    _schedule_analysis_selftest()
    _dependency_impact_selftest()
    _readiness_audit_selftest()

    class PlannerTests(unittest.TestCase):
        def test_v22_tags(self):
            """Tags trim aur deduplicate hon; caller ki list mehfooz rahe."""
            tasks = [{"id": "a", "title": "A", "tags": [" urgent ", "study", "urgent"]}]
            before = deepcopy(tasks)
            result = plan_steps("G", tasks)
            self.assertEqual(result["tasks"][0]["tags"], ["urgent", "study"])
            result["tasks"][0]["tags"].append("new")
            self.assertEqual(tasks, before)
            for bad in ("urgent", None, [""], [1], [False]):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    plan_steps("G", [{"id": "a", "title": "A", "tags": bad}])

        def test_v22_progress(self):
            """Done, pending aur dobara pending ka hisab durust ho."""
            old = plan_steps("Draft; Review")
            changed = mark_step(old, "step-1")
            self.assertEqual(step_progress(changed),
                             {"done": 1, "pending": 1, "total": 2, "percent": 50.0})
            self.assertEqual(old["tasks"][0]["status"], "pending")
            self.assertEqual(mark_step(changed, "step-1", "pending"), old)
            self.assertEqual(step_progress(plan_steps("G", []))["percent"], 0.0)
            for key, status in (("missing", "done"), ("step-1", "running"), ("step-1", None)):
                with self.assertRaises(ValueError):
                    mark_step(old, key, status)
            self.assertEqual(old, plan_steps("Draft; Review"))

        def test_v22_json(self):
            """JSON chakkar tags, waqt, dependencies aur halat mehfooz rakhe."""
            value = plan_steps("G", [
                {"id": "a", "title": "Parhai", "tags": ["study"], "estimated_minutes": 7},
                {"id": "b", "title": "Doosra", "depends_on": ["a"],
                 "priority": "high", "due_date": "2027-01-01"}])
            value = mark_step(value, "a")
            self.assertEqual(load_json(export_json(value)), value)
            self.assertEqual(load_json(export_json(plan_steps("G", []))), plan_steps("G", []))
            for bad in (None, "{", "[]", '{"goal":"G","goal":"H"}',
                        '{"goal":"G","tasks":[],"questions":NaN}'):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    load_json(bad)
            for field, bad in (("status", "running"), ("tags", "study"),
                               ("depends_on", ["missing"]), ("estimated_minutes", 0)):
                broken = deepcopy(value)
                broken["tasks"][0][field] = bad
                with self.assertRaises(ValueError):
                    load_json(json.dumps(broken))

        def test_v22_old_case(self):
            """Numeric plan aur purane handoff ab bhi bilkul waise hon."""
            old = plan("Draft; Review")
            queue = PlannerQueue("Draft; Review")
            self.assertEqual(queue.assign(), old["tasks"][0])
            self.assertEqual(queue.complete("step-1"), old["tasks"][1])
            self.assertIsNone(queue.complete("step-2"))
            self.assertNotIn("tags", old["tasks"][0])
            self.assertNotIn("status", old["tasks"][0])

        def test_v21_priority(self):
            """Tayyar qadam high se low tak aur barabar qadam asal tarteeb mein hon."""
            tasks = [{"id": "l", "title": "Low", "priority": "low"},
                     {"id": "m", "title": "Medium"},
                     {"id": "h", "title": "High", "priority": "high"},
                     {"id": "h2", "title": "High again", "priority": "high"}]
            before = deepcopy(tasks)
            rows = plan_steps("G", tasks)["tasks"]
            self.assertEqual([r["id"] for r in rows], ["h", "h2", "m", "l"])
            self.assertEqual([r["priority"] for r in rows],
                             ["high", "high", "medium", "low"])
            self.assertEqual(tasks, before)
            for bad in ("urgent", "HIGH", 1, True, None, []):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    plan_steps("G", [{"id": "x", "title": "X", "priority": bad}])

        def test_v21_dependency(self):
            """High qadam bhi apne tamam pehle qadam ke baad hi aaye."""
            tasks = [{"id": "ship", "title": "Ship", "priority": "high",
                      "depends_on": ["qa", "docs", "qa"]},
                     {"id": "docs", "title": "Docs", "priority": "low"},
                     {"id": "qa", "title": "Test", "priority": "medium"}]
            rows = plan_steps("G", tasks)["tasks"]
            self.assertEqual([r["id"] for r in rows], ["qa", "docs", "ship"])
            self.assertEqual(rows[-1]["depends_on"], ["qa", "docs"])
            rows[-1]["depends_on"].clear()
            self.assertEqual(tasks[0]["depends_on"], ["qa", "docs", "qa"])
            for bad in ([{"id": "a", "title": "A", "depends_on": ["missing"]}],
                        [{"id": "a", "title": "A", "depends_on": ["a"]}],
                        [{"id": "a", "title": "A", "depends_on": ["b"]},
                         {"id": "b", "title": "B", "depends_on": ["a"]}]):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    plan_steps("G", bad)

        def test_v21_estimated_time(self):
            """Har qadam ka musbat minute andaza ho aur diya hua waqt mehfooz rahe."""
            rows = plan_steps("Draft; Review")["tasks"]
            self.assertEqual([r["estimated_minutes"] for r in rows], [5, 5])
            self.assertEqual([r["priority"] for r in rows], ["medium", "medium"])
            self.assertEqual(rows[1]["depends_on"], ["step-1"])
            rows = plan_steps("G", [
                {"id": "a", "title": "A", "description": "x" * 241},
                {"id": "b", "title": "B", "estimated_minutes": 12}])["tasks"]
            self.assertEqual([r["estimated_minutes"] for r in rows], [15, 12])
            for bad in (0, -1, True, 2.5, "5", None):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    plan_steps("G", [{"id": "a", "title": "A", "estimated_minutes": bad}])

        def test_v21_old_behavior(self):
            """Purane numeric plan aur queue ka natija aur handoff na badlein."""
            expected = {"goal": "Draft; Review", "tasks": [
                {"id": "step-1", "title": "Draft", "priority": 0, "depends_on": []},
                {"id": "step-2", "title": "Review", "priority": 0,
                 "depends_on": ["step-1"]}], "questions": []}
            self.assertEqual(plan("Draft; Review"), expected)
            q = PlannerQueue("Draft; Review")
            self.assertEqual(q.assign(), expected["tasks"][0])
            self.assertEqual(q.complete("step-1"), expected["tasks"][1])
            self.assertIsNone(q.complete("step-2"))
            tasks = [{"id": "a", "title": "A", "priority": -2},
                     {"id": "b", "title": "B", "priority": 99}]
            self.assertEqual([r["id"] for r in plan("G", tasks)["tasks"]], ["b", "a"])
            self.assertEqual(plan_steps("Undivided goal"), plan("Undivided goal"))
            self.assertEqual(plan_steps("G", []), plan("G", []))

        def test_v20_subagents_merge(self):
            """Teen azad hisse saath chalein aur jawab asal tarteeb mein aaye."""
            from threading import Barrier
            gate = Barrier(3, timeout=10)

            def worker(task):
                gate.wait()
                return task["title"]

            task = {"id": "job", "title": "Draft; Review; Summarize"}
            run = spawn_subagents(task, 3, worker=worker, enabled=True)
            self.assertEqual(run["merged"], ["Draft", "Review", "Summarize"])
            self.assertEqual(run["status"],
                             {f"job-step-{i}": "completed" for i in range(1, 4)})
            self.assertEqual(run["errors"], {})
            self.assertNotIn("depends_on", task)

        def test_v20_subagents_default_off(self):
            """Opt-in ke baghair worker ko asal task sirf ek baar mile."""
            task = {"id": "job", "title": "Draft; Review; Summarize"}
            worker = lambda row: row["title"]
            old = PlannerQueue("Original", [task]).run(worker)
            run = spawn_subagents(task, 3, worker=worker)
            self.assertEqual(run.pop("merged"), [task["title"]])
            self.assertEqual(run, old)

        def test_parallel_independent_and_bounded(self):
            """Do azad tasks waqai saath chalein aur worker had na torein."""
            from threading import Barrier
            gate = Barrier(2, timeout=10)
            q = PlannerQueue("G", [{"id": str(i), "title": "Task"} for i in range(4)],
                             max_workers=2)
            active, peak = [0], [0]

            def worker(task):
                with q.lock:
                    active[0] += 1
                    peak[0] = max(peak[0], active[0])
                    self.assertEqual(q.status(task["id"]), "running")
                    self.assertLessEqual(sum(s == "running" for s in q.status().values()), 2)
                gate.wait()
                with q.lock:
                    active[0] -= 1
                return task["id"]

            report = q.run(worker)
            self.assertEqual(report["errors"], {})
            self.assertEqual(peak[0], 2)
            self.assertEqual(set(report["results"]), {"0", "1", "2", "3"})
            self.assertEqual(set(q.status().values()), {"completed"})
            self.assertEqual(q.progress()["percent"], 100.0)
            self.assertEqual(len(q.done_archive()), 4)

        def test_parallel_dependencies_and_snapshots(self):
            """Prerequisites mukammal hon tabhi dependent task chale."""
            from threading import Barrier
            gate = Barrier(2, timeout=10)
            q = PlannerQueue("G", [
                {"id": "a", "title": "A", "due_date": "2026-12-30"},
                {"id": "b", "title": "B", "due_date": "2026-12-30"},
                {"id": "c", "title": "C", "depends_on": ["a", "b"]}], max_workers=2)

            def worker(task):
                if task["id"] in ("a", "b"):
                    gate.wait()
                    self.assertGreaterEqual(q.progress()["remaining"], 2)
                    self.assertGreaterEqual(len(q.agenda("2026-12-30")), 2)
                    self.assertGreaterEqual(q.calendar_export().count("BEGIN:VEVENT"), 1)
                    self.assertEqual(q.status("c"), "blocked")
                else:
                    self.assertEqual(q.status("a"), "completed")
                    self.assertEqual(q.status("b"), "completed")
                task["depends_on"].append("detached")
                return True

            report = q.run(worker)
            self.assertEqual(report["errors"], {})
            self.assertEqual(len(report["results"]), 3)
            self.assertEqual(q.done_archive()[-1]["id"], "c")
            self.assertEqual(q.done_archive()[-1]["depends_on"], ["a", "b"])

        def test_parallel_default_serial(self):
            """Bina opt-in pehle wala aik-task rawayya barqarar rahe."""
            tasks = [{"id": str(i), "title": "Task"} for i in range(3)]
            q = PlannerQueue("G", tasks)
            self.assertEqual(q.assign()["id"], "0")
            self.assertEqual(q.assign()["id"], "0")
            self.assertEqual(q.complete("0")["id"], "1")
            q.complete("1")
            self.assertIsNone(q.complete("2"))
            q = PlannerQueue("G", tasks)
            seen = []

            def worker(task):
                self.assertEqual(sum(s == "running" for s in q.status().values()), 1)
                seen.append(task["id"])
                return task["id"]

            self.assertEqual(q.run(worker)["errors"], {})
            self.assertEqual(seen, ["0", "1", "2"])

        def test_parallel_failure_keeps_dependents_blocked(self):
            """Nakaam task ke bachay na chalein, azad task chalta rahe."""
            q = PlannerQueue("G", [
                {"id": "a", "title": "Fail"},
                {"id": "b", "title": "Blocked", "depends_on": ["a"]},
                {"id": "c", "title": "Independent"}], max_workers=2)

            def worker(task):
                if task["id"] == "a":
                    raise ValueError("expected failure")
                self.assertEqual(task["id"], "c")
                return 7

            report = q.run(worker)
            self.assertEqual(report["errors"], {"a": "expected failure"})
            self.assertEqual(report["results"], {"c": 7})
            self.assertEqual(q.status(), {"a": "failed", "b": "blocked", "c": "completed"})
            self.assertEqual(q.progress()["remaining"], 2)
            self.assertEqual(q.run(worker)["results"], {})
            with self.assertRaises(ValueError):
                q.complete("a")

        def test_parallel_manual_and_validation(self):
            """Manual parallel slots, validation aur run ownership ko janchna."""
            for bad in (0, -1, True, 1.5, "2", None):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    PlannerQueue("A; B", max_workers=bad)
            q = PlannerQueue("G", [{"id": "step-1", "title": "A"},
                                   {"id": "step-2", "title": "B"}], max_workers=2)
            self.assertEqual(q.assign()["id"], "step-1")
            self.assertEqual(q.assign()["id"], "step-2")
            self.assertEqual(q.progress()["remaining"], 2)
            with self.assertRaises(RuntimeError):
                q.run(lambda t: None)
            self.assertEqual(q.complete("step-2")["id"], "step-1")
            self.assertIsNone(q.complete("step-1"))
            q = PlannerQueue("A; B", max_workers=2)

            def worker(task):
                with self.assertRaises(RuntimeError):
                    q.assign()
                with self.assertRaises(RuntimeError):
                    q.complete(task["id"])
                with self.assertRaises(RuntimeError):
                    q.run(lambda t: None)
                with self.assertRaises(ValueError):
                    q.dependencies(task["id"], task["id"])

            self.assertEqual(q.run(worker)["errors"], {})
            with self.assertRaises(ValueError):
                q.run(None)
            self.assertEqual(PlannerQueue("Undivided").run(worker)["status"], {})

        def test_parallel_shared_notes_and_file_writes(self):
            """Mushtarka notes aur calendar file par lock se writes mehfooz hon."""
            from tempfile import TemporaryDirectory
            from threading import Barrier
            gate = Barrier(2, timeout=10)
            q = PlannerQueue("G", [
                {"id": "a", "title": "A", "due_date": "2026-12-30"},
                {"id": "b", "title": "B", "due_date": "2026-12-30"},
                {"id": "c", "title": "C", "depends_on": ["a", "b"]}], max_workers=2)
            with TemporaryDirectory() as folder:
                path = Path(folder) / "shared.ics"

                def worker(task):
                    if task["id"] != "c":
                        gate.wait()
                        for i in range(10):
                            q.add_note("c", task["id"] + str(i))
                            q.write_calendar(path)
                    return True

                self.assertEqual(q.run(worker)["errors"], {})
                data = path.read_bytes()
                self.assertTrue(data.startswith(b"BEGIN:VCALENDAR\r\n"))
                self.assertTrue(data.endswith(b"END:VCALENDAR\r\n"))
                self.assertEqual(data.count(b"BEGIN:VEVENT"), data.count(b"END:VEVENT"))
            self.assertEqual(len(q.notes("c")), 20)
            self.assertEqual(len(q.done_archive()[-1]["notes"]), 20)

        def test_priority_ranking(self):
            tasks = [{"id": " a ", "title": "Tiny", "due_date": " 2026-12-30 "},
                     {"id": "b", "title": "Large", "description": "x" * 241,
                      "due_date": "2026-12-30"},
                     {"id": "c", "title": "Late", "due_date": "2026-12-29"}]
            before = deepcopy(tasks)
            rows = priority(tasks, " 2026-12-30 ")
            self.assertEqual([r["id"] for r in rows], ["c", "b", "a"])
            self.assertEqual([r["rank"] for r in rows], [1, 2, 3])
            self.assertEqual(tasks, before)
            rows[0]["title"] = "Changed"
            self.assertEqual(priority([], "2026-12-30"), [])
            for bad in (None, "tasks", [{}], [{"id": "a", "title": "A", "description": 3}]):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    priority(bad)
            with self.assertRaises(ValueError):
                priority([], "not a date")

        def test_reschedule(self):
            q = PlannerQueue("G", [{"id": "a", "title": "A", "due_date": "2026-12-28"}])
            q.assign()
            before = q.deadline_status("2026-12-30")
            for key, target in (("missing", "2026-12-31"), ("a", "bad"), ("a", "2026-12-29")):
                with self.assertRaises(ValueError):
                    q.reschedule(key, target, "2026-12-30")
                self.assertEqual(q.deadline_status("2026-12-30"), before)
            row = q.reschedule(" a ", " 2026-12-31 ", "2026-12-30")
            row["due_date"] = "bad"
            self.assertEqual(q.assign()["due_date"], "2026-12-31")
            self.assertEqual(q.overdue("2026-12-30"), [])
            with self.assertRaises(ValueError):
                q.reschedule("a", "2027-01-01", "2026-12-30")
            q.complete("a")
            with self.assertRaises(ValueError):
                q.reschedule("a", "2027-01-01", "2027-01-01")

        def test_dependencies_edit(self):
            q = PlannerQueue("G", [{"id": "a", "title": "A"}, {"id": "b", "title": "B", "priority": 9}])
            self.assertEqual(q.dependencies(" b ", " a ")["depends_on"], ["a"])
            self.assertEqual(q.dependencies("b", "a")["depends_on"], ["a"])
            for pair in (("a", "b"), ("b", "b"), ("z", "a"), (None, "a")):
                with self.assertRaises(ValueError):
                    q.dependencies(*pair)
            self.assertEqual(q.assign()["id"], "a")
            with self.assertRaises(ValueError):
                q.dependencies("a", "b")
            self.assertEqual(q.complete("a")["id"], "b")
            with self.assertRaises(ValueError):
                q.dependencies("a", "b")

        def test_daily_agenda(self):
            q = PlannerQueue("G", [{"id": "a", "title": "A", "due_date": "2026-12-29"},
                {"id": "b", "title": "B", "due_date": "2026-12-30", "depends_on": ["a"]},
                {"id": "c", "title": "C", "due_date": "2026-12-31"},
                {"id": "d", "title": "D"}])
            before = q.progress()
            rows = q.daily_agenda(" 2026-12-30 ")
            self.assertEqual([r["id"] for r in rows], ["a", "b", "d"])
            self.assertEqual(rows[1]["blocked_by"], ["a"])
            rows[1]["depends_on"].clear()
            self.assertEqual(q.progress(), before)
            q.assign(); q.complete("a")
            self.assertEqual(q.agenda("2026-12-30")[0]["blocked_by"], [])
            self.assertEqual(PlannerQueue("unfinished").agenda("2026-12-30"), [])
            with self.assertRaises(ValueError):
                q.agenda("bad")

        def test_weekly_view(self):
            q = PlannerQueue("G", [{"id": "a", "title": "A", "due_date": "2026-12-29"},
                {"id": "b", "title": "B", "due_date": "2027-01-05"},
                {"id": "c", "title": "C", "due_date": "2027-01-06"},
                {"id": "d", "title": "D"}])
            rows = q.weekly_view(" 2026-12-30 ")
            self.assertEqual(len(rows["days"]), 7)
            self.assertEqual(rows["days"]["2027-01-05"][0]["id"], "b")
            self.assertEqual(rows["overdue"][0]["id"], "a")
            self.assertEqual(rows["undated"][0]["id"], "d")
            rows["overdue"].clear()
            self.assertEqual(len(q.weekly_view("2026-12-30")["overdue"]), 1)
            self.assertEqual(PlannerQueue("G").weekly_view("2026-12-30")["undated"], [])
            for bad in ("bad", "9999-12-31"):
                with self.assertRaises(ValueError):
                    q.weekly_view(bad)

        def test_time_blocks(self):
            q = PlannerQueue("G", [{"id": str(i), "title": "Task"} for i in range(7)] +
                [{"id": "blocked", "title": "Blocked", "depends_on": ["0"]}])
            before = q.progress()
            rows = q.time_blocks(" 2026-12-30 ")
            self.assertEqual([len(rows[k]) for k in ("morning", "afternoon", "evening", "blocked")], [3, 3, 1, 1])
            self.assertEqual(rows["blocked"][0]["id"], "blocked")
            rows["morning"][0]["title"] = "changed"
            self.assertEqual(q.assign()["title"], "Task")
            self.assertEqual(q.progress(), before)
            self.assertTrue(all(not v for v in PlannerQueue("G").time_blocks("2026-12-30").values()))
            with self.assertRaises(ValueError):
                q.time_blocks("bad")

        def test_recurring(self):
            task = {"id": " read ", "title": " Read ", "member": "Parwaaz", "notes": ["keep"]}
            before = deepcopy(task)
            rows = recurring(task, " 2026-12-31 ", 2)
            self.assertEqual([r["due_date"] for r in rows], ["2026-12-31", "2027-01-01"])
            self.assertEqual(rows[0]["id"], "read@2026-12-31")
            rows[0]["notes"].clear()
            self.assertEqual(rows[1]["notes"], ["keep"])
            self.assertEqual(task, before)
            q = PlannerQueue("Daily", rows)
            self.assertEqual(len(q.agenda("2026-12-31")), 1)
            q.assign(); q.complete(rows[0]["id"])
            self.assertEqual(q.progress()["finished"], 1)
            for bad in (None, {}, {"id": "x", "title": "X", "depends_on": ["missing"]}):
                with self.assertRaises(ValueError):
                    recurring(bad, "2026-12-30")
            for days in (True, 0, 367, 1.5, "2"):
                with self.assertRaises(ValueError):
                    recurring(task, "2026-12-30", days)
            for start in ("bad", "9999-12-31"):
                with self.assertRaises(ValueError):
                    recurring(task, start, 2)

        def test_done_archive(self):
            q = PlannerQueue(" Draft ; Review ")
            self.assertEqual(q.done_archive(), [])
            with self.assertRaises(ValueError):
                q.complete("step-1")
            self.assertEqual(q.done_archive(), [])
            q.assign()
            self.assertEqual(q.complete("step-1")["id"], "step-2")
            rows = q.done_archive()
            self.assertEqual(rows[0]["title"], "Draft")
            rows[0]["depends_on"].append("bad")
            self.assertEqual(q.done_archive()[0]["depends_on"], [])
            q.complete("step-2")
            self.assertEqual([t["id"] for t in q.done_archive()], ["step-1", "step-2"])
            self.assertEqual(q.agenda("2026-12-30"), [])
            self.assertEqual(q.progress()["finished"], 2)
            with self.assertRaises(ValueError):
                q.complete("step-2")
            self.assertEqual(len(q.done_archive()), 2)

        def test_task_notes(self):
            q = PlannerQueue(" Draft ; Review ")
            self.assertEqual(q.notes(" step-1 "), [])
            rows = q.add_note(" step-1 ", "  Check wording\nkeep detail  ")
            self.assertEqual(rows, ["Check wording\nkeep detail"])
            rows.clear()
            self.assertEqual(len(q.notes("step-1")), 1)
            for key, text in (("missing", "note"), (None, "note"), ("step-1", " "), ("step-1", 3)):
                with self.assertRaises(ValueError):
                    q.add_note(key, text)
            q.assign(); q.complete("step-1")
            self.assertEqual(q.done_archive()[0]["notes"], q.notes("step-1"))
            with self.assertRaises(ValueError):
                q.add_note("step-1", "too late")
            self.assertEqual(len(q.notes("step-1")), 1)
            self.assertEqual(q.assign()["id"], "step-2")

        def test_calendar_export(self):
            q = PlannerQueue("G", [{"id": "x", "title": "A, B; C\\D\nInjected: no " + "اردو" * 40,
                                     "due_date": "2026-12-31"},
                                    {"id": "undated", "title": "Undated"}])
            q.add_note("x", " First; note\nsecond, line ")
            before = q.progress()
            text = q.calendar_export()
            unfolded = text.replace("\r\n ", "")
            self.assertIn("DTEND;VALUE=DATE:20270101\r\n", text)
            self.assertIn("SUMMARY:A\\, B\\; C\\\\D\\nInjected: no ", unfolded)
            self.assertIn("DESCRIPTION:First\\; note\\nsecond\\, line", unfolded)
            self.assertEqual(text.count("BEGIN:VEVENT"), 1)
            self.assertEqual(text, q.export_calendar())
            self.assertTrue(text.endswith("END:VCALENDAR\r\n"))
            self.assertTrue(all(len(line.encode("utf-8")) <= 75 for line in text.split("\r\n")))
            self.assertEqual(q.progress(), before)
            q.assign(); q.complete("x")
            self.assertNotIn("BEGIN:VEVENT", q.calendar_export())
            self.assertNotIn("BEGIN:VEVENT", PlannerQueue("G").calendar_export())
            bad = PlannerQueue("G", [{"id": "a", "title": "A", "due_date": "9999-12-31"}])
            with self.assertRaises(ValueError):
                bad.calendar_export()

        def test_estimate_normal(self):
            self.assertEqual(estimate("Draft"), 5)
            self.assertEqual(estimate({"title": "Release", "description":
                                       "Draft; Test; Ship"}), 15)
            self.assertEqual(estimate("x" * 120), 5)
            self.assertEqual(estimate("x" * 121), 10)
            self.assertEqual(estimate("x" * 241), 15)
            self.assertEqual(estimate({"title": "x" * 60,
                                       "description": "y" * 60}), 10)

        def test_estimate_messy(self):
            task = {"title": " Fallback; Title ", "description":
                    " ; 1. Draft ;\n- Review\n* Ship ; ", "member": "Parwaaz"}
            before = deepcopy(task)
            self.assertEqual(estimate(task), 15)
            self.assertEqual(task, before)
            self.assertEqual(estimate(" 1. Draft ; ;\n - Review "), 10)
            self.assertEqual(estimate("a" + " " * 400 + "b"), 5)
            self.assertEqual(estimate({"title": "A; B", "description": "Note"}), 10)
            self.assertEqual(estimate("नमस्ते; Review"), 10)
            self.assertEqual(estimate("x" * 121 + "; y"), 15)

        def test_estimate_incomplete(self):
            self.assertEqual(estimate({"title": "Draft"}), 5)
            self.assertEqual(estimate({"description": "Draft"}), 5)
            self.assertEqual(estimate({"title": " ", "description": "Draft"}), 5)
            self.assertEqual(estimate({"title": "Draft", "id": None}), 5)

        def test_estimate_failures(self):
            for task in (None, True, 3, [], {}, "", " ; \n ", "- ; * ; 1. ",
                         {"title": None}, {"description": 7},
                         {"title": "Draft", "description": None}):
                before = deepcopy(task)
                with self.subTest(task=task), self.assertRaises(ValueError):
                    estimate(task)
                self.assertEqual(task, before)

        def test_estimate_preserves_existing_interfaces(self):
            tasks = [{"id": "a", "title": "Draft; Test", "member": "Parwaaz",
                      "due_date": "2026-12-28"},
                     {"id": "b", "title": "Ship", "depends_on": ["a"]}]
            queue = PlannerQueue("Release", tasks)
            before = (plan("Release", tasks), queue.progress(), queue.workload(),
                      queue.deadline_status("2026-12-29"),
                      queue.overdue("2026-12-29"), split(tasks[0]))
            self.assertEqual(estimate(tasks[0]), 10)
            self.assertEqual(before, (plan("Release", tasks), queue.progress(),
                             queue.workload(), queue.deadline_status("2026-12-29"),
                             queue.overdue("2026-12-29"), split(tasks[0])))
            self.assertEqual(queue.assign()["id"], "a")
            self.assertEqual(queue.complete("a")["id"], "b")

        def test_split_normal_and_integration(self):
            task = {"id": "release", "title": "Release", "member": "Parwaaz",
                    "owner": "Parwaaz", "description": "Draft; Test; Publish",
                    "due_date": "2026-12-28", "priority": 8}
            steps = split(task)
            self.assertEqual([s["title"] for s in steps], ["Draft", "Test", "Publish"])
            self.assertEqual([s["member"] for s in steps], ["Parwaaz"] * 3)
            self.assertTrue(all(s["owner"] == task["owner"] for s in steps))
            self.assertTrue(all(s["due_date"] == task["due_date"] for s in steps))
            self.assertTrue(all(s["priority"] == 8 for s in steps))
            queue = PlannerQueue("Release", steps)
            self.assertEqual(queue.workload()["pending_counts"]["Parwaaz"], 3)
            self.assertEqual(queue.progress()["remaining"], 3)
            self.assertEqual(queue.deadline_status("2026-12-29")["next_up"]["id"], "release-step-1")
            self.assertEqual(len(queue.overdue("2026-12-29")), 3)
            self.assertEqual(queue.assign()["id"], "release-step-1")
            self.assertEqual(queue.complete("release-step-1")["id"], "release-step-2")
            self.assertEqual(queue.complete("release-step-2")["id"], "release-step-3")
            self.assertIsNone(queue.complete("release-step-3"))
            self.assertEqual(queue.progress()["percent"], 100.0)

        def test_split_messy_and_detached(self):
            task = {"id": " job ", "title": "Fallback; Title",
                    "description": " ; 1. Draft ;\n- Review\n* Ship ; ",
                    "depends_on": [" prep ", "prep"], "member": " Toofan ",
                    "owner": {"name": "Toofan"}, "notes": ["keep"]}
            before = deepcopy(task)
            steps = split(task, 2)
            self.assertEqual([s["title"] for s in steps], ["Draft", "Review", "Ship"])
            self.assertEqual(steps[0]["id"], "job-step-1")
            self.assertEqual(steps[0]["depends_on"], ["prep"])
            self.assertEqual(steps[1]["depends_on"], ["job-step-1"])
            self.assertEqual(steps[0]["member"], " Toofan ")
            steps[0]["owner"]["name"] = "changed"
            steps[0]["notes"].append("changed")
            steps[0]["depends_on"].clear()
            self.assertEqual(task, before)
            self.assertEqual(steps[1]["owner"], before["owner"])
            self.assertEqual(steps[1]["notes"], ["keep"])
            self.assertEqual([s["title"] for s in split({"id": "x", "title": "A; B"})], ["A", "B"])

        def test_split_incomplete_fallback(self):
            steps = split({"id": "x", "title": "Investigate", "description": " ;\n "}, 4)
            self.assertEqual(len(steps), 4)
            self.assertEqual(steps[-1]["title"], "Investigate (part 4/4)")
            self.assertNotIn("member", steps[0])
            self.assertNotIn("due_date", steps[0])
            self.assertEqual(plan("Goal", steps)["tasks"][-1]["id"], "x-step-4")
            self.assertTrue(PlannerQueue("Undivided").questions)

        def test_split_failures(self):
            for task in (None, "text", {}, {"id": "x"}, {"id": " ", "title": "X"},
                         {"id": "x", "title": "X", "description": None},
                         {"id": "x", "title": "X", "depends_on": "prep"},
                         {"id": "x", "title": "X", "depends_on": [None]},
                         {"id": "x", "title": "X", "depends_on": ["x"]},
                         {"id": "x", "title": "X", "depends_on": ["x-step-1"]},
                         {"id": "x", "title": "X", "priority": True},
                         {"id": "x", "title": "X", "due_date": "2026-02-30"}):
                before = deepcopy(task)
                with self.subTest(task=task), self.assertRaises(ValueError):
                    split(task)
                self.assertEqual(task, before)
            for parts in (True, 1, 0, -1, 1001, 2.5, "3", None):
                with self.subTest(parts=parts), self.assertRaises(ValueError):
                    split({"id": "x", "title": "X"}, parts)

        def test_workload_normal_and_handoff(self):
            queue = PlannerQueue("Release", [
                {"id": "a", "title": "Draft", "member": "Parwaaz"},
                {"id": "b", "title": "Review", "member": "Parwaaz", "depends_on": ["a"]},
                {"id": "c", "title": "Ship", "member": "Parwaaz", "depends_on": ["b"]},
            ])
            before = queue.deadline_status("2026-12-29")
            report = queue.workload()
            self.assertEqual(report["pending_counts"]["Parwaaz"], 3)
            self.assertEqual(report["overloaded"], ["Parwaaz"])
            self.assertEqual(report["suggestion"]["members"], report["free"])
            self.assertEqual(len(report["free"]), 5)
            self.assertEqual(report["unassigned"], 0)
            self.assertEqual(queue.deadline_status("2026-12-29"), before)
            self.assertEqual(queue.assign()["id"], "a")
            self.assertEqual(queue.workload(), report)
            self.assertEqual(queue.complete("a")["id"], "b")
            self.assertEqual(queue.workload()["pending_counts"]["Parwaaz"], 2)
            self.assertEqual(queue.workload()["overloaded"], [])
            queue.complete("b")
            queue.complete("c")
            self.assertEqual(queue.progress()["percent"], 100.0)
            self.assertEqual(len(queue.workload()["free"]), 6)

        def test_workload_messy_snapshot_and_balanced(self):
            queue = PlannerQueue("Goal", [
                {"id": " a ", "title": " A ", "member": " Toofan "},
                {"id": "b", "title": "B", "member": "Guest"},
                {"id": "c", "title": "C", "member": "Toofan"},
            ])
            report = queue.workload([" Toofan ", "Guest", "Guest"], 1)
            self.assertEqual(report["pending_counts"], {"Toofan": 2, "Guest": 1})
            self.assertEqual(report["free"], [])
            self.assertEqual(report["overloaded"], ["Toofan"])
            self.assertEqual(report["suggestion"]["members"], ["Guest"])
            report["pending_counts"]["Toofan"] = 100
            report["suggestion"]["members"].clear()
            self.assertEqual(queue.workload(["Toofan", "Guest"])["pending_counts"]["Toofan"], 2)
            queue.assign()
            queue.complete("a")
            tied = queue.workload(["Toofan", "Guest"])
            self.assertEqual(tied["suggestion"]["members"], ["Toofan", "Guest"])

        def test_workload_incomplete_and_unassigned(self):
            for tasks in (None, [], ()):
                queue = PlannerQueue("Undivided goal", tasks)
                self.assertEqual(sum(queue.workload()["pending_counts"].values()), 0)
                self.assertEqual(len(queue.workload()["free"]), 6)
                self.assertIsNone(queue.workload([])["suggestion"])
                self.assertTrue(queue.questions)
            tasks = [{"id": str(i), "title": "Task", "member": member}
                     for i, member in enumerate((None, " ", 7))]
            tasks.append({"id": "missing", "title": "No owner"})
            queue = PlannerQueue("Goal", tasks)
            self.assertEqual(queue.workload([])["unassigned"], 4)
            self.assertEqual(queue.workload([])["pending_counts"], {})
            self.assertEqual(queue.progress()["remaining"], 4)

        def test_workload_failure_preserves_queue(self):
            queue = PlannerQueue("Draft; Review")
            before = queue.deadline_status("2026-12-29")
            for members in ("Toofan", {}, [None], [" "], [7]):
                with self.subTest(members=members), self.assertRaisesRegex(ValueError, "members"):
                    queue.workload(members)
            for threshold in (True, -1, 1.5, "2", None):
                with self.subTest(threshold=threshold), self.assertRaisesRegex(ValueError, "threshold"):
                    queue.workload(overload_threshold=threshold)
            self.assertEqual(queue.deadline_status("2026-12-29"), before)
            self.assertEqual(queue.assign()["id"], "step-1")

        def test_overdue_normal_and_messy(self):
            queue = PlannerQueue("Release", [
                {"id": "qa", "title": "QA", "due_date": " 2026-12-27 ", "member": " Toofan "},
                {"id": "ship", "title": "Ship", "due_date": "2026-12-28", "depends_on": ["qa"]},
                {"id": "docs", "title": "Docs", "due_date": "2026-12-29"},
            ])
            before = queue.deadline_status("2026-12-29")
            self.assertEqual(queue.assign()["id"], "qa")
            qa, ship = queue.overdue(" 2026-12-29 ")
            self.assertEqual((qa["member"], qa["days_late"]), ("Toofan", 2))
            self.assertEqual(qa["suggestion"]["suggested_due_date"], "2026-12-29")
            self.assertEqual((ship["member"], ship["days_late"]), (None, 1))
            self.assertEqual(ship["suggestion"], {"action": "finish_prerequisites", "task_ids": ["qa"]})
            ship["suggestion"]["task_ids"].clear()
            ship["depends_on"].clear()
            self.assertEqual(queue.deadline_status("2026-12-29"), before)
            queue.complete("qa")
            self.assertEqual([t["id"] for t in queue.overdue("2026-12-29")], ["ship"])

        def test_overdue_incomplete_and_failure(self):
            queue = PlannerQueue("Undivided goal")
            self.assertEqual(queue.overdue("2026-12-29"), [])
            self.assertEqual(PlannerQueue("Draft; Review").overdue("2026-12-29"), [])
            with self.assertRaisesRegex(ValueError, "today"):
                queue.overdue("2026-02-30")
            self.assertTrue(queue.questions)

        def test_progress_normal_and_snapshot(self):
            queue = PlannerQueue("Draft; Review; Ship")
            initial = {"finished": 0, "remaining": 3, "total": 3, "percent": 0.0}
            self.assertEqual(queue.progress(), initial)
            with self.assertRaisesRegex(ValueError, "active task"):
                queue.complete("step-1")
            self.assertEqual(queue.assign()["id"], "step-1")
            self.assertEqual(queue.progress(), initial)
            queue.complete("step-1")
            snapshot = queue.progress()
            self.assertEqual(snapshot, {"finished": 1, "remaining": 2,
                                        "total": 3, "percent": 33.33})
            snapshot["finished"] = 99
            self.assertEqual(queue.progress()["finished"], 1)
            self.assertEqual(queue.assign()["id"], "step-2")
            queue.complete("step-2")
            self.assertEqual(queue.progress()["percent"], 66.67)
            self.assertIsNone(queue.complete("step-3"))
            self.assertEqual(queue.progress(), {"finished": 3, "remaining": 0,
                                                "total": 3, "percent": 100.0})

        def test_progress_messy_and_deadlines(self):
            queue = PlannerQueue("Goal", [
                {"id": " ship ", "title": " Ship ", "priority": 9,
                 "depends_on": ["qa", " qa "], "due_date": " 2026-12-28 "},
                {"id": "qa", "title": " QA "}])
            before = queue.deadline_status("2026-12-29")
            self.assertEqual(queue.progress()["remaining"], 2)
            self.assertEqual(queue.deadline_status("2026-12-29"), before)
            self.assertEqual(queue.assign()["id"], "qa")
            queue.complete("qa")
            self.assertEqual(queue.progress(), {"finished": 1, "remaining": 1,
                                                "total": 2, "percent": 50.0})
            self.assertEqual(queue.deadline_status("2026-12-29")["next_up"]["id"], "ship")
            messy = PlannerQueue(" 1. Draft ; ;\n - Review ")
            self.assertEqual(messy.progress()["total"], 2)

        def test_progress_incomplete(self):
            for tasks in (None, [], ()):
                queue = PlannerQueue("Undivided goal", tasks)
                self.assertTrue(queue.questions)
                self.assertEqual(queue.progress(), {"finished": 0, "remaining": 0,
                                                    "total": 0, "percent": 0.0})
                self.assertIsNone(queue.assign())

        def test_progress_failure_preserves_counts(self):
            queue = PlannerQueue("Draft; Review")
            queue.assign()
            before = queue.progress()
            for bad in (None, "", "unknown", "step-2", 7):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    queue.complete(bad)
                self.assertEqual(queue.progress(), before)
            queue.complete("step-1")
            before = queue.progress()
            with self.assertRaises(ValueError):
                queue.complete("step-1")
            self.assertEqual(queue.progress(), before)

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

        def test_deadline_status(self):
            queue = PlannerQueue("Release", [
                {"id": "ship", "title": "Ship", "priority": 9,
                 "depends_on": ["qa"], "due_date": " 2026-12-28 "},
                {"id": "qa", "title": "QA", "due_date": "2026-12-29"},
            ])
            status = queue.deadline_status("2026-12-29")
            self.assertEqual(status["warnings"], ["ship overdue (due 2026-12-28)"])
            self.assertEqual(status["overdue"][0]["due_date"], "2026-12-28")
            self.assertEqual(status["next_up"]["id"], "qa")
            status["overdue"][0]["depends_on"].clear()
            with self.assertRaises(ValueError):
                queue.complete("qa")
            self.assertEqual(queue.assign()["id"], "qa")
            self.assertEqual(queue.complete("qa")["id"], "ship")
            self.assertEqual(queue.deadline_status("2026-12-30")["warnings"],
                             ["ship overdue (due 2026-12-28)"])
            queue.complete("ship")
            self.assertEqual(queue.deadline_status("2026-12-30"),
                             {"overdue": [], "warnings": [], "next_up": None})

        def test_missing_and_invalid_deadlines(self):
            queue = PlannerQueue("Undivided goal")
            self.assertIsNone(queue.deadline_status("2026-12-29")["next_up"])
            self.assertNotIn("due_date", PlannerQueue("Draft; Review").assign())
            for bad in (None, "", "2026-2-03", "2026-02-29", 20261229):
                with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "due_date"):
                    plan("Goal", [{"id": "a", "title": "A", "due_date": bad}])
            with self.assertRaisesRegex(ValueError, "today"):
                queue.deadline_status("tomorrow")

        def test_queue_handoff(self):
            queue = PlannerQueue("Release", [
                {"id": "ship", "title": "Ship", "priority": 99, "depends_on": ["qa"]},
                {"id": "docs", "title": "Docs", "priority": 1},
                {"id": "qa", "title": "QA", "priority": 2},
                {"id": "notes", "title": "Notes", "priority": 1}])
            self.assertEqual(queue.assign()["id"], "qa")
            self.assertEqual(queue.complete("qa")["id"], "ship")
            self.assertEqual(queue.complete("ship")["id"], "docs")
            self.assertEqual(queue.complete("docs")["id"], "notes")
            self.assertIsNone(queue.complete("notes"))
            self.assertIsNone(queue.assign())

        def test_queue_messy_steps(self):
            queue = PlannerQueue(" 1. Draft ; ;\n - Review ")
            first = queue.assign()
            first["id"] = "changed"
            self.assertEqual(queue.assign()["id"], "step-1")
            next_task = queue.complete("step-1")
            self.assertEqual(next_task["title"], "Review")
            next_task["depends_on"].clear()
            self.assertEqual(queue.assign()["depends_on"], ["step-1"])

        def test_queue_incomplete(self):
            queue = PlannerQueue("Improve onboarding")
            self.assertTrue(queue.questions)
            self.assertIsNone(queue.assign())

        def test_queue_rejects_invalid_completion(self):
            queue = PlannerQueue("Draft; Review")
            with self.assertRaisesRegex(ValueError, "active task"):
                queue.complete("step-1")
            queue.assign()
            with self.assertRaisesRegex(ValueError, "active task"):
                queue.complete("step-2")
            self.assertEqual(queue.assign()["id"], "step-1")
            queue.complete("step-1")
            with self.assertRaisesRegex(ValueError, "active task"):
                queue.complete("step-1")
            self.assertEqual(queue.assign()["id"], "step-2")

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PlannerTests)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", required=True)
    parser.parse_args()
    selftest()
