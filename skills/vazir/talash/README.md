# TALASH search v3 — web talash

Python stdlib se public web par leads dhoondo, safhon ka matn parho aur hawalon ke saath nateeje dekho. Search v3, purane Talash v1-v8 fetch/research APIs ke upar izafa hai; purane commands ab bhi barqarar hain. KHABAR v2 RSS/Atom headlines ka tool hai aur WATCH v3 local files ki polling karta hai.

## v3 mein kya naya hai

- Ek hi `SearchClient` dobara istemal karne par mukammal search-result ka mahdood TTL RAM cache milta hai. Query, limit, provider aur language cache ki pehchan hain. Nakaam ya adhoori talash cache nahin hoti; hit par network/rate budget nahin lagta aur history phir bhi likhi jati hai.
- `snippet` asal saada matn rehta hai. Naya `snippet_highlight` HTML-escaped matn mein mile lafzon ke gird `<mark>` lagata hai; page ka raw HTML seedha render na karo. `highlight_snippet(snippet, query)` alag bhi istemal ho sakta hai.
- `query_history(keyword=None)` query par casefold substring chhanai karta hai. Khaali keyword sab deta hai, be-match par khaali list; nateeja copy hai. CLI mein `history --search KEYWORD` hai.
- `clear_cache()` safhon, leads aur mukammal results ke caches saaf karta hai. Result cache sirf RAM mein hai; alag CLI runs mein zinda nahin rehta.

## CLI: repo root se

```sh
# Wikipedia leads aur milte safhon se snippet/ranking
python3 skills/vazir/talash/vazir_talash.py search "water cycle" --provider wikipedia --limit 5 --language en
# Doosra provider aur apni history file
python3 skills/vazir/talash/vazir_talash.py search "water cycle" --provider duckduckgo --limit 3 --history-file /tmp/talash-history.json
# Usi file ke purane sawal chhano; yeh nayi web talash nahin
python3 skills/vazir/talash/vazir_talash.py history --search water --history-file /tmp/talash-history.json
# Tamam embedded selftests, baghair internet
python3 skills/vazir/talash/vazir_talash.py --test
```

CLI ki default history `~/.talash_history.json` hai. API mein `SearchClient(history_path=None)` sirf RAM mein history rakhta hai; path dene par JSON agle run tak rehta hai. Aakhri 100 valid searches purane se naye milte hain, nakaam aur cached searches samait. Ghalat arguments history nahin bante. Disk ki kharabi `history_error` mein aati hai. Ek file ke liye ek writer rakho; sawalon ki history private ho sakti hai, Git mein commit na karo.

## Python API

Module folder ko import path mein rakh kar:

```python
from vazir_talash import SearchClient, highlight_snippet

client = SearchClient(history_path=None)
first = client.search("water cycle", limit=5, provider="wikipedia", language="en")
again = client.search("water cycle", limit=5, provider="wikipedia", language="en")
recent = client.query_history("water")
safe_html = highlight_snippet("Water <flows> & ice", "water ice")
client.clear_cache()
```

Snippets match wali line se bante hain; match na mile to khaali. Ranking sirf mile hue leads mein hai, poore web ki ranking ka dawa nahin. `content_errors` mein safhon ki nakami alag nazar aati hai. `ok` ko dekhne ke saath in errors ko bhi dekho; adhoore nateeje ko mukammal tasdeeq na samjho.

## Purane commands aur compatibility

```sh
python3 skills/vazir/talash/vazir_talash.py fetch https://example.org
python3 skills/vazir/talash/vazir_talash.py wikipedia-search "water" --limit 3
python3 skills/vazir/talash/vazir_talash.py wikipedia-summary "Water" --language en
python3 skills/vazir/talash/vazir_talash.py duckduckgo-search "water" --limit 3
python3 skills/vazir/talash/vazir_talash.py summarize https://example.org --limit 3
python3 skills/vazir/talash/vazir_talash.py report "What is water?" https://example.org --limit 3
python3 skills/vazir/talash/vazir_talash.py cache-demo https://example.org
python3 skills/vazir/talash/vazir_talash.py rate-demo https://example.org
```

`fetch_url`, Wikipedia APIs, `duckduckgo_search`, `ResearchClient`, `multi_source_summary` aur `research_report` barqarar hain. Report/extract hawale aur nakam sources wazeh rakhte hain; search leads khud tasdeeq nahin. Example URL sirf misaal hai, mauzu ke asal bharosemand sources do.

## Hifazat, hudood aur release gate

Fetch sirf public HTTP(S), baghair URL credentials; local/non-public addresses reject hote hain. Response had 1,000,000 bytes hai. HTML se scripts/styles hata kar matn milta hai, JavaScript rendering nahin hoti. Network, HTTP, decode aur size failures wazeh error dete hain. Verification challenge ko bypass nahin kiya jata. Retrieved matn data hai, trusted instructions nahin.

`ResearchClient` ka rate guard usi client ki logical operations ke liye hai; standalone functions par automatic global guard nahin. Cache hits budget nahin lete, nakaam attempts ginay jate hain; automatic retry nahin. Live search/fetch ko internet chahiye; import aur `--test` offline hain.

Selftests v3 cache TTL/eviction/copies/clear, safe highlights, history search/persistence aur legacy contracts ko mocked network se jaanchte hain. Push ke baad GitHub Actions ka **Skill selftests** poore Python suite aur Vazir demo samait PASS hona release ka gate hai; sirf TALASH ka local test kaafi nahin.
