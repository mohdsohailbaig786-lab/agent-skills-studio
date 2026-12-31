"""DREAM v2: raat ka offline khulasa; sirf apna log likhta hai.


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


def summarize_day(tareekh):
    """Us UTC din ki yaadon aur kaamon ka chhota khulasa log mein de."""
    day = _day(tareekh)
    rows = sorted(_records(day), key=lambda row: (-_importance(row), -row[3], row[0], row[1]))
    tasks = sum(row[0] == "tasks" for row in rows)
    lines = [f"## {day} | Raat ka khulasa", f"Yaadein: {len(rows) - tasks}; kaam: {tasks}."]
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
    args = parser.parse_args(argv)
    if args.test:
        import importlib.util
        spec = importlib.util.spec_from_file_location("dream_selftest", Path(__file__).with_name("selftest.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return 0 if module.selftest() else 1
    if not args.date and not args.improve:
        parser.error("--date ya --improve dein")
    if args.date:
        print(summarize_day(args.date))
    if args.improve:
        print(improve_notes())
    return 0




if __name__ == "__main__":
    sys.exit(main())
