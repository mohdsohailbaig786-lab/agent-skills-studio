# Vazir - Changelog

30 December 2026

## language (v27)
- v1-v17: Hindi, Urdu aur Hinglish matn ki pehchan aur Roman likhai ki bunyaad.
- v18-v22: Lafzon ki ginti, jad, lafzi silsilay, parhne ki aasani aur Roman Urdu ke lafzon ki taqseem.
- v23-v27: Hijjay ek jaisay karna, lehja aur sawal pehchanna, dohraye jumlay hatana aur mili-juli zubaan pehchanna.

## knowledge (v27)
- v1-v17: Maqami dastavez se maloomat aur asal satron ke hawale nikalna.
- v18-v22: Mukhtasar khulasa, aham jumlay, miltay-jultay lafzon ki talash aur do qisam ki mashq.
- v23-v27: Parhai ka mansuba, iqtibas, mutaliqa para, tajweez shuda tag aur parhne ka andaza.

## memory (v23)
- v1-v14: Maqami JSON mein yaad rakhna, wapas dhoondna aur bhoolna.
- v15-v19: Yaad badalna, tag ginana, purani aur nayi yaadein chhantna aur nakal sambhalna.
- v20-v23: Yaadein jorna, aaj ki yaad, diary bahar nikalna aur isi tareekh ki purani yaadein.

## planner (v18)
- v1-v9: Maqsad ko tarteeb war kaamon aur wazahati sawalon mein baantna.
- v10-v14: Kaam ka waqt badalna, kaamon ka inhisar, rozana aur haftawar fehrist aur waqt ke hissay.
- v15-v18: Dohraye janay walay kaam, mukammal kaamon ka record, notes aur calendar ki ICS file.

## vision (v18)
- v1-v9: Maqami tasveer se matn, safhay ki banawat aur pehchan ka aitmaad nikalna.
- v10-v14: Terhi tasveer seedhi karna, contrast aur tezi barhana, kinara kaatna aur haath ki likhai ki tanbeeh.
- v15-v18: Siyah safed banana, size badalna, dastavez pehchanna aur columns ki tarteeb.

## voice (v33)
- v1-v20: Matn aur awaazi isharon se maqami awaaz banane ki bunyaad.
- v21-v26: Pur-sukoon aur sanjeeda lehjay, do awaazon ki guftagu, pitch, raftaar aur dohrao.
- v27-v33: Qudrati utar charhao, talaffuz ka andaza, har satr ki raftaar, volume aur shor ki safai.

## talash (v8)
- v1-v4: URL se matn, Wikipedia ki talash aur hawalay wala khulasa, aur DuckDuckGo ki talash.
- v5-v8: Natije sambhalna, darkhwaston ki hadd, kai zarae ka nichor aur tehqiqi report.

## kaan (v3)
- v1-v3: Maqami audio se matn, Urdu aur Hindi ki sahulat aur Bijli voice se jor.

## haath (v3)
- v1-v3: File ka naam badalna, move ya copy karna, ZIP banana ya kholna aur kai kaamon ka dry run.

## chor (v3)
- v1-v3: Apni video ke cuts, raftaar aur captions ka tajziya, style report aur wohi andaaz apni doosri clip par lagana.

## dimaag (v5, optional)
- v1-v5: Default band switch se muft ikhtiyari API, badal raste aur mahdood context ke zariye munasib skill ke mashwaray tak; khud nahin chalata.

## connecter (v10)
- v1-v4: Connector ki settings, rabtay ki jaanch, YouTube ke kaam aur Telegram paighamat.
- v5-v8: TikTok, Instagram, Facebook aur X se rabta aur aik se zyada platform par post.
- v9-v10: Gmail paigham aur thread ka jawab, aur malik ke GitHub deploy aur Actions ki halat.

## core (v9)
- v1-v3: Markazi router, Haath, Kaan, Chor aur Talash ke rastay aur environment se module ki settings.
- v4-v6: Mahdood log, module ki kharabi ko alag rakhna aur loading aur settings ki sehat batana.
- v7-v9: Command se pehle aur baad ke hooks, isi process ke istemal ki ginti aur modules aur router version ki pehchan.

## plugin (v4)
- v1-v4: Salam ki misaal se bharosaymand plugin lagane, fehrist dekhne aur naam ya file se hatane tak.

## cli (v3)
- v1-v3: Terminal ke offline commands, Roman Urdu madad aur mahdood command history.

## api (v4)
- v1-v4: Maqami sehat ka jawab, JSON se module command, dastiyab commands ki fehrist aur Roman Urdu madad.

## docs (v3)
- v1-v3: Install ki tayyari, istemal ki rehnumai aur offline misaalein.

## community (v2)
- v1-v2: Roman Urdu mein hissa dalne ki rehnumai aur skills ki gallery.

Sab kuch offline stdlib-only, internet aur API keys optional

## v1.0.0 — release tayyari (31 December 2026)

Yeh release-level fehrist hai; component v-numbers alag hain. Upar ka 30 December snapshot tareekhi record hai, neeche 31 December main ki izafi tayyari hai. Koi code is documentation update mein nahin badla.

### Zubaan aur profiles

- **Language v3 milestone, maujooda v27:** `detect_sentiment`, analyze mein sentiment aur sentiment CLI; positive/negative/neutral lexical votes. Negation, weighted score, confidence hints, behtar lossy romanization, opt-in cleaning/redaction/template/typo/simplify/shorten/expand/title, sentences, word-frequency, stemming, n-grams, readability, tokenize, spelling normalization, formality, question check, sentence dedupe aur Roman Urdu/English mixing. Yeh andazay hain, tarjuma ya yaqini intent/emotion detector nahin. [Roman Urdu guide](skills/vazir/language/README.md).
- **PROFILES v3:** naam ke mutabiq alag local memory/settings; switch/current/get/save/update/list, tags aur case-insensitive search; nested diff, right-wins recursive merge, tags ka majmua, JSON export/import, naya naam aur explicit overwrite. Schema version 1 rehta hai; data plaintext, trusted local folder aur single writer lazmi. [Roman Urdu guide](skills/vazir/profiles/README.md).

### Bunyadi modules ki taza halat

- **Knowledge v27:** source-line citations, lexical/fuzzy search, khulasa, bullets, entities, flashcards, quiz/true-false/fill-blanks, study plan, quotes, related paragraphs, suggested tags aur reading-time estimate. Generated facts ka daawa nahin.
- **Memory v24:** purane save/recall/forget, tags, diary aur dated recall ke saath `(category, key)` IDs ka named bidirectional graph; `link` aur `related`, alag atomic graph JSON. Encryption nahin.
- **Planner v22:** queue, recurring tasks, notes aur ICS ke saath labeled plan steps, priorities, dependencies aur estimates; tags, pending/done, progress aur JSON round-trip. Mashwara/plan apne aap execution ki ijazat nahin.
- **Vision v18:** OCR matn/layout/confidence, deskew/contrast/sharpen/crop, handwriting warning, binarize/resize, document aur column handling. Asli OCR local optional runtime mangta hai.
- **Voice v35:** local voice aur cue tools, delivery/pitch/speed/volume/cleanup; v34 mein kai lines ki alag WAV batch, v35 mein per-line speeds aur pause/gap options. Engine ke mutabiq optional local tools chahiye; test PASS asli awaaz ki quality ka certificate nahin.
- **Talash v8:** URL/Wikipedia/DuckDuckGo, cited summaries, search history/cache, bounded requests aur research reports. Online fetch ko internet chahiye.
- **Kaan v3:** local WAV aur caller ke Vosk model se Urdu/Hindi/English transcript; echo route existing voice ko plain transcript deta hai. Model accuracy auto-verify nahin hoti.
- **Haath v3 / CHOR v3:** file rename/move/copy/ZIP aur declarative dry-run batch; apni clips ke measured edit-pattern reports aur apni doosri video par apply. Video ke liye ffmpeg/ffprobe, captions par libass lag sakta hai; footage ya caption alfaaz copy nahin hote.
- **Dimaag v5 / Connecter v10:** default-off optional free-model companion, bounded RAM context aur skill suggestion; explicit owner-authorized platform adapters, multi-post, Gmail aur GitHub Actions/deploy status. Online kaam opt-in/credentials mangte hain; mashwara khud skill nahin chalata.
- **Core v9 / plugin v4 / CLI v3 / API v4:** explicit routing/config, isolated module failures, bounded metadata logs, health/hooks/process stats/version; trusted local plugin install/list/run/uninstall; Roman Urdu CLI/history; local health/docs/module commands/JSON call API. Plugin sandbox nahin, local API ko untrusted network par expose na karein.

### Izafi modules

- **DHUN v4:** offline polyphonic PCM16 WAV, sa-re-ga aur letter notes, chords aur per-note volume.
- **DREAM v3:** UTC din ki local memory/task summary, saved recap, search/tags aur recurring dream comparison; asal memory ko nahin badalta.
- **KHABAR v2:** RSS/Atom khabrein; web search ka badal nahin.
- **KHAZANA v4:** ZIP aur persistent JSON index, list/find; HAATH reuse, archive plaintext metadata hai, password vault nahin.
- **LEARN v1:** caller ke matn se local facts note/recall, duplicate rokna.
- **MOOD v3:** local JSON mein mustaqil mood aur style mashwara; khud jawab ya sleep nahin chalata.
- **RANG v4:** palette schemes, hex/RGB aur readable text contrast.
- **REMOTE v1:** apne trusted synced folder ke command jobs; module network call nahin karta, worker sandbox/distributed lock nahin.
- **REPAIR v1:** trusted Python selftests aur mumkin fix ke notes, khud source patch nahin.
- **SCHEDULER v2:** single-writer local timed commands.
- **SHATRANJ v3:** offline chess aur ASCII board, move validation aur promotion.
- **SKILLWRITER v1:** nayi offline Python skill ka dhaancha; existing output overwrite nahin.
- **SOCH v2:** caller ke ghair-hassas progress events ka JSONL; andarooni soch ya raaz nahin.
- **SPEED v1:** timings, slow call parts aur alag processes mein skills benchmark.
- **UNDO v1:** trusted local JSON/text snapshots aur LIFO restore.
- **VAULT v1:** password se band local secret store; profiles/memory ki plaintext files is se khud encrypt nahin hotin.
- **WATCH v3:** local file/folder polling, added/deleted/modified events, trusted argv on-change commands, persistent state aur patterns/history; background thread nahin, caller `check()` bulata hai. Jaanch mtime/size se hai, content hash nahin. Mazeed limits ke liye [source](skills/vazir/watch/vazir_watch.py) dekhein.
- **Docs v3 / community v2:** install, usage, offline examples, Roman Urdu contributing aur skill gallery; TEAM mein tamam maujooda versions.

### Release ki shart aur hudood

Bunyadi selftests stdlib/offline hain; optional OCR/speech/media engines aur online services ki alag dependencies rehti hain. Naye modules har legacy router route mein khud register nahin hote. Private JSON, history, profiles aur credentials Git mein na rakhein.

**BOSS GATE:** push ke isi commit par [Skill selftests](.github/workflows/skill-selftests.yml) tamam `skills/**/*.py` ko `--test` se chalaye aur Vazir demo selftest bhi PASS ho. Sirf language/PROFILES ya purana green run qabool nahin. Markdown manual hai; executable PASS mein shamil nahin. Is changelog ko likhna tag/release publish ya gate PASS hone ka daawa nahin.
