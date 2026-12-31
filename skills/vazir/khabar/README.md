# KHABAR v2 — khabrein

RSS 2.0, RSS/RDF aur Atom feeds se headline, link aur published waqt nikalo.
Yeh feed reader hai, search engine nahin; Talash ko import ya duplicate nahin karta.
Sirf Python stdlib: urllib, xml.etree aur local disk cache.

## Istemaal

```sh
python skills/vazir/khabar/vazir_khabar.py https://example.org/feed --cache-dir /tmp/khabar
python skills/vazir/khabar/vazir_khabar.py https://example.org/feed --cache-dir /tmp/khabar --offline
python skills/vazir/khabar/vazir_khabar.py https://example.org/feed --cache-dir /tmp/khabar --refresh --limit 5
python skills/vazir/khabar/vazir_khabar.py --test
python skills/vazir/khabar/selftest.py --test
```

Python API: `Khabar(cache_dir=None, timeout=10).read(url, refresh=False, offline=False, limit=20)`.
`parse_feed(bytes)` seedha mock ya caller ke XML ko parhta hai.
Nateeja: ok, url, headlines (title/link/published), source aur warning.

## Cache ka qanoon

Pehli baar network; valid cache milne par dobara network bilkul nahin.
Restart ke baad bhi cache rehta hai. Taza khabrein sirf --refresh par.
--offline kabhi network nahin karta, refresh saath ho tab bhi nahin.
Refresh/network/XML fail ho to purana valid cache warning ke saath milta hai.
Cache na ho aur network fail ho to ok=false aur exit 1. Khaali valid feed ok=true hai.
Cache har exact URL ke SHA-256 naam wali XML file mein hai; atomic replace hota hai.
Default ~/.cache/vazir/khabar; private feed data ko apne munasib local folder mein rakho.
Hash sirf cache filename ke liye hai. Cache plaintext hai, encryption nahin.

## Hudood aur tests

HTTP(S) URLs, baghair credentials; 10 second timeout aur 2 MiB XML limit.
Sirf bharosemand feed URLs do; service par untrusted URLs expose na karo.
Link/published feed ke apne alfaaz hain, date normalize ya articles fetch nahin hote.
Relative links resolve nahin hote. Koi automatic polling, expiry ya router tabdeeli nahin.
Offline unittest mock RSS/Atom, duplicate removal, empty/malformed/oversize XML,
cache restart, network-free hits, refresh, offline fallback aur validation cover karta hai.
Existing Actions har Python file ko --test ke saath chalata hai; workflow nahin badla.

Duplicate check: existing Vazir directories aur recursive repository paths mein
KHABAR/RSS/Atom/feed naam ka module nahin tha; Talash ka fetch/research interface
alag hai. Sirf is naye folder mein tabdeeli ki gayi.

## v2: lafz, kai feeds aur top(n)

Purana single-feed read aur CLI, cache-first rawayya, offline aur refresh fallback waise hi hain.
read ki asal feed tartib nahin badalti. Keywords title par casefold substring OR milan hain;
string ek lafz/phrase hai, list mein koi bhi lafz mil sakta hai. Khaali list ya khaali lafz sab dete hain.
Filter hamesha limit se pehle lagta hai; cache mein asal XML hi rehta hai.

Python API:

- `Khabar().read(url, keywords=['science', 'space'], limit=5)`
- `Khabar().read_many([url1, url2], keywords='science', limit=20)`
- `Khabar().top(5, [url1, url2], offline=True)`
- `filter_headlines(rows, keywords)` aur `top(rows, n)` seedhe rows par bhi kaam karte hain.

read_many zyada se zyada 8 workers se feeds saath parhta hai. Har URL ka apna v1 cache hai.
Duplicate URL ek baar; duplicate headline link se, aur be-link headline title/published se hat-ti hai.
Pehle feed ki duplicate row rakhi jati hai. Merged nateeja nayi tareekh se purani taraf hota hai.
RSS RFC dates aur Atom ISO dates UTC mein compare hote hain; timezone na ho to UTC maana jata hai.
Na-maloom/ghalat tareekh aakhir mein, barabar waqt par input tartib rehti hai.
Kisi feed ki nakami par bhi doosri khabrein milti hain lekin ok=false hota hai;
feeds metadata har URL ka ok/source/warning deta hai. Warning mein nakam URL bhi hota hai.

Top ki ginti 0 se 1000; limit 1 se 1000. Kam headlines hon to jitni dastiyab hon utni milti hain.
Top pehle tamam parsed rows ko sort karta hai, har feed ko pehle 20 par nahin kaat-ta.

CLI:

```sh
python skills/vazir/khabar/vazir_khabar.py https://example.org/rss https://example.org/atom --keyword science --keyword space --top 5
python skills/vazir/khabar/vazir_khabar.py https://example.org/rss --keyword news --offline --limit 3
python skills/vazir/khabar/selftest.py --test
```

Offline selftests mein filter_case, multi_feed_case, top_case aur legacy_case ke saath v1 RSS/Atom,
cache restart, fallback, validation aur khaali feed ki jaanch bhi shamil hai.

## Release ki tayyari: KHABAR v2

Is release mein KHABAR v2 hai; WATCH v3 aur TALASH search v3 alag tools hain. KHABAR ka kaam RSS/Atom headlines, keyword chhanai, kai feeds ka majmua aur tareekh ke mutabiq top nateeje hai. Khabron ke links ko asal article ki tasdeeq na samjho.

Repo root se pehle cache bharo, phir baghair network wahi feed parho:

```sh
python3 skills/vazir/khabar/vazir_khabar.py https://example.org/rss --refresh --limit 5
python3 skills/vazir/khabar/vazir_khabar.py https://example.org/rss --offline --keyword science --limit 5
python3 skills/vazir/khabar/selftest.py --test
```

`example.org/rss` sirf misaal hai; apna bharosemand RSS/Atom URL do. Offline cache maujood na ho to kamyabi ka dawa nahin hota. Push ke baad GitHub Actions ka **Skill selftests** poore suite samait PASS hona release ka gate hai; sirf KHABAR ka test kaafi nahin.
