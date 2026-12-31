"""DREAM v7: raat ka offline khulasa; sirf apna log likhta hai.


VAZIR_DREAM_MEMORY se Memory JSON snapshot ka rasta dein; default
~/.vazir/memory.json hai. _saved ke UTC din se yaadein aur tasks milte hain.
VAZIR_DREAM_LOG se dream_log.md ka rasta badlein. Aik writer rakhein.
Log saada matn hai: hassas maloomat ki hifazat caller ki zimmedari hai.
"""
import argparse
from datetime import date, datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import sys




def _day(value):
    """Sakht ISO tareekh ko tasdeeq kare."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("tareekh YYYY-MM-DD honi chahiye")
    return date.fromisoformat(value).isoformat()




def _today():
    """Memory ki tarah UTC ka aaj de."""
    return datetime.now(timezone.utc).date().isoformat()




def _stamp(value):
    """Unix waqt ko mehfooz taur par jaanche."""
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("ghalat saved waqt")
    return value




def _records(day):
    """Snapshot sirf parhe; asal memory ya graph kabhi na badle."""
    path = Path(os.environ.get("VAZIR_DREAM_MEMORY", "~/.vazir/memory.json")).expanduser()
    try:
        with path.open(encoding="utf-8") as stream:
            data = json.load(stream)
    except FileNotFoundError:
        return []
    if not isinstance(data, dict):
        raise ValueError("memory object honi chahiye")
    saved = data.get("_saved", {})
    expires = data.get("_expires", {})
    pinned = data.get("_pinned", {})
    if not all(isinstance(v, dict) for v in (saved, expires, pinned)):
        raise ValueError("ghalat memory metadata")
    now = datetime.now(timezone.utc).timestamp()
    rows = []
    for category, times in saved.items():
        bucket = data.get(category)
        if not isinstance(times, dict) or not isinstance(bucket, dict):
            raise ValueError("ghalat memory category")
        for key, at in times.items():
            at = _stamp(at)
            if key not in bucket:
                raise ValueError("saved key ghaib hai")
            expiry = expires.get(category, {}).get(key)
            pins = pinned.get(category, {})
            if expiry is not None and _stamp(expiry) <= now and not (key in pins):
                continue
            if datetime.fromtimestamp(at, timezone.utc).date().isoformat() == day:
                rows.append((category, key, bucket[key], at))
    return sorted(rows, key=lambda row: (-row[3], row[0], row[1]))




def _text(value, limit=160):
    """Matn ko aik chhoti Markdown-safe line banaye."""
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
    text = " ".join(text.split())
    text = re.sub(r"[\x00-\x1f\x7f]", "", text)
    text = text.replace("<", "&lt;").replace(">", "&gt;").replace("[", "(").replace("]", ")")
    return text[:limit] + ("..." if len(text) > limit else "")




def _save(section):
    """Poora section append kare; disk ki ghalti chupaye nahin."""
    path = Path(os.environ.get("VAZIR_DREAM_LOG", str(Path(__file__).with_name("dream_log.md")))).expanduser()
    source = Path(os.environ.get("VAZIR_DREAM_MEMORY", "~/.vazir/memory.json")).expanduser()
    if path.resolve() == source.resolve():
        raise ValueError("log aur memory alag honi chahiye")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as stream:
        stream.write(section + "\n\n")
    return section




def _importance(row):
    """Zahir priority ko darja de; barabar par purani waqt tarteeb rahe."""
    value = row[2]
    if not isinstance(value, dict):
        return 0
    priority = value.get("importance", value.get("priority", 0))
    if type(priority) in (int, float) and math.isfinite(priority):
        return priority
    if isinstance(priority, str):
        return {"critical": 4, "urgent": 4, "high": 3, "medium": 2, "low": 1}.get(priority.casefold(), 0)
    return 0


def _step_summary(value):
    """Module ke zyada se zyada teen qadam ka chhota khulasa de."""
    if not isinstance(value, dict) or not isinstance(value.get("steps"), list):
        return _text(value)
    steps = value["steps"]
    parts = []
    for step in steps[:3]:
        if isinstance(step, dict):
            label = step.get("summary", step.get("action", step.get("name", "qadam")))
            status = step.get("status", "")
            parts.append(_text(label, 60) + (" (" + _text(status, 20) + ")" if status else ""))
        else:
            parts.append(_text(step, 60))
    module = _text(value.get("module", "module"), 30)
    tail = f"; mazeed {len(steps) - 3} qadam" if len(steps) > 3 else ""
    return _text(f"{module}: {len(steps)} qadam; " + "; ".join(parts) + tail)


def recall_summary(tareekh):
    """Agli dafa us din ka aakhri mehfooz khulasa parhe; kuch na likhe."""
    day = _day(tareekh)
    path = Path(os.environ.get("VAZIR_DREAM_LOG", str(Path(__file__).with_name("dream_log.md")))).expanduser()
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""
    heading = f"## {day} | Raat ka khulasa"
    for section in reversed(re.split(r"(?m)(?=^## )", text)):
        if section.splitlines() and section.splitlines()[0] == heading:
            return section.rstrip()
    return ""


def _tags(tags):
    """Tags saaf, chhote aur baghair dohrayi ke rakhe."""
    if tags is None:
        return []
    if isinstance(tags, str):
        tags = [tags]
    if not isinstance(tags, (list, tuple)):
        raise ValueError("tags list ya matn hon")
    result = []
    for tag in tags:
        if not isinstance(tag, str):
            raise ValueError("har tag matn ho")
        tag = " ".join(tag.split()).casefold()
        if not tag or len(tag) > 80:
            raise ValueError("tag aik se assi harf ho")
        if tag not in result:
            result.append(tag)
    if len(result) > 20:
        raise ValueError("bees se zyada tags nahin")
    return result


def _dreams():
    """Log ke asal khulase parhe; sabaq aur aik din ki purani naqal chhore."""
    path = Path(os.environ.get("VAZIR_DREAM_LOG", str(Path(__file__).with_name("dream_log.md")))).expanduser()
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    found = {}
    for section in re.split(r"(?m)(?=^## )", text):
        lines = section.rstrip().splitlines()
        if not lines:
            continue
        match = re.fullmatch(r"## ([0-9]{4}-[0-9]{2}-[0-9]{2}) \| Raat ka khulasa", lines[0])
        if not match:
            continue
        try:
            day = _day(match.group(1))
        except ValueError:
            continue
        tags = []
        if len(lines) > 2 and lines[2].startswith("Tags: "):
            try:
                tags = _tags(json.loads(lines[2][6:]))
            except (ValueError, TypeError):
                pass
        found[day] = {"date": day, "tags": tags, "summary": section.rstrip()}
    return [found[day] for day in sorted(found)]


def search_dreams(keyword="", tag=None):
    """Keyword ya poore tag se case-baghair talash kare; dono hon to dono milein."""
    if not isinstance(keyword, str):
        raise ValueError("keyword matn ho")
    wanted = _tags(tag) if tag is not None else []
    needle = " ".join(keyword.split()).casefold()
    return [item for item in _dreams()
            if all(value in item["tags"] for value in wanted)
            and needle in item["summary"].casefold()]


def recurring_dreams(min_count=2):
    """Do ya zyada mukhtalif din ka aik jaisa khwab dhoonde; andaza na lagaye."""
    if type(min_count) is not int or min_count < 2:
        raise ValueError("min_count kam az kam do ho")
    groups = {}
    for item in _dreams():
        for line in item["summary"].splitlines():
            match = re.match(r"^- [^/]+/[^:]+: (.+)$", line)
            if not match:
                continue
            content = match.group(1)
            normalized = " ".join(re.findall(r"\w+", content.casefold()))
            if not normalized:
                continue
            group = groups.setdefault(normalized, {"dream": content, "dates": set()})
            group["dates"].add(item["date"])
    return [{"dream": group["dream"], "dates": sorted(group["dates"]),
             "count": len(group["dates"])} for _, group in sorted(groups.items())
            if len(group["dates"]) >= min_count]


def review_calendar(start, end, tag=None):
    """Inclusive UTC log coverage for at most 366 days; never save or infer activity.

    Latest saved summary per day wins. A missing summary is not a failed task.
    Tag-excluded days are distinguished from days with no saved summary.
    """
    from datetime import timedelta
    first, last = date.fromisoformat(_day(start)), date.fromisoformat(_day(end))
    count = (last - first).days + 1
    if not 1 <= count <= 366:
        raise ValueError("calendar range must be 1..366 days")
    wanted = _tags(tag) if tag is not None else []
    indexed = {item["date"]: item for item in _dreams()}
    days = []
    for offset in range(count):
        day = (first + timedelta(days=offset)).isoformat()
        item = indexed.get(day)
        status = ("missing" if item is None else
                  "saved" if all(label in item["tags"] for label in wanted) else "filtered")
        days.append({"date": day, "status": status,
                     "summary": item["summary"] if status == "saved" else ""})
    return {"start": start, "end": end, "tags": wanted, "days": days,
            "saved_days": sum(item["status"] == "saved" for item in days),
            "missing_days": sum(item["status"] == "missing" for item in days),
            "filtered_days": sum(item["status"] == "filtered" for item in days)}


def review_gaps(start, end, tag=None):
    """Report contiguous unsaved UTC dates; filtered days are not gaps.

    Reuse the bounded latest-summary calendar and Kohinoor sequence_gaps.
    Missing summaries never imply failed tasks or absence of real activity.
    """
    import importlib.util
    calendar = review_calendar(start, end, tag)
    helper_path = Path(__file__).resolve().parents[2] / "kohinoor" / "sequence_gaps.py"
    spec = importlib.util.spec_from_file_location("_dream_sequence_gaps", helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    first = date.fromisoformat(calendar["start"]).toordinal()
    last = date.fromisoformat(calendar["end"]).toordinal()
    observed = [date.fromisoformat(item["date"]).toordinal()
                for item in calendar["days"] if item["status"] != "missing"]
    gaps = [{"start": date.fromordinal(a).isoformat(),
             "end": date.fromordinal(b).isoformat(), "days": b - a + 1}
            for a, b in helper.run({"start": first, "end": last, "observed": observed})]
    return {"start": start, "end": end, "tags": calendar["tags"], "gaps": gaps,
            "missing_days": calendar["missing_days"],
            "saved_days": calendar["saved_days"], "filtered_days": calendar["filtered_days"],
            "longest_gap": max((item["days"] for item in gaps), default=0)}


def summarize_day(tareekh, tags=None):
    """Us UTC din ki yaadon aur kaamon ka chhota khulasa log mein de."""
    labels = _tags(tags)
    day = _day(tareekh)
    rows = sorted(_records(day), key=lambda row: (-_importance(row), -row[3], row[0], row[1]))
    tasks = sum(row[0] == "tasks" for row in rows)
    lines = [f"## {day} | Raat ka khulasa", f"Yaadein: {len(rows) - tasks}; kaam: {tasks}."]
    if labels:
        lines.append("Tags: " + json.dumps(labels, ensure_ascii=False))
    for category, key, value, _ in rows[:5]:
        lines.append(f"- {_text(category, 30)}/{_text(key, 50)}: {_step_summary(value)}")
    if not rows:
        lines.append("Is din ki timestamp wali yaad ya kaam nahin mila.")
    elif len(rows) > 5:
        lines.append(f"- Mazeed {len(rows) - 5} records mukhtasar rakhne ke liye nahin dikhaye.")
    return _save("\n".join(lines))




def improve_notes():
    """Aaj ki zahir ghaltiyon se kal ke liye do ya teen misaale likhe."""
    day = _today()
    rows = _records(day)
    notes = []
    for category, key, value, _ in rows:
        text = json.dumps(value, ensure_ascii=False).casefold()
        if not re.search(r"\b(error|failed|failure|mistake|ghalti|galti|nakam)\b", text):
            continue
        if re.search(r"\b(test|tests|selftest)\b", text):
            advice = "Kal pehle chhota regression test chalao; PASS ke baad mukammal suite dekho."
        elif re.search(r"\b(file|path|missing)\b", text):
            advice = "Kal file ka rasta aur mojoodgi pehle jaancho; phir kaam shuru karo."
        else:
            advice = "Kal isi kaam ko chhote qadam mein dobara jaancho aur nateeja note karo."
        notes.append(f"- Misal {_text(category, 30)}/{_text(key, 50)}: {_text(value, 100)} — {advice}")
        if len(notes) == 3:
            break
    if not notes:
        notes.append("- Koi wazeh ghalti record nahin mili; andaza laga kar ghalti nahin banayi gayi.")
    while len(notes) < 3:
        fallback = ["- Ehtiyati misal: kal input ki tareekh aur required fields pehle jaancho.",
                    "- Ehtiyati misal: kaam ke baad test ka asal nateeja likho, kamyabi farz na karo.",
                    "- Ehtiyati misal: badlaw chhota rakho aur pehle backup ka rasta jaancho."]
        notes.append(fallback[len(notes) - 1])
    return _save("\n".join([f"## {day} | Kal ke liye sabaq"] + notes))




def review_weekdays(start, end, tag=None):
    """Seven ISO-weekday coverage buckets over the existing bounded calendar.

    Read-only saved-summary coverage, not productivity or task completion.
    Filtered dates are counted separately and excluded from coverage denominator.
    CLI: --review-start DATE --review-end DATE --review-weekdays [--review-tag TAG].
    """
    calendar = review_calendar(start, end, tag)
    names = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
    rows = [{"weekday": i + 1, "name": name, "total_days": 0,
             "saved_days": 0, "missing_days": 0, "filtered_days": 0}
            for i, name in enumerate(names)]
    for day in calendar["days"]:
        row = rows[date.fromisoformat(day["date"]).weekday()]
        row["total_days"] += 1
        row[day["status"] + "_days"] += 1
    for row in rows:
        eligible = row["saved_days"] + row["missing_days"]
        row["eligible_days"] = eligible
        row["coverage"] = row["saved_days"] / eligible if eligible else None
    return {"start": start, "end": end, "tags": calendar["tags"], "weekdays": rows,
            "saved_days": calendar["saved_days"], "missing_days": calendar["missing_days"],
            "filtered_days": calendar["filtered_days"], "read_only": True}


def _weekdays_selftest():
    """Test real log parsing, latest tags, leap day, CLI and no log writes."""
    import tempfile
    import unittest
    from unittest.mock import patch
    import subprocess

    class WeekdayTests(unittest.TestCase):
        def test_weekdays(self):
            with tempfile.TemporaryDirectory() as tmp:
                log = Path(tmp) / "dream.md"
                with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(log)}):
                    empty = review_weekdays("2024-02-28", "2024-03-01")
                    self.assertEqual(empty["missing_days"], 3)
                    self.assertEqual(len(empty["weekdays"]), 7)
                    self.assertIsNone(empty["weekdays"][0]["coverage"])
                    self.assertEqual(empty["weekdays"][3]["missing_days"], 1)
                    self.assertFalse(log.exists())
                    log.write_text('## 2024-02-29 | Raat ka khulasa\n\nTags: ["old"]\nold\n\n'
                                   '## 2024-02-29 | Raat ka khulasa\n\nTags: ["work"]\nnew\n')
                    before = log.read_bytes()
                    result = review_weekdays("2024-02-28", "2024-03-01", "work")
                    self.assertEqual(result["saved_days"], 1)
                    self.assertEqual(result["weekdays"][3]["coverage"], 1.0)
                    excluded = review_weekdays("2024-02-28", "2024-03-01", "old")
                    self.assertEqual(excluded["filtered_days"], 1)
                    self.assertIsNone(excluded["weekdays"][3]["coverage"])
                    self.assertEqual(excluded["missing_days"], 2)
                    full = review_weekdays("2024-01-01", "2024-12-31")
                    self.assertEqual(sum(r["total_days"] for r in full["weekdays"]), 366)
                    for start, end in (("bad", "2024-03-01"), ("2024-03-02", "2024-03-01"),
                                       ("2024-01-01", "2025-01-01")):
                        with self.assertRaises(ValueError):
                            review_weekdays(start, end)
                    cli = subprocess.run([sys.executable, __file__, "--review-start", "2024-02-28",
                                          "--review-end", "2024-03-01", "--review-weekdays"],
                                         capture_output=True, text=True)
                    self.assertEqual(cli.returncode, 0, cli.stderr)
                    self.assertEqual(json.loads(cli.stdout)["saved_days"], 1)
                    invalid = subprocess.run([sys.executable, __file__, "--review-weekdays"],
                                             capture_output=True, text=True)
                    self.assertNotEqual(invalid.returncode, 0)
                    self.assertEqual(log.read_bytes(), before)

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(WeekdayTests)).wasSuccessful()


def tag_cooccurrence(start, end, min_days=1):
    """Count explicit tag pairs on latest saved summaries in 1..366 UTC days.

    CLI: --review-start DATE --review-end DATE --review-tag-pairs
         [--pair-min-days N]. Pair threshold is a positive integer (not bool).
    Reuses review_calendar validation, _dreams parsing and Kohinoor tag_rollup.
    Each day counts once. No semantic association, causality, productivity,
    task status or missing-day inference. Read-only; returns no summary text.
    """
    import importlib.util
    from itertools import combinations

    if type(min_days) is not int or min_days < 1:
        raise ValueError("min_days must be a positive integer")
    calendar = review_calendar(start, end)
    eligible = {row["date"] for row in calendar["days"] if row["status"] == "saved"}
    records = [{"id": row["date"], "tags": row["tags"]}
               for row in _dreams() if row["date"] in eligible]
    helper_path = Path(__file__).resolve().parents[2] / "kohinoor" / "tag_rollup.py"
    spec = importlib.util.spec_from_file_location("_dream_tag_rollup", helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    rollup = helper.transform({"records": records})
    tags = rollup["tags"]
    pairs = []
    for left, right in combinations(sorted(tags), 2):
        dates = sorted(set(tags[left]["ids"]) & set(tags[right]["ids"]))
        if len(dates) >= min_days:
            pairs.append({"tags": [left, right], "dates": dates, "count": len(dates)})
    return {"start": start, "end": end, "min_days": min_days,
            "saved_days": calendar["saved_days"], "missing_days": calendar["missing_days"],
            "untagged_days": len(rollup["untagged"]),
            "tags": [{"tag": tag, "count": tags[tag]["count"]} for tag in sorted(tags)],
            "pairs": pairs}


def _pairs_selftest():
    """Latest-day dedupe, normalization, leap dates, thresholds, CLI and no writes."""
    import tempfile
    import unittest
    import subprocess
    from unittest.mock import patch

    class PairTests(unittest.TestCase):
        def test_latest_pairs_and_no_writes(self):
            with tempfile.TemporaryDirectory() as tmp:
                log, memory = Path(tmp) / "dream.md", Path(tmp) / "memory.json"
                def section(day, tags):
                    return (f"## {day} | Raat ka khulasa\nYaadein: 0; kaam: 0.\n"
                            + "Tags: " + json.dumps(tags) + "\nsummary\n\n")
                log.write_text(section("2024-02-28", ["obsolete", "work"])
                               + section("2024-02-28", [" WORK ", "Study", "work"])
                               + section("2024-02-29", ["study", "work", "اردو"])
                               + section("2024-03-01", [])
                               + section("2024-03-02", ["outside", "range"]))
                before = log.read_bytes()
                with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(log),
                                             "VAZIR_DREAM_MEMORY": str(memory)}):
                    result = tag_cooccurrence("2024-02-28", "2024-03-01", 2)
                    self.assertEqual(result["pairs"], [{"tags": ["study", "work"],
                        "dates": ["2024-02-28", "2024-02-29"], "count": 2}])
                    self.assertEqual(result["saved_days"], 3)
                    self.assertEqual(result["untagged_days"], 1)
                    self.assertEqual(result["tags"], [{"tag": "study", "count": 2},
                        {"tag": "work", "count": 2}, {"tag": "اردو", "count": 1}])
                    self.assertEqual(len(tag_cooccurrence("2024-02-28", "2024-03-01")["pairs"]), 3)
                    self.assertEqual(tag_cooccurrence("2024-02-28", "2024-03-01", 3)["pairs"], [])
                    cli = subprocess.run([sys.executable, __file__, "--review-start", "2024-02-28",
                        "--review-end", "2024-03-01", "--review-tag-pairs", "--pair-min-days", "2"],
                        capture_output=True, text=True)
                    self.assertEqual(cli.returncode, 0, cli.stderr)
                    self.assertEqual(json.loads(cli.stdout), result)
                self.assertEqual(log.read_bytes(), before)
                self.assertFalse(memory.exists())

        def test_empty_validation_and_cli(self):
            with tempfile.TemporaryDirectory() as tmp:
                log = Path(tmp) / "absent.md"
                with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(log)}):
                    empty = tag_cooccurrence("2024-01-01", "2024-12-31")
                    self.assertEqual(empty["missing_days"], 366)
                    self.assertEqual(empty["tags"], [])
                    self.assertEqual(empty["pairs"], [])
                    for bad in (True, 0, -1, 1.5, "2", None):
                        with self.assertRaises(ValueError):
                            tag_cooccurrence("2024-01-01", "2024-01-02", bad)
                    for start, end in (("bad", "2024-03-01"), ("2024-03-02", "2024-03-01"),
                                       ("2024-01-01", "2025-01-01")):
                        with self.assertRaises(ValueError):
                            tag_cooccurrence(start, end)
                    cmd = [sys.executable, __file__, "--review-start", "2024-01-01",
                           "--review-end", "2024-01-02", "--review-tag-pairs"]
                    for flags in (["--review-gaps"], ["--review-weekdays"],
                                  ["--review-tag", "work"], ["--date", "2024-01-01"],
                                  ["--pair-min-days", "0"]):
                        cli = subprocess.run(cmd + flags, capture_output=True, text=True)
                        self.assertNotEqual(cli.returncode, 0)
                    cli = subprocess.run([sys.executable, __file__, "--pair-min-days", "2"],
                                         capture_output=True, text=True)
                    self.assertNotEqual(cli.returncode, 0)
                    self.assertFalse(log.exists())

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(PairTests)).wasSuccessful()



def review_compare(start, end, tag=None):
    """Compare a bounded calendar with its immediately preceding equal window.

    CLI: --review-start DATE --review-end DATE --review-compare [--review-tag TAG].
    Saved/missing/filtered deltas describe log coverage, never productivity.
    No summary text, writes or task execution. Both windows use review_calendar.
    """
    from datetime import timedelta
    current = review_calendar(start, end, tag)
    first = date.fromisoformat(current["start"])
    length = len(current["days"])
    try:
        previous_start = (first - timedelta(days=length)).isoformat()
        previous_end = (first - timedelta(days=1)).isoformat()
    except OverflowError as exc:
        raise ValueError("previous window is before year 1") from exc
    previous = review_calendar(previous_start, previous_end, tag)
    def counts(calendar):
        return {key: calendar[key] for key in
                ("start", "end", "saved_days", "missing_days", "filtered_days")}
    return {"days_per_window": length, "tags": current["tags"],
            "current": counts(current), "previous": counts(previous),
            "delta": {key: current[key] - previous[key] for key in
                      ("saved_days", "missing_days", "filtered_days")},
            "read_only": True, "measure": "saved-summary-coverage-only"}


def _compare_selftest():
    """Leap boundaries, normalized filtering, latest entries, CLI and no writes."""
    import tempfile
    import unittest
    import subprocess
    from unittest.mock import patch

    class CompareTests(unittest.TestCase):
        def test_windows_and_cli(self):
            with tempfile.TemporaryDirectory() as tmp:
                log, memory = Path(tmp) / "dream.md", Path(tmp) / "memory.json"
                def section(day, tags):
                    return (f"## {day} | Raat ka khulasa\nYaadein: 0; kaam: 0.\n"
                            + "Tags: " + json.dumps(tags) + "\nprivate text\n\n")
                log.write_text(section("2024-02-26", ["work"])
                               + section("2024-02-28", ["old"])
                               + section("2024-02-28", ["WORK"])
                               + section("2024-02-29", ["other"]))
                before = log.read_bytes()
                with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(log),
                                             "VAZIR_DREAM_MEMORY": str(memory)}):
                    result = review_compare("2024-02-28", "2024-03-01", " Work ")
                    self.assertEqual(result["previous"]["start"], "2024-02-25")
                    self.assertEqual(result["previous"]["end"], "2024-02-27")
                    self.assertEqual(result["days_per_window"], 3)
                    self.assertEqual(result["tags"], ["work"])
                    self.assertEqual(result["delta"], {"saved_days": 0,
                        "missing_days": -1, "filtered_days": 1})
                    self.assertNotIn("private text", json.dumps(result))
                    self.assertEqual(review_compare("2024-02-28", "2024-03-01")["delta"]["saved_days"], 1)
                    cli = subprocess.run([sys.executable, __file__, "--review-start", "2024-02-28",
                        "--review-end", "2024-03-01", "--review-compare", "--review-tag", "work"],
                        capture_output=True, text=True)
                    self.assertEqual(cli.returncode, 0, cli.stderr)
                    self.assertEqual(json.loads(cli.stdout), result)
                self.assertEqual(log.read_bytes(), before)
                self.assertFalse(memory.exists())

        def test_empty_bounds_and_conflicts(self):
            with tempfile.TemporaryDirectory() as tmp:
                log = Path(tmp) / "absent.md"
                with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(log)}):
                    result = review_compare("2024-01-01", "2024-12-31")
                    self.assertEqual(result["days_per_window"], 366)
                    self.assertEqual(result["delta"], dict(saved_days=0, missing_days=0, filtered_days=0))
                    one = review_compare("2024-01-01", "2024-01-01")
                    self.assertEqual(one["previous"]["end"], "2023-12-31")
                    for start, end in (("bad", "2024-01-01"), ("2024-01-02", "2024-01-01"),
                                       ("2024-01-01", "2025-01-01"), ("0001-01-01", "0001-01-01")):
                        with self.assertRaises(ValueError):
                            review_compare(start, end)
                    cmd = [sys.executable, __file__, "--review-compare"]
                    for flags in ([], ["--review-start", "2024-01-01"],
                                  ["--review-start", "2024-01-01", "--review-end", "2024-01-01", "--review-gaps"],
                                  ["--review-start", "2024-01-01", "--review-end", "2024-01-01", "--review-weekdays"],
                                  ["--review-start", "2024-01-01", "--review-end", "2024-01-01", "--review-tag-pairs"],
                                  ["--review-start", "2024-01-01", "--review-end", "2024-01-01", "--date", "2024-01-01"]):
                        cli = subprocess.run(cmd + flags, capture_output=True, text=True)
                        self.assertNotEqual(cli.returncode, 0)
                    self.assertFalse(log.exists())

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(CompareTests)).wasSuccessful()


def review_transitions(start, end, tag=None):
    """Count adjacent calendar-status pairs; never infer activity or causation.

    All nine saved/missing/filtered pairs are explicit, including zero counts.
    No transitions outside the requested inclusive window are counted.
    Summary text is never returned. Existing calendar validation is reused.
    """
    calendar = review_calendar(start, end, tag)
    states = ("saved", "missing", "filtered")
    counts = {(a, b): 0 for a in states for b in states}
    days = calendar["days"]
    for previous, current in zip(days, days[1:]):
        counts[previous["status"], current["status"]] += 1
    return {"start": start, "end": end, "tags": calendar["tags"],
            "adjacent_pairs": len(days) - 1,
            "transitions": [{"from": a, "to": b, "count": counts[a, b]}
                            for a in states for b in states],
            "saved_days": calendar["saved_days"],
            "missing_days": calendar["missing_days"],
            "filtered_days": calendar["filtered_days"]}


def _transitions_selftest():
    """Offline regression for adjacency, filter boundaries and no disclosure."""
    import tempfile
    import unittest
    import subprocess
    from unittest.mock import patch

    class TransitionTests(unittest.TestCase):
        def test_pairs_and_cli(self):
            with tempfile.TemporaryDirectory() as tmp:
                log = Path(tmp) / "log.md"
                memory = Path(tmp) / "memory.json"
                log.write_text('## 2024-02-28 | Raat ka khulasa\nprivate text\nTags: ["work"]\n\n'
                               '## 2024-03-01 | Raat ka khulasa\nsecret text\nTags: ["home"]\n\n')
                before = log.read_bytes()
                with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(log),
                                             "VAZIR_DREAM_MEMORY": str(memory)}):
                    result = review_transitions("2024-02-28", "2024-03-02", "WORK")
                    counts = {(r["from"], r["to"]): r["count"] for r in result["transitions"]}
                    self.assertEqual(len(counts), 9)
                    self.assertEqual(sum(counts.values()), 3)
                    for pair in (("saved", "missing"), ("missing", "filtered"), ("filtered", "missing")):
                        self.assertEqual(counts[pair], 1)
                    self.assertEqual(result["tags"], ["work"])
                    self.assertNotIn("private text", json.dumps(result))
                    self.assertNotIn("secret text", json.dumps(result))
                    cli = subprocess.run([sys.executable, __file__, "--review-start", "2024-02-28",
                        "--review-end", "2024-03-02", "--review-tag", "WORK", "--review-transitions"],
                        capture_output=True, text=True)
                    self.assertEqual(cli.returncode, 0, cli.stderr)
                    self.assertEqual(json.loads(cli.stdout), result)
                self.assertEqual(log.read_bytes(), before)
                self.assertFalse(memory.exists())

        def test_bounds_and_conflicts(self):
            with tempfile.TemporaryDirectory() as tmp:
                log = Path(tmp) / "absent.md"
                with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(log)}):
                    single = review_transitions("2024-01-01", "2024-01-01")
                    self.assertEqual(single["adjacent_pairs"], 0)
                    full = review_transitions("2024-01-01", "2024-12-31")
                    self.assertEqual(full["adjacent_pairs"], 365)
                    self.assertEqual(sum(r["count"] for r in full["transitions"]), 365)
                    for start, end in (("bad", "2024-01-01"), ("2024-01-02", "2024-01-01"),
                                       ("2024-01-01", "2025-01-01")):
                        with self.assertRaises(ValueError):
                            review_transitions(start, end)
                    cmd = [sys.executable, __file__, "--review-transitions"]
                    self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
                    cmd += ["--review-start", "2024-01-01", "--review-end", "2024-01-01"]
                    for flag in ("--review-gaps", "--review-weekdays", "--review-compare", "--review-tag-pairs", "--improve"):
                        self.assertNotEqual(subprocess.run(cmd + [flag], capture_output=True).returncode, 0)
                    self.assertFalse(log.exists())

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(TransitionTests)).wasSuccessful()


def tag_changes(start, end, tag=None):
    """Explicit tag deltas for consecutive calendar dates both saved in view.

    Missing/filtered dates break adjacency; never bridge gaps or read memory.
    Latest saved summary per day wins. No summary text or activity inference.
    """
    calendar = review_calendar(start, end, tag)
    indexed = {item["date"]: item for item in _dreams()}
    changes = []
    for before, after in zip(calendar["days"], calendar["days"][1:]):
        if before["status"] != "saved" or after["status"] != "saved":
            continue
        old = set(indexed[before["date"]]["tags"])
        new = set(indexed[after["date"]]["tags"])
        changes.append({"from": before["date"], "to": after["date"],
            "added": sorted(new - old), "removed": sorted(old - new),
            "retained": sorted(old & new), "changed": old != new})
    return {"start": start, "end": end, "tags": calendar["tags"],
            "changes": changes, "compared_pairs": len(changes),
            "changed_pairs": sum(item["changed"] for item in changes),
            "skipped_pairs": len(calendar["days"]) - 1 - len(changes)}


def _tag_changes_selftest():
    """Offline latest-tag deltas, gap separation, limits and CLI regression."""
    import tempfile
    import unittest
    import subprocess
    from unittest.mock import patch

    class TagChangeTests(unittest.TestCase):
        def test_deltas_and_cli(self):
            with tempfile.TemporaryDirectory() as tmp:
                log, memory = Path(tmp) / "log.md", Path(tmp) / "memory.json"
                log.write_text('## 2024-02-28 | Raat ka khulasa\nprivate text\nTags: ["work", "old"]\n\n'
                    '## 2024-02-29 | Raat ka khulasa\nsecret text\nTags: ["stale"]\n\n'
                    '## 2024-02-29 | Raat ka khulasa\nlatest text\nTags: ["WORK", "new", "new"]\n\n'
                    '## 2024-03-01 | Raat ka khulasa\nnext text\nTags: ["work", "new"]\n\n'
                    '## 2024-03-03 | Raat ka khulasa\nafter gap\nTags: ["home"]\n\n', encoding="utf-8")
                before = log.read_bytes()
                with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(log),
                                             "VAZIR_DREAM_MEMORY": str(memory)}):
                    result = tag_changes("2024-02-28", "2024-03-03")
                    self.assertEqual(result["compared_pairs"], 2)
                    self.assertEqual(result["skipped_pairs"], 2)
                    self.assertEqual(result["changed_pairs"], 1)
                    self.assertEqual(result["changes"][0], {"from": "2024-02-28", "to": "2024-02-29",
                        "added": ["new"], "removed": ["old"], "retained": ["work"], "changed": True})
                    filtered = tag_changes("2024-02-28", "2024-03-03", "new")
                    self.assertEqual(filtered["compared_pairs"], 1)
                    self.assertEqual(filtered["changed_pairs"], 0)
                    self.assertNotIn("private text", json.dumps(result))
                    self.assertNotIn("secret text", json.dumps(result))
                    cli = subprocess.run([sys.executable, __file__, "--review-start", "2024-02-28",
                        "--review-end", "2024-03-03", "--tag-changes"], capture_output=True, text=True)
                    self.assertEqual(cli.returncode, 0, cli.stderr)
                    self.assertEqual(json.loads(cli.stdout), result)
                self.assertEqual(log.read_bytes(), before)
                self.assertFalse(memory.exists())

        def test_bounds_missing_and_conflicts(self):
            with tempfile.TemporaryDirectory() as tmp:
                log = Path(tmp) / "absent.md"
                with patch.dict(os.environ, {"VAZIR_DREAM_LOG": str(log)}):
                    self.assertEqual(tag_changes("2024-01-01", "2024-01-01")["changes"], [])
                    self.assertEqual(tag_changes("2024-01-01", "2024-12-31")["skipped_pairs"], 365)
                    for start, end in (("bad", "2024-01-01"), ("2024-01-02", "2024-01-01"),
                                       ("2024-01-01", "2025-01-01")):
                        with self.assertRaises(ValueError):
                            tag_changes(start, end)
                    with self.assertRaises(ValueError):
                        tag_changes("2024-01-01", "2024-01-01", True)
                    cmd = [sys.executable, __file__, "--tag-changes"]
                    self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
                    cmd += ["--review-start", "2024-01-01", "--review-end", "2024-01-01"]
                    for flag in ("--review-gaps", "--review-weekdays", "--review-compare",
                                 "--review-transitions", "--review-tag-pairs", "--improve"):
                        self.assertNotEqual(subprocess.run(cmd + [flag], capture_output=True).returncode, 0)
                    self.assertFalse(log.exists())

    return unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(TagChangeTests)).wasSuccessful()


def main(argv=None):
    """CLI ya alag selftest chalaye; import par kuch na likhe."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--date")
    parser.add_argument("--improve", action="store_true")
    parser.add_argument("--review-start")
    parser.add_argument("--review-end")
    parser.add_argument("--review-tag")
    parser.add_argument("--review-gaps", action="store_true")
    parser.add_argument("--review-weekdays", action="store_true")
    parser.add_argument("--review-transitions", action="store_true")
    parser.add_argument("--tag-changes", action="store_true")
    parser.add_argument("--review-compare", action="store_true")
    parser.add_argument("--review-tag-pairs", action="store_true")
    parser.add_argument("--pair-min-days", type=int)
    args = parser.parse_args(argv)
    if args.test:
        import importlib.util
        spec = importlib.util.spec_from_file_location("dream_selftest", Path(__file__).with_name("selftest.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return 0 if module.selftest() and _weekdays_selftest() and _pairs_selftest() and _compare_selftest() and _transitions_selftest() and _tag_changes_selftest() else 1
    if args.pair_min_days is not None and not args.review_tag_pairs:
        parser.error("pair-min-days requires review-tag-pairs")
    if args.review_start or args.review_end or args.review_tag is not None or args.review_gaps or args.review_weekdays or args.review_tag_pairs or args.review_compare or args.review_transitions or args.tag_changes:
        if not args.review_start or not args.review_end or args.date or args.improve:
            parser.error("review requires start/end and cannot save date/improve")
        if sum((args.review_gaps, args.review_weekdays, args.review_tag_pairs, args.review_compare, args.review_transitions, args.tag_changes)) > 1:
            parser.error("choose one review report")
        if args.review_tag_pairs and args.review_tag is not None:
            parser.error("tag pairs cannot use review-tag")
        try:
            if args.review_tag_pairs:
                result = tag_cooccurrence(args.review_start, args.review_end,
                                          1 if args.pair_min_days is None else args.pair_min_days)
                print(json.dumps(result, ensure_ascii=False))
                return 0
            reader = tag_changes if args.tag_changes else review_transitions if args.review_transitions else review_compare if args.review_compare else (review_weekdays if args.review_weekdays else (review_gaps if args.review_gaps else review_calendar))
            print(json.dumps(reader(args.review_start, args.review_end, args.review_tag), ensure_ascii=False))
        except (ValueError, OSError) as exc:
            print("DREAM: " + str(exc), file=sys.stderr)
            return 1
        return 0
    if not args.date and not args.improve:
        parser.error("--date ya --improve dein")
    if args.date:
        print(summarize_day(args.date))
    if args.improve:
        print(improve_notes())
    return 0




if __name__ == "__main__":
    sys.exit(main())
