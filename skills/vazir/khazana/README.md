# KHAZANA v2 — files ka archive aur index

Kohinoor ka file-organization module. ZIP banao, JSON index sambhalo aur dekho ke
kaunsi source file kaunse archive mein rakhi gayi thi. **VAULT passwords ka hai;
KHAZANA files ka hai.** Password ya encryption ka koi naya nizam nahin hai.
ZIP aur index plaintext hain; sensitive files ke liye munasib private storage rakhein.

## Duplicate check aur reuse

Naya folder banane se pehle main ka repository tree, Studio catalog aur Vazir ke
modules dekhe gaye. KHAZANA/indexed file archive module maujood nahin tha.
HAATH mein pehle se zip_files(sources, destination) tha: yeh module usi helper ko
lazy-load karke reuse karta hai, jo Python stdlib zipfile se archive banata hai.
ZIP writer ya extractor dobara nahin banaya. KHAZANA ka naya hissa persistent
archive index aur source-to-archive lookup hai. HAATH aur VAULT badle nahin gaye.

## CLI

Repository root se (output aur index ke parent folders pehle bana lein):

~~~sh
python skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json archive /tmp/notes.zip notes.txt report.txt
python skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json list
python skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json find notes.txt
python skills/vazir/khazana/vazir_khazana.py --test
python skills/vazir/khazana/selftest.py --test
~~~

--index subcommand se pehle dein. Default khazana_index.json current directory
mein hai; explicit path behtar hai. CLI JSON likhta hai; ghalti stderr aur nonzero
status deti hai. Import data files nahin banata aur network nahin istemal karta.
Existing Skill selftests workflow har Python file ko --test ke saath chalata hai,
is liye dono entry points bina workflow badle discover hote hain.

## Python interface

- archive(files, destination, index_path="khazana_index.json"): record deta hai.
- list_archives(index_path="khazana_index.json"): insertion-order records deta hai.
- find_file(file, index_path="khazana_index.json"): exact absolute source path ke
  tamam matches deta hai; ek file kai archives mein ho sakti hai.
- selftest(): temporary-file imtehan chala kar bool deta hai.

Version 1 JSON ka shape:

~~~json
{"version": 1, "archives": [{"archive": "/tmp/notes.zip", "files": [
  {"source": "/work/notes.txt", "member": "notes.txt", "size": 123}
]}]}
~~~

Source aur archive paths absolute store hote hain; member basename hota hai aur
size uncompressed bytes hain. Relative lookup current directory se resolve hota
hai. Yeh historical inventory hai: list/find ZIP ya source ko khol kar dobara
verify nahin karte. Source delete hone ke baad bhi record milta hai. Archive move,
delete ya bahar se change ho to index khud update nahin hota. Missing index par
khaali list milti hai aur koi file nahin banti; corrupt/unsupported index par
error aata hai, usay silently reset nahin kiya jata.

## Hifazat aur hudood

- 1..1000 explicit regular files; recursive directories aur symlinks nahin.
- HAATH basename policy: case-insensitive duplicates, backslash/colon wale naam
  aur existing destination reject. Alag folders ke ek jaise basenames bhi reject.
- ZIP ke liye .zip extension; archive, index aur sources alag hone chahiye.
- Original files sirf parhi jati hain; overwrite aur automatic source deletion nahin.
- Index same-directory temporary file, flush/fsync aur os.replace se update hota hai.
  Index update fail ho to is call ka naya ZIP hata diya jata hai aur purana index
  salamat rehta hai. Error cleanup bhi fail ho sakta hai to disk error propagate hota hai.
- Single writer aur trusted, non-concurrently-mutated local paths zaroori hain.
  ZIP + JSON do-file crash transaction nahin: process/power loss se orphan ZIP reh
  sakta hai. Locking, crash recovery, extraction, metadata preservation, live ZIP
  integrity monitoring, encryption aur password storage v1 ka hissa nahin hain.
- Runtime archives/index ko Git mein commit na karein. Sirf is folder ke source,
  selftests aur documentation add kiye gaye; router/catalog/workflow untouched hain.

## Selftest coverage

14 offline tests: byte roundtrip aur empty file, memberships, multiple archives,
missing/deleted source lookup, fresh-process persistence, CLI success/failure,
corrupt index preservation, no overwrite, indexed destination reuse, bad inputs,
basename collision, missing parent, source/index symlink rejection, simulated
index-write rollback, helper failure aur import-without-data-side-effects.

## v2: restore, integrity aur missing

Purane archive/list/find aur version 1 index ka rawayya wahi hai.

~~~sh
python skills/vazir/khazana/vazir_khazana.py restore /tmp/notes.zip notes.txt /tmp/recovered.txt
python skills/vazir/khazana/vazir_khazana.py integrity /tmp/notes.zip
python skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json missing
~~~

- restore(archive_path, member, destination): ek basename member nayi file mein
  nikale. Parent folder pehle se ho; overwrite, symlink aur unsafe member mana hain.
  Nakami par apni adhoori output hata de. Index na badle.
- check_integrity(archive_path): ZIP ko testzip se parhe; ok boolean aur bad_member
  ya error de. Yeh CRC/format check hai, authenticity ya encryption ka saboot nahin.
  CLI integrity ghalat ZIP par status 1 deta hai.
- missing_archives(index_path): index ke ghair maujood archive records de;
  corrupt magar maujood ZIP missing nahin. Symlink paths purani policy se mana hain.

Restore trusted local ZIP ke liye hai; untrusted compressed data ke liye resource
sandbox ya decompression quota nahin. Existing files overwrite nahin hotin.
Selftests mein restore, integrity, missing aur tamam v1 regression cases shamil hain.

## v3: SHA-256, verify aur duplicates

Har naye archive ke har file record mein lowercase 64-hex `sha256` save hota hai. Hash source ke bajaye ZIP member ke asal uncompressed bytes se 1 MiB chunks mein nikalta hai; khali file bhi shamil hai. Python stdlib hashlib reuse hota hai. Version 1 index shape, HAATH helper aur v2 commands barqarar hain; kisi doosre module ko nahin badla.

```sh
python skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json verify /tmp/notes.zip
python skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json duplicates
```

- `verify(archive_path, index_path="khazana_index.json")`: indexed ZIP ke tamam members ka size aur SHA-256 milaye. JSON mein archive, ok aur issues milte hain; mismatch, missing/repeated/extra member, corrupt ya missing ZIP par ok false aur CLI exit 1. Unindexed archive error hai. Source files ki zaroorat nahin; verify disk ya index nahin badalta.
- `duplicates(index_path="khazana_index.json")`: ek SHA-256 ke records ko group kare jab content kam az kam do mukhtalif archives mein ho. Naam/path alag ho sakte hain; sirf ek archive ke do members group nahin banate. JSON groups mein sha256 aur files (archive/source/member/size/sha256) hain. Yeh historical index report hai, live verification nahin: har ZIP ke liye verify chalayein.
- Purane be-hash records list/find/restore/integrity/missing mein waise hi chalte hain; koi khamosh migration nahin. Verify unhein checksum unavailable (legacy index) ke saath fail karta hai, duplicates unhein skip karta hai. Nayi archive creation purane records ko preserve karti hai. Baseline chahiye to naya destination archive banayein.
- SHA-256 accidental tabdeeli ka pata deta hai; signed/authenticated manifest nahin. Agar ZIP aur index dono badal diye jayein to authenticity ki guarantee nahin. Index ko trusted/private rakhein.
- Selftests mein checksum (khali/nonempty), valid-CRC tampering, deleted source, verify CLI/status, missing/corrupt ZIP, member set, duplicate content/renamed file, distinct content, malformed hashes aur legacy compatibility shamil hain. Purane tamam regression cases barqarar hain.

## v4: backup, rebuild aur storage stats

Purane commands, version 1 index schema aur v3 selftests salamat hain.

```sh
python skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json backup /tmp/notes.zip /tmp/notes-copy.zip
python skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json rebuild
python skills/vazir/khazana/vazir_khazana.py --index /tmp/khazana.json stats
```

- `backup(archive_path, destination, index_path)`: indexed aur verified ZIP ki byte-for-byte copy naye .zip naam se banaye. Copy ka record bhi index mein aaye; source paths aur members wahi rahein. Existing/indexed destination overwrite nahin hota. Index write fail ho to apni nayi copy hata de. Legacy be-hash index ko pehle rebuild karein.
- `rebuild(index_path)` (CLI alias `index-rebuild`): tamam indexed ZIP members ke SHA-256 aur uncompressed sizes dobara calculate kare. Original source files ki zaroorat nahin. Membership badli, ZIP missing/corrupt ho ya read fail ho to poora purana index salamat rahe; sab sahi hon to aik atomic index write ho. Missing index par khaali result aur koi file nahin banti. Disk par ghair-indexed ZIP dhoondhna is command ka kaam nahin.
- Rebuild jaan-boojh kar maujooda ZIP bytes ko naya baseline maanta hai; isay tampering ka saboot mitane ke liye ghair-iradi taur par na chalayein. Pehle verify ka natija dekh lein.
- `stats(index_path)`: `archives` indexed archives, `files` indexed file copies, `total_size` uncompressed indexed bytes, `archive_bytes` maujood ZIP files ke actual disk bytes, aur `missing_archives` de. Backup ki file copies dobara count hoti hain; deduplication nahin hoti. Missing ZIP ke historical members total mein rehte hain, disk bytes mein nahin. Yeh read-only command hai.

Naye Roman Urdu selftests backup roundtrip/no-overwrite/rollback, legacy aur changed-content rebuild/failed rebuild preservation, empty/missing storage stats, naye CLI commands aur purana behavior jaanchte hain. Tamam pehle ke cases bhi suite mein hain. Sirf KHAZANA folder badla; DREAM aur workflow ko nahin chhera.


## v5: source redundancy coverage (read-only)

API: source_coverage(index_path="khazana_index.json", min_copies=2).
CLI: python skills/vazir/khazana/vazir_khazana.py --index /tmp/index.json coverage --min-copies 2

Har exact indexed source path ke distinct maujood archive paths, missing paths,
copies aur shortfall milte hain; report source path par sorted hai. Threshold
positive integer hai (bool mana). Empty/missing index empty report deta hai,
koi file nahin banata. Legacy be-hash rows bhi shamil hain.

Yeh duplicates() ka badal nahin: woh hash ke mutabiq content group karta hai;
coverage source-path redundancy ka planning view hai. Source ko nahin kholta,
ZIP bytes verify nahin karta aur index nahin badalta. Corrupt magar maujood
regular ZIP bhi path count mein aati hai. content_verified hamesha false hai;
bytes ke liye maujooda verify command alag chalayein. Do paths aik hi device
par ho sakte hain; yeh independent backups ya latest content ki guarantee nahin.
Sirf indexed sources scope mein hain; disk scan ya automatic backup nahin.

Naye selftests do copies, missing copy, deleted source, empty/corrupt index,
invalid thresholds, CLI aur byte-identical index preservation jaanchte hain.
Purane v1-v4 tests barqarar; dono Python entry points --test se chalte hain.

## v6: archive-loss impact simulation (read-only)

`removal_impact(archive_path, index_path="khazana_index.json", min_copies=2)`
reuses `source_coverage` to simulate losing one indexed archive path.

```sh
python skills/vazir/khazana/vazir_khazana.py --index /tmp/index.json impact /tmp/notes.zip --min-copies 2
```

For affected exact source paths, sorted by source, the JSON reports
`copies_before`, `copies_after`, `remaining_paths`, `shortfall_before`,
`shortfall_after` and `newly_uncovered`. Top-level `newly_uncovered` counts
sources losing their final currently present archive path. An already missing
target causes no new loss. Unknown targets and invalid thresholds are errors.

This is a planning view, NOT deletion permission: no ZIP/source contents are
read, no hashes are checked, nothing is deleted or rewritten. Present corrupt
ZIPs still count as paths, versions sharing a source path may differ, and paths
on one device are not independent backups. `content_verified` is false and
`simulation_only` is true. Existing symlink/index validation is reused.

Selftests cover partial overlap, last-copy loss, missing and unknown targets,
invalid thresholds, absent index, CLI JSON and unchanged archive/index bytes.
Both Python entry points continue to support `--test`.
