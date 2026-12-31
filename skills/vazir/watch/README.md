# Vazir WATCH v2

Stdlib-only polling: `os.scandir`, `mtime_ns` aur file size. Third-party watchdog nahin.

## API

```python
from vazir_watch import Watcher
w = Watcher("/tmp/my-watch.json")
w.watch("/path/to/folder")  # file bhi de sakte hain
w.on_change("/path/to/folder", ["python3", "/path/to/trusted_job.py"])
changes = w.check()
```

Module-level `watch(path, on_change=None)`, `check()` aur `on_change(path, command)` bhi hain. Default state `~/.vazir/watch.json`; `VAZIR_WATCH_FILE` se badlo. `watch` baseline reset karta hai; `on_change` baseline ko chhore baghair command badalta hai; `None` command band karta hai.

`check()` sirf badle roots ki list deta hai: `path`, `added`, `deleted`, `modified` (sorted absolute file paths), aur `command` (None, returncode ya error). Rename deletion + addition hai. Subfolders recursively scan hote hain; empty directory ka event nahin. Watched file/folder mitne par us ke files deleted, wapas aane par added hain.

## CLI aur tests

```sh
python skills/vazir/watch/vazir_watch.py --state /tmp/watch.json watch /path/to/folder
python skills/vazir/watch/vazir_watch.py --state /tmp/watch.json check
python skills/vazir/watch/vazir_watch.py --test
python skills/vazir/watch/selftest.py --test
```

Command ke liye watch ke aakhir mein `--on-change python3 /path/to/trusted_job.py` do. JSON runtime state Git mein commit na karo. Existing Actions workflow dono Python entrypoints ke `--test` khud discover karta hai. Tests temporary files use karte hain: recursive add/delete/mtime, restart, commands, command failure/timeout, symlink, state exclusion, wrappers, CLI aur corrupt JSON.

## Hifazat aur hudood

- Koi background service nahin; caller waqtan fawaqtan `check()` bulaye. Polls ke darmiyan ban kar mitne wali file miss ho sakti hai. Same mtime aur same size ka content change bhi miss ho sakta hai.
- Sirf trusted local paths aur trusted argv commands: shell strings reject hain, `shell=False`. State JSON ko trusted rakho: us mein saved commands check par chal sakti hain.
- Command har changed root par ek baar, timeout 10 seconds; output discard. `VAZIR_WATCH_PATH` aur `VAZIR_WATCH_EVENT` env milte hain. Koi event text command mein interpolate nahin hota.
- Baseline command se pehle atomic replace hota hai: failure automatic retry nahin karta, crash delivery guarantee nahin. Hook watched files badle to agle check mein naya event aa sakta hai.
- Single writer; locking nahin. State aur us ke temporary files scan se excluded. Symlinks follow nahin hote; OS permissions errors propagate, jhoote deletion ke taur par report nahin hote. Adversarial filesystem ke liye sandbox nahin.
- Core router, API, gallery aur doosre modules ko nahin badla; yeh standalone module hai.


## v2: patterns, events aur history

`watch(path, on_change=None, patterns=None)` purani calls ko waisa hi rakhta hai.
`patterns="*.py"` ya `["*.py", "*.json"]` do. Case-sensitive glob basename ya root-relative `/` path se match hota hai; basename glob nested files ko bhi chunta hai. None tamam files dekhta hai; khaali list reject hoti hai.

`check()` ke purane fields barqarar hain. Naya `events` field har file ka `{ "type": "add" | "change" | "delete", "path": absolute_path }` deta hai. Rename ab bhi delete + add hai.

`w.history()` aur module `history()` pichle changed-root results purane se naye dete hain, commands ke natije samait. `history(limit=5)` aakhri paanch, `history(0)` khaali list deta hai. Yeh read-only copy hai; check ke baghair filesystem scan nahin hota. History JSON mein restart par bachi rehti hai, purani v1 state bhi chalti hai. History abhi unbounded hai; single-writer aur crash-delivery ki purani hudood barqarar hain. Baseline ke saath event pehle save hota hai; command ke baad natija dobara save hota hai.

```sh
python skills/vazir/watch/vazir_watch.py --state /tmp/watch.json watch /path/to/folder --pattern "*.py"
python skills/vazir/watch/vazir_watch.py --state /tmp/watch.json history --limit 5
```

Selftests mein pattern filter, add/change/delete, persistent history aur tamam purane regression cases hain.
