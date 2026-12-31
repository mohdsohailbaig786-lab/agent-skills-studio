"""DREAM v5: raat ka offline khulasa; sirf apna log likhta hai.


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
    args = parser.parse_args(argv)
    if args.test:
        import importlib.util
        spec = importlib.util.spec_from_file_location("dream_selftest", Path(__file__).with_name("selftest.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return 0 if module.selftest() else 1
    if args.review_start or args.review_end or args.review_tag is not None or args.review_gaps:
        if not args.review_start or not args.review_end or args.date or args.improve:
            parser.error("review requires start/end and cannot save date/improve")
        try:
            reader = review_gaps if args.review_gaps else review_calendar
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
